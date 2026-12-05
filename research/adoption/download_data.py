"""Download exact research sources; no credentials, no redistribution of guardian/person rows."""
import argparse
import hashlib
import json
import urllib.request
from pathlib import Path
from audit_manydogs import FILES, verified_bytes

HUMAN_REV = "39e836104429a443d725690fd5c84d7cbf4bb317"
HUMAN = {
    "big_five_scores.csv":"c327b43381b208c82975580cacec520372aba8e5",
    "trait_scoring_keys.csv":"c85145e6c82eb13cee76816f3b3667f51dd9cbd7",
}
DOG_API = "https://api.figshare.com/v2/articles/715896/versions/1"

def fetch(url, limit=50_000_000):
    with urllib.request.urlopen(url,timeout=120) as response:
        raw=response.read(limit+1)
    if len(raw)>limit: raise ValueError("Download exceeds size bound")
    return raw

def save_verified(path, raw):
    if path.exists():
        if path.read_bytes()!=raw: raise ValueError("Existing file differs: "+str(path))
    else:
        with path.open("xb") as f: f.write(raw)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--source",choices=("all","manydogs","human","dog"),default="all")
    args=p.parse_args(); args.out.mkdir(parents=True,exist_ok=True)
    entries={}; errors={}
    def record(name,url,raw,license):
        entries[name]={"source":url,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw),"license":license}
    if args.source in ("all","manydogs"):
        for name in FILES:
            try:
                raw=verified_bytes(args.out,name,True)
                record(name,"https://github.com/ManyDogsProject/md1_data",raw,"CC-BY-4.0")
            except Exception as exc: errors[name]=str(exc)
    if args.source in ("all","human"):
        for name,sha in HUMAN.items():
            try:
                url=f"https://raw.githubusercontent.com/automoto/big-five-data/{HUMAN_REV}/{name}"
                path=args.out/name
                raw=path.read_bytes() if path.exists() else fetch(url)
                blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
                if blob!=sha: raise ValueError("Pinned blob mismatch")
                save_verified(path,raw);record(name,url,raw,"MIT repository; underlying IPIP data terms require review")
            except Exception as exc: errors[name]=str(exc)
    if args.source in ("all","dog"):
        try:
            meta=json.loads(fetch(DOG_API,2_000_000))
            license=meta.get("license") or {}
            if "CC BY" not in str(license.get("name","")).upper():
                raise ValueError("Review original dataset license before download")
            files=[f for f in meta["files"] if f["name"].lower().endswith((".csv",".tsv",".txt"))]
            if len(files)!=1: raise ValueError("Original source file selection ambiguous; obtain manually")
            f=files[0];url=f["downloadUrl"]
            if not url.startswith(("https://figshare.com/","https://api.figshare.com/","https://ndownloader.figshare.com/")):
                raise ValueError("Unexpected download host")
            raw=fetch(url)
            md5=f.get("computed_md5") or f.get("supplied_md5")
            if not md5 or hashlib.md5(raw).hexdigest()!=md5: raise ValueError("Figshare checksum mismatch")
            save_verified(args.out/"dog_training.csv",raw)
            record("dog_training.csv",url,raw,license["name"])
        except Exception as exc: errors["dog_training.csv"]=str(exc)
    result={"sources":entries,"errors":errors}
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if errors: raise SystemExit(2)
    name="data_manifest_"+args.source+".json"
    save_verified(args.out/name,json.dumps(result,indent=2).encode())

if __name__=="__main__":
    main()
