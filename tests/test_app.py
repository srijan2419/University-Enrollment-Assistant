import json
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
import app.engine as eng
from app.main import app
from tools.build import validate

@pytest.fixture(scope="module")
def client(tmp_path_factory):
    prior=eng.STATE
    eng.STATE=tmp_path_factory.mktemp("state")/"release"
    try:
        with TestClient(app) as c: yield c
    finally:
        eng.STATE=prior

def ask(c,s):
    return c.post("/ask",json={"question":s}).json()

def test_citation_and_wording(client):
    a=ask(client,"How do I become Fees Arranged?")
    p=a["passages"][0]
    assert a["status"]=="answer" and p["id"]=="fees" and p["url"].startswith("https://uwaterloo.ca/finance/")

@pytest.mark.parametrize("q",["Tell me my balance","My student ID is 00000000. What is a permission number?","What is my transcript?"])
def test_private_guard_before_any_model_call(client,q,monkeypatch):
    def fail(*args): pytest.fail("private input reached the encoder")
    monkeypatch.setattr(client.app.state.assistant.model,"vector",fail)
    a=ask(client,q)
    assert a["reason"]=="personal_record" and a["passages"]==[]

def test_partial(client):
    a=ask(client,"What is a permission number? And where can I park?")
    assert a["status"]=="partial" and [p["id"] for p in a["passages"]]==["permit"] and a["advisor"]

def test_ambiguous(client): assert ask(client,"What is the deadline?")["status"]=="refer"

@pytest.mark.parametrize("body",[{},{"question":1},{"question":"  "},{"question":"x"*301},{"question":"test","email":"x"}])
def test_schema(client,body): assert client.post("/ask",json=body).status_code==422

def test_content_type(client): assert client.post("/ask",content="text").status_code==415

def test_body_limit(client): assert client.post("/ask",json={"question":"x"*5000}).status_code==413

def test_pipeline_stops_on_missing_source():
    rows=json.loads(Path("data/bad_missing_source.json").read_text())
    with pytest.raises(ValueError,match="source must"): validate(rows)

def test_duplicate():
    r=json.loads(Path("data/policies.json").read_text(encoding="utf8"))[0]
    with pytest.raises(ValueError,match="duplicate"):validate([r,r])

def test_expiry(client):
    from datetime import date
    a=client.app.state.assistant.ask("Winter 2027 tuition due when?",today=date(2027,1,2))
    assert a["status"]=="refer"

def test_health_reports_passage_expiry(client):
    h=client.get("/healthz").json()
    assert isinstance(h["expired_passages"],list) and isinstance(h["expiring_within_14_days"],list)
    assert not set(h["expired_passages"]) & set(h["expiring_within_14_days"])

def test_rollback_changes_behavior(client):
    try:
        eng.set_version("1.0")
        assert client.get("/healthz").json()["release"]=="1.0"
        assert ask(client,"What is a permission number?")["status"]=="refer"
    finally: eng.set_version("1.1")
    assert ask(client,"What is a permission number?")["passages"][0]["id"]=="permit"

def test_metrics_no_raw_text(client):
    phrase="test of a deadline"
    ask(client,phrase)
    m=client.get("/metrics")
    assert m.json()["ask_requests"]>0 and m.json()["server_p95_ms_last_200"]>=0 and phrase not in m.text

def test_cannot_activate_unknown_model():
    with pytest.raises(ValueError):eng.set_version("99.0")

def test_release_digest_rejects_modified_bytes(tmp_path,monkeypatch):
    orig=Path("releases/1.1.sha256").read_text()
    monkeypatch.chdir(tmp_path)
    Path("releases").mkdir()
    Path("releases/1.1.json").write_text("{}")
    Path("releases/1.1.sha256").write_text(orig)
    with pytest.raises(ValueError,match="integrity"):eng.load_release("1.1")

def test_full_stop_splits_late_registration_and_osap(client):
    a=ask(client,"I missed the registration deadline. Will changing my course load affect my OSAP?")
    assert a["status"]=="partial" and [p["id"] for p in a["passages"]]==["aid"]

@pytest.mark.parametrize("q",["Where do I register a bicycle?","How much are Winter 2027 fees?"])
def test_related_words_can_still_be_out_of_scope(client,q):
    assert ask(client,q)["status"]=="refer"
