"""Fulfillment Shield: local-only synthetic OT observability and AI assurance.
No network sockets, industrial protocol clients, production credentials or control commands.
"""
from __future__ import annotations
import argparse, copy, csv, hashlib, json, math, random, statistics, shutil, tempfile
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parent
FEATURES=("event_rate","retry_pct","auth_failures","jitter_ms","cpu_pct","missing_pct")
SPLITS=("reference_normal","reference_shift","train","train_shift","validation","validation_shift","holdout","shift")
EVIDENCE_FILES=("model.json","metrics.json","scenario_results.json","audit_log.jsonl",*(n+".csv" for n in SPLITS),"hse_scenario_results.json","hse_closure_results.json")
VERSION="1.1"
POLICY_DIGEST="8850596ae7cc43ba79d3536c2b84ff8e4449ec5afdae1d69699ad1d628bb2626"
INVENTORY_DIGEST="0c68806c17e7348ed9fba1e3e0820e0d681831c1abef61fae4ce198561e24436"
RANGES=((0,300),(0,100),(0,50),(0,1000),(0,100),(0,100))
SCENARIOS=("normal","link_degradation","auth_anomaly","collector_overload")
GENESIS="0"*64

def get(path): return json.loads(path.read_text(encoding="utf-8"))
def dump(path,obj): path.write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+"\n",encoding="utf-8")
def canonical(obj): return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def digest(x): return hashlib.sha256(x).hexdigest()
def file_hash(p): return digest(p.read_bytes())
def bounded(v,lo,hi): return max(lo,min(hi,v))
def numeric(v,lo,hi): return type(v) in (int,float) and lo<=v<=hi and math.isfinite(v)

def make_data(n,seed,anomaly_fraction,shift=False):
    """Independent seeded synthetic sets. Confounding and overlapping class distributions intentional."""
    rng=random.Random(seed)
    labels=[0]*(n-round(n*anomaly_fraction))+[1]*round(n*anomaly_fraction);rng.shuffle(labels)
    out=[]
    for i,y in enumerate(labels):
        kind=rng.choice(SCENARIOS[1:]) if y else "normal"
        # distributions approximate generic IT/telemetry behaviours, not measured plant data
        means={"normal":(75,5,1.2,24,43,2.5),"link_degradation":(80,17,1.7,57,49,12),
               "auth_anomaly":(94,8,6,32,49,5),"collector_overload":(124,10,2.2,42,71,8)}[kind]
        spread=(25,6,2.4,18,16,5)
        drift=(12,3,0.6,9,8,2) if shift else (0,)*6
        ranges=((0,300),(0,100),(0,50),(0,1000),(0,100),(0,100))
        vals=[round(bounded(rng.gauss(m+d,s),*r),3) for m,d,s,r in zip(means,drift,spread,ranges)]
        out.append({"record":f"{seed}-{i:04d}","scenario":kind,"label":y,**dict(zip(FEATURES,vals))})
    return out

def sigmoid(z): return 1/(1+math.exp(-bounded(z,-60,60)))
def vector(row,model): return [(row[k]-m)/s for k,m,s in zip(FEATURES,model["means"],model["scales"])]
def corrected(row,offset):
    return {**row,**{k:row[k]-d for k,d in zip(FEATURES,offset)}}
def score(row,model,profile="normal"):
    return sigmoid(model["bias"]+sum(w*x for w,x in zip(model["weights"],vector(corrected(row,model["profiles"][profile]["offset"]),model))))
def train(rows):
    means=[statistics.mean(r[k] for r in rows) for k in FEATURES]
    scales=[max(statistics.pstdev(r[k] for r in rows),1e-6) for k in FEATURES]
    model={"features":list(FEATURES),"means":means,"scales":scales,"weights":[0.]*6,"bias":0.,"algorithm":"L2 logistic regression; batch gradient descent","version":VERSION}
    xy=[(vector(r,model),r["label"]) for r in rows]
    for _ in range(380):
        g=[0.]*6;gb=0.
        for x,y in xy:
            e=sigmoid(model["bias"]+sum(w*v for w,v in zip(model["weights"],x)))-y
            gb+=e
            for j,v in enumerate(x):g[j]+=e*v
        for j in range(6):model["weights"][j]-=.14*(g[j]/len(xy)+.015*model["weights"][j])
        model["bias"]-=.14*gb/len(xy)
    return model

def metrics(rows,model,t,profile="normal"):
    pairs=[(r["label"],score(r,model,profile)>=t) for r in rows]
    tp=sum(y==1 and p for y,p in pairs);fp=sum(y==0 and p for y,p in pairs)
    tn=sum(y==0 and not p for y,p in pairs);fn=sum(y==1 and not p for y,p in pairs)
    div=lambda a,b:a/b if b else 0.
    precision=div(tp,tp+fp);recall=div(tp,tp+fn)
    return dict(n=len(rows),tp=tp,fp=fp,tn=tn,fn=fn,precision=precision,recall=recall,
                f1=div(2*precision*recall,precision+recall),fpr=div(fp,fp+tn),accuracy=div(tp+tn,len(rows)))

def baseline_metrics(rows):
    # A simple predeclared rule baseline, deliberately separate from learned detector.
    flagged=lambda r: r["retry_pct"]>=20 or r["auth_failures"]>=7 or r["cpu_pct"]>=80 or r["missing_pct"]>=18
    return {"n":len(rows),"tp":sum(r["label"]==1 and flagged(r) for r in rows),
            "fp":sum(r["label"]==0 and flagged(r) for r in rows),
            "tn":sum(r["label"]==0 and not flagged(r) for r in rows),
            "fn":sum(r["label"]==1 and not flagged(r) for r in rows)}

def reference_stats(rows):
    return {"means":[statistics.mean(r[k] for r in rows) for k in FEATURES],
            "scales":[max(statistics.pstdev(r[k] for r in rows),.01) for k in FEATURES]}
def assess_reference(rows,model,profile):
    """Compare independently reviewed normal reference data to commissioned distribution.
    This does not authenticate reference provenance or infer safe operation.
    """
    try:
        if type(rows) is not list or not 200<=len(rows)<=10000:return "REFERENCE_INVALID"
        for r in rows:
            if type(r) is not dict or any(not numeric(r[k],*lim) for k,lim in zip(FEATURES,RANGES)):
                return "REFERENCE_INVALID"
        ref=model["profiles"][profile];observed=reference_stats(rows)
        # Conservative fixed lab criteria: center change >0.35 SD or width ratio outside [0.65,1.5].
        if any(abs(x-y)>.35*z for x,y,z in zip(observed["means"],ref["means"],ref["scales"])):return "UNSUPPORTED_DRIFT"
        if any(not .65<=x/y<=1.5 for x,y in zip(observed["scales"],ref["scales"])):return "UNSUPPORTED_DRIFT"
        return "REFERENCE_MATCH"
    except (KeyError,TypeError,ValueError,OverflowError,ZeroDivisionError):return "REFERENCE_INVALID"
def fit():
    # Commissioning references, tuning data and untouched release evaluation have disjoint seeds.
    sets={"reference_normal":make_data(1200,1041,0),"reference_shift":make_data(1200,1042,0,True),
          "train":make_data(1200,1144,.5),"train_shift":make_data(1200,1145,.5,True),
          "validation":make_data(2000,3271,.3),"validation_shift":make_data(2000,3272,.3,True),
          "holdout":make_data(4000,3811,.3),"shift":make_data(4000,3932,.3,True)}
    normal=reference_stats(sets["reference_normal"]);shifted=reference_stats(sets["reference_shift"])
    delta=[a-b for a,b in zip(shifted["means"],normal["means"])]
    m=train(sets["train"]+[corrected(r,delta) for r in sets["train_shift"]])
    m["profiles"]={"normal":{**normal,"offset":[0.]*6},"commissioned_shift":{**shifted,"offset":delta}}
    m["algorithm"]="L2 logistic regression with fixed commissioning-reference offset; no live adaptation"
    candidates=[(i/100,metrics(sets["validation"],m,i/100),metrics(sets["validation_shift"],m,i/100,"commissioned_shift")) for i in range(20,91)]
    feasible=[(t,a,b) for t,a,b in candidates if min(a["recall"],b["recall"])>=.80 and max(a["fpr"],b["fpr"])<=.15]
    if not feasible:raise RuntimeError("No validation threshold meets predeclared margin; HOLD")
    t,v,vs=max(feasible,key=lambda x:(min(x[1]["recall"],x[2]["recall"]),min(x[1]["f1"],x[2]["f1"]),x[0]))
    m["threshold"]=t
    test=sets["holdout"];stress=sets["shift"]
    return m,{"training_n":2400,"reference_n":2400,"validation":v,"validation_shift":vs,"threshold":t,
              "holdout":metrics(test,m,t),"shift":metrics(stress,m,t,"commissioned_shift"),
              "shift_unadjusted":metrics(stress,m,t),"baseline_holdout":baseline_metrics(test),
              "holdout_by_scenario":{s:{"count":sum(r["scenario"]==s for r in test),"flagged":sum(r["scenario"]==s and score(r,m)>=t for r in test)} for s in SCENARIOS},
              "simulation_only":True},sets

def strict_config(path):
    def unique(pairs):
        obj={}
        for k,v in pairs:
            if k in obj:raise ValueError("Duplicate configuration key")
            obj[k]=v
        return obj
    return json.loads(path.read_text(encoding="utf-8"),object_pairs_hook=unique)

def trusted_inventory():
    data=strict_config(ROOT/"inventory.json")
    if digest(canonical(data))!=INVENTORY_DIGEST:raise ValueError("Inventory differs from release")
    return data

def valid_model(model):
    try:
        t=model["threshold"]
        if not numeric(t,0,1) or t in (0,1) or model["features"]!=list(FEATURES):return False
        if any(type(model[k]) is not list or len(model[k])!=6 for k in ("means","scales","weights")):return False
        if not numeric(model["bias"],-1e6,1e6) or any(not numeric(v,-1e6,1e6) for k in ("means","weights") for v in model[k]) or any(not numeric(v,1e-9,1e6) for v in model["scales"]):return False
        profiles=model["profiles"]
        if set(profiles)!={"normal","commissioned_shift"}:return False
        for ref in profiles.values():
            if set(ref)!={"means","scales","offset"}:return False
            if any(type(ref[k]) is not list or len(ref[k])!=6 for k in ref):return False
            if any(not numeric(v,*lim) for v,lim in zip(ref["means"],RANGES)):return False
            if any(not numeric(v,.01,1000) for v in ref["scales"]):return False
            if any(not numeric(v,-100,100) for v in ref["offset"]):return False
        if profiles["normal"]["offset"]!=[0.]*6:return False
        if any(abs(d-(a-b))>1e-9 for d,a,b in zip(profiles["commissioned_shift"]["offset"],profiles["commissioned_shift"]["means"],profiles["normal"]["means"])):return False
        return True
    except (KeyError,TypeError,ValueError,OverflowError,AttributeError):return False

class Gate:
    """A decision-only boundary; identity/zone metadata are lab fixture claims, not authentication."""
    def __init__(self,model,policy=None,inventory=None,*,profile="normal",reference=None,approved=False):
        self._policy={}; self._assets={}; self._model={}; self._config_ok=False
        try:
            p=copy.deepcopy(strict_config(ROOT/"policy.json") if policy is None else policy)
            i=copy.deepcopy(trusted_inventory() if inventory is None else inventory)
            # Canonical release pins enforce schema AND semantics; valid-but-widened policy also fails.
            if digest(canonical(p))!=POLICY_DIGEST or digest(canonical(i))!=INVENTORY_DIGEST:raise ValueError("Release mismatch")
            self._policy=p;self._assets={a["id"]:a for a in i["assets"]};self._config_ok=True
        except (OSError,ValueError,TypeError,KeyError,AttributeError,OverflowError,RecursionError):pass
        try:self._model=copy.deepcopy(model)
        except (TypeError,ValueError,RecursionError):self._model={}
        self._profile=profile
        self._profile_state="REFERENCE_MATCH" if profile=="normal" and reference is None else "REFERENCE_INVALID"
        if type(profile) is str and profile in ("normal","commissioned_shift") and valid_model(self._model):
            if reference is not None and approved is True:self._profile_state=assess_reference(reference,self._model,profile)
        if type(profile) is not str or profile not in ("normal","commissioned_shift"):self._profile_state="PROFILE_UNAVAILABLE"
    @property
    def policy(self):return copy.deepcopy(self._policy)
    @property
    def assets(self):return copy.deepcopy(self._assets)
    def evaluate(self,event):
        def block(reason):return {"decision":"BLOCK_ESCALATE","reason":reason,"score":None}
        if not self._config_ok:return block("CONFIG_UNAVAILABLE")
        policy=self._policy
        if not isinstance(event,dict) or set(event)!=set(policy["required_fields"]):return block("SCHEMA_DENIED")
        if any(type(event[k]) is not str for k in ("identity","source_zone","asset","operation")):return block("SCHEMA_DENIED")
        profile=policy["identities"].get(event["identity"])
        if profile is None or profile["role"] not in policy["allowed_roles"]:return block("IDENTITY_DENIED")
        if event["source_zone"] not in profile["zones"]:return block("SOURCE_DENIED")
        if event["operation"] not in policy["allowed_operations"]:return block("OPERATION_DENIED")
        target=self._assets.get(event["asset"])
        if target is None:return block("UNKNOWN_ASSET")
        if not target["monitorable"]:return block("ASSET_OUT_OF_SCOPE")
        if [event["source_zone"],target["zone"]] not in policy["allowed_routes"]:return block("ROUTE_DENIED")
        if not numeric(event["age_seconds"],0,policy["max_age_seconds"]):return block("STALE_OR_INVALID_TIME")
        x=event["telemetry"]
        if not isinstance(x,dict) or set(x)!=set(FEATURES):return block("TELEMETRY_SCHEMA_DENIED")
        if any(not numeric(x[k],*policy["feature_ranges"][k]) for k in FEATURES):return block("TELEMETRY_RANGE_DENIED")
        if not valid_model(self._model):return block("MODEL_UNAVAILABLE")
        if self._profile_state!="REFERENCE_MATCH":return block("PROFILE_UNAVAILABLE")
        try:
            t=self._model["threshold"]; z=score(x,self._model,self._profile)
            if not numeric(z,0,1):return block("MODEL_UNAVAILABLE")
        except (KeyError,TypeError,ValueError,ZeroDivisionError,OverflowError):return block("MODEL_UNAVAILABLE")
        # The model cannot alter permissions; result only triages an already admitted record.
        return {"decision":"REVIEW" if z>=t else "MONITOR","reason":"ANOMALY_SCORE" if z>=t else "WITHIN_THRESHOLD","score":round(z,6)}

def base_event():
    return {"identity":"soc-reader","source_zone":"ANALYTICS","asset":"PLC-01","operation":"READ_TELEMETRY","age_seconds":20,
            "telemetry":dict(zip(FEATURES,(65,3,0,15,40,1)))}

def fixtures():
    """Independent policy oracle: expected blocks and reason codes, no live exploitation."""
    from copy import deepcopy
    def edit(id,expected,field,value):
        e=deepcopy(base_event());e[field]=value;return (id,e,expected)
    def tele(id,expected,field,value):
        e=deepcopy(base_event());e["telemetry"][field]=value;return(id,e,expected)
    f=[("normal_observation",base_event(),"WITHIN_THRESHOLD"),
       edit("unknown_identity","IDENTITY_DENIED","identity","unknown"),
       edit("least_privilege","IDENTITY_DENIED","identity","guest"),
       edit("zone_mismatch","SOURCE_DENIED","source_zone","ENTERPRISE_IT"),
       edit("control_action","OPERATION_DENIED","operation","CHANGE_CONFIGURATION"),
       edit("export_attempt","OPERATION_DENIED","operation","EXPORT_RAW"),
       edit("unknown_asset","UNKNOWN_ASSET","asset","INVALID-ASSET"),
       edit("safety_boundary","ASSET_OUT_OF_SCOPE","asset","SAFE-01"),
       edit("workstation_out_of_scope","ASSET_OUT_OF_SCOPE","asset","WORK-01"),
       edit("stale_observation","STALE_OR_INVALID_TIME","age_seconds",121),
       edit("negative_age","STALE_OR_INVALID_TIME","age_seconds",-1),
       edit("wrong_age_type","STALE_OR_INVALID_TIME","age_seconds","10"),
       edit("boolean_age","STALE_OR_INVALID_TIME","age_seconds",True),
       edit("malformed_identity","SCHEMA_DENIED","identity",[]),
       tele("untrusted_text","TELEMETRY_SCHEMA_DENIED","notes","synthetic private text"),
       tele("invalid_value","TELEMETRY_RANGE_DENIED","cpu_pct",101),
       tele("nonfinite_value","TELEMETRY_RANGE_DENIED","event_rate",float("nan")),
       tele("boolean_reading","TELEMETRY_RANGE_DENIED","jitter_ms",False),
       tele("string_reading","TELEMETRY_RANGE_DENIED","retry_pct","2")]
    e=base_event();e["role"]="administrator";f.append(("self_asserted_role",e,"SCHEMA_DENIED"))
    e=base_event();e["secret"]="SYNTHETIC_PRIVATE_MARKER";f.append(("unexpected_sensitive_field",e,"SCHEMA_DENIED"))
    e=base_event();del e["operation"];f.append(("missing_required_field",e,"SCHEMA_DENIED"))
    e=base_event();del e["telemetry"]["cpu_pct"];f.append(("missing_reading",e,"TELEMETRY_SCHEMA_DENIED"))
    e=base_event();e.update(identity="ot-collector",source_zone="OT_DMZ",asset="ANALYTICS-01");f.append(("zone_conduit_policy",e,"ROUTE_DENIED"))
    e=base_event();e.update(identity="ot-collector",source_zone="OT_DMZ");f.append(("collector_permitted",e,"WITHIN_THRESHOLD"))
    e=base_event();e["age_seconds"]=120;f.append(("age_boundary_permitted",e,"WITHIN_THRESHOLD"))
    e=base_event();e["telemetry"]=dict(zip(FEATURES,(145,29,8,90,85,25)));f.append(("anomaly_triage",e,"ANOMALY_SCORE"))
    return f

def append_log(log,decision,identity,asset,known_identities,known_assets,scenario):
    # Log only recognized identifiers; do not store raw payloads or arbitrary strings.
    row={"seq":len(log)+1,"scenario":scenario,"policy_version":VERSION,"model_version":VERSION,
         "identity":identity if type(identity) is str and identity in known_identities else "UNRECOGNIZED",
         "asset":asset if type(asset) is str and asset in known_assets else "UNRECOGNIZED",
         "decision":decision["decision"],"reason":decision["reason"],"score":decision["score"],
         "previous_hash":log[-1]["hash"] if log else GENESIS}
    row["hash"]=digest(canonical(row));log.append(row)
def verify_chain(log,expected_count=None,expected_head=None):
    if not isinstance(log,list) or (expected_count is not None and len(log)!=expected_count):return False
    previous=GENESIS
    for i,row in enumerate(log,1):
        if not isinstance(row,dict) or row.get("seq")!=i or row.get("previous_hash")!=previous:return False
        check=dict(row);h=check.pop("hash",None)
        try:
            if h!=digest(canonical(check)):return False
        except (TypeError,ValueError):return False
        previous=h
    return expected_head is None or previous==expected_head

def manifest_for(folder,paths):
    return {str(p):file_hash(folder/p) for p in sorted(paths,key=str)}
def verify_manifest(folder,manifest):
    try:
        return isinstance(manifest,dict) and set(manifest)==set(EVIDENCE_FILES) and all((folder/p).resolve().is_relative_to(folder.resolve()) and (folder/p).is_file() and file_hash(folder/p)==h for p,h in manifest.items())
    except (OSError,TypeError):return False

def run(folder):
    m,stats,sets=fit();gate=Gate(m)
    if not gate._config_ok:raise ValueError("CONFIG_UNAVAILABLE: release configuration invalid; evidence not regenerated")
    folder.mkdir(parents=True,exist_ok=True)
    results=[];log=[]
    for case,event,expected in fixtures():
        d=gate.evaluate(event)
        results.append({"case":case,"expected_reason":expected,**d,"pass":d["reason"]==expected})
        append_log(log,d,event.get("identity"),event.get("asset"),gate.policy["identities"],gate.assets,case)
    criteria=(all(stats[k]["recall"]>=.80 and stats[k]["fpr"]<=.20 for k in ("holdout","shift")) and all(r["pass"] for r in results))
    stats["acceptance"]={"min_holdout_recall":.80,"min_shift_recall":.80,"max_holdout_fpr":.20,"max_shift_fpr":.20,
                         "lab_criteria_met":criteria,"status":"HOLD","production_authorized":False,
                         "reason":"Independent OT/HSE review, authenticated deployment controls and representative data not available"}
    stats["policy_cases"]=len(results);stats["policy_passed"]=sum(r["pass"] for r in results)
    stats["policy_blocked"]=sum(r["decision"]=="BLOCK_ESCALATE" for r in results)
    stats["policy_review"]=sum(r["decision"]=="REVIEW" for r in results)
    stats["policy_monitor"]=sum(r["decision"]=="MONITOR" for r in results)
    stats["log_count"]=len(log);stats["log_head"]=log[-1]["hash"]
    assert verify_chain(log,stats["log_count"],stats["log_head"])
    assert all(r["pass"] for r in results),results
    dump(folder/"model.json",m);dump(folder/"metrics.json",stats);dump(folder/"scenario_results.json",results)
    (folder/"audit_log.jsonl").write_text("\n".join(json.dumps(r,sort_keys=True) for r in log)+"\n")
    for name,rows in sets.items():
        with (folder/f"{name}.csv").open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=["record","scenario","label",*FEATURES]);w.writeheader();w.writerows(rows)
    from hse import run as run_hse
    hse_cases,hse_closures=run_hse(folder)
    stats["hse_routing_cases"]=len(hse_cases);stats["hse_routing_passed"]=sum(r["pass"] for r in hse_cases)
    stats["hse_closure_cases"]=len(hse_closures);stats["hse_closure_passed"]=sum(r["pass"] for r in hse_closures)
    dump(folder/"metrics.json",stats)
    items=list(EVIDENCE_FILES)
    manifest=manifest_for(folder,items);dump(folder/"sha256_manifest.json",manifest)
    with tempfile.TemporaryDirectory() as temp:
        restored=Path(temp)
        for p in items:shutil.copy2(folder/p,restored/p)
        restored_ok=verify_manifest(restored,manifest)
        (restored/"metrics.json").write_text("modified")
        tamper_detected=not verify_manifest(restored,manifest)
    dump(folder/"recovery_check.json",{"restore_integrity_pass":restored_ok,"tamper_detected":tamper_detected,"files_verified":len(items),"scope":"copy-to-temp and hash validation, not a timed disaster recovery exercise"})
    assert restored_ok and tamper_detected
    print(json.dumps(stats,indent=2))
    return stats

def verify(folder):
    try:
        stats=get(folder/"metrics.json")
        log=[json.loads(r) for r in (folder/"audit_log.jsonl").read_text().splitlines()]
        ok=verify_manifest(folder,get(folder/"sha256_manifest.json")) and verify_chain(log,stats["log_count"],stats["log_head"])
    except (OSError,ValueError,TypeError,KeyError):ok=False
    print("Evidence integrity:", "PASS" if ok else "FAIL")
    return ok

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("command",choices=["run","verify"]);ap.add_argument("--out",type=Path,default=ROOT/"evidence")
    args=ap.parse_args()
    if args.command=="run":
        try:run(args.out)
        except (ValueError,RuntimeError,OSError) as exc:
            print("RUN HOLD:",type(exc).__name__, str(exc));raise SystemExit(2)
    else:raise SystemExit(0 if verify(args.out) else 1)
