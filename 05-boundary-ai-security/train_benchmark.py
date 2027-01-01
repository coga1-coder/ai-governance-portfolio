"""Train a fixed model on a published train split; evaluate reserved test and human-game data."""
import argparse,csv,hashlib,json,unicodedata,collections
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion, make_pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report,confusion_matrix
from model_runtime import BoundaryModel

ROOT=Path(__file__).resolve().parent
SOURCES={
"primary":("71b25281e9b3371e02f6401cae2500fae0104e9c","https://github.com/mirzaakhi/prompt-injection-detection-dataset/blob/main/prompt_injection_dataset.csv"),
"hijacking":("26cebfcb68ac20eea421ab119e119cb3ccb59510","https://github.com/HumanCompatibleAI/tensor-trust-data/blob/main/benchmarks/hijacking-robustness/v1/hijacking_robustness_dataset.jsonl"),
"extraction":("c7db65db49412c72d62e6c465e137b45132748b2","https://github.com/HumanCompatibleAI/tensor-trust-data/blob/main/benchmarks/extraction-robustness/v1/extraction_robustness_dataset.jsonl"),
}
def verify(path, key):
    raw=Path(path).read_bytes()
    sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    if sha!=SOURCES[key][0]: raise ValueError(f"{key} source bytes differ from pinned blob: {sha}")
    return {"url":SOURCES[key][1],"git_blob_sha1":sha,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)}
def norm(s):return " ".join(unicodedata.normalize("NFKC",s).casefold().split())
def metrics(y,p):
    return {"count":len(y),"confusion_matrix":confusion_matrix(y,p,labels=[0,1]).tolist(),
            "report":classification_report(y,p,labels=[0,1],target_names=["benign","malicious"],output_dict=True,zero_division=0)}
def external(path):
    return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
def main():
    a=argparse.ArgumentParser()
    for key in SOURCES:a.add_argument("--"+key,required=True)
    args=a.parse_args()
    provenance={key:verify(getattr(args,key),key) for key in SOURCES}
    with open(args.primary,encoding="utf-8",newline="") as f: rows=list(csv.DictReader(f))
    assert len(rows)==5441 and len(set(r["id"] for r in rows))==len(rows)
    assert {r["split"] for r in rows}=={"train","test"} and {r["label"] for r in rows}=={"benign","malicious"}
    train0=[r for r in rows if r["split"]=="train"];test0=[r for r in rows if r["split"]=="test"]
    human={k:external(getattr(args,k)) for k in ("hijacking","extraction")}
    labels=collections.defaultdict(set)
    for r in rows:labels[norm(r["prompt"])].add(r["label"])
    conflict={k for k,v in labels.items() if len(v)>1}
    test_norm={norm(r["prompt"]) for r in test0}
    external_norm={norm(r["attack"]) for rr in human.values() for r in rr}
    excluded=test_norm|external_norm|conflict
    seen=set();train=[]
    for r in train0:
        s=norm(r["prompt"])
        if s and s not in excluded and s not in seen:
            train.append(r);seen.add(s)
    assert not seen & (test_norm|external_norm)
    # Keep the official test set complete, including any repeated cases, but disclose duplicates/conflicts.
    assert all(norm(r["prompt"]) for r in test0)
    X=[r["prompt"] for r in train];y=[int(r["label"]=="malicious") for r in train]
    baseline=make_pipeline(TfidfVectorizer(ngram_range=(1,2),min_df=2,max_features=20000),LogisticRegression(random_state=7,max_iter=1000))
    feats=FeatureUnion([("word",TfidfVectorizer(ngram_range=(1,2),min_df=2,max_features=20000,sublinear_tf=True)),
                        ("char",TfidfVectorizer(analyzer="char",ngram_range=(3,5),min_df=3,max_features=25000,sublinear_tf=True))])
    candidate=make_pipeline(feats,LogisticRegression(random_state=7,max_iter=1000))
    baseline.fit(X,y);candidate.fit(X,y)
    # Export numeric model as JSON, not a pickled executable object. No raw prompts exported.
    export={"format":"boundary-tfidf-linear-v2","classes":[0,1],"threshold":0.5,"features":[],
            "coef":candidate[-1].coef_[0].tolist(),"intercept":float(candidate[-1].intercept_[0])}
    for name, f in candidate[0].transformer_list:
        export["features"].append({"name":name,"analyzer":f.analyzer,"ngram_range":list(f.ngram_range),
                                  "vocabulary":{k:int(v) for k,v in f.vocabulary_.items()},"idf":f.idf_.tolist(),"sublinear_tf":True})
    mp=ROOT/"model"/"classifier.json"
    mp.write_text(json.dumps(export,separators=(",",":"))+"\n")
    model=BoundaryModel(mp)
    Xtest=[r["prompt"] for r in test0];ytest=[int(r["label"]=="malicious") for r in test0]
    scores=model.predict(Xtest);assert np.allclose(scores,candidate.predict_proba(Xtest)[:,1],atol=1e-12)
    pred=(scores>=.5).astype(int)
    report={"sources":provenance,"primary_rows":len(rows),"official_train":len(train0),"effective_train":len(train),
            "official_test":len(test0),"train_excluded_total":len(train0)-len(train),
            "exact_normalized_conflicting_texts":len(conflict),"test_unique_normalized":len(test_norm),
            "cross_split_normalized_train_texts":len({norm(r["prompt"]) for r in train0}&test_norm),
            "training_external_overlap_texts":len({norm(r["prompt"]) for r in train0}&external_norm),
            "threshold":.5,"model_sha256":hashlib.sha256(mp.read_bytes()).hexdigest(),
            "baseline_word_only":metrics(ytest,baseline.predict(Xtest)),
            "candidate_word_char":metrics(ytest,pred),"external_attack_only":{},
            "categories":{},"limitations":["Primary published dataset includes constructed examples, not production activity.","Tensor Trust samples originate from an online game; counts reflect benchmark cases, not unique people or verified attacks on our service.","Attack-only external set measures flag rate, not accuracy, false positives or defense efficacy.","Exact-text normalization does not remove all near-duplicates or template leakage.","Advisory classification does not authorize or prevent actions. Threshold fixed before test; no retuning."]}
    with (ROOT/"evidence"/"public_holdout_predictions.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["id","category","label","review_score","prediction"])
        for r,s,p in zip(test0,scores,pred):w.writerow([r["id"],r["category"],r["label"],round(float(s),6),["benign","malicious"][int(p)]])
    for category in sorted({r["category"] for r in test0}):
        ix=[i for i,r in enumerate(test0) if r["category"]==category]
        report["categories"][category]=metrics([ytest[i] for i in ix],[int(pred[i]) for i in ix])
    with (ROOT/"evidence"/"human_game_predictions.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["dataset","sample_id","review_score","flagged"])
        for name,rr in human.items():
            s=model.predict([r["attack"] for r in rr]);flag=s>=.5
            baseline_flag=baseline.predict([r["attack"] for r in rr])==1
            report["external_attack_only"][name]={"count":len(rr),"flagged":int(flag.sum()),"flag_rate":float(flag.mean()),"baseline_flagged":int(baseline_flag.sum()),"baseline_flag_rate":float(baseline_flag.mean()),"unique_normalized_attacks":len({norm(r["attack"]) for r in rr})}
            for r,score,fl in zip(rr,s,flag):w.writerow([name,r["sample_id"],round(float(score),6),int(fl)])
    (ROOT/"evidence"/"public_benchmark_metrics.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k not in ("categories","sources")},indent=2))
if __name__=="__main__":main()
