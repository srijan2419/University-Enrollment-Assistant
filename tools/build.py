"""Validate public passages, encode them, fit IDF weights, write versioned JSON."""
import argparse
from collections import Counter
from datetime import date
import hashlib
import json
import math
from pathlib import Path
import re
from urllib.parse import urlsplit

def words(s):
    return set(re.findall(r"[a-z0-9]+",s.lower())) - {"the","a","to","in","my","i","is","for","what","how","do","can","of","and","it","when","are","does","with"}

def validate(rows):
    if not isinstance(rows,list) or not rows:
        raise ValueError("corpus must be a non-empty list")
    seen = set()
    for r in rows:
        if not isinstance(r,dict): raise ValueError("each passage must be an object")
        key = r.get("id", "?")
        if not re.fullmatch("[a-z][a-z0-9-]*", key) or key in seen:
            raise ValueError(f"{key}: missing or duplicate passage id")
        seen.add(key)
        url = urlsplit(r.get("source",""))
        if url.scheme != "https" or url.netloc != "uwaterloo.ca" or not url.path.strip("/"):
            raise ValueError(f"{key}: source must be an HTTPS University of Waterloo policy URL")
        if not r.get("title"): raise ValueError(f"{key}: missing source title")
        if date.fromisoformat(r["reviewed"]) > date.fromisoformat(r["valid_through"]):
            raise ValueError(f"{key}: invalid review window")
        for field in ("answers","aliases","anchors"):
            items=r.get(field)
            if not isinstance(items,list) or not items or any(not isinstance(s,str) or not s.strip() for s in items):
                raise ValueError(f"{key}: invalid {field}")
        if len(r["answers"]) != 2: raise ValueError(f"{key}: require two supported wordings")

def build(rows, model, version):
    df=Counter()
    for r in rows:
        examples=[r["answers"][0],*r["aliases"]]
        r["vectors"]=[model.vector(s).tolist() for s in examples]
        r["terms"]=sorted(words(" ".join(examples+r["anchors"])))
        df.update(r["terms"])
    return {"version":version,"rows":rows,"idf":{k:1+math.log((len(rows)+1)/(n+1)) for k,n in df.items()}}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",default="data/policies.json")
    p.add_argument("--check-only",action="store_true")
    args=p.parse_args()
    try:
        rows=json.loads(Path(args.input).read_text(encoding="utf8"))
        validate(rows)
    except (ValueError, KeyError, TypeError, OSError) as e:
        p.exit(2,f"PIPELINE BLOCKED: {e}\n")
    if args.check_only:
        print(f"PASS: {len(rows)} source records validated")
        return
    from app.model import Model
    model=Model()
    out=Path("releases");out.mkdir(exist_ok=True)
    for version, selected in [("1.0",[r for r in rows if r["id"]!="permit"]),("1.1",rows)]:
        value=json.dumps(build(selected,model,version),sort_keys=True,separators=(",",":")).encode()
        (out/f"{version}.json").write_bytes(value)
        (out/f"{version}.sha256").write_text(hashlib.sha256(value).hexdigest()+"\n")
        print(f"BUILT {version}: {len(selected)} policy passages")

if __name__ == "__main__": main()
