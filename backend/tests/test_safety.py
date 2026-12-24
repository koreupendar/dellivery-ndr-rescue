from datetime import date
from unittest.mock import patch
import httpx
import pytest
from sqlalchemy import select
from app import tms, config as cfg, worker, ai
from app.db import Session, Case, Job, Action, Usage, now, uid


def test_gateway_handles_outage_and_bad_output(chat, monkeypatch):
    monkeypatch.setenv("LLM_DAILY_CALLS", "2")
    monkeypatch.setenv("LLM_APPROVED", "gemini,groq")
    profile = '{"quality":{"en":0.97},"valid":1,"max_call_usd":0}'
    monkeypatch.setenv(
        "LLM_PROFILES", '{"gemini":' + profile + ',"groq":' + profile + "}"
    )
    for p in ("GEMINI", "GROQ"):
        monkeypatch.setenv(p + "_API_KEY", uid())
        monkeypatch.setenv(p + "_MODEL", "test")
    with patch.object(
        ai, "call", side_effect=[TimeoutError, ('{"intent":"confirm"}', 21)]
    ) as spy:
        out = chat[-1]("please bring parcel")
        assert spy.call_count == 2 and out["state"] == "waiting"
        assert chat[-1]("please bring parcel")["state"] == "human"
        assert spy.call_count == 2
    with Session() as s:
        assert not any(s.scalars(select(Usage.success)))


def test_duplicate_webhook_and_bad_token(client, monkeypatch):
    secret = uid()
    monkeypatch.setattr(cfg, "HOOK", secret)
    secret = cfg.hint_token()
    url = "/api/webhook"
    assert client.post(url, json={"awb": "TEST"}).status_code == 403
    for i in range(2):
        assert (
            client.post(url + "?token=" + secret, json={"awb": "TEST"}).status_code
            == 200
        )
    with Session() as s:
        assert len(s.scalars(select(Job).filter_by(kind="hint")).all()) == 1


def test_missed_ack_same_key_after_restart(chat, monkeypatch):
    keys = []

    class BadNetwork(tms.Simulation):
        def write(self, awb, kind, p, nonce):
            keys.append(nonce)
            if len(keys) == 1:
                raise tms.Failure(503)
            return super().write(awb, kind, p, nonce)

    monkeypatch.setattr(tms, "get_carrier", lambda _: BadNetwork())
    send = chat[-1]
    item = send("return it")
    with patch.object(worker, "run_action", side_effect=worker.run_one):
        assert send("yes")["state"] == "uncertain"
    with Session.begin() as s:
        j = s.scalar(select(Job).filter_by(kind="dispatch"))
        j.due = now() - 1
    assert worker.run_one()
    with Session() as s:
        assert s.get(Case, item["id"]).state == "resolved"
    assert len(keys) == 2 and keys[0] == keys[1]


def test_carrier_rate_limit(monkeypatch):
    key = uid()
    carrier = tms.Carrier(key)
    with patch.object(
        tms.client,
        "request",
        return_value=httpx.Response(429, headers={"Retry-After": "11"}),
    ) as request:
        with pytest.raises(tms.Failure) as err:
            carrier.feed()
        assert err.value.delay == 11
        with pytest.raises(tms.Failure):
            carrier.feed()
        assert request.call_count == 1
    key = uid()
    for i in range(20):
        tms.reserve(key, True)
    with pytest.raises(tms.Failure):
        tms.reserve(key, True)
    for i in range(10):
        tms.reserve(key)
    with pytest.raises(tms.Failure):
        tms.reserve(key)


def test_retryable_reads():
    replies = [
        httpx.ReadTimeout("timeout"),
        httpx.Response(500),
        httpx.Response(200, json={"data": [], "next_page": None}),
    ]
    with (
        patch.object(tms.client, "request", side_effect=replies),
        patch.object(tms.time, "sleep"),
    ):
        assert tms.Carrier(uid()).feed()["data"] == []


def test_customer_link_and_brand(chat, client):
    from app.auth import issue

    staff, path, customer, send = chat
    data = client.get("/api/desk", headers=staff).json()
    other = next(c for c in data["rows"] if c["id"] != path.split("/")[-1])
    assert client.get("/api/cases/" + other["id"], headers=customer).status_code == 404
    scoped = {"Authorization": "Bearer " + issue("brand", data["tenant"])}
    assert client.get("/api/desk", headers=scoped).status_code == 401
    expired = {"Authorization": "Bearer " + issue("admin", data["tenant"], ttl=-20)}
    assert client.get("/api/desk", headers=expired).status_code == 401
    c = send("return")
    req = dict(
        text="yes", nonce=c["pending"]["nonce"], request_id=uid(), version=c["version"]
    )
    for i in range(2):
        assert (
            client.post(path + "/messages", headers=customer, json=req).status_code
            == 200
        )
    with Session() as s:
        assert len(s.scalars(select(Action).filter_by(case_id=c["id"])).all()) == 1


def test_renewed_address_followup(chat):
    send = chat[-1]
    send("Flat 3, Lake Road, near Park, 560038")
    assert send("yes")["outcome"] == "address"
    with patch.object(tms, "today", return_value=date(2026, 12, 21)):
        second = send("tomorrow evening")
        assert second["state"] == "confirmation"
        assert send("yes")["outcome"] == "reattempt"


def test_zero_width_stop(chat):
    send = chat[-1]
    send("return")
    assert send("S\u200bTOP")["state"] == "opted_out"
    assert send("yes")["outcome"] == "opt-out"
