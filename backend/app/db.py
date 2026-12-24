import time, uuid
from sqlalchemy import (
    Column,
    String,
    Text,
    Integer,
    Boolean,
    ForeignKey,
    JSON,
    Float,
    UniqueConstraint,
    create_engine,
    event,
    select,
)
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from . import config as cfg


def uid():
    return uuid.uuid4().hex


def now():
    return int(time.time())


def col(t=String, **kwargs):
    return Column(t, nullable=False, **kwargs)


def pk():
    return col(primary_key=True, default=uid)


def ref():
    return col(ForeignKey("cases.id", ondelete="CASCADE"), index=True)


class Base(DeclarativeBase):
    pass


class Tenant(Base):
    __tablename__ = "tenants"
    id = pk()
    credential = col(Text, default="")
    expires = col(Integer, default=0)


class Brand(Base):
    __tablename__ = "brands"
    id = pk()
    tenant = col(ForeignKey("tenants.id"), index=True)
    name = col()
    settings = col(JSON, default=dict)
    __table_args__ = (UniqueConstraint("tenant", "name"),)


class Case(Base):
    """One conversation per failed attempt. Contact details never copied from the feed."""

    __tablename__ = "cases"
    id = pk()
    tenant = col(ForeignKey("tenants.id"), index=True)
    brand = col(ForeignKey("brands.id"), index=True)
    event = col()
    awb = col(index=True)
    reason = col()
    city = col()
    amount = col(Integer)
    mode = col()
    attempt = col(Integer)
    failed = col(Integer)
    created = col(Integer, default=now)
    updated = col(Integer, default=now, index=True)
    resolved = col(Integer, default=0)
    state = col(default="waiting", index=True)
    lang = col()
    outcome = col(default="")
    pending = col(Text, default="")
    sentiment = col(default="Neutral")
    summary = col(default="")
    stopped = col(Boolean, default=False)
    responded = col(Boolean, default=False)
    reminded = col(Boolean, default=False)
    unclear = col(Integer, default=0)
    version = col(Integer, default=1)
    __table_args__ = (UniqueConstraint("tenant", "event"),)
    __mapper_args__ = {"version_id_col": version}


class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True)
    case_id = ref()
    role = col()
    body = col(Text)
    at = col(Integer, default=now)
    request = col(default=uid)
    __table_args__ = (UniqueConstraint("case_id", "request"),)


class Action(Base):
    __tablename__ = "actions"
    id = pk()
    case_id = ref()
    nonce = col(unique=True)
    kind = col()
    payload = col(Text)
    status = col(default="queued")
    at = col(Integer, default=now)
    evidence = col(default="")


class Ticket(Base):
    __tablename__ = "tickets"
    case_id = Column(ForeignKey("cases.id", ondelete="CASCADE"), primary_key=True)
    owner = col(default="")
    reason = col()
    active = col(Boolean, default=True)
    at = col(Integer, default=now)


class Job(Base):
    __tablename__ = "jobs"
    id = pk()
    kind = col()
    target = col(index=True)
    state = col(default="queued", index=True)
    due = col(Integer, default=now, index=True)
    tries = col(Integer, default=0)
    lease = col(Integer, default=0)
    error = col(default="")
    __table_args__ = (UniqueConstraint("kind", "target"),)


class Audit(Base):
    __tablename__ = "audit"
    id = Column(Integer, primary_key=True)
    case_id = ref()
    at = col(Integer, default=now)
    actor = col()
    event = col()


class Usage(Base):
    __tablename__ = "usage_records"
    id = pk()
    case_id = ref()
    provider = col()
    model = col()
    at = col(Integer, default=now)
    ms = col(Integer, default=0)
    tokens = col(Integer, default=0)
    cost = col(Float, default=0)
    success = col(Boolean, default=False)


class Signal(Base):
    __tablename__ = "rescue_signals"
    id = pk()
    tenant = col(index=True)
    at = col(Integer, default=now)


class Meta(Base):
    __tablename__ = "runtime_state"
    id = col(primary_key=True)
    value = col(JSON)


sqlite = cfg.DB.startswith("sqlite:")
engine = create_engine(
    cfg.DB,
    pool_pre_ping=True,
    hide_parameters=True,
    connect_args={"check_same_thread": False, "timeout": 15}
    if sqlite
    else {"prepare_threshold": None, "connect_timeout": 10},
    pool_size=5,
    max_overflow=6,
)
if sqlite:

    @event.listens_for(engine, "connect")
    def setup(conn, _):
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA journal_mode=WAL")


Session = sessionmaker(engine, expire_on_commit=False)


def lock(s, cls, key):
    return s.scalar(
        select(cls)
        .where(cls.__mapper__.primary_key[0] == key)
        .execution_options(populate_existing=True)
        .with_for_update()
    )


def audit(s, c, what, actor="system"):
    c.updated = now()
    s.add(Audit(case_id=c.id, event=what, actor=actor))
    s.add(Signal(tenant=c.tenant))


def note(s, c, text, role="assistant", request=None):
    if c.stopped:
        return
    s.add(
        Message(case_id=c.id, body=cfg.seal(text), role=role, request=request or uid())
    )
    c.updated = now()


def enqueue(s, kind, target, delay=0):
    j = Job(kind=kind, target=target, due=now() + delay)
    s.add(j)
    return j
