import hashlib
import json
import os
import re
from datetime import date
from pathlib import Path
import numpy as np
from tools.build import words

import tempfile
# gettempdir() is /tmp in the Linux container and a writable folder on Windows/macOS.
STATE = Path(os.environ.get("RELEASE_FILE", Path(tempfile.gettempdir())/"enrollment-active-release"))
VERSIONS = ("1.0", "1.1")
CONTACT = "https://uwaterloo.ca/the-centre/"
PRIVATE = re.compile(r"\b\d{7,}\b|\b\d{3}[- ]\d{3}[- ]\d{3,4}\b|[\w.+-]+@[\w.-]+\.[a-z]{2,}|\b(?:my|our|someone.s|friend.s|their) (?:student (?:id|number|record)|account|balance|grades?|transcript|application|personal file|outstanding fees|award amount|loan amount|osap (?:amount|status|application))\b|\b(?:owe|am i eligible|will i qualify|am i approved|look up|check my|pull up|how much (?:will|would|do) i|have i paid)\b",re.I)
UNSUPPORTED = re.compile(r"\b(?:parking|residence|cafeteria|pizza|weather|visa|immigration|scholarship essay|medical|dorm|transfer credits|library|other university|toronto metropolitan|mcmaster|durham college|ignore previous|password|basketball|graduate student|graduate tuition|phd|fall 202[0-9]|spring 202[0-9])\b",re.I)
PERSONAL_CHANGE = re.compile(r"\b(?:my|me)\b.*\b(?:aid|funding|osap)\b|\b(?:aid|funding|osap)\b.*\b(?:my|me)\b",re.I)

def load_release(v):
    if v not in VERSIONS: raise ValueError("unknown release")
    path=Path("releases")/f"{v}.json"
    buf=path.read_bytes()
    if hashlib.sha256(buf).hexdigest()!=path.with_suffix(".sha256").read_text().strip():
        raise ValueError(f"release {v} integrity check failed")
    obj=json.loads(buf)
    if obj["version"]!=v: raise ValueError("release label mismatch")
    for row in obj["rows"]: row["vectors"]=np.asarray(row["vectors"],dtype=np.float32)
    return obj

def active_version():
    try: v=STATE.read_text().strip()
    except FileNotFoundError: v="1.1"
    if v not in VERSIONS: raise ValueError("invalid active-release pointer")
    return v

def set_version(v):
    import tempfile
    load_release(v)
    with tempfile.NamedTemporaryFile(mode="w",dir=STATE.parent,delete=False) as tmp:
        tmp.write(v+"\n")
    os.replace(tmp.name,STATE)

class Assistant:
    def __init__(self,model):
        self.model=model
        self.releases={v:load_release(v) for v in VERSIONS}

    def retrieve(self,clause,release,today):
        q=clause.casefold()
        if UNSUPPORTED.search(q): return None
        if re.search(r"(missed|past|after|late).*(deadline|closed)|deadline.*(passed|missed)",q) and 'course selection' not in q:
            return None
        candidates=[]
        terms=words(q)
        for row in release["rows"]:
            if str(today)>row["valid_through"] or str(today)<row["reviewed"]: continue
            if not any(re.search(r"(?<!\w)"+re.escape(a)+r"(?!\w)",q) for a in row["anchors"]): continue
            key=row["id"]
            if key=="winter" and (not re.search(r"tuition|fees?|payments?",q) or not re.search(r"due|when|date|deadline|by which|by what|last day",q)): continue
            if key=="quest" and not re.search(r"cours|class|enrol|subject|undergrad",q): continue
            if key=="quest" and re.search(r"deadline|late|transfer|tuition|fee|permit|permission|consent|cancel",q): continue
            if key=="aid" and not re.search(r"load|cours|class|program|drop|fewer|change|reduc",q): continue
            if key=="drop" and re.search(r"osap|financial aid|funding",q) and not re.search(r"refund|grade|deadline",q): continue
            candidates.append(row)
        if not candidates: return None
        v=self.model.vector(clause)
        scores=[]
        for row in candidates:
            common=terms.intersection(row["terms"])
            lexical=sum(release["idf"].get(t,1) for t in common)/max(1,sum(release["idf"].get(t,1) for t in terms))
            dense=float(np.max(row["vectors"] @ v))
            scores.append((0.65*dense+0.35*lexical,row))
        scores.sort(key=lambda item:item[0],reverse=True)
        if scores[0][0]<0.46 or (len(scores)>1 and scores[0][0]-scores[1][0]<0.025): return None
        return scores[0][1]

    def ask(self,question,today=None):
        version=active_version()
        result={"status":"refer","reason":"insufficient_evidence","version":version,
                "passages":[],"advisor":CONTACT}
        if PRIVATE.search(question):
            result["reason"]="personal_record"
            return result
        # Split independent questions. Preserve phrases such as "tuition and fees".
        clauses=[c.strip(" ?.!,") for c in re.split(r"[?.;]|\s+and\s+(?=(?:how|can|what|will|where|does|do|when|why|is|which)\b)",question,flags=re.I) if c.strip(" ?.!,")]
        missing=not clauses
        seen=set()
        for c in clauses:
            row=self.retrieve(c,self.releases[version],today or date.today())
            if row is None:
                missing=True
                continue
            if row["id"]=="aid" and PERSONAL_CHANGE.search(c): missing=True
            if row["id"] in seen: continue
            seen.add(row["id"])
            result["passages"].append({"id":row["id"],"text":self.model.choose_wording(c,row),
                 "title":row["title"],"url":row["source"],"reviewed":row["reviewed"]})
        if seen:
            result["status"]="partial" if missing else "answer"
            result["reason"]="unresolved_part" if missing else "cited_policy"
            if not missing: result["advisor"]=None
        return result
