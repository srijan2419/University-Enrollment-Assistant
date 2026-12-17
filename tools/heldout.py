"""Diagnostic run of the held-out set (data/heldout.json). Never used for tuning.

Expected outcomes were written from the policy text before the system was run on them.
Unlike tools.evaluate this does not gate on a threshold: it reports pass rates with
95% Wilson intervals so small samples are not over-read. Same fixed as-of date as the
development fixture. Exit status is always 0 unless --min-pass is given.
"""
import argparse
from collections import defaultdict
from datetime import date
import json
import math
from pathlib import Path
from app.engine import Assistant
from app.model import Model

AS_OF = date(2026, 12, 10)

def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(max(0, centre - half), 3), round(min(1, centre + half), 3))

def run(path="data/heldout.json"):
    engine = Assistant(Model())
    rows = {r["id"]: r for r in json.loads(Path("data/policies.json").read_text(encoding="utf8"))}
    counts = defaultdict(lambda: [0, 0])
    cases = []
    for c in json.loads(Path(path).read_text(encoding="utf8")):
        a = engine.ask(c["question"], today=AS_OF)
        ids = [p["id"] for p in a["passages"]]
        route = a["status"] == c["expected"]
        sources = set(ids) == set(c["ids"]) and all(p["url"] == rows[p["id"]]["source"] for p in a["passages"])
        wording = all(p["text"] in rows[p["id"]]["answers"] for p in a["passages"])
        ok = route and sources and wording
        for k in (c["category"], c["group"], "all"):
            counts[k][0] += int(ok); counts[k][1] += 1
        cases.append({**c, "actual": a["status"], "actual_ids": ids, "pass": ok})
    summary = {k: {"passed": v[0], "total": v[1], "rate": round(v[0] / v[1], 3),
                   "ci95": wilson(*v)} for k, v in sorted(counts.items())}
    return {"as_of": str(AS_OF), "release": a["version"], "summary": summary, "cases": cases}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out")
    p.add_argument("--min-pass", type=float, help="optional overall pass-rate gate, 0-1")
    args = p.parse_args()
    report = run()
    if args.out: Path(args.out).write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
    for k, v in report["summary"].items():
        print(f"{k:16} {v['passed']:>2}/{v['total']:<2}  {v['rate']:.0%}  95% CI {v['ci95'][0]:.0%}-{v['ci95'][1]:.0%}")
    print("\nFailures:")
    for c in report["cases"]:
        if not c["pass"]:
            print(f"  {c['case']} [{c['category']}] {c['question'][:70]!r}\n      expected {c['expected']} {c['ids']}  got {c['actual']} {c['actual_ids']}")
    if args.min_pass is not None and report["summary"]["all"]["rate"] < args.min_pass: raise SystemExit(3)
