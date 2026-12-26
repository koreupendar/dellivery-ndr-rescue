"""Local sustained desk traffic and callback replay. Isolated database and no external I/O."""

import os, tempfile, time, statistics, json, secrets, math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

tmp = tempfile.TemporaryDirectory()
os.environ.update(
    APP_MODE="test",
    DATABASE_URL="sqlite:///" + (Path(tmp.name) / "drill.db").as_posix(),
    LLM_APPROVED="",
    SENTRY_DSN="",
    WEBHOOK_SECRET=secrets.token_hex(32),
    WORKER="false",
)
from fastapi.testclient import TestClient
from sqlalchemy import select
from app import config, tms, worker
from app.main import app
from app.db import engine, Session, Job, Case, now


def run(cycles=45):
    values = []

    class Fake:
        def __init__(self, key):
            pass

        def lookup(self, awb):
            return dict(
                awb=awb,
                ndr_id="probe-" + awb,
                attempted_at="2026-12-25T00:00:00Z",
                attempt_no=1,
                customer={},
                address={"city": "Delhi"},
                brand="Probe",
                reason_code="ADDRESS_ISSUE",
                payment_mode="COD",
                cod_amount=90,
            )

        def feed(self, page):
            return {
                "data": [self.lookup("SIM"), self.lookup("MISSED")],
                "next_page": None,
            }

    with (
        patch.object(tms, "Carrier", Fake),
        TestClient(app) as client,
        ThreadPoolExecutor(4) as pool,
    ):
        headers = {
            "Authorization": "Bearer " + client.post("/api/demo").json()["token"]
        }
        path = "/api/webhook?token=" + config.hint_token()

        def read(i):
            start = time.monotonic()
            r = client.get("/api/desk?limit=12&offset=" + str(i * 12), headers=headers)
            assert r.status_code == 200 and len(r.json()["rows"]) == 12
            return round((time.monotonic() - start) * 1000)

        with Session.begin() as s:
            s.add(Job(kind="poll", target=config.TENANT))
        start = time.monotonic()
        for cycle in range(cycles):
            values.extend(pool.map(read, range(4)))
            assert client.post(path, json={"awb": "SIM"}).is_success
            with Session.begin() as s:
                s.scalar(select(Job).filter_by(kind="poll")).due = now()
            while worker.run_one():
                pass
            time.sleep(max(0, start + (cycle + 1) * 2 - time.monotonic()))
        with Session() as s:
            assert (
                len(
                    list(s.scalars(select(Case.id).where(Case.tenant == config.TENANT)))
                )
                == 2
            )
            assert (
                len(list(s.scalars(select(Job).filter_by(kind="hint", state="done"))))
                == 1
            )
        print(
            json.dumps(
                dict(
                    seconds=round(time.monotonic() - start, 1),
                    reads=len(values),
                    callbacks=cycles,
                    polls=cycles,
                    unique_cases=2,
                    p50_ms=statistics.median(values),
                    p95_ms=sorted(values)[math.ceil(len(values) * 0.95) - 1],
                )
            )
        )
    engine.dispose()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--cycles", type=int, default=45)
    args = parser.parse_args()
    if not 1 <= args.cycles <= 900:
        parser.error("Choose 1 to 900 two-second cycles")
    run(args.cycles)
