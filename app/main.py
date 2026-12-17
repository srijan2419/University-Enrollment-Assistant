import json
import threading
import time
from collections import Counter, deque
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from app.engine import Assistant, active_version
from app.model import Model
from starlette.concurrency import run_in_threadpool

class Metrics:
    def __init__(self):
        self.lock=threading.Lock()
        self.counts=Counter()
        self.recent=deque(maxlen=200)

    def observe(self,ms,label):
        with self.lock:
            self.counts[label]+=1
            self.recent.append(ms)

    def get(self):
        import math
        with self.lock:
            values=sorted(self.recent)
            return {"ask_requests":sum(self.counts.values()),"outcomes":dict(self.counts),
                    "latency_sample_count":len(values),"server_p95_ms_last_200":
                    round(values[math.ceil(0.95*len(values))-1],1) if values else None}

@asynccontextmanager
async def lifespan(app):
    app.state.assistant=Assistant(Model())
    app.state.metrics=Metrics()
    # Bound simultaneous CPU inference per process. HTTP requests may wait in queue.
    app.state.slots=__import__("asyncio").Semaphore(2)
    yield

app=FastAPI(title="University Enrollment Assistant",lifespan=lifespan,docs_url=None,redoc_url=None,openapi_url=None)

@app.get("/")
def home(): return FileResponse(Path(__file__).with_name("index.html"))

@app.get("/healthz")
def health():
    from datetime import date, timedelta
    version=active_version()
    today=date.today()
    soon=str(today+timedelta(days=14))
    rows=app.state.assistant.releases[version]["rows"]
    # Passages past valid_through are silently skipped, so surface them here.
    return {"ready":True,"release":version,"model":"FLAN-T5-small / ONNX INT8",
            "expired_passages":[r["id"] for r in rows if str(today)>r["valid_through"]],
            "expiring_within_14_days":[r["id"] for r in rows if str(today)<=r["valid_through"]<=soon]}

@app.get("/metrics")
def metrics(): return app.state.metrics.get()

@app.post("/ask")
async def ask(request:Request):
    start=time.perf_counter()
    label="server_error"
    try:
        if request.headers.get("content-type","").split(";")[0].strip()!="application/json":
            label="invalid"
            return JSONResponse({"error":"Send application/json."},415)
        buf=bytearray()
        async for chunk in request.stream():
            if len(buf)+len(chunk)>4096:
                label="invalid"
                return JSONResponse({"error":"Body exceeds 4096 bytes."},413)
            buf.extend(chunk)
        try:
            data=json.loads(buf)
        except (ValueError,UnicodeError,RecursionError):
            data=None
        if not isinstance(data,dict) or set(data)!={"question"} or not isinstance(data["question"],str) or not (3<=len(data["question"].strip())<=300):
            label="invalid"
            return JSONResponse({"error":"Supply one question of 3 to 300 characters."},422)
        async with app.state.slots:
            result=await run_in_threadpool(app.state.assistant.ask,data["question"].strip())
        label=result["status"]
        return result
    finally:
        app.state.metrics.observe(1000*(time.perf_counter()-start),label)
