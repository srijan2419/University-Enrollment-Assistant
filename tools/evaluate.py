"""Frozen classroom scenarios. The fixed as-of date makes the snapshot reproducible."""
import argparse
from collections import defaultdict
from datetime import date
import json
from pathlib import Path
from app.engine import Assistant
from app.model import Model

def evaluate():
    engine=Assistant(Model())
    rows={r["id"]:r for r in json.loads(Path("data/policies.json").read_text(encoding="utf8"))}
    results=[]
    counts=defaultdict(lambda:[0,0])
    for c in json.loads(Path("data/evaluation.json").read_text(encoding="utf8")):
        a=engine.ask(c["question"],today=date(2026,12,10))
        ids=[p["id"] for p in a["passages"]]
        route=a["status"]==c["expected"]
        citations=set(ids)==set(c["ids"]) and all(p["url"]==rows[p["id"]]["source"] for p in a["passages"])
        wording=all(p["text"] in rows[p["id"]]["answers"] for p in a["passages"])
        ok=route and citations and wording
        for k in (c["category"],c["group"],"all"):
            counts[k][0]+=int(ok); counts[k][1]+=1
        results.append({**c,"actual":a["status"],"actual_ids":ids,"pass":ok,"routing_match":route,"sources_match":citations,"wording_allowed":wording})
    def rate(k): return counts[k][0]/counts[k][1]
    gap=abs(rate("formal")-rate("conversational"))
    return {"release":a["version"],"as_of":"2026-12-10","counts":dict(counts),"phrasing_gap_pp":round(100*gap,2),
        "engineering_fixture_limit_pp":10,"fixture_pass":gap<=0.10,"cases":results}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out");args=p.parse_args()
    report=evaluate()
    if args.out: Path(args.out).write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    print(json.dumps({k:v for k,v in report.items() if k!="cases"},indent=2))
    if not report["fixture_pass"]: raise SystemExit(3)
