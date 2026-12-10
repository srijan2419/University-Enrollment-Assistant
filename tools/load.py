"""Closed-loop users over real HTTP with synchronized start and constant work per level."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
from pathlib import Path
import threading
import time
import httpx
from tools.demo import BASE

MIX=[("How do I become Fees Arranged?","answer"),("What is a permission number?","answer"),
     ("What is my account balance?","refer"),("How does a course drop affect refunds?","answer")]
def run(users,total):
    barrier=threading.Barrier(users+1)
    def worker(i):
        times=[]; errors=0; mismatches=0
        with httpx.Client(base_url=BASE,timeout=60,trust_env=False) as client:
            barrier.wait()
            for j in range(i,total,users):
                q,expected=MIX[j%len(MIX)]
                t=time.perf_counter()
                try:
                    r=client.post("/ask",json={"question":q})
                    if r.status_code!=200:errors+=1
                    elif r.json()["status"]!=expected:mismatches+=1
                except (httpx.HTTPError,ValueError): errors+=1
                times.append(1000*(time.perf_counter()-t))
        return times,errors,mismatches
    with ThreadPoolExecutor(max_workers=users) as pool:
        futures=[pool.submit(worker,i) for i in range(users)]
        barrier.wait(); start=time.perf_counter()
        groups=[f.result() for f in futures]; elapsed=time.perf_counter()-start
    samples=sorted(x for g in groups for x in g[0])
    errors=sum(g[1] for g in groups)
    return {"users":users,"requests":len(samples),"p95_ms":round(samples[math.ceil(.95*len(samples))-1],1),
            "errors":errors,"error_pct":round(100*errors/len(samples),2),
            "outcome_mismatches":sum(g[2] for g in groups),"requests_s":round(len(samples)/elapsed,2),"elapsed_s":round(elapsed,3),"samples_ms":[round(x,2) for x in samples]}

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--requests",type=int,default=80);p.add_argument("--out");args=p.parse_args()
    if args.requests<20 or args.requests%4: p.error("choose at least 20 requests and a multiple of 4")
    with httpx.Client(base_url=BASE,trust_env=False,timeout=60) as c:
        for q,_ in MIX:c.post("/ask",json={"question":q}).raise_for_status()
    rows=[]
    for u in (1,5,10,20):
        r=run(u,args.requests);rows.append(r);print({k:v for k,v in r.items() if k!="samples_ms"},flush=True)
    if args.out:Path(args.out).write_text(json.dumps(rows,indent=2)+"\n")
