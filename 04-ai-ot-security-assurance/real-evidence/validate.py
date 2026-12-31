"""Read-only retrospective benchmark; no live connections, commands, or plant controls."""
import argparse, csv, hashlib, json, platform, re
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import IsolationForest
from sklearn.metrics import confusion_matrix, roc_auc_score, average_precision_score
from fetch_sources import verify_bytes
ROOT=Path(__file__).resolve().parent
FEATURES=['Accelerometer1RMS','Accelerometer2RMS','Current','Pressure','Temperature','Thermocouple','Voltage','Volume Flow RateRMS']
SEED=144
ALPHA=.01
GATES={'recall_min':.80,'fpr_max':.05,'event_recall_min':.90}
WATCHLIST={'siemens','rockwell','unitronics','schneider electric','mitsubishi electric','honeywell','moxa','emerson','advantech','festo','national instruments','johnson controls'}
AS_OF='2026-12-31'
def load_record(path,normal=False):
    d=pd.read_csv(path,sep=';')
    expected=['datetime']+FEATURES+([] if normal else ['anomaly','changepoint'])
    if list(d.columns)!=expected: raise ValueError(f'Schema mismatch {path}')
    d['datetime']=pd.to_datetime(d.datetime,format='%Y-%m-%d %H:%M:%S',errors='raise')
    if d.datetime.duplicated().any() or not d.datetime.is_monotonic_increasing: raise ValueError(f'Bad timestamp {path}')
    vals=d[FEATURES].to_numpy(dtype=float)
    if not np.isfinite(vals).all(): raise ValueError('Nonfinite telemetry')
    if not normal and (not d.anomaly.isin([0,1]).all() or not d.changepoint.isin([0,1]).all()): raise ValueError('Invalid labels')
    return d
def robust_fit(x):
    med=np.median(x,axis=0); scale=1.4826*np.median(abs(x-med),axis=0)
    scale=np.where(scale>1e-12,scale,np.maximum(np.std(x,axis=0),1e-12))
    return med,scale
def score_z(x,med,scale):return np.max(abs((x-med)/scale),axis=1)
def metric(y,score,threshold):
    pred=score>threshold
    tn,fp,fn,tp=map(int,confusion_matrix(y,pred,labels=[0,1]).ravel())
    div=lambda a,b:float(a/b) if b else None
    p=div(tp,tp+fp);rec=div(tp,tp+fn)
    return {'n':len(y),'tn':tn,'fp':fp,'fn':fn,'tp':tp,'precision':p,'recall':rec,'fpr':div(fp,fp+tn),'f1':div(2*tp,2*tp+fp+fn),'accuracy':div(tp+tn,len(y)),'auroc':float(roc_auc_score(y,score)) if len(set(y))==2 else None,'average_precision':float(average_precision_score(y,score)) if len(set(y))==2 else None,'false_positive_samples_per_observed_normal_hour':div(3600*fp,fp+tn)}
def events(d,pred):
    y=d.anomaly.to_numpy(dtype=int);starts=np.flatnonzero((y==1)&np.r_[True,y[:-1]==0]);ends=np.flatnonzero((y==1)&np.r_[y[1:]==0,True])
    delays=[]
    for a,b in zip(starts,ends):
        hit=np.flatnonzero(pred[a:b+1])
        delays.append(float((d.datetime.iloc[a+int(hit[0])]-d.datetime.iloc[a]).total_seconds()) if len(hit) else None)
    return delays
def evaluate(data,out):
    items=json.loads((ROOT/'source_manifest.json').read_text())['sources']
    for e in items: verify_bytes((data/e['path']).read_bytes(),e)
    tests=[]
    for e in items:
        path=e['path']
        if path.startswith('skab/data/') and '/anomaly-free/' not in path:
            tests.append((path,load_record(data/path)))
    normal=load_record(data/'skab/data/anomaly-free/anomaly-free.csv',True)
    earliest=min(d.datetime.min() for _,d in tests)
    eligible=normal[normal.datetime<earliest];excluded=len(normal)-len(eligible)
    cut=int(len(eligible)*.60);train=eligible.iloc[:cut];cal=eligible.iloc[cut:]
    if len(train)<100 or len(cal)<100 or train.datetime.max()>=cal.datetime.min() or cal.datetime.max()>=earliest:raise ValueError('Invalid temporal split')
    xtrain=train[FEATURES].to_numpy();xcal=cal[FEATURES].to_numpy()
    med,scale=robust_fit(xtrain)
    model=IsolationForest(n_estimators=200,contamination='auto',max_samples=256,random_state=SEED,n_jobs=1).fit((xtrain-med)/scale)
    models={'robust_z':lambda x:score_z(x,med,scale),'isolation_forest':lambda x:-model.score_samples((x-med)/scale)}
    thresholds={k:float(np.quantile(fn(xcal),1-ALPHA,method='higher')) for k,fn in models.items()}
    out.mkdir(parents=True,exist_ok=True)
    results=[];by_model={};family_results=[]
    all_times=pd.concat([d.datetime for _,d in tests],ignore_index=True)
    irregular=sum(int((d.datetime.diff().dt.total_seconds().iloc[1:]!=1).sum()) for _,d in tests)
    for name,fn in models.items():
        ys=[];scores=[];all_delays=[];group={}
        for path,d in tests:
            y=d.anomaly.to_numpy(dtype=int);scores_f=fn(d[FEATURES].to_numpy());pred=scores_f>thresholds[name]
            delays=events(d,pred);base=metric(y,scores_f,thresholds[name]);base.update({'model':name,'experiment':path.split('skab/data/')[1],'family':path.split('/')[2],'events':len(delays),'events_detected':sum(v is not None for v in delays),'first_detection_seconds':delays[0] if len(delays)==1 else None})
            results.append(base);ys.append(y);scores.append(scores_f);all_delays.extend(delays);group.setdefault(base['family'],[]).append((y,scores_f,delays))
        aggregate=metric(np.concatenate(ys),np.concatenate(scores),thresholds[name]);detected=[v for v in all_delays if v is not None]
        aggregate.update({'threshold':thresholds[name],'calibration_fpr':float((fn(xcal)>thresholds[name]).mean()),'events':len(all_delays),'events_detected':len(detected),'event_recall':len(detected)/len(all_delays),'median_event_delay_seconds_detected_only':float(np.median(detected)) if detected else None})
        aggregate['gate_checks']={'recall':aggregate['recall']>=GATES['recall_min'],'fpr':aggregate['fpr']<=GATES['fpr_max'],'event_recall':aggregate['event_recall']>=GATES['event_recall_min']}
        aggregate['benchmark_gate_pass']=all(aggregate['gate_checks'].values())
        by_model[name]=aggregate
        for family,records in sorted(group.items()):
            a=metric(np.concatenate([r[0] for r in records]),np.concatenate([r[1] for r in records]),thresholds[name]);delays=[v for r in records for v in r[2]]
            a.update({'model':name,'family':family,'experiments':len(records),'events':len(delays),'events_detected':sum(v is not None for v in delays)});family_results.append(a)
    # Recorded data replay: a fixed, preselected experiment (first lexicographic path), downsampled to one row per 10 actual records; no synthetic values.
    replay_path,replay=tests[0];rs=models['isolation_forest'](replay[FEATURES].to_numpy())
    replay_rows=[{'elapsed_s':float((replay.datetime.iloc[i]-replay.datetime.iloc[0]).total_seconds()),'score':round(float(rs[i]),7),'label':int(replay.anomaly.iloc[i]),'alert':bool(rs[i]>thresholds['isolation_forest'])} for i in range(0,len(replay),10)]
    summary={'scope':'physical laboratory sensor recordings; labeled process anomalies, not confirmed cyberattacks; no production environment','source_files_verified':len(items),'skab_files':len(tests)+1,'experiments':len(tests),'features':len(FEATURES),'normal_source_rows':len(normal),'training_rows':len(train),'calibration_rows':len(cal),'normal_rows_excluded_to_avoid_test_overlap':excluded,'train_end':str(train.datetime.max()),'calibration_end':str(cal.datetime.max()),'first_test_start':str(earliest),'evaluation_observations':len(all_times),'unique_evaluation_timestamps':int(all_times.nunique()),'repeated_timestamp_observations':int(len(all_times)-all_times.nunique()),'non_one_second_intervals_in_evaluation':irregular,'sampling_note':'File-level experiments retained; overlapping timestamps are not independent, gaps are not filled, alerts per hour are sample-exposure proxies.','model_seed':SEED,'alpha':ALPHA,'prespecified_demo_gates':GATES,'models':by_model,'production_decision':'HOLD: no actual attack telemetry validation, safety qualification, site validation or independent review','replay':{'experiment':replay_path,'sample_every':10,'threshold':thresholds['isolation_forest'],'rows':replay_rows},'software':{'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'scikit_learn':sklearn.__version__}}
    (out/'benchmark.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    for fn,rows in [('experiment_metrics.csv',results),('family_metrics.csv',family_results)]:
        with (out/fn).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    return summary
def triage_kev(data,out):
    with (data/'kev.csv').open(newline='',encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
    if not rows or any(not re.fullmatch(r'CVE-\d{4}-\d{4,}',r['cveID']) for r in rows) or len({r['cveID'] for r in rows})!=len(rows):raise ValueError('Invalid KEV catalog')
    matches=[]
    for r in rows:
        if r['vendorProject'].strip().casefold() in WATCHLIST:
            matches.append({'cve':r['cveID'],'vendor':r['vendorProject'],'product':r['product'],'catalog_added':r['dateAdded'],'catalog_due_date':r['dueDate'],'ransomware_status':r['knownRansomwareCampaignUse'],'disposition':'INVENTORY_MATCH_REQUIRED','proposed_owner':'OT asset owner + security','recommended_next_step':'Confirm actual product/version and exposure against authoritative inventory; review vendor guidance and route through safety-aware change management.','source':'CISA KEV pinned catalog'})
    matches.sort(key=lambda r:r['cve'])
    with (out/'kev_watchlist.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(matches[0]));w.writeheader();w.writerows(matches)
    summary={'catalog_records':len(rows),'vendor_watchlist':sorted(WATCHLIST),'candidate_records':len(matches),'confirmed_asset_matches':0,'scope':'Exact vendor-string triage of public known-exploited records. Not comprehensive OT vulnerability classification, no site inventory, scans, exposure checks, exploitation or patching performed. Catalog due dates are not asserted to apply to any fictional or private operator.','as_of':AS_OF}
    (out/'kev_summary.json').write_text(json.dumps(summary,indent=2)+'\n');return summary
def main():
    p=argparse.ArgumentParser();p.add_argument('--data',required=True,type=Path);p.add_argument('--out',type=Path,default=ROOT/'evidence');a=p.parse_args()
    s=evaluate(a.data,a.out);k=triage_kev(a.data,a.out)
    print(json.dumps({key:s[key] for key in ['source_files_verified','evaluation_observations','training_rows','calibration_rows','models','production_decision']}|{'kev':k},indent=2))
if __name__=='__main__':main()
