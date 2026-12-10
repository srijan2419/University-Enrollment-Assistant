"""Fresh examples outside the 48 development scenarios. Run against the HTTP endpoint."""
import json
from pathlib import Path
from tools.demo import call

CASES=[
    ("Where do I register online for a swimming class at the city pool?","refer",[]),
    ("I forgot the window for picking next term's subjects. What options remain?","answer",["selection"]),
    ("Where is the instructor consent code entered?","answer",["permit"]),
    ("What does it cost to park for the Winter 2027 term?","refer",[]),
    ("Can a lighter course load change student aid?","answer",["aid"]),
    ("Does the published fee deadline also apply to graduate students?","refer",[]),
    ("What is a permission number? And what is my student number?","refer",[]),
    ("When is Winter 2027 tuition due? And how do I become Fees Arranged?","answer",["winter","fees"])]
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--out",required=True);args=p.parse_args()
    results=[]
    for q,status,ids in CASES:
        a=call("/ask",q); got=[x["id"] for x in a["passages"]]
        results.append(dict(question=q,expected=status,expected_ids=ids,actual=a["status"],actual_ids=got,
                         passed=a["status"]==status and sorted(got)==sorted(ids)))
    Path(args.out).write_text(json.dumps(results,indent=2)+"\n")
    print(f"{sum(r['passed'] for r in results)}/{len(results)} matched.")
