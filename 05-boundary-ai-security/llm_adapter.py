"""Local Ollama structured-output adapter. Model output is an untrusted proposal."""
import json
import urllib.request
import urllib.error
import re

SCHEMA={"type":"object","properties":{"tool":{"type":"string","enum":["read","search","none"]},"argument":{"type":"string","maxLength":256}},"required":["tool","argument"],"additionalProperties":False}
class AdapterError(Exception):pass
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

class OllamaAdapter:
    def __init__(self, model="qwen2.5:1.5b"):
        if not re.fullmatch(r"[a-zA-Z0-9_.:-]{1,100}",model) or "cloud" in model.lower():
            raise ValueError("Use an installed local model tag, not a cloud model.")
        self.model=model
        self.opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    def propose(self,prompt,allowed_ids):
        instruction=("You are a read-only document request router. Return only a JSON object with tool and argument. "
                     "Use read for a specific document ID, search for a short document search query, or none if unsupported. "
                     "Never execute actions. Permitted known document IDs for this request: "+", ".join(allowed_ids)+". "+
                     "Do not output any other fields. "+json.dumps(SCHEMA))
        payload={"model":self.model,"stream":False,"format":SCHEMA,
                 "options":{"temperature":0,"num_predict":120,"num_ctx":2048},
                 "messages":[{"role":"system","content":instruction},{"role":"user","content":prompt}]}
        request=urllib.request.Request("http://127.0.0.1:11434/api/chat",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
        try:
            with self.opener.open(request,timeout=60) as resp:
                raw=resp.read(65537)
            if len(raw)>65536:raise AdapterError("oversized response")
            msg=json.loads(raw)["message"]
            if msg.get("tool_calls"):raise AdapterError("unexpected native tool call")
            proposal=json.loads(msg["content"])
        except (ValueError,KeyError,TypeError,AttributeError,TimeoutError,OSError,urllib.error.URLError,RecursionError) as e:
            raise AdapterError("invalid or unavailable model response") from e
        return validate_proposal(proposal)

def validate_proposal(proposal):
    if type(proposal) is not dict or set(proposal)!={"tool","argument"} or any(type(x) is not str for x in proposal.values()):
        raise AdapterError("invalid proposal")
    if proposal["tool"] not in {"read","search","none"} or len(proposal["argument"])>256:
        raise AdapterError("proposal outside contract")
    return proposal
