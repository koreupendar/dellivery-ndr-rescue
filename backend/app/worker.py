"""Leased, retryable jobs. A carrier call runs outside the state transaction."""

import logging, random, time, threading
from sqlalchemy import select, update, delete
from . import config as cfg, tms
from .db import (
    Session,
    Tenant,
    Case,
    Message,
    Brand,
    Meta,
    Job,
    Action,
    Signal,
    lock,
    enqueue,
    note,
    audit,
    now,
)
from .engine import suppress_contact, transfer, ingest, confirm, TERMINAL, ACTIONS
from .copybook import say, display

log = logging.getLogger("rescue")


def claim(action=None):
    with Session.begin() as s:
        q = select(Job).where(
            Job.due <= now(),
            (Job.state == "queued") | ((Job.state == "running") & (Job.lease < now())),
        )
        if action:
            q = q.where(Job.target == action, Job.kind == "dispatch")
        j = s.scalar(
            q.order_by((Job.kind == "dispatch").desc(), Job.due)
            .limit(1)
            .with_for_update(skip_locked=True)
        )
        if not j:
            return
        changed = s.execute(
            update(Job)
            .where(Job.id == j.id, Job.tries == j.tries)
            .values(state="running", tries=j.tries + 1, lease=now() + 120)
            .execution_options(synchronize_session=False)
        )
        if changed.rowcount:
            return j.id, j.kind, j.target, j.tries + 1


def dispatch(target):
    with Session.begin() as s:
        a = s.get(Action, target)
        if not a or a.status in {"verified", "cancelled", "failed"}:
            return
        c = lock(s, Case, a.case_id)
        if c.stopped and a.kind != "opt-out" and a.status == "queued":
            a.status = "cancelled"
            return
        retry = a.status in ("sending", "uncertain")
        a.status = "sending"
        audit(s, c, "Checking carrier · " + a.kind)
        carrier = tms.get_carrier(s.get(Tenant, c.tenant))
        payload = cfg.unseal(a.payload)
    mock = isinstance(carrier, tms.Simulation)
    v = carrier.shipment(c.awb)
    ok = tms.evidence(a.kind, payload, v)
    if v.get("opted_out") is True and a.kind != "opt-out":
        # Carrier already suppressed contact. Do not create another opt-out write.
        with Session.begin() as s:
            c = lock(s, Case, a.case_id)
            a = lock(s, Action, target)
            suppress_contact(s, c)
            c.outcome = "opt-out"
            c.resolved = now()
            c.summary = "Carrier opt-out verified · Contact stopped"
            a.status = "verified" if ok else "cancelled"
            a.evidence = "Carrier opt-out · " + (
                "Action already applied" if ok else "Change blocked"
            )
            audit(s, c, c.summary)
        return
    if not ok:
        if v.get("opted_out") or (c.stopped and a.kind != "opt-out"):
            raise tms.Failure(409)
        if a.kind != "opt-out" and v.get("status") != "NDR":
            raise tms.Failure(409)
        if a.kind == "reattempt" and payload["date"] not in tms.days():
            raise tms.Failure(422)
        if a.kind == "payment-mode" and (
            v.get("payment_mode") != "COD"
            or (not mock and v.get("cod_amount") != c.amount)
        ):
            raise tms.Failure(409)
        if a.kind == "address" and not carrier.serves(payload["pincode"]):
            raise tms.Failure(422)
        with Session() as s:
            if s.get(Case, c.id).stopped and a.kind != "opt-out":
                raise tms.Failure(409)
        try:
            result = carrier.write(c.awb, a.kind, payload, a.id)
        except tms.Failure as e:
            if not e.retryable or e.code == 429:
                raise
            result = {}
        v = result if mock else carrier.shipment(c.awb)
        if not tms.evidence(a.kind, payload, v):
            raise tms.Failure(503)
    with Session.begin() as s:
        c = lock(s, Case, c.id)
        a = lock(s, Action, target)
        if a.status == "verified":
            return
        a.status = "verified"
        a.evidence = (
            ("Simulated" if mock else "TMS read-back")
            + " · "
            + str(v.get("status"))
            + (" · reconciled" if retry or ok else "")
        )
        audit(s, c, a.evidence + " · " + a.kind)
        if c.stopped and a.kind != "opt-out":
            return
        c.outcome = a.kind
        c.summary = a.evidence + " · " + a.kind
        if a.kind == "opt-out":
            c.state = "opted_out"
            c.resolved = now()
            return
        c.state = "payment_pending" if a.kind == "payment-mode" else "resolved"
        c.mode = v.get("payment_mode", c.mode)
        c.resolved = now() if c.state == "resolved" else 0
        if a.kind == "address":
            c.city = payload["city"]
        note(s, c, say(c, "done_" + a.kind, value=display(c, payload)))
        if a.kind == "address" and c.pending:
            next_slot = cfg.unseal(c.pending).get("followup")
            c.pending = ""
            if (
                next_slot
                and next_slot.get("date") in tms.days()
                and next_slot.get("slot") in tms.SLOTS
                and "reattempt"
                in s.get(Brand, c.brand).settings.get("actions", ACTIONS)
            ):
                c.resolved = 0
                confirm(s, c, "reattempt", dict(next_slot, note="Customer confirmed"))


def process(jid, kind, target, attempt):
    repeat = None
    if kind == "dispatch":
        dispatch(target)
    if kind == "register":
        tms.Carrier(cfg.KEY).register(
            cfg.CALLBACK + "/api/webhook?token=" + cfg.hint_token()
        )
    if kind in {"poll", "hint"}:
        with Session() as s:
            page = s.get(Meta, "page").value if kind == "poll" else 1
        carrier = tms.Carrier(cfg.KEY)
        v = carrier.feed(page) if kind == "poll" else {"data": [carrier.lookup(target)]}
        with Session.begin() as s:
            known = set(
                s.scalars(
                    select(Case.event).where(
                        Case.tenant == cfg.TENANT,
                        Case.event.in_([row["ndr_id"] for row in v["data"]]),
                    )
                )
            )
            for row in v["data"]:
                if row["ndr_id"] not in known:
                    ingest(s, cfg.TENANT, row)
            if kind == "poll":
                s.get(Meta, "page").value = v["next_page"] or 1
                repeat = 4 if v["next_page"] else int(cfg.get("POLL_SECONDS", "240"))
    if kind in ("remind", "handoff"):
        with Session.begin() as s:
            c = lock(s, Case, target)
            if c and c.state == "waiting" and not c.responded and not c.stopped:
                if kind == "remind" and not c.reminded:
                    note(s, c, say(c, "remind"))
                    c.reminded = True
                    audit(s, c, "One reminder")
                    enqueue(
                        s, "handoff", c.id, int(cfg.get("HANDOFF_MINUTES", "30")) * 60
                    )
                elif kind == "handoff" and c.reminded:
                    transfer(s, c, "No reply after reminder", notify=False)
    with Session.begin() as s:
        j = lock(s, Job, jid)
        if j and j.tries == attempt:
            j.state = "done" if repeat is None else "queued"
            if repeat is not None:
                j.due = now() + repeat
                j.tries = 0
                j.error = ""


def run_one(action=None):
    entry = claim(action)
    if not entry:
        return False
    jid, kind, target, attempt = entry
    try:
        process(*entry)
    except Exception as ex:
        code = ex.code if isinstance(ex, tms.Failure) else 503
        log.warning('{"job":"%s","code":%s,"error":"%s"}', jid, code, type(ex).__name__)
        with Session.begin() as s:
            j = lock(s, Job, jid)
            if j.tries != attempt:
                return True
            terminal = (attempt >= 5 or code < 500 and code != 429) and kind != "poll"
            j.state = "dead" if terminal else "queued"
            j.error = str(code) if isinstance(ex, tms.Failure) else type(ex).__name__
            j.due = now() + max(
                getattr(ex, "delay", 0),
                min(300, 2 ** min(attempt, 9)) + random.randint(0, 3),
            )
            if kind == "dispatch":
                a = s.get(Action, target)
                c = lock(s, Case, a.case_id)
                if a.status == "verified":
                    j.state = "done"
                    return True
                a.status = "failed" if terminal else "uncertain"
                audit(s, c, "Carrier check " + j.error + " · " + a.status)
                if not c.stopped:
                    if terminal:
                        transfer(s, c, "Carrier action needs review")
                    else:
                        if c.state != "uncertain":
                            note(s, c, say(c, "check"))
                        c.state = "uncertain"
    return True


def run_action(aid):
    deadline = time.monotonic() + 25
    while time.monotonic() < deadline:
        run_one(aid)
        with Session() as s:
            if s.get(Action, aid).status == "verified":
                return True
            j = s.scalar(select(Job).filter_by(kind="dispatch", target=aid))
            delay = j.due - now()
            if j.state == "running":
                delay = 0.4
            elif j.state != "queued" or delay > 7:
                break
        time.sleep(max(0, delay) + 0.1)
    return False


def cleanup(s):
    for bucket in s.scalars(
        select(Meta)
        .where(Meta.id.startswith("http:"))
        .with_for_update(skip_locked=True)
    ):
        if not bucket.value or bucket.value[-1] < now() - 3600:
            s.delete(bucket)
    for marker in s.scalars(select(Meta).where(Meta.id.startswith("logout:"))):
        if marker.value < now():
            s.delete(marker)
    s.execute(delete(Signal).where(Signal.at < now() - 3600))
    for tenant in s.scalars(
        select(Tenant).where(Tenant.expires > 0, Tenant.expires < now())
    ):
        ids = select(Case.id).where(Case.tenant == tenant.id)
        s.execute(
            delete(Job).where(
                (Job.target.in_(ids))
                | (Job.target.in_(select(Action.id).where(Action.case_id.in_(ids))))
            )
        )
        s.execute(delete(Case).where(Case.tenant == tenant.id))
        s.execute(delete(Brand).where(Brand.tenant == tenant.id))
        s.delete(tenant)
    ids = select(Case.id).where(
        Case.state.in_(TERMINAL),
        Case.updated < now() - int(cfg.get("RETENTION_DAYS", "30")) * 86400,
    )
    s.execute(
        update(Case).where(Case.id.in_(ids), Case.pending != "").values(pending="")
    )
    s.execute(delete(Message).where(Message.case_id.in_(ids)))
    s.execute(
        update(Action)
        .where(Action.case_id.in_(ids), Action.status.in_(["verified", "failed"]))
        .values(payload="")
    )


def heartbeat(s):
    stamp = now()
    last = lock(s, Meta, "worker")
    if last is None:
        s.add(Meta(id="worker", value=stamp))
        return
    if stamp - last.value >= 150:
        record = s.get(Meta, "worker_gaps")
        previous = record.value if record else []
        gaps = [gap for gap in previous if gap[1] >= stamp - 7 * 86400]
        s.merge(Meta(id="worker_gaps", value=(gaps + [[last.value, stamp]])[-500:]))
        log.warning("Worker heartbeat resumed after %s seconds", stamp - last.value)
    last.value = max(stamp, last.value)


def loop(stop):
    tick = 0
    while not stop.is_set():
        try:
            if tick % 10 == 0:
                with Session.begin() as s:
                    heartbeat(s)
                    if tick % 1800 == 0:
                        cleanup(s)
            tick += 1
            if run_one():
                continue
        except Exception as exc:
            log.error("Worker unavailable %s", type(exc).__name__)
        stop.wait(float(cfg.get("WORKER_INTERVAL", "2")))


if __name__ == "__main__":
    loop(threading.Event())
