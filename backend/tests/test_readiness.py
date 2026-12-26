import pytest
from datetime import timedelta
from app import language, tms, ai, auth
from app.db import Session, Case


@pytest.mark.parametrize(
    "phrase,day,slot",
    [
        ("kal subah bhejo", 1, "morning"),
        ("aaj shaam", 0, "evening"),
        ("कल शाम", 1, "evening"),
        ("இன்று மதியம்", 0, "afternoon"),
        ("naalaikku kaalai", 1, "morning"),
        ("inniku maalai", 0, "evening"),
        ("day after tomorrow morning", 2, "morning"),
        ("tmrw afternoon", 1, "afternoon"),
    ],
)
def test_day_slot(phrase, day, slot):
    assert (
        language.parse_date(phrase) == (tms.today() + timedelta(days=day)).isoformat()
    )
    assert language.parse_slot(phrase) == slot


@pytest.mark.parametrize(
    "phrase",
    [
        "kal aaya tha",
        "कल आया था",
        "kal nahi",
        "aaj tmrw",
        "not tomorrow",
        "நாளை வேண்டாம்",
        "kal or today",
    ],
)
def test_unsafe_day(phrase):
    assert language.parse_date(phrase) == "invalid"


def test_kal_context():
    assert ai.minimize("kal shaam bhejo") == ["kal", "shaam", "bhejo"]
    assert not ai.minimize("kal flat 126 shaam")


def test_desk_changes(client, chat):
    h, path, _, _ = chat
    url = "/api/desk?limit=5&compact=true"

    def get(suffix=""):
        r = client.get(url + suffix, headers=h)
        assert r.is_success
        return r.json()

    page = get()
    known = "&known=" + page["revision"]
    assert len(page["rows"]) == 5 and get(known)["unchanged"]
    second = get("&offset=5")
    assert second["revision"] == page["revision"] and "brands" not in second
    assert get(known)["rows"] == []
    other = auth.issue("agent", "other")
    assert (
        client.get(url + known, headers={"Authorization": "Bearer " + other}).json()[
            "revision"
        ]
        != page["revision"]
    )
    with Session.begin() as s:
        s.get(Case, path.split("/")[-1]).sentiment = "Satisfied"
    assert get(known)["revision"] != page["revision"]
    assert get(known)["rows"]


def test_saturday_request_does_not_book_sunday(chat, monkeypatch):
    from datetime import date

    monkeypatch.setattr(tms, "today", lambda: date(2026, 12, 26))
    result = chat[-1]("tmrw evning")
    assert result["state"] == "date"
    assert "2026-12-27" not in result["days"]


def test_heartbeat_recovery(client, monkeypatch):
    from app import worker
    from app.db import Meta, now

    stamp = now()
    with Session.begin() as s:
        s.add(Meta(id="worker", value=stamp - 301))
        s.add(Meta(id="worker_gaps", value=[[stamp - 900000, stamp - 800000]]))
    monkeypatch.setattr(worker, "now", lambda: stamp)
    with Session.begin() as s:
        worker.heartbeat(s)
    with Session.begin() as s:
        worker.heartbeat(s)
    with Session() as s:
        assert s.get(Meta, "worker_gaps").value == [[stamp - 301, stamp]]
        assert s.get(Meta, "worker").value == stamp


def test_cleanup_boundaries(chat, monkeypatch):
    from app import worker
    from app.db import Message, now
    from sqlalchemy import select

    monkeypatch.setenv("RETENTION_DAYS", "30")
    stamp = now()
    monkeypatch.setattr(worker, "now", lambda: stamp)
    with Session.begin() as s:
        old, active, recent = s.scalars(select(Case).limit(3)).all()
        old.state = recent.state = "resolved"
        active.state = "uncertain"
        old.updated = active.updated = stamp - 30 * 86400 - 1
        recent.updated = stamp - 30 * 86400
        worker.cleanup(s)
        for c in [old, active, recent]:
            assert bool(s.scalar(select(Message.id).filter_by(case_id=c.id))) == (
                c != old
            )


@pytest.mark.parametrize(
    "text,word", [("पार्सल कहाँ है", "डिलीवरी"), ("பார்சல் எங்கே", "பெறும்போது")]
)
def test_tracking_language(chat, text, word):
    c = chat[-1](text)
    last = c["messages"][-1]["text"]
    assert word in last and c["awb"] in last and "Customer Not Reachable" not in last


def test_redaction_language(chat):
    messages = chat[-1]("मेरा ओटीपी 123456")["messages"]
    assert any("निजी जानकारी" in m["text"] for m in messages)
    assert all("123456" not in m["text"] for m in messages)


def test_staff_resolution(chat, client):
    from app.db import Action, Ticket
    from sqlalchemy import select

    h, path, customer, _ = chat

    def control(action, version, headers=h):
        return client.post(
            path + "/control",
            headers=headers,
            json={"action": action, "version": version},
        )

    original = client.get(path, headers=h).json()
    v = original["version"]
    assert control("resolve", v).status_code == 409
    v = control("take", v).json()["version"]
    assert control("resolve", v, customer).status_code == 403
    assert control("resolve", v - 1).status_code == 409
    result = control("resolve", v).json()
    assert result["state"] == "resolved" and result["resolved"] > 0
    assert result["outcome"] == "staff_resolution" and not result["mine"]
    assert any("Resolved by staff" in event["event"] for event in result["history"])
    assert control("resolve", result["version"]).status_code == 409
    with Session() as s:
        assert not s.get(Ticket, result["id"]).active
        assert not s.scalar(select(Action.id).filter_by(case_id=result["id"]))


def test_staff_return_requires_customer(chat, client):
    h, path, customer, send = chat
    v = client.get(path, headers=h).json()["version"]
    taken = client.post(
        path + "/control", headers=h, json=dict(action="take", version=v)
    ).json()
    r = client.post(
        path + "/control",
        headers=h,
        json=dict(
            action="request_return", version=taken["version"], text="Wrong product"
        ),
    ).json()
    assert r["state"] == "confirmation" and not r["mine"] and not r["actions"]
    assert r["pending"]["data"]["reason"] == "Wrong product"
    assert send("yes")["state"] == "resolved"
    result = client.get(path, headers=h).json()
    assert result["outcome"] == "rto" and len(result["actions"]) == 1


@pytest.mark.parametrize("kind", ["reattempt", "rto", "address", "payment-mode"])
def test_agent_approved(chat, client, kind):
    h, path, customer, send = chat
    c = client.get(path, headers=h).json()
    taken = client.post(
        path + "/control", headers=h, json=dict(action="take", version=c["version"])
    ).json()
    assert taken["mine"]
    send("yes")
    v = client.get(path, headers=h).json()["version"]
    fields = {
        "reattempt": dict(date=tms.days()[1], slot="morning"),
        "rto": dict(reason="Wrong product"),
        "address": dict(
            line1="12 Test Road", landmark="School", city="Delhi", pincode="110001"
        ),
        "payment-mode": {},
    }[kind]
    data = dict(action="submit_approved", kind=kind, fields=fields, version=v)
    assert client.post(path + "/control", headers=h, json=data).status_code == 409
    data["customer_approved"] = True
    r = client.post(path + "/control", headers=h, json=data)
    assert r.is_success, r.text
    assert r.json()["outcome"] == kind
    assert client.post(path + "/control", headers=h, json=data).status_code == 409


def test_fast_snapshot(client, chat):
    import gzip

    h = chat[0]
    base = client.get("/api/desk", headers=h).json()
    url = "/api/desk?limit=500&compact=true&snapshot=true"
    r = client.get(url, headers={**h, "Accept-Encoding": "gzip"})
    assert r.headers["content-encoding"] == "gzip"
    assert len(gzip.compress(r.content)) < len(r.content) // 2
    page = r.json()
    assert page["rows"] == base["rows"] and page["next_offset"] is None
    assert client.get(url + "&known=" + page["revision"], headers=h).json()["unchanged"]


def test_carrier_optout_suppresses_without_followup(chat, client, monkeypatch):
    class Suppressed(tms.Simulation):
        def shipment(self, awb):
            return {"status": "NDR", "opted_out": True}

        def write(self, *args):
            raise AssertionError("Unexpected write")

    monkeypatch.setattr(tms, "get_carrier", lambda _: Suppressed())
    h, path, _, send = chat
    send("return parcel")
    before = client.get(path, headers=h).json()
    send("yes")
    result = client.get(path, headers=h).json()
    assert (
        result["state"] == "opted_out" and result["actions"][0]["status"] == "cancelled"
    )
    assert not any(
        m["role"] != "customer" for m in result["messages"][len(before["messages"]) :]
    )
    assert client.post(path + "/link", headers=h).status_code == 409
