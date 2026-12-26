"""Opt-in browser flows on five newly created carrier test events only."""

import os, sys, tempfile, secrets, socket, threading, subprocess, time, json
from pathlib import Path


def run():
    if sys.argv[1:] != ["--create-five-test-events"]:
        raise SystemExit("Requires --create-five-test-events")
    with tempfile.TemporaryDirectory() as home:
        os.environ.update(
            APP_MODE="test",
            DATABASE_URL="sqlite:///" + (Path(home) / "browser.db").as_posix(),
            APP_SECRET=secrets.token_urlsafe(40),
            LLM_APPROVED="",
            SENTRY_DSN="",
            WORKER="false",
            TMS_API_KEY="",
            ENABLE_EVAL_HOOKS="false",
        )
        import uvicorn
        from fastapi.staticfiles import StaticFiles
        from app import config, main, tms, auth, engine
        from app.db import Session, Tenant, Action, uid, engine as db
        from sqlalchemy import select

        front = config.ROOT / "frontend"
        main.app.mount("/", StaticFiles(directory=front / "dist", html=True))
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        origin = "http://127.0.0.1:" + str(listener.getsockname()[1])
        api = uvicorn.Server(
            uvicorn.Config(main.app, access_log=False, log_level="critical")
        )
        thread = threading.Thread(
            target=api.run, kwargs={"sockets": [listener]}, daemon=True
        )
        thread.start()
        try:
            for _ in range(100):
                if api.started:
                    break
                time.sleep(0.1)
            assert api.started
            nonce = uid()
            for attempt in range(3):
                create = tms.client.post(
                    config.TMS + "/sandbox/tenants",
                    json={"name": "rescue-" + nonce[:8]},
                    headers={"Idempotency-Key": nonce},
                )
                print("Test tenant response", create.status_code, flush=True)
                if create.status_code < 500:
                    break
                time.sleep(5 * (attempt + 1))
            create.raise_for_status()
            key = create.json()["api_key"]
            carrier = tms.Carrier(key)
            tenant = "test-" + uid()
            with Session.begin() as s:
                s.add(Tenant(id=tenant, credential=config.seal(key)))

            def retry(fn, *args):
                for i in range(4):
                    try:
                        return fn(*args)
                    except tms.Failure as exc:
                        if not exc.retryable or i == 3:
                            raise
                        time.sleep(max(exc.delay, 2**i))

            failures = []
            for kind, reason in [
                ("reattempt", "CUSTOMER_NOT_REACHABLE"),
                ("address", "ADDRESS_ISSUE"),
                ("payment-mode", "COD_NOT_READY"),
                ("rto", "CUSTOMER_REFUSED"),
                ("opt-out", "CUSTOMER_NOT_REACHABLE"),
            ]:
                print("Starting", kind, flush=True)
                record = retry(
                    carrier.request,
                    "/sandbox/ndr",
                    {
                        "reason_code": reason,
                        "language": "en",
                        "customer_name": "Synthetic Browser",
                    },
                    uid(),
                )
                info = retry(carrier.lookup, record["awb"])
                with Session.begin() as s:
                    case = engine.ingest(s, tenant, info)
                if kind == "rto":
                    time.sleep(62)
                data = dict(
                    kind=kind,
                    origin=origin,
                    id=case.id,
                    token=auth.issue("customer", tenant, case.id, 300),
                )
                result = subprocess.run(
                    ["node", "tests/carrier.cjs"],
                    cwd=front,
                    input=json.dumps(data),
                    text=True,
                    timeout=130,
                )
                with Session() as s:
                    a = s.scalars(
                        select(Action).filter_by(case_id=case.id)
                    ).one_or_none()
                    passed = bool(
                        result.returncode == 0
                        and a
                        and a.kind == kind
                        and a.status == "verified"
                        and tms.evidence(
                            kind,
                            config.unseal(a.payload),
                            retry(carrier.shipment, case.awb),
                        )
                    )
                    print(
                        kind, "browser and independent carrier read", passed, flush=True
                    )
                    if not passed:
                        failures.append(kind)
            if failures:
                raise SystemExit("Review " + ",".join(failures))
        finally:
            api.should_exit = True
            thread.join(8)
            db.dispose()


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        raise SystemExit("Carrier drill stopped: " + type(exc).__name__) from None
