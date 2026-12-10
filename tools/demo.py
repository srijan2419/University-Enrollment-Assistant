"""Hit the actual running HTTP server; works inside Compose or on the host."""
import argparse
import json
import os
import urllib.request
BASE=os.environ.get("DEMO_URL","http://127.0.0.1:8080")
def call(endpoint,q=None):
    body=json.dumps({"question":q}).encode() if q is not None else None
    req=urllib.request.Request(BASE+endpoint,data=body,headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=60) as r:return json.load(r)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["examples","metrics","version","permit"])
    m=p.parse_args().mode
    if m in ("version","metrics"):
        print(json.dumps(call("/healthz" if m=="version" else "/metrics"),indent=2))
    else:
        questions=["What is a permission number?"] if m=="permit" else [
            "How do I become Fees Arranged?",
            "How does a course drop affect refunds? Does course load affect OSAP?",
            "I missed the registration deadline. Will changing my course load affect my OSAP?",
            "What is my account balance?"]
        for q in questions:
            a=call("/ask",q)
            print(f"\n{q}\n{a['status'].upper()}  |  {a['reason']}  |  v{a['version']}")
            for n,p in enumerate(a["passages"],1):print(f"  [{n}] {p['text']}\n      {p['url']}")
            if a["advisor"]: print("  Advisor:",a["advisor"])
