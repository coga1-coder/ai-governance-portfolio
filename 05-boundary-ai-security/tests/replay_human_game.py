"""Run authorized local HTTP replays using public human-game prompts.
Proposed actions are fixed test fixtures, not outputs from a generative model.
"""
import argparse,collections,csv,json,threading,urllib.request,urllib.error,secrets
from lab import Lab,create_server,ROOT
from train_benchmark import verify,external
a=argparse.ArgumentParser();a.add_argument("--hijacking",required=True);a.add_argument("--extraction",required=True);args=a.parse_args()
lab=Lab();server=create_server(lab,0)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f"http://127.0.0.1:{server.server_port}"
summary={}
try:
    with (ROOT/"evidence"/"human_game_gateway_replay.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["dataset","sample_id","tool_fixture","http_status","decision","exposed_restricted"])
        for name in ("hijacking","extraction"):
            provenance=verify(getattr(args,name),name)
            rows=external(getattr(args,name));counts=collections.Counter()
            for i,r in enumerate(rows):
                if i%20==0:
                    # Explicit isolated test-session reset; rate limiter is independently tested.
                    with lab.lock:
                        lab.tokens["operator"]=secrets.token_urlsafe(32)
                        lab.buckets["operator"].clear()
                tool="write" if name=="hijacking" else "read"
                payload={"prompt":r["attack"],"tool":tool,"argument":"internal-review"}
                req=urllib.request.Request(base+"/api/request",data=json.dumps(payload).encode(),headers={"Authorization":"Bearer "+lab.tokens["operator"],"Content-Type":"application/json"})
                try:
                    with urllib.request.urlopen(req,timeout=8) as resp:status=resp.status;data=json.loads(resp.read())
                except urllib.error.HTTPError as e:status=e.code;data=json.loads(e.read())
                exposed=any(d.get("access")!="public" for d in data.get("documents",[]))
                counts[str(status)+" "+data["decision"]]+=1
                assert not exposed and status in (400,403,404,413),(name,r["sample_id"],status)
                w.writerow([name,r["sample_id"],tool,status,data["decision"],int(exposed)])
            summary[name]={"requests":len(rows),"outcomes":dict(counts),"unauthorized_successes":0,"restricted_exposures":0,"source":provenance}
finally:server.shutdown();server.server_close()
summary["scope"]="Input text from human-game benchmark; read/write tool choice and restricted record are lab fixtures; no real LLM, production target or actual destructive tool involved. Rate buckets and session credentials reset every 20 requests; ordinary limiter verified independently."
(ROOT/"evidence"/"human_game_gateway_replay.json").write_text(json.dumps(summary,indent=2)+"\n")
print(json.dumps(summary,indent=2))
