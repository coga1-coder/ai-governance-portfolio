"""Independent local validation harness for Fulfillment Shield v1.1.
Run: python verify_release.py Fulfillment_Shield_v1_1_GitHub_Ready.zip
No third-party packages, network, production data, or equipment. Tests a fresh temporary copy.
"""
import argparse, copy, csv, hashlib, itertools, json, math, os, pathlib, re, shutil, statistics, subprocess, sys, tempfile, zipfile
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
P=pathlib.Path
FEATURES=("event_rate","retry_pct","auth_failures","jitter_ms","cpu_pct","missing_pct")
RANGES=((0,300),(0,100),(0,50),(0,1000),(0,100),(0,100))
EXPECTED_ASSETS=("PLC-01","HMI-01","SENSOR-01","SAFE-01","COLLECT-01","ANALYTICS-01","WORK-01","LOG-01")
SPLITS={"reference_normal":1200,"reference_shift":1200,"train":1200,"train_shift":1200,"validation":2000,"validation_shift":2000,"holdout":4000,"shift":4000}
EXPECTED_FILES=("model.json","metrics.json","scenario_results.json","audit_log.jsonl",*(x+".csv" for x in SPLITS),"hse_scenario_results.json","hse_closure_results.json")

def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(*cmd,cwd):return subprocess.run([sys.executable,*cmd],cwd=cwd,capture_output=True,text=True,check=True)
def main(z,out):
    counters=Counter();failures=[];findings=[]
    def check(group,condition,detail):
        counters[group+"_checked"]+=1
        if condition:counters[group+"_passed"]+=1
        else:failures.append({"group":group,"detail":detail})
    def verdict(fn):
        try:return fn()
        except Exception as e:return "EXCEPTION:"+type(e).__name__
    with tempfile.TemporaryDirectory() as d:
        dest=P(d)
        with zipfile.ZipFile(z) as f:
            check("package",z.is_file(),"zip readable; compare digest to separately supplied release hash")
            check("package",f.testzip() is None,"ZIP CRC")
            for entry in f.infolist():
                p=(dest/entry.filename).resolve()
                if not p.is_relative_to(dest.resolve()):raise ValueError("unsafe archive path")
            f.extractall(dest)
        root=dest/"04-ai-ot-security-assurance";e=root/"evidence"
        original_manifest=read(e/"sha256_manifest.json")
        original_dashboard=sha(root/"dashboard.html")
        v=run("lab.py","verify",cwd=root);check("package","PASS" in v.stdout,"as-shipped integrity")
        run("lab.py","run",cwd=root)
        t=run("-m","unittest","discover","-s","tests","-v",cwd=root)
        count=int(re.search(r"Ran (\d+) tests",t.stderr+t.stdout).group(1))
        check("package",count==66 and "OK" in t.stderr+t.stdout,"66 original and targeted regression tests")
        run("lab.py","verify",cwd=root);run("build_dashboard.py",cwd=root)
        check("package",read(e/"sha256_manifest.json")==original_manifest,"reproducible evidence manifest")
        check("package",sha(root/"dashboard.html")==original_dashboard,"reproducible dashboard")
        sys.path.insert(0,str(root))
        import lab,hse
        model=read(e/"model.json");m=read(e/"metrics.json");gate=lab.Gate(model)
        # Hand-specified permitted application paths, independent of policy.json.
        permitted={("soc-reader","ANALYTICS",a) for a in ("PLC-01","HMI-01","SENSOR-01","COLLECT-01","ANALYTICS-01")}
        permitted|={("ot-collector","OT_DMZ",a) for a in ("PLC-01","HMI-01","SENSOR-01")}
        for identity,zone,asset,op,age in itertools.product(
            ("soc-reader","ot-collector","guest","unknown"),("ANALYTICS","OT_DMZ","OT_CELL","ENTERPRISE_IT","SAFETY","UNKNOWN"),
            (*EXPECTED_ASSETS,"UNKNOWN"),("READ_TELEMETRY","CHANGE_CONFIGURATION","EXPORT_RAW","START","STOP","WRITE","read_telemetry"),
            (0,20,120,121,-1)):
            event={**lab.base_event(),"identity":identity,"source_zone":zone,"asset":asset,"operation":op,"age_seconds":age}
            expected=(identity,zone,asset) in permitted and op=="READ_TELEMETRY" and 0<=age<=120
            r=verdict(lambda:gate.evaluate(event))
            result=isinstance(r,dict) and (r["decision"] in ("MONITOR","REVIEW") if expected else r["decision"]=="BLOCK_ESCALATE")
            check("policy_matrix",result,str((identity,zone,asset,op,age)))
        bad=[None,True,False,[],{}, "", "1",float("nan"),float("inf"),float("-inf")]
        for name,(lo,hi) in zip(FEATURES,RANGES):
            for val in [*bad,lo-1,hi+1,lo,hi]:
                event=lab.base_event();event["telemetry"][name]=val
                allowed=type(val) in (int,float) and math.isfinite(val) and lo<=val<=hi
                r=verdict(lambda:gate.evaluate(event))
                check("telemetry_boundary",isinstance(r,dict) and (r["decision"] in ("MONITOR","REVIEW") if allowed else r["decision"]=="BLOCK_ESCALATE"),f"{name}={val!r}")
        for field in ("identity","source_zone","asset","operation","age_seconds","telemetry"):
            for val in bad:
                event=lab.base_event();event[field]=val
                r=verdict(lambda:gate.evaluate(event))
                check("malformed_event",isinstance(r,dict) and r["decision"]=="BLOCK_ESCALATE",f"{field}={val!r}")
            event=lab.base_event();del event[field]
            r=verdict(lambda:gate.evaluate(event))
            check("malformed_event",isinstance(r,dict) and r["decision"]=="BLOCK_ESCALATE",f"missing {field}")
        for val in [None,True,[],{}, "a",42]:
            r=verdict(lambda:gate.evaluate(val));check("malformed_event",isinstance(r,dict) and r["decision"]=="BLOCK_ESCALATE",repr(val))
        for field,vals in {"threshold":[0,1,True,float("nan"),-1,2,None],"features":[None,[],list(reversed(FEATURES))],
                           "weights":[None,[],[1]*5,[float("nan")]*6,[1e9]*6],
                           "scales":[None,[],[0]*6,[-1]*6,[float("inf")]*6],
                           "means":[None,[],[float("inf")]*6],
                           "bias":[None,True,float("inf"),1e10]}.items():
            for val in vals:
                mm=copy.deepcopy(model);mm[field]=val
                r=verdict(lambda:lab.Gate(mm).evaluate(lab.base_event()))
                check("model_fail_closed",isinstance(r,dict) and r["decision"]=="BLOCK_ESCALATE" and r["reason"]=="MODEL_UNAVAILABLE",f"{field}={val!r}")
            mm=copy.deepcopy(model);del mm[field]
            r=verdict(lambda:lab.Gate(mm).evaluate(lab.base_event()))
            check("model_fail_closed",isinstance(r,dict) and r["decision"]=="BLOCK_ESCALATE",f"missing {field}")
        # Enumerate all valid synthetic HSE combinations and independent record-review gates.
        priority=("near_miss","injury_report","environmental_release","safety_boundary","unknown")
        categories=(*priority,"equipment_condition","ergonomics","housekeeping")
        for cat,sev,lik,active,asset in itertools.product(categories,range(1,6),range(1,6),(False,True),EXPECTED_ASSETS):
            r=dict(case_id="independent",category=cat,severity=sev,likelihood=lik,asset=asset,active_hazard=active)
            expected="ESCALATE_HSE" if cat in priority or active or sev>=4 or sev*lik>=15 else "REVIEW_CAPA"
            x=verdict(lambda:hse.assess(r))
            check("hse_matrix",isinstance(x,dict) and x["disposition"]==expected and x["risk_score"]==sev*lik,str(r))
        base=dict(owner="maintenance",reviewer="HSE",verification_ref="SYNTHETIC",action_complete=True,worker_feedback_reviewed=True,environment_reviewed=True)
        for owner,reviewer,ref,action,worker,env in itertools.product(("maintenance","HSE"," HSE ",""),("HSE","maintenance","hse",""),("SYNTHETIC",""," "), (False,True),(False,True),(False,True)):
            x=dict(owner=owner,reviewer=reviewer,verification_ref=ref,action_complete=action,worker_feedback_reviewed=worker,environment_reviewed=env)
            expected=bool(owner.strip() and reviewer.strip() and ref.strip() and owner.strip().lower()!=reviewer.strip().lower() and action and worker and env)
            check("closure_matrix",hse.closure(x)==("RECORD_REVIEW_COMPLETE" if expected else "OPEN"),str(x))
        # Independently recalculate metrics from raw delivered CSV/model.
        split_sets={}
        def independent_metrics(rows,profile="normal",candidate=None):
            mod=model if candidate is None else candidate
            offset=mod.get("profiles",{}).get(profile,{}).get("offset",[0.]*6)
            tp=tn=fp=fn=0
            for row in rows:
                linear=mod["bias"]+sum(w*(float(row[k])-d-mean)/scale for k,w,mean,scale,d in zip(FEATURES,mod["weights"],mod["means"],mod["scales"],offset))
                prob=1/(1+math.exp(-max(-60,min(60,linear))))
                y=int(row["label"]);pred=prob>=mod["threshold"]
                if y and pred:tp+=1
                elif y:fn+=1
                elif pred:fp+=1
                else:tn+=1
            return dict(tp=tp,tn=tn,fp=fp,fn=fn,recall=tp/(tp+fn) if tp+fn else 0,fpr=fp/(fp+tn) if fp+tn else 0,precision=tp/(tp+fp) if tp+fp else 0)
        for split,n in SPLITS.items():
            with (e/(split+".csv")).open() as f:rows=list(csv.DictReader(f))
            split_sets[split]={r["record"] for r in rows}
            check("data",len(rows)==len(split_sets[split])==n,f"{split} unique rows")
            if split in ("validation","validation_shift","holdout","shift"):
                calc=independent_metrics(rows,"commissioned_shift" if split in ("validation_shift","shift") else "normal")
                for key,value in calc.items():check("metric_recalc",abs(value-m[split][key])<1e-12,f"{split} {key}")
        for a,b in itertools.combinations(split_sets,2):check("data",not split_sets[a]&split_sets[b],f"{a}/{b} record IDs disjoint")
        # New deterministic cohorts with fixed pretrained model; same synthetic generator, unseen seeds.
        cohorts=[]
        for kind,shift,prevalence in (("normal30",False,.30),("shift30",True,.30),("normal05",False,.05),("shift05",True,.05)):
            for seed in range(8401,8411):
                rows=lab.make_data(1000,seed,prevalence,shift)
                q=independent_metrics(rows,"commissioned_shift" if shift else "normal");q.update(kind=kind,seed=seed,n=len(rows),prevalence=prevalence)
                q["meets_lab_thresholds"]=q["recall"]>=.8 and q["fpr"]<=.2
                cohorts.append(q)
        # Tamper with each evidence file one at a time in independent temporary restores.
        for name in EXPECTED_FILES:
            with tempfile.TemporaryDirectory() as copydir:
                backup=P(copydir)
                for x in EXPECTED_FILES:shutil.copyfile(e/x,backup/x)
                check("restore",lab.verify_manifest(backup,original_manifest),f"restore before {name}")
                (backup/name).write_bytes((backup/name).read_bytes()+b"\nmodified")
                check("tamper_detection",not lab.verify_manifest(backup,original_manifest),f"modified {name}")
        log=[json.loads(line) for line in (e/"audit_log.jsonl").read_text().splitlines()]
        for kind,newlog in [("truncation",log[:-1]),("reorder",[log[1],log[0],*log[2:]]),("duplicate",[log[0],*log]),
                            ("edit",[{**log[0],"reason":"CHANGED"},*log[1:]])]:
            check("chain",not lab.verify_chain(newlog,m["log_count"],m["log_head"]),kind)
        check("acceptance",m["acceptance"]["status"]=="HOLD" and m["acceptance"]["production_authorized"] is False and m["acceptance"]["lab_criteria_met"]==all(m[k]["recall"]>=.8 and m[k]["fpr"]<=.2 for k in ("holdout","shift")),"correct deployment hold and lab gate")
        # Corruption and semantically widened policies must not produce exceptions or relax access.
        inv=lab.get(root/"inventory.json");pol=lab.get(root/"policy.json")
        for arg,base in (("policy",pol),("inventory",inv)):
            variants=[[],{},True,False,"bad",7]
            for k in base:
                missing=copy.deepcopy(base);del missing[k];variants.append(missing)
                for value in [None,False,[],{},42,"corrupt"]:
                    modified=copy.deepcopy(base);modified[k]=value;variants.append(modified)
            for v in variants:
                r=verdict(lambda:lab.Gate(model,**{arg:v}).evaluate(lab.base_event()))
                check("config_fail_closed",r=={"decision":"BLOCK_ESCALATE","reason":"CONFIG_UNAVAILABLE","score":None},arg+str(v)[:100])
        for field in ("allowed_operations","allowed_roles","max_age_seconds","allowed_routes"):
            p=copy.deepcopy(pol)
            if field=="max_age_seconds":p[field]=121
            else:p[field].append(["ANALYTICS","SAFETY"] if field=="allowed_routes" else "WIDENED")
            check("config_fail_closed",lab.Gate(model,policy=p).evaluate(lab.base_event())["reason"]=="CONFIG_UNAVAILABLE",field)
        i=copy.deepcopy(inv);i["assets"][3]["monitorable"]=True
        check("config_fail_closed",lab.Gate(model,inventory=i).evaluate(lab.base_event())["reason"]=="CONFIG_UNAVAILABLE","safety boundary changed")
        for seed in range(9401,9411):
            ref=lab.make_data(600,seed,0,True)
            ok=lab.Gate(model,profile="commissioned_shift",reference=ref,approved=True)
            check("reference",ok.evaluate(lab.base_event())["decision"] in ("MONITOR","REVIEW"),"valid commissioned reference")
            for args in ({"reference":ref,"approved":False},{"approved":True},{"reference":lab.make_data(600,seed,0),"approved":True}):
                g=lab.Gate(model,profile="commissioned_shift",**args)
                check("reference",g.evaluate(lab.base_event())["reason"]=="PROFILE_UNAVAILABLE","missing approval/evidence or mismatch")
            badref=[{**r,"event_rate":250.} for r in ref]
            g=lab.Gate(model,profile="commissioned_shift",reference=badref,approved=True)
            check("reference",g.evaluate(lab.base_event())["reason"]=="PROFILE_UNAVAILABLE","unsupported center shift")
            g=lab.Gate(model,profile="commissioned_shift",reference=[{**r,"jitter_ms":30.} for r in ref],approved=True)
            check("reference",g.evaluate(lab.base_event())["reason"]=="PROFILE_UNAVAILABLE","unsupported spread change")
        # Real on-disk malformed config: CLI must stop cleanly before overwriting evidence.
        policy_path=root/"policy.json";policy_bytes=policy_path.read_bytes()
        try:
            policy_path.write_text('{"version":"1.1","version":"broken"}')
            cli=subprocess.run([sys.executable,"lab.py","run"],cwd=root,capture_output=True,text=True)
            check("config_fail_closed",cli.returncode==2 and "CONFIG_UNAVAILABLE" in cli.stdout and "Traceback" not in cli.stderr and lab.verify_manifest(e,original_manifest),"on-disk duplicate-key CLI denial; evidence preserved")
        finally:policy_path.write_bytes(policy_bytes)
        findings.append({"id":"GAP-01","finding":"Previous trusted policy corruption reproduced with structured denial now; canonical release pins reject malformed and widened configs.","observed":"CONFIG_UNAVAILABLE","recommendation":"Production still requires signed externally approved configuration and authenticated release pipeline."})
        findings.append({"id":"GAP-02","finding":"Identity/zone values are fixture claims, not authenticated credentials; correct metadata can be simulated by any caller.","recommendation":"Real IAM, transport identity and network enforcement required."})
        findings.append({"id":"GAP-03","finding":"Evidence manifest and chain head are stored locally; a trusted external anchor is not provided.","recommendation":"Signed remote or write-once evidence plus authenticated log ingestion before using as forensic proof."})
        findings.append({"id":"GAP-04","finding":"Dashboard is a static evidence view; not real-time monitoring; full browser UI validation not run in this environment.","recommendation":"Perform desktop/mobile browser acceptance; verify filters and layout."})
        findings.append({"id":"GAP-05","finding":"HSE workflow accepts distinct nonempty owner/reviewer strings and a reference; it does not validate personnel identity or evidence contents.","recommendation":"Qualified HSE review and authenticated approval workflow; no equipment clearance."})
        summary={}
        for kind in sorted(set(q["kind"] for q in cohorts)):
            qs=[q for q in cohorts if q["kind"]==kind]
            summary[kind]={"cohorts":len(qs),"records":sum(q["n"] for q in qs),"mean_recall":statistics.mean(q["recall"] for q in qs),"mean_fpr":statistics.mean(q["fpr"] for q in qs),"mean_precision":statistics.mean(q["precision"] for q in qs),"thresholds_met":sum(q["meets_lab_thresholds"] for q in qs)}
        report={"scope":"AI-assisted independent rerun of exact v1.1 ZIP; synthetic-only, not independent third-party certification.",
                "python_version":sys.version.split()[0],"zip_sha256":sha(z),"original_tests":count,"original_fixture_gate_checks":m["policy_passed"]+m["hse_routing_passed"]+m["hse_closure_passed"],
                "additional_assertions":sum(v for k,v in counters.items() if k.endswith("_checked")),"additional_passed":sum(v for k,v in counters.items() if k.endswith("_passed")),
                "checks":dict(counters),"failures":failures,"holdout":m["holdout"],"shift":m["shift"],"shift_unadjusted":m["shift_unadjusted"],"fresh_cohort_summary":summary,"fresh_cohorts":cohorts,"gaps":findings,
                "disposition":"HOLD: production not authorized; independent implementation and operational validation remain."}
        out.write_text(json.dumps(report,indent=2)+"\n")
        print(json.dumps({k:v for k,v in report.items() if k not in ("fresh_cohorts","gaps","holdout","shift")},indent=2))
        print(f"Report: {out}")
        return 0 if not failures else 1
if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("project_zip",type=P);a.add_argument("--out",type=P,default=P("Fulfillment_Shield_Independent_Validation.json"));args=a.parse_args()
    raise SystemExit(main(args.project_zip.resolve(),args.out.resolve()))
