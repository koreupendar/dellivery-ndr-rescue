"""The only boundary allowed to send carrier requests."""

from threading import Lock
import hashlib, time, random, re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import httpx
from . import config as cfg
from .db import Session, Meta, lock, sqlite

IST = ZoneInfo("Asia/Kolkata")
SLOTS = ("morning", "afternoon", "evening")


def today():
    return datetime.now(IST).date()


def days():
    return [
        d.isoformat()
        for i in range(4)
        if (d := today() + timedelta(days=i)).weekday() != 6
    ]


class Failure(Exception):
    def __init__(self, code=503, delay=1):
        self.code, self.delay = code, delay
        self.retryable = code == 429 or code >= 500
        super().__init__(f"Carrier {code}")


client = httpx.Client(
    timeout=httpx.Timeout(9, connect=4),
    limits=httpx.Limits(max_connections=12),
    trust_env=False,
)
_gate = Lock()
_buckets = {}


def reserve(key, background=False, block=0):
    """Sliding window per key. Polling leaves ten slots for interactive requests."""
    identity = "quota-" + hashlib.sha256(key.encode()).hexdigest()
    with _gate, Session.begin() as s:
        if sqlite:
            b = _buckets.setdefault(identity, {})
        else:
            from sqlalchemy.dialects.postgresql import insert

            s.execute(
                insert(Meta).values(id=identity, value={}).on_conflict_do_nothing()
            )
            row = lock(s, Meta, identity)
            b = dict(row.value)
        t = time.time()
        hits = [x for x in b.get("hits", []) if x > t - 60.1]
        if block:
            b["until"] = t + block
        else:
            delay = max(
                b.get("until", 0) - t,
                hits[0] + 60.1 - t if len(hits) >= (20 if background else 30) else 0,
            )
            if delay > 0:
                raise Failure(429, int(delay) + 1)
            b["hits"] = hits + [t]
        if not sqlite:
            row.value = b


def safe_id(awb):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", awb):
        raise Failure(422)
    return awb


class Carrier:
    def __init__(self, key):
        if not key:
            raise Failure(401)
        self.key = key

    def request(self, path, body=None, nonce=None, background=False, **params):
        headers = {"Authorization": "Bearer " + self.key}
        if nonce:
            headers["Idempotency-Key"] = nonce
        for index in range(3):
            reserve(self.key, background)
            try:
                r = client.request(
                    "GET" if body is None else "POST",
                    cfg.TMS + path,
                    params=params,
                    json=body,
                    headers=headers,
                )
                if r.is_success:
                    data = r.json()
                    if not isinstance(data, dict):
                        raise Failure(502)
                    return data
                if r.status_code == 429:
                    wait = r.headers.get("Retry-After", "60")
                    wait = max(1, int(wait)) if wait.isdecimal() else 60
                    reserve(self.key, block=wait)
                    raise Failure(429, wait)
                if r.status_code < 500:
                    raise Failure(r.status_code)
                error = Failure(r.status_code)
            except (httpx.HTTPError, ValueError):
                error = Failure(503)
            if body is not None or index == 2:
                raise error
            time.sleep((2**index) * 0.35 + random.random() / 5)

    def shipment(self, awb):
        v = self.request("/shipments/" + safe_id(awb))
        if v.get("awb") != awb:
            raise Failure(502)
        return v

    def feed(self, page=1):
        page = self.request(
            "/ndr", page=page, status="open", per_page=50, background=True
        )
        if not isinstance(page.get("data"), list) or "next_page" not in page:
            raise Failure(502)
        return page

    def lookup(self, awb):
        v = self.request("/ndr", awb=safe_id(awb))
        record = next((c for c in v.get("data", []) if c["awb"] == awb), None)
        if not record:
            raise Failure(404)
        shipment = self.shipment(awb)
        return record | {
            k: shipment[k]
            for k in ("payment_mode", "cod_amount", "status", "opted_out", "address")
            if k in shipment
        }

    def serves(self, pin):
        if not re.fullmatch("[0-9]{6}", pin):
            return False
        v = self.request("/pincodes/" + pin)
        return v.get("valid") is True and v.get("serviceable") is True

    def write(self, awb, kind, data, nonce):
        if kind not in {"address", "reattempt", "payment-mode", "opt-out", "rto"}:
            raise Failure(422)
        result = self.request("/shipments/" + safe_id(awb) + "/" + kind, data, nonce)
        if result.get("awb") != awb:
            raise Failure(502)
        return result

    def register(self, url):
        if not url.startswith("https://"):
            raise ValueError("HTTPS required")
        return self.request(
            "/webhooks", {"url": url}, hashlib.sha256(url.encode()).hexdigest()
        )


def evidence(kind, p, v):
    if kind == "reattempt":
        nxt = v.get("next_attempt") or {}
        return v.get("status") == "REATTEMPT_SCHEDULED" and all(
            nxt.get(k) == p[k] for k in ("date", "slot")
        )
    if kind == "address":
        a = v.get("address") or {}
        return all(
            str(a.get(k, "")).strip() == str(value).strip() for k, value in p.items()
        )
    if kind == "payment-mode":
        return v.get("payment_mode") in ("PREPAID_PENDING", "PREPAID")
    if kind == "rto":
        return v.get("status") == "RTO_CONFIRMED"
    return kind == "opt-out" and v.get("opted_out") is True


class Simulation:
    """Local development only, with no outbound network or payment URLs."""

    def serves(self, pin):
        return bool(re.fullmatch("[1-9][0-9]{5}", pin)) and pin != "999999"

    def shipment(self, awb):
        return {"awb": awb, "payment_mode": "COD", "status": "NDR"}

    def write(self, awb, kind, p, nonce):
        return {
            "awb": awb,
            "status": {"reattempt": "REATTEMPT_SCHEDULED", "rto": "RTO_CONFIRMED"}.get(
                kind, "NDR"
            ),
            "next_attempt": p,
            "address": p,
            "payment_mode": "PREPAID_PENDING" if kind == "payment-mode" else "COD",
            "opted_out": kind == "opt-out",
        }


def get_carrier(tenant):
    if tenant.credential:
        return Carrier(cfg.unseal(tenant.credential))
    if cfg.DEMO or cfg.MODE == "test" or tenant.id.startswith("demo-"):
        return Simulation()
    return Carrier(cfg.KEY)
