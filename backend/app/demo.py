"""Seed a scoped sandbox from fictional events, without pilot PII."""

from .db import Case, Action, Brand, Message, Ticket, now, uid
from . import config as cfg
from .copybook import say
from .tms import days


def seed(s, tenant):
    names = [
        "The Souled Store",
        "Mamaearth",
        "boAt",
        "Snitch",
        "Plum",
        "Wakefit",
        "Bewakoof",
        "Sugar Cosmetics",
    ]
    cities = [
        "Bengaluru",
        "Mumbai",
        "New Delhi",
        "Chennai",
        "Hyderabad",
        "Pune",
        "Lucknow",
        "Jaipur",
    ]
    reasons = [
        "CUSTOMER_NOT_REACHABLE",
        "ADDRESS_ISSUE",
        "COD_NOT_READY",
        "FUTURE_DELIVERY_REQUESTED",
        "CUSTOMER_REFUSED",
    ]
    brands = [Brand(id=uid(), name=n, tenant=tenant) for n in names]
    s.add_all(brands)
    s.flush()
    events = []
    for i in range(48):
        b = brands[i % 8]
        failed = now() - 60 * (3 + 8 * i if i < 12 else 120 + (i - 12) * 250)
        state = (
            (
                "waiting",
                "human",
                "waiting",
                "waiting",
                "waiting",
                "waiting",
                "human",
                "waiting",
                "waiting",
                "waiting",
                "waiting",
                "human",
            )[i]
            if i < 12
            else "resolved"
        )
        kind = (
            ""
            if i < 12
            else [
                "reattempt",
                "address",
                "reattempt",
                "rto",
                "reattempt",
                "address",
                "payment-mode",
            ][i % 7]
        )
        if kind == "payment-mode":
            state = "payment_pending"
        c = Case(
            id=uid(),
            tenant=tenant,
            brand=b.id,
            event=f"DEMO-{i + 1}",
            awb=f"DL{7842913601 - i * 3917}",
            reason=reasons[i % 5],
            city=cities[(i * 3) % 8],
            amount=499 + (i * 247) % 3600,
            mode="PREPAID_PENDING" if kind == "payment-mode" else "COD",
            attempt=1 + int(i % 6 == 1),
            failed=failed,
            created=failed + 28,
            updated=failed + 50,
            lang=["en", "en", "hinglish", "ta", "hi", "en", "hi", "en"][i % 8]
            if i < 12
            else "en",
            state=state,
            outcome=kind,
            responded=bool(kind) or state == "human",
        )
        s.add(c)

        def post(role, text, offset):
            events.append(
                Message(
                    case_id=c.id, role=role, body=cfg.seal(text), at=failed + offset
                )
            )

        post("assistant", say(c, c.reason, brand=b.name), 28)
        if state == "human":
            post(
                "customer",
                "Please connect me to support." if c.lang == "en" else "सहायता चाहिए",
                41,
            )
            post("assistant", say(c, "handoff"), 50)
            c.summary = "Customer requested support"
            events.append(Ticket(case_id=c.id, reason=c.summary, at=failed + 50))
        if kind:
            value = {
                "reattempt": days()[1] + " · morning",
                "address": "12 Example Road, Test School, " + c.city + ", 560038",
                "rto": "",
                "payment-mode": str(c.amount),
            }[kind]
            post(
                "customer",
                {
                    "reattempt": "Please reschedule for " + value,
                    "address": "Correct my address to " + value,
                    "payment-mode": "Can I pay online?",
                    "rto": "I no longer need this order.",
                }[kind],
                60,
            )
            post("assistant", say(c, kind, value=value), 63)
            post("customer", "Yes, confirm", 120 + i * 17)
            c.updated = failed + 130 + i * 17
            if state == "resolved":
                c.resolved = c.updated
            post("assistant", say(c, "done_" + kind, value=value), c.updated - failed)
            events.append(
                Action(
                    case_id=c.id,
                    kind=kind,
                    at=c.updated,
                    nonce=uid(),
                    payload="",
                    status="verified",
                    evidence="Simulated · " + kind,
                )
            )
            c.summary = "Simulated · " + kind
    s.flush()
    s.add_all(events)
