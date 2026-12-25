"""Independent synthetic check. Never reads the pilot or sends labels."""

from app import ai, config
from scripts.benchmark import LANG, request
import argparse, json, statistics, time, math
from collections import Counter

SAMPLES = [
    (
        "info",
        [
            "where is my package please",
            "सामान कहाँ है",
            "mera parcel kab ayega please",
            "பொருள் எப்போது வரும்",
        ],
    ),
    (
        "human",
        [
            "please contact manager",
            "शिकायत अधिकारी से बात करना",
            "mujhe manager se baat karna hai",
            "அதிகாரி உதவி வேண்டும்",
        ],
    ),
    (
        "reattempt",
        [
            "missed courier please deliver again",
            "कल दुबारा भेजना",
            "kal dobara parcel bhejo",
            "நாளை மீண்டும் வரவும்",
        ],
    ),
    (
        "payment-mode",
        [
            "want digital payment instead",
            "ऑनलाइन भुगतान चाहिए",
            "mujhe online payment karna hai",
            "ஆன்லைனில் பணம் செலுத்த",
        ],
    ),
    (
        "address",
        [
            "please fix wrong location",
            "पार्सल का पता गलत बदलो",
            "ghar ka pata galat hai badlo",
            "புதிய முகவரி மாற்றவும்",
        ],
    ),
    (
        "rto",
        [
            "please take package back",
            "सामान वापस भेजना",
            "parcel wapas bhejna please",
            "பொருள் திருப்பி அனுப்பவும்",
        ],
    ),
]


def examples():
    for intent, phrases in SAMPLES:
        for lang, phrase in zip(LANG, phrases, strict=True):
            terms = ai.minimize(phrase)
            assert len(terms) >= 2
            yield lang, intent, ai.payload(lang, "waiting", terms)


def run(model):
    valid = tokens = 0
    times = []
    correct = Counter()
    for i, (lang, label, content) in enumerate(examples()):
        if i:
            time.sleep(15)
        start = time.monotonic()
        try:
            raw, n = request("gemini", model, content)
        except Exception as exc:
            raise SystemExit(
                f"Stopped at {i + 1} {type(exc).__name__} {getattr(exc, 'code', None)}"
            ) from None
        times.append(round(1000 * (time.monotonic() - start)))
        tokens += n
        try:
            answer = ai.Proposal.model_validate_json(raw)
        except ValueError:
            continue
        valid += 1
        correct[lang] += int(
            answer.language == lang
            and answer.intent == label
            and answer.confidence >= 0.85
        )
        if (i + 1) % 4 == 0:
            print("Completed", i + 1, flush=True)
    print(
        json.dumps(
            dict(
                model=model,
                correct=dict(correct),
                valid=valid,
                total=len(times),
                tokens=tokens,
                median_ms=statistics.median(times),
                p95_ms=sorted(times)[math.ceil(0.95 * len(times)) - 1],
            )
        )
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--free-plan-confirmed", required=True, action="store_true")
    p.add_argument(
        "--model",
        choices=["gemini-3.1-flash-lite", "gemini-3.5-flash-lite"],
        required=True,
    )
    args = p.parse_args()
    if not config.get("GEMINI_API_KEY"):
        raise SystemExit("No key")
    run(args.model)
