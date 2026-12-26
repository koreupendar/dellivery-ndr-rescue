import hmac
import jwt
from fastapi import HTTPException, Request
from . import config as cfg
from .db import now, uid, Session, Meta
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

_jwks = (
    jwt.PyJWKClient(cfg.SUPA + "/auth/v1/.well-known/jwks.json", timeout=4)
    if cfg.SUPA
    else None
)


def issue(role, tenant, case="", ttl=3600):
    return jwt.encode(
        dict(
            role=role,
            tenant=tenant,
            case=case,
            sub=uid(),
            aud="rescue",
            exp=now() + ttl,
        ),
        cfg.SECRET,
        algorithm="HS256",
    )


def token(request):
    header = request.headers.get("authorization", "")
    if not header.startswith("Bearer "):
        raise HTTPException(401, "Please sign in")
    return header[7:]


def identity(request: Request):
    raw = token(request)
    try:
        options = {"require": ["exp", "sub", "aud"]}
        if jwt.get_unverified_header(raw)["alg"] == "HS256":
            claims = jwt.decode(
                raw,
                cfg.SECRET,
                algorithms=["HS256"],
                audience="rescue",
                options=options,
            )
        else:
            signing = _jwks.get_signing_key_from_jwt(raw).key
            user = jwt.decode(
                raw,
                signing,
                algorithms=["ES256", "RS256"],
                audience="authenticated",
                issuer=cfg.SUPA + "/auth/v1",
                options=options,
            )
            claims = dict(
                user["app_metadata"],
                sub=user["sub"],
                session_id=user["session_id"],
                exp=user["exp"],
            )
            if claims.get("tenant") != cfg.TENANT:
                raise ValueError()
        if claims.get("role") not in ("admin", "agent", "brand", "customer"):
            raise ValueError()
        if claims["role"] == "brand" and not claims.get("brand"):
            raise ValueError()
        claims["revocation"] = "logout:" + claims.get("session_id", claims["sub"])
        with Session() as s:
            if "session_id" in claims and not s.scalar(
                text(
                    "SELECT rescue_private.active_staff(CAST(:sub AS uuid), CAST(:sid AS uuid))"
                ),
                {"sub": claims["sub"], "sid": claims["session_id"]},
            ):
                raise ValueError()
            if s.get(Meta, claims["revocation"]):
                raise ValueError()
        return claims
    except SQLAlchemyError:
        raise HTTPException(503, "Session check unavailable") from None
    except Exception:
        raise HTTPException(401, "Invalid or expired session") from None


def allowed(user, c):
    if (
        not c
        or c.tenant != user["tenant"]
        or (user["role"] == "customer" and user.get("case") != c.id)
        or (user["role"] == "brand" and user.get("brand") != c.brand)
    ):
        raise HTTPException(404, "Case unavailable")


def require(user, *roles):
    if user["role"] not in roles:
        raise HTTPException(403, "Access denied")


def check_eval(r: Request):
    if not cfg.EVAL:
        raise HTTPException(404)
    expected = cfg.get("EVAL_TOKEN")
    if expected and not hmac.compare_digest(token(r), expected):
        raise HTTPException(401)
