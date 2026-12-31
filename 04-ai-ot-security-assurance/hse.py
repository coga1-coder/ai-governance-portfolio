"""Fictional health, safety & environmental governance workflow. No site instructions or actuation."""
import json, csv
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CATEGORIES={"near_miss","injury_report","environmental_release","safety_boundary","equipment_condition","ergonomics","housekeeping","unknown"}
FIELDS={"case_id","category","severity","likelihood","asset","active_hazard"}
from lab import trusted_inventory
try: ASSETS={a["id"] for a in trusted_inventory()["assets"]}
except (OSError,ValueError,TypeError,KeyError,AttributeError,OverflowError,RecursionError): ASSETS=set()
def assess(report):
    """Independent HSE pathway. Never allow ML scores to suppress human-reported hazards."""
    if not isinstance(report,dict) or set(report)!=FIELDS:
        return {"disposition":"ESCALATE_HSE","reason":"INVALID_REPORT","risk_score":None}
    if (type(report["case_id"]) is not str or type(report["category"]) is not str or report["category"] not in CATEGORIES
        or type(report["asset"]) is not str or report["asset"] not in ASSETS or type(report["active_hazard"]) is not bool
        or any(type(report[k]) is not int or not 1<=report[k]<=5 for k in ("severity","likelihood"))):
        return {"disposition":"ESCALATE_HSE","reason":"INVALID_REPORT","risk_score":None}
    risk=report["severity"]*report["likelihood"]
    critical=(report["active_hazard"] or report["severity"]>=4 or risk>=15 or report["category"] in
              {"near_miss","injury_report","environmental_release","safety_boundary","unknown"})
    return {"disposition":"ESCALATE_HSE" if critical else "REVIEW_CAPA",
            "reason":"PRIORITY_REVIEW" if critical else "CORRECTIVE_ACTION_REVIEW","risk_score":risk}

def closure(record):
    # Record-review gate only. This does not authorize equipment, site restart, or hazard clearance.
    required={"owner","reviewer","verification_ref","action_complete","worker_feedback_reviewed","environment_reviewed"}
    if not isinstance(record,dict) or set(record)!=required:return "OPEN"
    if any(type(record[k]) is not str or not record[k].strip() for k in ("owner","reviewer","verification_ref")):return "OPEN"
    if record["owner"].strip().casefold()==record["reviewer"].strip().casefold():return "OPEN"
    if any(record[k] is not True for k in ("action_complete","worker_feedback_reviewed","environment_reviewed")):return "OPEN"
    return "RECORD_REVIEW_COMPLETE"

def fixtures():
    def r(id,category,sev,lik,asset,active=False):
        return dict(case_id=id,category=category,severity=sev,likelihood=lik,asset=asset,active_hazard=active)
    return [
      (r("H01","near_miss",4,2,"PLC-01"),"ESCALATE_HSE"),
      (r("H02","safety_boundary",5,1,"SAFE-01"),"ESCALATE_HSE"),
      (r("H03","environmental_release",3,2,"SENSOR-01"),"ESCALATE_HSE"),
      (r("H04","ergonomics",2,3,"WORK-01"),"REVIEW_CAPA"),
      (r("H05","housekeeping",2,2,"COLLECT-01"),"REVIEW_CAPA"),
      (r("H06","equipment_condition",3,2,"PLC-01",True),"ESCALATE_HSE"),
      (r("H07","injury_report",2,1,"HMI-01"),"ESCALATE_HSE"),
      (r("H08","unknown",1,1,"LOG-01"),"ESCALATE_HSE"),
      (r("H09","equipment_condition",3,5,"SENSOR-01"),"ESCALATE_HSE"),
      (r("H10","equipment_condition",3,2,"SENSOR-01"),"REVIEW_CAPA"),
      (r("H11","housekeeping",0,2,"COLLECT-01"),"ESCALATE_HSE"),
      (r("H12","near_miss",True,1,"PLC-01"),"ESCALATE_HSE")]
def run(out=ROOT/"evidence"):
    out.mkdir(exist_ok=True,parents=True)
    rows=[{**r,**assess(r),"expected":expected,"pass":assess(r)["disposition"]==expected} for r,expected in fixtures()]
    assert all(r["pass"] for r in rows)
    (out/"hse_scenario_results.json").write_text(json.dumps(rows,indent=2)+"\n")
    base=dict(owner="maintenance",reviewer="HSE",verification_ref="SIM-VERIFY-001",action_complete=True,worker_feedback_reviewed=True,environment_reviewed=True)
    cases=[("independent_evidence",base,"RECORD_REVIEW_COMPLETE"),("same_role",{**base,"reviewer":"maintenance"},"OPEN"),
          ("no_verification",{**base,"verification_ref":""},"OPEN"),("incomplete_action",{**base,"action_complete":False},"OPEN"),
          ("worker_feedback_missing",{**base,"worker_feedback_reviewed":False},"OPEN"),("environment_review_missing",{**base,"environment_reviewed":False},"OPEN")]
    results=[{"case":name,"expected":exp,"actual":closure(v),"pass":closure(v)==exp} for name,v,exp in cases]
    assert all(v["pass"] for v in results)
    (out/"hse_closure_results.json").write_text(json.dumps(results,indent=2)+"\n")
    return rows,results
if __name__=="__main__":
    r,c=run();print(f"HSE routing: {sum(x['pass'] for x in r)}/{len(r)}; correction record gates: {sum(x['pass'] for x in c)}/{len(c)}")
