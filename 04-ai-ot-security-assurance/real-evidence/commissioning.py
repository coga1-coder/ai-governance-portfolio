"""Exploratory follow-up on the already studied SKAB experiments.
Conditional commissioning assumes a human-confirmed healthy prefix; dataset labels
are used only to reject retrospectively ineligible prefixes, never as input features.
Never use this for live controls or claim independent validation.
"""
import argparse, csv, json
from pathlib import Path
import numpy as np
from validate import ROOT, FEATURES, GATES, load_record, robust_fit, score_z, metric, events
from fetch_sources import verify_bytes
PREFIX=300
FIT=200
ALPHA=.01
def run(data,out):
    files=json.loads((ROOT/'source_manifest.json').read_text())['sources']
    for e in files:verify_bytes((data/e['path']).read_bytes(),e)
    ys=[];aggregate_scores=[];all_delays=[];results=[];rejected=[];excluded=0;rejected_rows=0
    for e in files:
        p=e['path']
        if not p.startswith('skab/data/') or '/anomaly-free/' in p:continue
        d=load_record(data/p);n=len(d);x=d[FEATURES].to_numpy()
        if n<=PREFIX or d.anomaly.iloc[:PREFIX].any():
            rejected.append({'experiment':p,'reason':'First 300 records not demonstrably normal; do not commission','rows':n});rejected_rows+=n;continue
        med,scale=robust_fit(x[:FIT]);score=score_z(x,med,scale)
        thr=float(np.quantile(score[FIT:PREFIX],1-ALPHA,method='higher'))
        # Normalize by each individually calibrated threshold so a common decision boundary of 1 is valid.
        z=score[PREFIX:]/max(thr,1e-12)
        t=d.iloc[PREFIX:];y=t.anomaly.to_numpy(dtype=int)
        # Causal three-consecutive observed alerts, resetting on gaps > 2 sec.
        over=z>1;filtered=np.zeros(len(z),dtype=float);streak=0
        ts=t.datetime.to_numpy()
        for i,v in enumerate(over):
            if i and (ts[i]-ts[i-1])/np.timedelta64(1,'s')>2:streak=0
            streak=streak+1 if v else 0
            if streak>=3: filtered[i]=z[i]
        a=metric(y,filtered,1.0);delays=events(t,filtered>1)
        a.update({'experiment':p,'events':len(delays),'events_detected':sum(v is not None for v in delays),'first_detection_seconds':delays[0] if len(delays)==1 else None})
        results.append(a);excluded+=PREFIX;ys.append(y);aggregate_scores.append(filtered);all_delays.extend(delays)
    y=np.concatenate(ys);score=np.concatenate(aggregate_scores);a=metric(y,score,1.0);detected=[v for v in all_delays if v is not None]
    a.update({'events':len(all_delays),'events_detected':len(detected),'event_recall':len(detected)/len(all_delays),'median_event_delay_seconds_detected_only':float(np.median(detected)) if detected else None})
    # Event coverage also includes the event in the rejected experiment; it is not silently discarded.
    rejected_events=sum(len(events(load_record(data/r['experiment']),np.zeros(r['rows'],dtype=bool))) for r in rejected)
    a['event_recall_including_rejected_experiments']=len(detected)/(len(all_delays)+rejected_events)
    a['gate_checks']={'recall':a['recall']>=GATES['recall_min'],'fpr':a['fpr']<=GATES['fpr_max'],'event_recall_including_rejected':a['event_recall_including_rejected_experiments']>=GATES['event_recall_min']}
    a['benchmark_gate_pass']=all(a['gate_checks'].values())
    s={'method':'Per-experiment robust-z, first 200 confirmed-normal readings fit, next 100 calibrate, fixed 99th percentile, causal three-sample persistence, reset on gaps >2s','evaluation_status':'Exploratory follow-up on previously inspected experiments; not independent holdout or new field validation. Healthy-prefix eligibility is retrospectively established by labels, rather than known in live operation. No claims of improved production safety.','eligible_experiments':len(results),'rejected_experiments':rejected,'commissioning_observations_excluded':excluded,'rejected_observations':rejected_rows,'metrics':a,'production_decision':'HOLD'}
    (out/'commissioning.json').write_text(json.dumps(s,indent=2,allow_nan=False)+'\n')
    with (out/'commissioning_metrics.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(results[0]));w.writeheader();w.writerows(results)
    return s
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--out',type=Path,default=ROOT/'evidence');a=p.parse_args();print(json.dumps(run(a.data,a.out),indent=2))
