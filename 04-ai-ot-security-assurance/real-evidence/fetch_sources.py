"""Fetch only pinned publicly documented source files; do not connect to OT systems."""
import argparse, hashlib, json
from pathlib import Path
from urllib.request import urlopen
ROOT=Path(__file__).resolve().parent
def verify_bytes(data, entry):
    if len(data)!=entry['bytes'] or hashlib.sha256(data).hexdigest()!=entry['sha256'] or hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()!=entry['git_blob_sha1']:
        raise ValueError('Source integrity mismatch: '+entry['path'])
def main():
    p=argparse.ArgumentParser(); p.add_argument('--data',type=Path,required=True); args=p.parse_args()
    for e in json.loads((ROOT/'source_manifest.json').read_text())['sources']:
        dest=args.data/e['path'];dest.parent.mkdir(parents=True,exist_ok=True)
        if dest.exists():
            verify_bytes(dest.read_bytes(),e); print('Verified',e['path']); continue
        with urlopen(e['url'],timeout=60) as r:
            buf=r.read(e['bytes']+1)
        verify_bytes(buf,e); dest.write_bytes(buf);print('Fetched and verified',e['path'])
if __name__=='__main__':main()
