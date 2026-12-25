"""Server settings. Local simulation is opt-in outside loopback."""

import os, hashlib, base64, json, secrets
from pathlib import Path
from dotenv import load_dotenv
from cryptography.fernet import Fernet

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")


def get(k, default=""):
    return os.getenv(k, default).strip()


MODE = get("APP_MODE", "demo")
DEMO = MODE == "demo"
KEY = get("TMS_API_KEY")
SECRET = get("APP_SECRET")
DB = get("DATABASE_URL", "sqlite:///" + (ROOT / "rescue.db").as_posix()).replace(
    "postgresql://", "postgresql+psycopg://"
)
TMS = "https://d2fx6o52qv8n2b.cloudfront.net/v1"
ORIGIN = get("FRONTEND_ORIGIN", "http://127.0.0.1:5173").rstrip("/")
SUPA = get("SUPABASE_URL").rstrip("/")
TENANT = get("TENANT_ID", "pilot")
EVAL = get("ENABLE_EVAL_HOOKS", "false") == "true"
HOOK = get("WEBHOOK_SECRET")
CALLBACK = get("PUBLIC_API_URL").rstrip("/")


def hint_token():
    import hmac

    return hmac.digest(HOOK.encode(), b"ndr.created", "sha256").hex()


if MODE not in {"demo", "test", "sandbox", "production"}:
    raise RuntimeError("Invalid APP_MODE")
if MODE in {"production", "sandbox"}:
    if not (
        len(SECRET) >= 32
        and KEY
        and SUPA.startswith("https://")
        and ORIGIN.startswith("https://")
        and DB.startswith("postgresql+psycopg://")
        and "sslmode=verify-full" in DB
    ):
        raise RuntimeError(
            "Set APP_SECRET, TMS_API_KEY, Supabase URL, HTTPS origin and TLS PostgreSQL URL"
        )
if not SECRET:
    if MODE == "test":
        SECRET = secrets.token_urlsafe(32)
    else:
        raise RuntimeError("Generate APP_SECRET first. See README.")


def field_cipher(secret):
    return Fernet(
        base64.urlsafe_b64encode(hashlib.sha256(("db:" + secret).encode()).digest())
    )


cipher = field_cipher(SECRET)


def seal(data):
    return cipher.encrypt(json.dumps(data, ensure_ascii=False).encode()).decode()


def unseal(value):
    return json.loads(cipher.decrypt(value.encode())) if value else {}
