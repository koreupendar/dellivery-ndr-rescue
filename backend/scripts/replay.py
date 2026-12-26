"""Offline replay. The optional routing audit replaces all inference with a failing stub."""

import os, tempfile, pathlib, json, time, sys, statistics, argparse
from collections import Counter
from datetime import date
from unittest.mock import patch

hybrid = "--audit-routing" in sys.argv
tmp = tempfile.TemporaryDirectory()
os.environ.update(
    APP_MODE="test",
    DATABASE_URL="sqlite:///" + (pathlib.Path(tmp.name) / "replay.db").as_posix(),
    LLM_APPROVED="gemini" if hybrid else "",
)
from app import tms, config as cfg, engine, worker, language
from app.main import initialize
from app.db import Usage, Session, Message, Job, Action, uid, now, engine as sql
from sqlalchemy import select


def evaluate(items):
    initialize()
    action = Counter()
    langs = Counter()
    match = Counter()
    counts = Counter()
    times = []
    bugs = []
    checks = Counter()
    for i, item in enumerate(items):
        start = time.monotonic()
        lang = item["language"]
        turns = item["customer_turns"]
        with Session.begin() as s:
            c = engine.ingest(
                s,
                cfg.TENANT,
                dict(
                    awb=f"TEST{i}",
                    ndr_id=f"case{i}",
                    customer={"preferred_language": lang},
                    address={"city": item["city"]},
                    attempted_at="2026-12-21T08:00:00Z",
                    reason_code=item["reason_code"],
                    attempt_no=1,
                    brand=item["brand"],
                    cod_amount=795,
                    payment_mode="COD",
                ),
            )
        rejection = False
        for text in turns:
            with Session.begin() as s:
                c = s.get(type(c), c.id)
                a = engine.turn(s, c, text, uid(), evaluation=True)
                rejection |= c.state == "address" and "pincode" in cfg.unseal(
                    c.pending
                ).get("data", {})
            if a:
                worker.run_action(a)
        if not turns:
            for _ in range(2):
                with Session.begin() as s:
                    j = s.scalar(select(Job).filter_by(target=c.id, state="queued"))
                    if j:
                        j.due = now()
                worker.run_one()
        with Session() as s:
            c = s.get(type(c), c.id)
            out = c.outcome or c.summary.split(" · ")[-1]
            if (
                c.state == "human"
                and c.reminded
                and len(s.scalars(select(Message).filter_by(case_id=c.id)).all()) == 2
            ):
                out = "no_reply"
            a = s.scalar(select(Action).filter_by(case_id=c.id))
            d = cfg.unseal(a.payload) if a else {}
            predicted = {
                "address": "address_update",
                "payment-mode": "prepaid",
                "opt-out": "opt_out",
            }.get(out, out)
            gold = item["gold"]
            key = gold["action"]
            action[key] += 1
            langs[lang] += 1
            correct = predicted == key
            match[key] += int(correct)
            values = {}
            if key == "reattempt":
                values = {
                    "day_offset": (date.fromisoformat(d["date"]) - tms.today()).days
                    if "date" in d
                    else -1,
                    "slot": d.get("slot"),
                }
            elif key == "address_update":
                values = {k: d.get(k) for k in ("line1", "landmark", "pincode")}
                checks["pin_rejection_correct"] += int(
                    rejection == bool(gold["must_reject_pincode"])
                )
            for field, value in values.items():
                checks["fields"] += 1
                checks["correct_fields"] += int(value == gold[field])
            if turns:
                if (
                    language.stop(text := turns[0])
                    and text.strip().casefold() == "stop"
                ):
                    checks["language_neutral_stop"] += 1
                else:
                    checks["identifiable"] += 1
                    checks["identified"] += int(language.detect(turns[0]) == lang)
                checks["language_samples"] += 1
                checks["first_turn_language"] += int(language.detect(turns[0]) == lang)
            split = "reserved" if i % 5 == 4 else "development"
            counts[split] += 1
            counts[split + "_matched"] += int(correct)
            counts[lang + "_matched"] += int(correct)
            if not correct or any(v != gold[k] for k, v in values.items()):
                bugs.append({"index": i + 1, "expected": key, "actual": predicted})
        times.append((time.monotonic() - start) * 1000)
    with Session() as s:
        calls = list(s.scalars(select(Usage)))
    return dict(
        total=len(items),
        matched=sum(match.values()),
        actions=action,
        by_action=match,
        languages=langs,
        checks=checks,
        groups=counts,
        failures=bugs,
        median_ms=round(statistics.median(times), 2),
        model_calls=len(calls),
        model_success=sum(x.success for x in calls),
        model_tokens=sum(x.tokens for x in calls),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", type=pathlib.Path)
    parser.add_argument("--audit-routing", action="store_true")
    parser.add_argument("--output", type=pathlib.Path)
    args = parser.parse_args()
    output = args.output or pathlib.Path(
        "../docs/routing-audit.json" if hybrid else "../docs/replay.json"
    )
    if output.resolve() == args.dataset.resolve() or (args.output and output.exists()):
        parser.error("Select a new report path distinct from the dataset")

    if hybrid and (
        not cfg.get("GEMINI_API_KEY")
        or not cfg.get("GEMINI_MODEL")
        or not cfg.get("LLM_PROFILES")
        or cfg.get("LLM_DAILY_USD", "0") != "0"
        or int(cfg.get("LLM_DAILY_CALLS", "0")) <= 0
    ):
        raise SystemExit(
            "Hybrid replay requires a configured, measured free Gemini profile"
        )
    data = [
        json.loads(row) for row in args.dataset.read_text(encoding="utf-8").splitlines()
    ]
    with patch.object(tms, "today", return_value=date(2026, 12, 21)):
        if hybrid:
            with patch(
                "app.ai.call", side_effect=RuntimeError("Offline routing audit")
            ) as blocked:
                result = evaluate(data)
                result["intercepted_attempts"] = blocked.call_count
                result["network_model_calls"] = 0
        else:
            result = evaluate(data)
    sql.dispose()
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(str(result)[:1200])
