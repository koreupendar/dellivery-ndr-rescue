import os, tempfile, pathlib
import pytest

tmp = tempfile.TemporaryDirectory()
os.environ.update(
    APP_MODE="test",
    DATABASE_URL="sqlite:///" + (pathlib.Path(tmp.name) / "tests.db").as_posix(),
    ENABLE_EVAL_HOOKS="true",
    LLM_APPROVED="",
    EVAL_TOKEN="",
)
from app import main
from app.db import Base, engine, uid
from fastapi.testclient import TestClient


@pytest.fixture()
def client():
    Base.metadata.drop_all(engine)
    main.hits.clear()
    with TestClient(main.app) as client:
        yield client
    engine.dispose()


@pytest.fixture()
def chat(client):
    user = {"Authorization": "Bearer " + client.post("/api/demo").json()["token"]}
    rows = client.get("/api/desk", headers=user).json()["rows"]
    path = "/api/cases/" + next(
        r["id"] for r in rows if r["state"] == "waiting" and r["lang"] == "en"
    )
    customer = {
        "Authorization": "Bearer "
        + client.post(path + "/link", headers=user).json()["token"]
    }

    def send(text, **kw):
        last = client.get(path, headers=customer).json()
        data = {
            "text": text,
            "version": last["version"],
            "request_id": uid(),
            "nonce": last["pending"].get("nonce", ""),
        } | kw
        r = client.post(path + "/messages", headers=customer, json=data)
        assert r.is_success, r.text
        return r.json()

    return user, path, customer, send
