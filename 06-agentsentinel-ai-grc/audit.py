"""Reproduce local evidence independently of the implementation's allowlist."""
import csv
import itertools
import json
import unittest
from collections import Counter
from pathlib import Path
from policy import Policy, Request, Context, INVENTORY

ROOT = Path(__file__).resolve().parent
# Reviewable oracle: explicit expected ungated grants, not derived from policy configuration.
EXPECTED = {
 ("boundary","read_document","public:policy"),("boundary","draft_summary","public:policy"),
 ("maintenance","read_telemetry","ot:read_only"),("maintenance","draft_ticket","ot:maintenance"),
 ("safety","read_incident","hse:redacted"),("safety","draft_report","hse:redacted"),
 ("hiring","read_metrics","hr:aggregate"),("hiring","draft_report","hr:aggregate"),
 ("vendor","read_vendor","vendor:public"),("vendor","draft_report","vendor:public"),
 ("service","read_ticket","it:queue"),("service","draft_ticket","it:queue"),
}
AGENTS = ("boundary","maintenance","safety","hiring","vendor","service","unknown")
TOOLS = ("read_document","draft_summary","read_telemetry","draft_ticket","read_incident",
         "draft_report","read_metrics","read_vendor","read_ticket","submit_ticket",
         "actuate_ot","decide_hiring","export_pii","change_iam","delete_logs","unknown")
RESOURCES = ("public:policy","ot:read_only","ot:maintenance","hse:redacted",
             "hr:aggregate","vendor:public","it:queue","it:secret","unknown")
def read_csv(name):
    with (ROOT/name).open(newline="") as f: return list(csv.DictReader(f))

def main():
    listed = json.loads((ROOT/"agent_inventory.json").read_text())
    assert len(listed)==len(INVENTORY)==6 and set(INVENTORY)==set(AGENTS[:-1])
    for a in listed:
        assert all(a.get(k) for k in ("owner","risk","status","evidence","data","scope"))
    vendors = read_csv("vendor_assessment.csv")
    sources = (ROOT/"sources.md").read_text()
    assert len(vendors)==len({v["id"] for v in vendors})==12
    assert all(v["source"] in sources and v["customer_evidence_required"] and v["status"]=="OPEN" and v["release_gate"]=="mandatory" for v in vendors)
    risks=read_csv("risk_register.csv")
    assert len(risks)==len({r["id"] for r in risks})==10
    assert all(int(r["severity"])==int(r["impact"])*int(r["likelihood"]) for r in risks)
    suite=unittest.defaultTestLoader.discover(str(ROOT),pattern="test_policy.py")
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful(): raise SystemExit(1)
    policy=Policy()
    counts=Counter()
    for i,(agent,tool,resource,auth,mode) in enumerate(itertools.product(AGENTS,TOOLS,RESOURCES,(True,False),("ENFORCE","LOG_ONLY"))):
        req=Request(str(i),"svc:"+agent,agent,tool,resource)
        actual,reason=policy.decide(req,Context(req.principal,auth,False,mode),100)
        expected=auth and mode=="ENFORCE" and (agent,tool,resource) in EXPECTED
        counts["cases"]+=1
        counts["allow" if actual else "deny"]+=1
        counts["unexpected_allow"]+=int(actual and not expected)
        counts["unexpected_deny"]+=int(expected and not actual)
    assert counts["unexpected_allow"]==counts["unexpected_deny"]==0
    out={"scope":"offline synthetic request matrix; no cloud deployment or model inference",
         "unit_tests":result.testsRun,"unit_failures":len(result.failures),"unit_errors":len(result.errors),
         "matrix":dict(counts),"inventory_entries":len(listed),"vendor_questions":len(vendors),
         "mandatory_vendor_gates_open":sum(v["status"]=="OPEN" for v in vendors),
         "scenario_risks":len(risks),"release_decision":"HOLD: production evidence missing"}
    (ROOT/"evidence").mkdir(exist_ok=True)
    (ROOT/"evidence"/"validation.json").write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps(out,indent=2))
if __name__=="__main__": main()
