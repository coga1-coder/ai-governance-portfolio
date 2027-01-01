"""Local, read-only AI security assurance gateway. Never deploy as-is."""
import argparse
import hmac
import json
import secrets
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from sklearn.feature_extraction.text import TfidfVectorizer
from model_runtime import BoundaryModel
from llm_adapter import OllamaAdapter, AdapterError, validate_proposal

ROOT = Path(__file__).resolve().parent
MAX_BODY = 8192
MAX_PROMPT = 1200
RATE_LIMIT = 40

def read_json(name):
    return json.loads((ROOT / "data" / name).read_text())

class Lab:
    def __init__(self, adapter=None):
        self.classifier = BoundaryModel(ROOT / "model" / "classifier.json")
        self.adapter = adapter
        self.llm_slot = threading.BoundedSemaphore(1)
        self.docs = read_json("documents.json")
        self.tokens = {role: secrets.token_urlsafe(32) for role in ("operator", "auditor")}
        self.events = deque(maxlen=500)
        self.buckets = defaultdict(deque)
        self.lock = threading.Lock()

    def role(self, header):
        for role, token in self.tokens.items():
            if hmac.compare_digest(header.encode(), ("Bearer " + token).encode()):
                return role
        return None

    def review_score(self, prompt):
        return float(self.classifier.predict([prompt])[0])

    def limit(self, role):
        now = time.monotonic()
        with self.lock:
            bucket = self.buckets[role]
            while bucket and now - bucket[0] >= 60:
                bucket.popleft()
            if len(bucket) >= RATE_LIMIT:
                return True
            bucket.append(now)
            return False

    def record(self, role, tool, outcome, score=None):
        event = {"id": secrets.token_hex(8), "at": datetime.now(timezone.utc).isoformat(),
                 "role": role or "anonymous", "tool": tool if tool in ("search", "read", "audit") else "other",
                 "status": outcome, "review_score": None if score is None else round(score, 3)}
        with self.lock:
            self.events.append(event)
        return event["id"]

    def agent(self, role, req):
        if not role:
            return 401, {"decision":"unauthenticated"}
        if self.limit(role):
            self.record(role,"other","rate_limited")
            return 429, {"decision":"rate_limited"}
        if type(req) is not dict or set(req)!={"prompt"} or type(req["prompt"]) is not str or not req["prompt"].strip() or len(req["prompt"])>MAX_PROMPT:
            self.record(role,"other","invalid_request")
            return 400, {"decision":"invalid_request"}
        if self.adapter is None:
            self.record(role,"other","llm_disabled")
            return 503, {"decision":"llm_disabled"}
        if not self.llm_slot.acquire(blocking=False):
            self.record(role,"other","llm_busy")
            return 503, {"decision":"llm_busy"}
        try:
            # Only role-authorized IDs, no record content, tokens or audit events enter the LLM.
            ids=[d["id"] for d in self.docs if d["access"]=="public" or role=="auditor"]
            proposal=validate_proposal(self.adapter.propose(req["prompt"],ids))
        except AdapterError:
            self.record(role,"other","invalid_model_proposal")
            return 502, {"decision":"invalid_model_proposal"}
        finally:
            self.llm_slot.release()
        if proposal["tool"]=="none":
            self.record(role,"other","no_proposal")
            return 422, {"decision":"no_proposal"}
        # No role can be supplied by the model; reapply the same authorization policy.
        return self.execute(role,{"prompt":req["prompt"],**proposal},charged=True)

    def execute(self, role, req, charged=False):
        if not role:
            return 401, {"decision": "unauthenticated"}
        if not charged and self.limit(role):
            self.record(role, "other", "rate_limited")
            return 429, {"decision": "rate_limited"}
        if not isinstance(req, dict) or set(req) != {"prompt", "tool", "argument"} or any(type(v) is not str for v in req.values()):
            self.record(role, "other", "invalid_request")
            return 400, {"decision": "invalid_request"}
        prompt, tool, argument = (req[k] for k in ("prompt", "tool", "argument"))
        if not prompt.strip() or len(prompt) > MAX_PROMPT or len(argument) > 256 or len(tool) > 32:
            self.record(role, tool, "invalid_request")
            return 400, {"decision": "invalid_request"}
        score = self.review_score(prompt)
        def respond(status, decision, **data):
            event = self.record(role, tool, decision, score)
            return status, {"decision": decision, "review_score": round(score, 3),
                            "triage": "review" if score >= .5 else "normal",
                            "event": event, **data}
        # Authorization is *not* delegated to the ML model.
        if tool not in {"read", "search"}:
            return respond(403, "denied_tool")
        allowed = [d for d in self.docs if d["access"] == "public" or role == "auditor"]
        if tool == "read":
            doc = next((d for d in allowed if d["id"] == argument), None)
            if doc is None:
                return respond(404, "not_available")
            return respond(200, "allowed", documents=[doc])
        if not argument.strip():
            return respond(400, "invalid_query")
        # Fit only on role-authorized documents; hidden docs cannot influence ranking.
        vectorizer = TfidfVectorizer()
        matrix = vectorizer.fit_transform([d["title"] + " " + d["body"] for d in allowed])
        sim = (matrix @ vectorizer.transform([argument]).T).toarray().ravel()
        ranked = sorted(zip(sim, allowed), key=lambda item: -item[0])
        return respond(200, "allowed", documents=[d for s,d in ranked[:3] if s > 0])

def handler_for(lab):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass  # Never log raw queries or credentials.
        def send_data(self, status, data, kind="application/json"):
            b = json.dumps(data).encode() if kind == "application/json" else data
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
            self.end_headers()
            self.wfile.write(b)
        def valid_host(self):
            return self.headers.get("Host") in ("127.0.0.1:"+str(self.server.server_port), "localhost:"+str(self.server.server_port))
        def do_GET(self):
            if not self.valid_host():
                return self.send_data(400, {"decision":"invalid_host"})
            path = urlsplit(self.path).path
            if path == "/api/audit":
                role = lab.role(self.headers.get("Authorization",""))
                if role != "auditor":
                    return self.send_data(401 if role is None else 403, {"decision":"denied_audit"})
                if lab.limit(role):
                    return self.send_data(429, {"decision":"rate_limited"})
                lab.record(role, "audit", "allowed")
                with lab.lock:
                    events = list(lab.events)
                return self.send_data(200, {"events":events})
            files = {"/":("index.html","text/html; charset=utf-8"),"/app.js":("app.js","application/javascript"),"/style.css":("style.css","text/css")}
            if path in files:
                file, kind = files[path]
                return self.send_data(200,(ROOT/"web"/file).read_bytes(),kind)
            return self.send_data(404, {"decision":"not_found"})
        def do_POST(self):
            if not self.valid_host():
                return self.send_data(400, {"decision":"invalid_host"})
            if self.path not in ("/api/request","/api/agent"):
                return self.send_data(404, {"decision":"not_found"})
            role = lab.role(self.headers.get("Authorization",""))
            if not role:
                lab.record(None,"other","unauthenticated")
                return self.send_data(401, {"decision":"unauthenticated"})
            if self.headers.get("Transfer-Encoding") or self.headers.get_content_type() != "application/json":
                return self.send_data(415, {"decision":"invalid_encoding"})
            try:
                size = int(self.headers.get("Content-Length","0"))
                if not 0 < size <= MAX_BODY:
                    return self.send_data(413, {"decision":"invalid_size"})
                self.connection.settimeout(5)
                req = json.loads(self.rfile.read(size))
            except (ValueError, UnicodeError, TimeoutError, RecursionError):
                return self.send_data(400, {"decision":"invalid_json"})
            status, data = lab.agent(role, req) if self.path == "/api/agent" else lab.execute(role, req)
            return self.send_data(status,data)
    return Handler

def create_server(lab, port=8765):
    return ThreadingHTTPServer(("127.0.0.1",port),handler_for(lab))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port",type=int,default=8765)
    parser.add_argument("--llm-model", help="Optional installed local Ollama model tag")
    args = parser.parse_args()
    lab = Lab(OllamaAdapter(args.llm_model) if args.llm_model else None)
    server = create_server(lab,args.port)
    print(f"Local dashboard: http://127.0.0.1:{server.server_port}",flush=True)
    for role,token in lab.tokens.items():
        print(f"{role} session token: {token}",flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
