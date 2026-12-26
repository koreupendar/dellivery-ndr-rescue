import base64, struct, hashlib
import hmac, logging, threading, re, json
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from typing import Literal
from starlette.concurrency import run_in_threadpool
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.gzip import GZipMiddleware
from pydantic import BaseModel, Field, ConfigDict, model_validator
from sqlalchemy import select, func, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm.exc import StaleDataError
from . import config as cfg, worker, engine, auth, tms, language, demo
from .db import (
    Session,
    Base,
    engine as sql,
    sqlite,
    now,
    uid,
    Case,
    Action,
    Message,
    Tenant,
    Ticket,
    Meta,
    Audit,
    Brand,
    Usage,
    Job,
    lock,
    enqueue,
    audit,
    note,
)
from .copybook import say


def initialize():
    if sqlite:
        Base.metadata.create_all(sql)
    with Session.begin() as s:
        if not s.get(Tenant, cfg.TENANT):
            s.add(Tenant(id=cfg.TENANT))
            s.flush()
            if cfg.DEMO:
                demo.seed(s, cfg.TENANT)
        for name, value in [("page", 1), ("budget", 0)]:
            if not s.get(Meta, name):
                s.add(Meta(id=name, value=value))
        if cfg.MODE in ("sandbox", "production") and not s.scalar(
            select(Job.id).filter_by(kind="poll")
        ):
            enqueue(s, "poll", cfg.TENANT)
        if cfg.MODE == "sandbox" and cfg.CALLBACK.startswith("https://") and cfg.HOOK:
            if not s.scalar(
                select(Job.id).filter_by(kind="register", target=cfg.TENANT)
            ):
                enqueue(s, "register", cfg.TENANT)


@asynccontextmanager
async def lifespan(app):
    initialize()
    stop = threading.Event()
    if cfg.get("SENTRY_DSN"):
        import sentry_sdk

        sentry_sdk.init(
            dsn=cfg.get("SENTRY_DSN"),
            send_default_pii=False,
            before_send=lambda event, hint: {
                "event_id": event["event_id"],
                "message": "Backend exception",
                "level": "error",
            },
            traces_sample_rate=0,
        )
    if cfg.MODE != "test" and cfg.get("WORKER", "true") == "true":
        t = threading.Thread(target=worker.loop, args=(stop,), daemon=True)
        t.start()
    yield
    stop.set()


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[cfg.ORIGIN]
    + (["http://localhost:5173", "http://127.0.0.1:4173"] if cfg.DEMO else []),
    allow_methods=["GET", "POST", "PUT"],
    allow_headers=["Authorization", "Content-Type", "X-Webhook-Token"],
)
# Compress large queue responses, leaving small token and chat responses alone.
app.add_middleware(GZipMiddleware, minimum_size=4096, compresslevel=4)
hits = defaultdict(deque)
log = logging.getLogger("uvicorn.error")


def shared_limit(ip, group, limit):
    """Serialize a sliding window across replicas without persisting IP addresses."""
    from sqlalchemy.dialects.postgresql import insert

    key = (
        "http:"
        + hmac.digest(cfg.SECRET.encode(), (group + "|" + ip).encode(), "sha256").hex()
    )
    with Session.begin() as s:
        s.execute(insert(Meta).values(id=key, value=[]).on_conflict_do_nothing())
        row = lock(s, Meta, key)
        stamp = now()
        recent = [ts for ts in row.value if ts > stamp - 60]
        if len(recent) >= limit:
            return False
        row.value = recent + [stamp]
        return True


@app.middleware("http")
async def protect(r: Request, next_handler):
    rid = uid()
    endpoint = r.url.path
    if cfg.DEMO and r.url.hostname not in ("localhost", "127.0.0.1", "testserver"):
        return JSONResponse({}, 403)
    if r.method in ("POST", "PUT"):
        size = r.headers.get("content-length", "0")
        if (
            not size.isdecimal()
            or int(size) > 16384
            or r.headers.get("transfer-encoding")
        ):
            return JSONResponse({"detail": "Invalid body size"}, 413)
        if len(await r.body()) > 16384:
            return JSONResponse({}, 413)
    ip = r.client.host if r.client else "unknown"
    if not sqlite:
        ip = r.headers.get("x-forwarded-for", ip).split(",")[-1].strip()
    if endpoint != "/health" and r.method != "OPTIONS":
        key = (ip, endpoint if endpoint in ("/api/session", "/api/demo") else "api")
        limit = 8 if key[1] != "api" else 200
        if not sqlite:
            try:
                if not await run_in_threadpool(shared_limit, ip, key[1], limit):
                    return JSONResponse(
                        {"detail": "Please wait before retrying"},
                        429,
                        headers={"Retry-After": "60"},
                    )
            except Exception:
                return JSONResponse({"detail": "Service temporarily unavailable"}, 503)
        window = hits[key] if sqlite else deque()
        while window and window[0] < now() - 60:
            window.popleft()
        if len(window) >= limit:
            return JSONResponse({"detail": "Please wait before retrying"}, 429)
        window.append(now())
    try:
        resp = await next_handler(r)
    except Exception as exc:
        log.error(json.dumps({"id": rid, "error": type(exc).__name__}))
        resp = JSONResponse({"detail": "Service temporarily unavailable"}, 503)
    resp.headers.update(
        {
            "X-Request-ID": rid,
            "Cache-Control": "no-store",
            "Referrer-Policy": "no-referrer",
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "Strict-Transport-Security": "max-age=31536000",
        }
    )
    if r.method == "POST" or resp.status_code >= 400:
        log.info(json.dumps({"id": rid, "status": resp.status_code}))
    return resp


@app.exception_handler(RequestValidationError)
async def invalid(r, e):
    return JSONResponse({"detail": "Check the submitted fields"}, 422)


@app.exception_handler(StaleDataError)
@app.exception_handler(IntegrityError)
async def conflict(r, e):
    return JSONResponse({"detail": "Conversation changed. Refresh and retry."}, 409)


@app.exception_handler(tms.Failure)
async def unavailable(r, e):
    return JSONResponse(
        {"detail": "Carrier unavailable or shipment invalid"},
        e.code if e.code in [401, 404, 422, 429] else 503,
    )


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Login(Strict):
    code: str = Field(min_length=1, max_length=128)


class Input(Strict):
    text: str = Field(min_length=1, max_length=750)


class Reply(Input):
    request_id: str = Field(pattern=r"^[a-zA-Z0-9-]{8,64}$")
    version: int
    nonce: str = ""
    choice: Literal[
        "",
        "language",
        "address",
        "reattempt",
        "payment-mode",
        "rto",
        "human",
        "cancel",
        "confirm",
    ] = ""
    fields: dict[str, str] | None = None
    lang: str = ""


class Control(Strict):
    action: Literal[
        "take",
        "release",
        "message",
        "resolve",
        "request_return",
        "propose",
        "submit_approved",
    ]
    kind: Literal["", "reattempt", "address", "payment-mode", "rto"] = ""
    fields: dict[str, str] = Field(default_factory=dict)
    customer_approved: bool = Field(default=False, strict=True)
    text: str = Field(default="", max_length=600)
    version: int


class Eval(Strict):
    awb: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,100}$")
    tms_api_key: str = Field(pattern=r"^[!-~]{6,512}$")


class Options(Strict):
    name: str = Field(min_length=1, max_length=45)
    color: str = Field(pattern=r"^#[a-fA-F0-9]{6}$")
    logo: str = Field(max_length=3, default="")
    image: str = Field(default="", max_length=11000)
    tone: Literal["Friendly", "Formal"] = "Friendly"
    greeting: str = Field(max_length=65, default="")
    actions: list[Literal["address", "reattempt", "payment-mode", "rto"]] = Field(
        min_length=1, max_length=4
    )
    languages: list[Literal["en", "hi", "hinglish", "ta"]] = Field(
        min_length=1, max_length=4
    )
    handoff: int = Field(ge=1, le=3)

    @model_validator(mode="after")
    def safety(self):
        if self.image:
            if not self.image.startswith("data:image/png;base64,"):
                raise ValueError("Expected PNG")
            raw = base64.b64decode(self.image.split(",", 1)[1], validate=True)
            if (
                raw[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
                or len(raw) < 45
                or struct.unpack(">II", raw[16:24]) != (40, 40)
                or not raw.endswith(bytes.fromhex("0000000049454e44ae426082"))
            ):
                raise ValueError("Invalid icon")
        for t in (self.name, self.greeting, self.logo):
            if (
                not re.fullmatch(r"[\w\s!&.'-]*", t)
                or language.promise(t)
                or language.sensitive(t)
                or re.search("http|www|pay|otp|pin|free|confirm|return", t, re.I)
            ):
                raise ValueError("Unsafe copy")
        return self


user = Depends(auth.identity)


def only_staff(u):
    auth.require(u, "admin", "agent", "brand")


@app.get("/health")
def health():
    with Session() as s:
        w = s.get(Meta, "worker")
        return {
            "status": "ok",
            "database": s.scalar(text("SELECT 1")) == 1,
            "worker": bool(w and now() - w.value < 150),
            "demo": cfg.DEMO,
        }


@app.post("/api/demo")
def start():
    tenant = cfg.TENANT
    if not cfg.DEMO:
        with Session.begin() as s:
            if (
                s.scalar(
                    select(func.count(Tenant.id)).where(Tenant.id.startswith("demo-"))
                )
                > 60
            ):
                raise HTTPException(429, "Demo capacity reached")
            tenant = "demo-" + uid()
            s.add(Tenant(id=tenant, expires=now() + 7200))
            s.flush()
            demo.seed(s, tenant)
    return {"token": auth.issue("admin", tenant, ttl=7100)}


@app.post("/api/demo/inference")
def preview_inference(u=user):
    """One fixed synthetic prompt. No user-supplied prompt or case mutation."""
    from types import SimpleNamespace
    from .ai import advise

    auth.require(u, "admin")
    if not u["tenant"].startswith("demo-") or cfg.MODE == "production":
        raise HTTPException(403, "Demo only")
    with Session.begin() as s:
        cid = s.scalar(
            select(Case.id).where(Case.tenant == u["tenant"]).order_by(Case.id)
        )
        if not cid:
            raise HTTPException(404)
        preview = SimpleNamespace(
            id=cid, state="waiting", lang="en", preview=True, sentiment="Neutral"
        )
        intent = advise(s, preview, "please bring parcel again")
        usage = getattr(preview, "inference", None)
        if not usage or not usage.success:
            return {"available": False}
        return dict(
            available=True,
            model=usage.model,
            intent=intent,
            sentiment=preview.sentiment,
            ms=usage.ms,
            tokens=usage.tokens,
        )


@app.post("/api/logout")
def logout(u=user):
    with Session.begin() as s:
        s.merge(Meta(id=u["revocation"], value=max(now() + 86400, u["exp"])))
    return {"signed_out": True}


@app.post("/api/session")
def login(body: Login):
    if cfg.MODE != "sandbox" or not hmac.compare_digest(
        body.code.encode(), cfg.get("JUDGE_CODE").encode()
    ):
        raise HTTPException(401, "Invalid access code")
    return {"token": auth.issue("agent", cfg.TENANT)}


def row(c, b, t):
    priority = "Normal"
    why = "First attempt"
    if c.state in ("human", "uncertain"):
        priority = "Urgent"
        why = "Desk attention needed"
    elif c.state not in engine.TERMINAL and c.sentiment == "Frustrated":
        priority = "High"
        why = "Frustration reported"
    elif c.state not in engine.TERMINAL and (c.attempt > 1 or now() - c.failed > 1800):
        priority = "High"
        why = "Repeat attempt" if c.attempt > 1 else "Over 30 minutes old"
    if c.state not in engine.TERMINAL:
        factors = []
        if c.state == "human":
            factors.append("Support requested")
        if c.state == "uncertain":
            factors.append("Carrier result unknown")
        if c.reminded and not c.responded:
            factors.append("No reply after reminder")
        if c.attempt > 1:
            factors.append("Repeated failure")
        if c.sentiment == "Frustrated":
            factors.append("Frustration reported")
        if now() - c.failed > 7200:
            factors.append("Over two hours old")
        if factors:
            why = " · ".join(factors)
            if len(factors) >= 3:
                priority = "Urgent"
            elif priority == "Normal":
                priority = "High"
    else:
        why = "Case closed"
    return dict(
        id=c.id,
        awb=c.awb,
        brand=b.settings.get("name") or b.name,
        brand_id=b.id,
        city=c.city,
        reason=c.reason,
        amount=c.amount,
        mode=c.mode,
        attempt=c.attempt,
        failed=c.failed,
        updated=c.updated,
        created=c.created,
        resolved=c.resolved,
        lang=c.lang,
        state=c.state,
        outcome=c.outcome,
        responded=c.responded,
        priority=priority,
        why=why,
        owner=t.owner[:8] if t and t.active else "",
        version=c.version,
    )


@app.get("/api/operations")
def operations(u=user):
    auth.require(u, "admin", "agent")
    with Session() as s:
        cutoff = now() - 7 * 86400
        by_agent = {}
        for actor, event, count in s.execute(
            select(Audit.actor, Audit.event, func.count())
            .join(Case)
            .where(
                Case.tenant == u["tenant"],
                Audit.at >= cutoff,
                Audit.event.in_(
                    ["Claimed by desk", "Staff reply", "Released to assistant"]
                ),
            )
            .group_by(Audit.actor, Audit.event)
        ):
            stats = by_agent.setdefault(
                actor[:8], dict(claims=0, replies=0, releases=0)
            )
            stats[
                {
                    "Claimed by desk": "claims",
                    "Staff reply": "replies",
                    "Released to assistant": "releases",
                }[event]
            ] = count
        issues = [
            dict(
                case_id=cid,
                awb=awb,
                kind=kind,
                status=status,
                tries=tries,
                error=error,
                due=due if status == "uncertain" else None,
            )
            for cid, awb, kind, status, tries, error, due in s.execute(
                select(
                    Case.id,
                    Case.awb,
                    Action.kind,
                    Action.status,
                    Job.tries,
                    Job.error,
                    Job.due,
                )
                .select_from(Case)
                .join(Action, Action.case_id == Case.id)
                .join(Job, (Job.kind == "dispatch") & (Job.target == Action.id))
                .where(
                    Case.tenant == u["tenant"],
                    Action.status.in_(["uncertain", "failed"]),
                )
                .order_by(Action.at.desc())
                .limit(50)
            )
        ]
        heartbeat = s.get(Meta, "worker")
        history = s.get(Meta, "worker_gaps") if u["tenant"] == cfg.TENANT else None
        gaps = [
            end - start
            for start, end in (history.value if history else [])
            if end >= cutoff
        ]
        return dict(
            agents=by_agent,
            heartbeat_at=heartbeat.value if heartbeat else None,
            gaps=len(gaps),
            longest_gap=max(gaps, default=0),
            issues=issues,
            worker=bool(heartbeat and now() - heartbeat.value < 150),
            at=now(),
        )


@app.get("/api/desk")
def desk(
    u=user,
    offset: int = 0,
    limit: int | None = None,
    known: str = "",
    compact: bool = False,
    snapshot: bool = False,
):
    only_staff(u)
    with Session() as s:
        q = (
            select(Case, Ticket)
            .outerjoin(Ticket, Ticket.case_id == Case.id)
            .where(Case.tenant == u["tenant"])
        )
        brands = select(Brand).filter_by(tenant=u["tenant"])
        if u["role"] == "brand":
            q = q.where(Case.brand == u["brand"])
            brands = brands.where(Brand.id == u["brand"])
        if offset < 0 or limit is not None and not 1 <= limit <= 500:
            raise HTTPException(422, "Invalid page")
        if snapshot and compact and limit == 500:
            limit = 2500
        # Read the revision and page from the same snapshot, including on a busy desk.
        if not sqlite and limit:
            s.execute(
                text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            )
        brand_rows = list(s.scalars(brands))
        by_brand = {b.id: b for b in brand_rows}
        revision = ""
        if limit:
            total, versions = s.execute(
                q.with_only_columns(func.count(Case.id), func.sum(Case.version))
            ).one()
            scope = [
                u["tenant"],
                u["role"],
                sorted((b.id, b.settings.get("name") or b.name) for b in brand_rows),
            ]
            tag = hashlib.sha256(json.dumps(scope).encode()).hexdigest()[:16]
            revision = f"{tag}-{total}-{versions or 0}"
        unchanged = bool(revision and known == revision and not offset)
        q = q.order_by(Case.updated.desc(), Case.id).offset(offset)
        if limit:
            q = q.limit(0 if unchanged else limit + 1)
        rows = [
            dict(
                row(c, by_brand[c.brand], t),
                sentiment=c.sentiment,
                escalation=t.reason if t and t.active else "",
                reminded=c.reminded,
            )
            for c, t in s.execute(q)
        ]
        more = limit is not None and len(rows) > limit
        if more:
            rows.pop()
        if limit and offset and compact:
            return dict(
                rows=rows,
                revision=revision,
                next_offset=offset + len(rows) if more else None,
            )
        failed = []
        if u["role"] == "admin":
            failed = [
                dict(id=j.id, kind=j.kind, error=j.error, tries=j.tries)
                for j in s.scalars(failed_jobs(u["tenant"]).limit(30))
            ]
        usage = (
            s.execute(
                select(
                    Usage.provider,
                    Usage.model,
                    func.count(),
                    func.sum(Usage.tokens),
                    func.sum(Usage.cost),
                    func.avg(Usage.ms),
                    func.count().filter(Usage.success.is_(False)),
                )
                .join(Case)
                .where(Case.tenant == u["tenant"])
                .group_by(Usage.provider, Usage.model)
            ).all()
            if u["role"] == "admin"
            else []
        )
        return dict(
            role=u["role"],
            tenant=u["tenant"],
            demo=cfg.DEMO or u["tenant"].startswith("demo-"),
            rows=rows,
            revision=revision,
            unchanged=unchanged,
            staff_session="session_id" in u,
            next_offset=offset + len(rows) if more else None,
            failed_jobs=failed,
            brands=[
                dict(id=b.id, name=b.name, settings=b.settings) for b in brand_rows
            ],
            usage=[list(r) for r in usage],
        )


def failed_jobs(tenant):
    ids = select(Case.id).where(Case.tenant == tenant)
    return (
        select(Job)
        .where(
            Job.state == "dead",
            ((Job.kind.in_(["remind", "handoff"])) & Job.target.in_(ids))
            | ((Job.kind == "register") & (Job.target == tenant)),
        )
        .order_by(Job.due.desc())
    )


@app.post("/api/jobs/{jid}/retry")
def retry_job(jid: str, u=user):
    auth.require(u, "admin")
    with Session.begin() as s:
        j = s.scalar(failed_jobs(u["tenant"]).where(Job.id == jid).with_for_update())
        if not j:
            raise HTTPException(404, "Job unavailable")
        j.state = "queued"
        j.tries = 0
        j.due = now()
        j.error = ""
        if j.kind != "register":
            s.add(Audit(case_id=j.target, actor=u["sub"], event="Retry " + j.kind))
        return {"state": "queued"}


@app.put("/api/brands/{bid}")
def brand(bid: str, v: Options, u=user):
    auth.require(u, "admin")
    with Session.begin() as s:
        b = lock(s, Brand, bid)
        if not b or b.tenant != u["tenant"]:
            raise HTTPException(404)
        b.settings = v.model_dump()
        return b.settings


def shipment_history(s, c):
    scope = (Case.tenant == c.tenant, Case.brand == c.brand, Case.awb == c.awb)
    events = [
        dict(
            at=failed,
            event=f"Attempt {attempt} · Delivery failed · {reason.replace('_', ' ').title()}",
        )
        for failed, attempt, reason in s.execute(
            select(Case.failed, Case.attempt, Case.reason).where(*scope)
        )
    ]
    events.extend(
        dict(at=at, event=f"Attempt {attempt} · {event}")
        for at, attempt, event in s.execute(
            select(Audit.at, Case.attempt, Audit.event)
            .join(Case, Audit.case_id == Case.id)
            .where(*scope)
            .order_by(Audit.id)
        )
    )
    return sorted(events, key=lambda item: item["at"])


def detail(s, c, u):
    auth.allowed(u, c)
    b = s.get(Brand, c.brand)
    ticket = s.get(Ticket, c.id)
    result = row(c, b, ticket)
    messages = s.scalars(
        select(Message).filter_by(case_id=c.id).order_by(Message.id)
    ).all()
    result.update(
        settings=b.settings,
        days=tms.days(),
        demo=cfg.DEMO or c.tenant.startswith("demo-"),
        pending=cfg.unseal(c.pending),
        summary=" · ".join(
            filter(
                None,
                [
                    c.summary or "No customer reply",
                    "Attempt " + str(c.attempt),
                    "Reminder sent" if c.reminded else "",
                    {
                        "date": "Ask for a delivery day",
                        "slot": "Ask for a time slot",
                        "confirmation": "Awaiting explicit approval",
                        "address": "Check address and serviceability",
                        "uncertain": "Verify carrier response before further changes",
                        "human": "Staff follow-up required",
                    }.get(c.state, ""),
                ],
            )
        ),
        sentiment=c.sentiment,
        messages=[
            dict(id=m.id, role=m.role, text=cfg.unseal(m.body), at=m.at)
            for m in messages
        ],
        mine=bool(ticket and ticket.active and ticket.owner == u["sub"]),
        ticket=ticket.reason if ticket and ticket.active else "",
    )
    if u["role"] != "customer":
        result.update(
            actions=[
                dict(
                    kind=a.kind,
                    status=a.status,
                    at=a.at,
                    evidence=a.evidence,
                    attempts=j.tries if j else 0,
                    error=j.error if j else "",
                )
                for a, j in s.execute(
                    select(Action, Job)
                    .outerjoin(
                        Job, (Job.target == Action.id) & (Job.kind == "dispatch")
                    )
                    .where(Action.case_id == c.id)
                )
            ],
            history=shipment_history(s, c) if u["role"] != "brand" else [],
        )
        if u["role"] == "brand":
            result.update(messages=[], pending={}, history=[])
    else:
        for k in ("owner", "ticket", "summary", "sentiment", "why"):
            result.pop(k, None)
    return result


@app.get("/api/cases/{cid}")
def case(cid: str, u=user):
    with Session() as s:
        return detail(s, s.get(Case, cid), u)


@app.post("/api/cases/{cid}/coach")
def coach(cid: str, u=user):
    from . import ai

    auth.require(u, "admin", "agent")
    with Session.begin() as s:
        c = s.get(Case, cid)
        auth.allowed(u, c)
        if c.stopped or c.state in engine.TERMINAL + engine.BUSY:
            raise HTTPException(409, "Case is closed or processing")
        c.preview = c.tenant.startswith("demo-")
        draft = ai.route(s, c, "", coach=True)
        if not isinstance(draft, ai.Coach):
            return {"available": False}
        return dict(
            available=True,
            version=c.version,
            model=c.inference.model,
            **draft.model_dump(),
        )


@app.post("/api/cases/{cid}/link")
def link(cid: str, u=user):
    auth.require(u, "admin", "agent")
    with Session.begin() as s:
        c = s.get(Case, cid)
        auth.allowed(u, c)
        if c.stopped:
            raise HTTPException(409, "Contact suppressed")
        s.add(Audit(case_id=cid, event="Customer session issued", actor=u["sub"]))
        return {"token": auth.issue("customer", c.tenant, cid, 900)}


@app.post("/api/cases/{cid}/messages")
def reply(cid: str, v: Reply, u=user):
    auth.require(u, "customer")
    with Session.begin() as s:
        c = lock(s, Case, cid)
        auth.allowed(u, c)
        if (
            not language.stop(v.text)
            and c.version != v.version
            and not s.scalar(
                select(Message.id).filter_by(case_id=cid, request=v.request_id)
            )
        ):
            raise HTTPException(
                409, "This proposal has changed. Check the latest message."
            )
        aid = engine.turn(
            s, c, v.text, v.request_id, v.choice, v.fields, v.nonce, v.lang
        )
    if aid:
        worker.run_action(aid)
    return case(cid, u)


@app.post("/api/cases/{cid}/control")
def control(cid: str, v: Control, u=user):
    aid = None
    auth.require(u, "admin", "agent")
    with Session.begin() as s:
        c = lock(s, Case, cid)
        auth.allowed(u, c)
        if c.version != v.version or c.state in engine.TERMINAL + engine.BUSY:
            raise HTTPException(409, "Case changed or closed")
        t = s.get(Ticket, cid)
        if t and t.active and t.owner and t.owner != u["sub"]:
            raise HTTPException(409, "Another agent owns this conversation")
        if v.action == "take":
            engine.transfer(s, c, "Claimed by desk", u["sub"], c.state != "human")
        elif not t or not t.active or t.owner != u["sub"]:
            raise HTTPException(409, "Claim this case first")
        elif v.action in ("resolve", "request_return", "propose", "submit_approved"):
            if (
                c.state != "human"
                or c.stopped
                or s.scalar(
                    select(Action.id)
                    .where(
                        Action.case_id == cid,
                        Action.status.in_(["queued", "sending", "uncertain"]),
                    )
                    .limit(1)
                )
            ):
                raise HTTPException(409, "Review outstanding carrier actions first")
            t.active = False
            if v.action != "resolve":
                kind = "rto" if v.action == "request_return" else v.kind
                if not kind or kind not in s.get(Brand, c.brand).settings.get(
                    "actions", engine.ACTIONS
                ):
                    raise HTTPException(403, "Action unavailable for this brand")
                data = {k: value.strip() for k, value in v.fields.items()}
                if kind == "rto":
                    if v.action == "request_return":
                        data = {"reason": v.text}
                    if set(data) != {"reason"} or data["reason"] not in (
                        "Wrong product",
                        "Not ordered",
                        "No longer needed",
                        "Delivery delay",
                        "Payment issue",
                        "Other",
                    ):
                        raise HTTPException(422, "Choose a return reason")
                elif kind == "reattempt":
                    if (
                        set(data) != {"date", "slot"}
                        or data["date"] not in tms.days()
                        or data["slot"] not in tms.SLOTS
                    ):
                        raise HTTPException(
                            422, "Choose an available delivery day and slot"
                        )
                    data["note"] = "Customer confirmed"
                elif kind == "address":
                    if (
                        set(data) != {"line1", "landmark", "city", "pincode"}
                        or not engine.valid_address(data)
                        or not re.fullmatch("[1-9][0-9]{5}", data["pincode"])
                    ):
                        raise HTTPException(
                            422, "Check the full address and six-digit pincode"
                        )
                    if not tms.get_carrier(s.get(Tenant, c.tenant)).serves(
                        data["pincode"]
                    ):
                        raise HTTPException(422, "This pincode is not serviceable")
                else:
                    if c.mode != "COD" or c.amount <= 0 or data:
                        raise HTTPException(422, "Prepaid conversion unavailable")
                    data = {"mode": "prepaid"}
                if v.action == "submit_approved":
                    if (
                        not v.customer_approved
                        or not c.responded
                        or not s.scalar(
                            select(Message.id)
                            .filter_by(case_id=cid, role="customer")
                            .limit(1)
                        )
                    ):
                        raise HTTPException(409, "Request customer confirmation first")
                    aid = engine.queue(s, c, dict(kind=kind, data=data, nonce=uid()))
                    c.summary = "Agent recorded customer approval · " + kind
                else:
                    engine.confirm(s, c, kind, data)
                    c.summary = "Staff requested confirmation · " + kind
                if kind == "rto":
                    c.summary += " · " + data["reason"]
            else:
                c.state = "resolved"
                c.resolved = now()
                c.pending = ""
                c.outcome = "staff_resolution"
                c.summary = "Resolved by staff · No carrier update"
            for job in s.scalars(
                select(Job).where(
                    Job.target == cid,
                    Job.kind.in_(["remind", "handoff"]),
                    Job.state == "queued",
                )
            ):
                job.state = "cancelled"
            audit(s, c, c.summary, u["sub"])
        elif v.action == "release":
            t.active = False
            c.state = "waiting"
            c.summary = "Automation resumed"
            note(s, c, say(c, "wait"))
            audit(s, c, "Released to assistant", u["sub"])
        else:
            if (
                not v.text
                or language.promise(v.text)
                or language.sensitive(v.text)
                or re.search(
                    r"https?://|www\.|confirmed|payment received|money back",
                    v.text,
                    re.I,
                )
            ):
                raise HTTPException(422, "Avoid promises, links and private details")
            note(s, c, v.text, "agent")
            audit(s, c, "Staff reply", u["sub"])
        c.version += 1
        s.flush()
        if not aid:
            return detail(s, c, u)
    worker.run_action(aid)
    return case(cid, u)


@app.post("/api/webhook")
def webhook(payload: dict, r: Request):
    if not cfg.HOOK or not hmac.compare_digest(
        r.query_params.get("token", "").encode(), cfg.hint_token().encode()
    ):
        raise HTTPException(403)
    event = payload.get("data", payload)
    if isinstance(event, dict) and isinstance(event.get("awb"), str):
        awb = tms.safe_id(event["awb"])
        with Session.begin() as s:
            if not s.scalar(select(Job.id).filter_by(kind="hint", target=awb)):
                enqueue(s, "hint", awb)
    return {"accepted": True}


def transcript(s, c, last=0):
    return [
        {"text": cfg.unseal(m.body)}
        for m in s.scalars(
            select(Message)
            .where(
                Message.case_id == c.id, Message.id > last, Message.role == "assistant"
            )
            .order_by(Message.id)
        )
    ]


@app.post("/api/eval/conversations", dependencies=[Depends(auth.check_eval)])
def evaluate(v: Eval):
    info = tms.Carrier(v.tms_api_key).lookup(v.awb)
    with Session.begin() as s:
        tenant = Tenant(
            id="eval-" + uid(),
            credential=cfg.seal(v.tms_api_key),
            expires=now() + 86400,
        )
        s.add(tenant)
        s.flush()
        c = engine.ingest(s, tenant.id, info)
        return {"conversation_id": c.id, "messages": transcript(s, c)}


@app.post(
    "/api/eval/conversations/{cid}/messages", dependencies=[Depends(auth.check_eval)]
)
def evaluate_message(cid: str, v: Input):
    with Session.begin() as s:
        c = lock(s, Case, cid)
        if (
            not c
            or not c.tenant.startswith("eval-")
            or s.get(Tenant, c.tenant).expires <= now()
        ):
            raise HTTPException(404)
        last = s.scalar(select(func.max(Message.id)).where(Message.case_id == cid)) or 0
        aid = engine.turn(s, c, v.text, uid(), evaluation=True)
    if aid and not worker.run_action(aid):
        raise HTTPException(503, "Awaiting carrier verification")
    with Session() as s:
        return {"messages": transcript(s, c, last)}
