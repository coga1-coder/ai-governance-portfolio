"""Fetch exact public source blobs from GitHub's REST API. Run on your own connected machine.
No raw datasets are included in the release. Check upstream terms before redistribution.
"""
import argparse,base64,json,urllib.request
from pathlib import Path
from train_benchmark import SOURCES,verify
a=argparse.ArgumentParser();a.add_argument("--directory",default="external_data");args=a.parse_args()
out=Path(args.directory);out.mkdir(parents=True,exist_ok=True)
for name,(sha,url) in SOURCES.items():
    repo=url.split("github.com/",1)[1].split("/blob/",1)[0]
    req=urllib.request.Request("https://api.github.com/repos/"+repo+"/git/blobs/"+sha,headers={"Accept":"application/vnd.github+json","User-Agent":"Boundary-research-reproducibility"})
    with urllib.request.urlopen(req,timeout=90) as r:data=json.load(r)
    if data["encoding"]!="base64" or data["sha"]!=sha:raise ValueError("source metadata mismatch")
    dest=out/(name+(".csv" if name=="primary" else ".jsonl"))
    dest.write_bytes(base64.b64decode(data["content"]))
    print(name,verify(dest,name)["sha256"])
