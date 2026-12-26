"""Disposable loopback-only PostgreSQL exercise. Never connects to a configured database."""

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json
from cryptography.fernet import Fernet
import argparse, os, subprocess, tempfile, secrets, socket, sys, time


def drill(binary):
    with tempfile.TemporaryDirectory(prefix="rescue_pg_") as folder:
        base = Path(folder)
        dbdir = base / "pgdata"
        pw = base / "pw"
        key = secrets.token_hex(24)
        pw.write_text(key + "\n")
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]

        def cmd(name, *args):
            p = subprocess.run(
                [str(binary / name), "-D", str(dbdir), *args],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=60,
            )
            if p.returncode:
                print("Database command failed", name, p.returncode)
                raise RuntimeError(name)

        def initialise():
            cmd(
                "initdb",
                "--no-locale",
                "--encoding=UTF8",
                "-U",
                "drill",
                "--auth=scram-sha-256",
                "--pwfile=" + str(pw),
            )
            pw.unlink()

        initialise()

        def start():
            cmd(
                "pg_ctl",
                "-l",
                str(base / "postgres.log"),
                "-o",
                f"-h 127.0.0.1 -p {port}",
                "-w",
                "start",
            )

        def stop():
            cmd("pg_ctl", "-m", "fast", "-w", "stop")

        start()
        try:
            from sqlalchemy.engine import URL

            url = URL.create(
                "postgresql+psycopg",
                username="drill",
                password=key,
                host="127.0.0.1",
                port=port,
                database="postgres",
            )
            os.environ.update(
                APP_MODE="test",
                APP_SECRET=secrets.token_hex(32),
                DATABASE_URL=url.render_as_string(hide_password=False),
                LLM_APPROVED="",
                SENTRY_DSN="",
                TMS_API_KEY="",
                WORKER="false",
            )
            from app import main, db, config, tms
            from scripts.rotate import rewrap
            from sqlalchemy import create_engine, select, text, func
            from fastapi.testclient import TestClient
            from unittest.mock import patch
            import httpx

            db.Base.metadata.create_all(db.engine)
            with TestClient(main.app, raise_server_exceptions=False) as client:
                h = {
                    "Authorization": "Bearer "
                    + client.post("/api/demo").json()["token"]
                }
                assert (
                    len(client.get("/api/desk?limit=12", headers=h).json()["rows"])
                    == 12
                )
                # Independent Python processes share the same PostgreSQL buckets.
                code = """from app import main,tms
n=m=0
for i in range(22):
 n+=int(main.shared_limit('127.0.0.1','testdrill',11))
 try:tms.reserve('fake-test-carrier');m+=1
 except tms.Failure as e:assert e.code==429
print(n,m)"""

                def replica(_):
                    return [
                        int(v)
                        for v in subprocess.check_output(
                            [sys.executable, "-c", code], timeout=60
                        ).split()
                    ]

                with ThreadPoolExecutor(2) as pool:
                    stats = list(pool.map(replica, range(2)))
                totals = list(map(sum, zip(*stats)))
                assert totals == [11, 30], totals
                print(
                    "Two processes, 44 attempts each type, allowed API / carrier",
                    totals,
                    flush=True,
                )
                with patch.object(
                    tms.client,
                    "request",
                    side_effect=[
                        httpx.Response(429, headers={"Retry-After": "1"}),
                        httpx.Response(200, json={"ok": True}),
                    ],
                ) as send:
                    c = tms.Carrier("quota-drill")
                    for i in range(2):
                        try:
                            c.request("/synthetic", {}, "same-action")
                        except tms.Failure as exc:
                            assert exc.code == 429
                        else:
                            raise AssertionError()
                    time.sleep(1.1)
                    assert c.request("/synthetic", {}, "same-action")["ok"]
                    assert send.call_count == 2 and all(
                        x.kwargs["headers"]["Idempotency-Key"] == "same-action"
                        for x in send.call_args_list
                    )
                stop()
                assert client.get("/health").status_code == 503
                assert client.get("/api/desk", headers=h).status_code == 503
                start()
                assert client.get("/health").json()["database"]
                assert len(client.get("/api/desk", headers=h).json()["rows"]) == 48
                print(
                    "Injected 429 recovered; database outage failed closed and recovered",
                    flush=True,
                )
            # Exercise an actual encrypted archive and a separate PostgreSQL cluster.
            archive = base / "snapshot.enc"
            key_for_archive = Fernet.generate_key()
            tables = db.Base.metadata.sorted_tables
            with db.engine.connect().execution_options(
                isolation_level="REPEATABLE READ"
            ) as src:
                snapshot = {
                    t.name: [
                        dict(row)
                        for row in src.execute(
                            select(t).order_by(*t.primary_key)
                        ).mappings()
                    ]
                    for t in tables
                }
            archive.write_bytes(
                Fernet(key_for_archive).encrypt(json.dumps(snapshot).encode())
            )
            db.engine.dispose()
            stop()
            dbdir = base / "independent"
            pw.write_text(key + "\n")
            initialise()
            start()
            recovered = json.loads(
                Fernet(key_for_archive).decrypt(archive.read_bytes())
            )
            assert recovered == snapshot
            other = create_engine(url, hide_parameters=True)
            db.Base.metadata.create_all(other)
            counts = []
            with other.begin() as dst:
                for table in tables:
                    rows = recovered[table.name]
                    if rows:
                        dst.execute(table.insert(), rows)
                    q = select(table).order_by(*table.primary_key)
                    assert dst.execute(q).mappings().all() == snapshot[table.name]
                    counts.append(len(rows))
                for name in ["messages", "audit"]:
                    dst.execute(
                        text(
                            f"SELECT setval(pg_get_serial_sequence('{name}','id'),coalesce(max(id),0)+1,false) FROM {name}"
                        )
                    )
            fresh = config.field_cipher(secrets.token_hex(32))
            with db.Session(bind=other) as s:
                assert s.scalar(select(func.count()).select_from(db.Case)) == 48
                n = rewrap(s, config.cipher, fresh)
                s.commit()
                assert n > 0 and rewrap(s, fresh, config.cipher) == n
                s.commit()
                assert config.unseal(s.scalar(select(db.Message.body)))
            print(
                "Independent local restore",
                len(counts),
                "tables",
                sum(counts),
                "rows. Rotated and reversed",
                n,
                "values",
            )
            other.dispose()
            db.engine.dispose()
        finally:
            if (dbdir / "postmaster.pid").exists():
                stop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pg-bin", required=True, type=Path)
    drill(parser.parse_args().pg_bin.resolve())
