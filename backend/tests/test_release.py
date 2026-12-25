import json, sqlite3
from unittest.mock import patch
import pytest
from sqlalchemy import select
from sqlalchemy.exc import OperationalError
from app import auth, ai, language, worker, config
from app.db import Session, Case, Job, Message, Action, Meta, now, uid, engine
from scripts.benchmark import cases


def test_synthetic_prompts():
    assert len(set(cases())) == 40
    for _, _, content in cases():
        assert set(json.loads(content)["keywords"]) <= ai.WORDS


@pytest.mark.parametrize(
    "text",
    [
        "otp 5382",
        "contact name@example.com",
        "deliver Flat 77",
        "please bring 12345",
        "ओटीपी 123",
        "கடவுச்சொல் 123",
    ],
)
def test_do_not_send(text):
    assert not ai.minimize(text.lower())


def test_advisory(chat, monkeypatch):
    for k, v in dict(
        LLM_APPROVED="gemini",
        GEMINI_MODEL="test",
        GEMINI_API_KEY=uid(),
        LLM_DAILY_CALLS="2",
        LLM_PROFILES=json.dumps(
            {
                "gemini": {
                    "quality": {"en": 1},
                    "model": "test",
                    "max_call_usd": 0,
                    "valid": 1,
                }
            }
        ),
    ).items():
        monkeypatch.setenv(k, v)
    with patch.object(
        ai,
        "call",
        return_value=(
            json.dumps(
                dict(intent="rto", confidence=0.99, sentiment="Neutral", language="en")
            ),
            20,
        ),
    ) as call:
        assert chat[-1]("please take parcel back")["state"] == "confirmation"
        assert call.call_count == 1
        with Session() as s:
            assert not s.scalar(
                select(Action).filter_by(case_id=chat[1].split("/")[-1])
            )
        chat[-1]("please do not take parcel back")
        assert call.call_count == 1


def test_paging_logout(chat, client):
    headers = chat[0]
    pages = [
        client.get("/api/desk?limit=2&offset=" + str(i), headers=headers).json()
        for i in [0, 2]
    ]
    assert pages[0]["next_offset"] == 2
    assert len({r["id"] for page in pages for r in page["rows"]}) == 4
    assert client.post("/api/logout", headers=headers).is_success
    assert client.get("/api/desk", headers=headers).status_code == 401
    assert client.get(chat[1], headers=chat[2]).is_success


def test_brand_and_retry(client, chat):
    headers, path, _, _ = chat
    data = client.get("/api/desk", headers=headers).json()
    bid = data["rows"][0]["brand_id"]
    from app.main import app

    app.dependency_overrides[auth.identity] = lambda: dict(
        sub="scoped", role="brand", brand=bid, tenant=data["tenant"]
    )
    try:
        scoped = client.get("/api/desk").json()
        assert all(r["brand_id"] == bid for r in scoped["rows"])
        assert not scoped["usage"] and not scoped["failed_jobs"]
        foreign = next(r["id"] for r in data["rows"] if r["brand_id"] != bid)
        assert client.get("/api/cases/" + foreign).status_code == 404
        assert client.post(path + "/link").status_code == 403
        assert client.post("/api/jobs/unknown/retry").status_code == 403
    finally:
        app.dependency_overrides.clear()
    with Session.begin() as s:
        target = path.split("/")[-1]
        job = s.scalar(select(Job).filter_by(target=target, kind="remind"))
        if not job:
            job = Job(target=target, kind="remind")
            s.add(job)
        job.state = "dead"
    url = "/api/jobs/" + job.id + "/retry"
    assert client.post(url, headers=headers).is_success
    assert client.post(url, headers=headers).status_code == 404


def test_retention_restore(chat, tmp_path):
    cid = chat[1].split("/")[-1]
    chat[-1]("return parcel")
    chat[-1]("yes")
    with (
        engine.connect() as conn,
        sqlite3.connect(tmp_path / "snapshot.db") as snapshot,
        sqlite3.connect(tmp_path / "restored.db") as restored,
    ):
        conn.connection.driver_connection.backup(snapshot)
        snapshot.backup(restored)
        assert restored.execute("pragma integrity_check").fetchone() == ("ok",)
        assert restored.execute("pragma foreign_key_check").fetchall() == []
        assert config.unseal(
            restored.execute(
                "select body from messages where case_id=?", (cid,)
            ).fetchone()[0]
        )
    with Session.begin() as s:
        s.get(Case, cid).updated = now() - 86400 * 90
        worker.cleanup(s)
        assert not s.scalar(select(Message).filter_by(case_id=cid))
        assert not s.scalar(select(Action).filter_by(case_id=cid)).payload


def test_session_db_outage(chat, client):
    with patch.object(
        Session.class_,
        "get",
        side_effect=OperationalError("query", {}, Exception("private")),
    ):
        response = client.get("/api/desk", headers=chat[0])
        assert response.status_code == 503 and "private" not in response.text


def test_slot_corrections(chat):
    assert language.parse_slot("day after tomorrow in the evening") == "evening"
    assert language.parse_slot("after evening") == "invalid"
    assert language.parse_date("कल या आज") == "invalid"
    send = chat[-1]
    first = send("tmrw evning")
    assert first["state"] == "confirmation"
    second = send("morning")
    assert second["pending"]["data"]["date"] == first["pending"]["data"]["date"]
    assert second["pending"]["data"]["slot"] == "morning"
    assert second["pending"]["nonce"] != first["pending"]["nonce"]


def test_revocation_cleanup(client):
    with Session.begin() as s:
        s.add(Meta(id="logout:expired", value=now() - 1))
        worker.cleanup(s)
        s.flush()
        assert s.get(Meta, "logout:expired") is None
