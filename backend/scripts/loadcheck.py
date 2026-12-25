"""Bounded local load drill. No network, carrier or model calls."""

import os, tempfile, time, statistics, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

tmp = tempfile.TemporaryDirectory()
os.environ.update(
    APP_MODE="test",
    DATABASE_URL="sqlite:///" + (Path(tmp.name) / "stress.db").as_posix(),
    LLM_APPROVED="",
    SENTRY_DSN="",
)
from app.main import app
from app.db import engine
from fastapi.testclient import TestClient


def run():
    with TestClient(app) as client:
        token = client.post("/api/demo").json()["token"]
        headers = {"Authorization": "Bearer " + token}

        def request(i):
            start = time.monotonic()
            response = client.get(
                f"/api/desk?limit=12&offset={(i % 4) * 12}", headers=headers
            )
            assert response.status_code == 200 and len(response.json()["rows"]) == 12
            return round((time.monotonic() - start) * 1000)

        start = time.monotonic()
        with ThreadPoolExecutor(8) as pool:
            values = sorted(pool.map(request, range(180)))
        elapsed = time.monotonic() - start
        print(
            json.dumps(
                dict(
                    concurrency=8,
                    requests=len(values),
                    p50_ms=statistics.median(values),
                    p95_ms=values[170],
                    max_ms=max(values),
                    seconds=round(elapsed, 2),
                )
            )
        )
    engine.dispose()


if __name__ == "__main__":
    run()
