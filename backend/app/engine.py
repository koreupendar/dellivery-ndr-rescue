"""Shared customer and evaluator workflow. No network writes in this transaction."""

from datetime import datetime
import re
from sqlalchemy import select, update
from . import config as cfg, tms, language as nlp
from .db import (
    Action,
    Brand,
    Case,
    Job,
    Message,
    Ticket,
    Tenant,
    audit,
    note,
    now,
    uid,
    enqueue,
)
from .copybook import say, display, LANG

ACTIONS = ("reattempt", "address", "payment-mode", "rto")
BUSY = ("pending", "uncertain")
TERMINAL = ("resolved", "closed", "opted_out", "payment_pending")


def ingest(s, tenant, row, delayed=True):
    c = s.scalar(select(Case).filter_by(tenant=tenant, event=row["ndr_id"]))
    if c:
        return c
    b = s.scalar(select(Brand).filter_by(tenant=tenant, name=row["brand"]))
    if b is None:
        b = Brand(name=row["brand"], tenant=tenant, settings={})
        s.add(b)
        s.flush()
    lang = (row["customer"].get("preferred_language") or "en").lower()
    langs = b.settings.get("languages", LANG)
    lang = lang if lang in langs else langs[0]
    c = Case(
        tenant=tenant,
        brand=b.id,
        awb=tms.safe_id(row["awb"]),
        event=row["ndr_id"],
        reason=row["reason_code"],
        city=row["address"]["city"],
        amount=int(row.get("cod_amount") or 0),
        mode=row["payment_mode"],
        failed=int(datetime.fromisoformat(row["attempted_at"]).timestamp()),
        attempt=int(row["attempt_no"]),
        lang=lang,
    )
    s.add(c)
    s.flush()
    if row.get("opted_out") or s.scalar(
        select(Case.id).where(
            Case.tenant == tenant, Case.awb == c.awb, Case.stopped.is_(True)
        )
    ):
        c.stopped = True
        c.state = "opted_out"
        c.outcome = "opt-out"
    elif row.get("status", "NDR") != "NDR":
        c.state = "closed"
    else:
        greeting = b.settings.get("greeting", "")
        if not greeting and b.settings.get("tone") == "Formal":
            greeting = {
                "en": "Hello.",
                "hi": "नमस्कार।",
                "hinglish": "Namaste.",
                "ta": "வணக்கம்.",
            }[lang]
        note(
            s,
            c,
            (
                greeting
                + " "
                + say(c, c.reason, brand=b.settings.get("name") or b.name)
            ).strip(),
        )
        if delayed:
            enqueue(s, "remind", c.id, int(cfg.get("REMINDER_MINUTES", "30")) * 60)
    audit(s, c, "NDR received · " + c.reason)
    return c


def transfer(s, c, why, actor="", notify=True):
    ticket = s.get(Ticket, c.id)
    if ticket is None:
        ticket = Ticket(case_id=c.id, reason=why)
        s.add(ticket)
    ticket.active = True
    ticket.owner = actor
    ticket.reason = why
    c.state = "human"
    c.pending = ""
    c.summary = why
    audit(s, c, why, actor or "system")
    if notify:
        note(s, c, say(c, "handoff"))


def queue(s, c, proposal):
    a = Action(
        id=uid(),
        case_id=c.id,
        kind=proposal["kind"],
        nonce=proposal["nonce"],
        payload=cfg.seal(proposal["data"]),
    )
    s.add(a)
    enqueue(s, "dispatch", a.id)
    c.pending = (
        cfg.seal({"followup": proposal["followup"]})
        if proposal.get("followup") and a.kind == "address"
        else ""
    )
    if not c.stopped:
        c.state = "pending"
    c.summary = "Requested " + a.kind
    audit(s, c, "Queued " + a.kind)
    return a.id


def suppress_contact(s, c):
    c.stopped = True
    c.state = "opted_out"
    c.pending = ""
    s.execute(
        update(Job)
        .where(Job.target == c.id, Job.state == "queued")
        .values(state="cancelled")
    )
    for a in s.scalars(select(Action).filter_by(case_id=c.id, status="queued")):
        a.status = "cancelled"
    if ticket := s.get(Ticket, c.id):
        ticket.active = False


def stop_case(s, c):
    suppress_contact(s, c)
    return queue(s, c, dict(kind="opt-out", nonce=uid(), data={}))


def valid_address(data):
    return (
        all(
            2 <= len(data.get(k, "").strip()) <= 150
            for k in ["line1", "landmark", "city"]
        )
        and bool(
            re.search(r"\d", data["line1"])
            and re.search(r"[^\W\d_]{2,}", data["line1"])
        )
        and not any(nlp.sensitive(str(v)) for v in data.values())
    )


def confirm(s, c, kind, params):
    c.state = "confirmation"
    c.pending = cfg.seal(dict(kind=kind, data=params, nonce=uid(), expires=now() + 900))
    note(s, c, say(c, kind, value=display(c, params)))
    audit(s, c, "Confirmation requested · " + kind)


def turn(
    s, c, text, request, choice="", fields=None, nonce="", lang="", evaluation=False
):
    if c.stopped or s.scalar(
        select(Message.id).filter_by(case_id=c.id, request=request)
    ):
        return
    b = s.get(Brand, c.brand)
    allowed = b.settings.get("actions", ACTIONS)
    langs = b.settings.get("languages", LANG)
    if nlp.stop(text):
        c.responded = True
        return stop_case(s, c)
    if c.state in TERMINAL:
        if (
            c.outcome == "address"
            and (
                choice == "reattempt"
                or (not choice and nlp.intent(text) == "reattempt")
            )
            and "reattempt" in allowed
        ):
            c.state = "waiting"
            c.resolved = 0
        else:
            return
    if not choice and (switch := nlp.requested_language(text)):
        choice, lang = "language", switch
    if choice == "language":
        if lang in langs and c.state not in BUSY + ("human",):
            c.lang = lang
            p = cfg.unseal(c.pending)
            if c.state == "confirmation":
                note(s, c, say(c, p["kind"], value=display(c, p["data"])))
            else:
                key = {"date": "date", "slot": "slot", "address": "address_form"}.get(
                    c.state, "wait"
                )
                note(s, c, say(c, key))
            audit(s, c, "Language · " + lang)
        return
    if c.state in BUSY:
        return
    t = nlp.normal(text)
    language = c.lang if choice else nlp.detect(t, c.lang)
    if language in langs:
        c.lang = language
    c.responded = True
    s.execute(
        update(Job)
        .where(Job.target == c.id, Job.state == "queued")
        .values(state="cancelled")
    )
    note(
        s,
        c,
        say(c, "redacted") if nlp.sensitive(t) else text,
        "customer",
        request,
    )
    audit(s, c, "Reply received", "customer")
    if c.state == "human":
        return
    p = cfg.unseal(c.pending)
    kind = choice or nlp.intent(t)
    if nlp.sensitive(t) or nlp.promise(t):
        kind = nlp.intent(t)
    if re.search(r"angry|frustrated|fed up|worst|unacceptable|गुस्सा|नाराज़|கோபம்", t):
        c.sentiment = "Frustrated"
    if kind == "unclear" and c.state in ("date", "slot", "address"):
        kind = p.get("kind", "unclear")
    c.advice = None
    if kind == "unclear":
        from .ai import advise

        kind = (
            advise(s, c, t)
            if not c.tenant.startswith("demo-") or cfg.MODE == "test"
            else "unclear"
        )
    if kind == "not_ordered":
        kind = "rto"
        fields = {"reason": "Not ordered"}
    c.summary = "Customer intent · " + kind

    if c.advice:
        audit(
            s,
            c,
            f"AI suggestion · {kind} · {c.sentiment} · {round(c.advice.confidence * 100)}% model confidence",
        )
        c.summary = "AI suggestion · " + kind

    def answer(key, state="waiting", draft=None):
        c.state = state
        c.pending = cfg.seal(draft) if draft else ""
        intro = (
            say(c, "empathy") + " "
            if c.advice and c.advice.sentiment == "Frustrated"
            else ""
        )
        note(s, c, intro + say(c, key))

    def unclear(key="redirect"):
        c.unclear += 1
        c.sentiment = "Confused"
        if c.unclear >= b.settings.get("handoff", 2):
            return transfer(s, c, "Needs clarification")
        answer(key)

    if kind == "human":
        return transfer(s, c, "Customer requested support")
    if kind == "confirm":
        if (
            c.state != "confirmation"
            or (not evaluation and nonce != p.get("nonce"))
            or p.get("expires", 0) < now()
            or p.get("kind") not in allowed
        ):
            return answer("cancel")
        if p["kind"] == "reattempt" and p["data"]["date"] not in tms.days():
            return answer("date", "date", {"kind": "reattempt"})
        if p["kind"] == "payment-mode" and (c.mode != "COD" or c.amount <= 0):
            return answer("payment_unavailable")
        return queue(s, c, p)
    if kind == "cancel":
        return answer("cancel")
    if kind == "close_politely":
        c.sentiment = "Frustrated"
        c.outcome = kind
        return answer(kind, "closed")
    if kind == "multi":
        schedule = nlp.parse_date(t)
        slot = nlp.parse_slot(t)
        if (
            "address" in allowed
            and "reattempt" in allowed
            and schedule in tms.days()
            and slot in tms.SLOTS
            and re.search("address|पता|முகவரி", t)
            and not re.search(
                "cancel|return|refuse|reject|wapas|वापस|திருப்பி|pay|upi|online|prepaid|ऑनलाइन|ஆன்லைனில்|not|don't|nahi|नहीं|வேண்டாம்",
                t,
            )
        ):
            return answer(
                "address_first",
                "address",
                dict(kind="address", data={}, followup=dict(date=schedule, slot=slot)),
            )
        return unclear("multi")
    if kind in ("unsafe", "no_promise", "redirect"):
        return answer(kind)
    if kind == "info":
        # Keep the reason and payment label in the requested language.
        c.state = "waiting"
        c.pending = ""
        mode = say(c, c.mode) if c.mode in {"COD", "PREPAID", "PREPAID_PENDING"} else ""
        note(
            s,
            c,
            " · ".join(
                filter(
                    None,
                    [
                        c.awb,
                        mode,
                        say(c, c.reason, brand=b.settings.get("name") or b.name),
                    ],
                )
            ),
        )
        return
    if kind not in ACTIONS:
        return unclear()
    if kind not in allowed:
        return transfer(s, c, "Action unavailable for brand")
    data = (
        p.get("data", {})
        if p.get("kind") == kind
        and c.state in ("address", "date", "slot", "confirmation")
        else {}
    )
    if kind == "reattempt":
        day = nlp.parse_date(t) or data.get("date")
        slot = nlp.parse_slot(t) or data.get("slot")
        d = {"kind": kind, "data": {}}
        if slot in tms.SLOTS:
            d["data"]["slot"] = slot
        if day not in tms.days() or re.search(
            r"(tomorrow|today|kal|आज|कल) (or|या) ", t
        ):
            return answer("date", "date", d)
        if slot not in tms.SLOTS:
            return answer("slot", "slot", {"kind": kind, "data": {"date": day}})
        return confirm(
            s, c, kind, {"date": day, "slot": slot, "note": "Customer confirmed"}
        )
    if kind == "address":
        followup = p.get("followup") if p.get("kind") == "address" else None
        data = (
            {
                k: fields.get(k, "").strip()
                for k in ["line1", "landmark", "city", "pincode"]
            }
            if fields
            else nlp.address(text, data, c.city)
        )
        draft = {"kind": kind, "data": data, "followup": followup}
        if not valid_address(data):
            return answer("address_form", "address", draft)
        try:
            valid = tms.get_carrier(s.get(Tenant, c.tenant)).serves(
                data.get("pincode", "")
            )
        except tms.Failure:
            return transfer(s, c, "Serviceability check unavailable")
        if not valid:
            c.unclear += 1
            if c.unclear >= 3:
                return transfer(s, c, "Address needs review")
            return answer("pin", "address", draft)
        confirm(s, c, kind, data)
        if followup:
            c.pending = cfg.seal(dict(cfg.unseal(c.pending), followup=followup))
        return
    if kind == "payment-mode":
        if c.mode != "COD" or c.amount <= 0:
            return answer("payment_unavailable")
        return confirm(s, c, kind, {"mode": "prepaid"})
    reason = (fields or {}).get("reason", "Customer declined")
    if reason not in (
        "Not ordered",
        "No longer needed",
        "Delivery delay",
        "Payment issue",
        "Other",
    ):
        reason = "Customer declined"
    return confirm(s, c, kind, {"reason": reason})
