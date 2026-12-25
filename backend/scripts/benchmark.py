"""Paced, opt-in model comparison. Only synthetic, minimized terms leave this process."""

import argparse, json, time, statistics
from collections import Counter
from app import ai, config

SAMPLES = {
    "reattempt": [
        "please bring parcel again",
        "फिर से पार्सल भेजो",
        "parcel dobara bhejna",
        "மீண்டும் பார்சல் அனுப்பவும்",
    ],
    "address": ["change delivery location", "पता बदलो", "pata badlo", "முகவரி மாற்றவும்"],
    "payment-mode": [
        "want pay online",
        "ऑनलाइन भुगतान करना है",
        "online paise dena hai",
        "ஆன்லைனில் பணம் செலுத்த வேண்டும்",
    ],
    "human": [
        "speak supervisor please",
        "अधिकारी से बात करना",
        "manager se baat karna hai",
        "அதிகாரி பேச வேண்டும்",
    ],
    "info": ["where parcel", "पार्सल कहाँ", "parcel kahan hai", "பார்சல் எங்கே"],
    "rto": [
        "return parcel please",
        "पार्सल वापस भेजो",
        "parcel wapas bhejo",
        "பார்சல் திருப்பி அனுப்பு",
    ],
    "reattempt2": ["send courier tomorrow", "कल भेजो", "kal ghar bhejo", "நாளை அனுப்பவும்"],
    "address2": ["wrong address", "गलत पता", "galat pata", "முகவரி தவறு"],
    "human2": [
        "need customer service",
        "मुझे मदद चाहिए",
        "mujhe madad chahiye",
        "உதவி வேண்டும்",
    ],
    "info2": [
        "track delivery",
        "पार्सल कब आएगा",
        "parcel kab ayega",
        "பார்சல் எப்போது வரும்",
    ],
}
LANG = ["en", "hi", "hinglish", "ta"]


def cases():
    for label, texts in SAMPLES.items():
        for lang, t in zip(LANG, texts, strict=True):
            terms = ai.minimize(t)
            assert len(terms) >= 2, (lang, label)
            yield lang, label.rstrip("2"), ai.payload(lang, "waiting", terms)


def request(provider, model, content):
    for attempt in range(3):
        try:
            return ai.call(provider, model, content)
        except Exception as exc:
            status = getattr(exc, "status_code", getattr(exc, "code", None))
            if (
                status not in (500, 502, 503, 504)
                and type(exc).__name__ != "ReadTimeout"
            ) or attempt == 2:
                raise
            print("Transient provider error", status, flush=True)
            time.sleep(20 * (attempt + 1))


def run(provider, model, skip=0):
    if not config.get(provider.upper() + "_API_KEY"):
        raise SystemExit("Missing provider key")
    correct = Counter()
    latency = []
    valid = tokens = 0
    for i, (lang, label, content) in enumerate(cases()):
        if i < skip:
            continue
        if i > skip:
            time.sleep(15 if provider == "gemini" else 8)
        start = time.monotonic()
        try:
            raw, n = request(provider, model, content)
            tokens += n
        except Exception as e:
            print("Partial results", valid, dict(correct), tokens, flush=True)
            raise SystemExit(
                f"Stopped at request {i + 1}: {type(e).__name__}, HTTP {getattr(e, 'status_code', getattr(e, 'code', None))}"
            ) from None
        if i % 4 == 0:
            print("Requests completed", i + 1, flush=True)
        latency.append(round(1000 * (time.monotonic() - start)))
        try:
            v = ai.Proposal.model_validate_json(raw)
        except ValueError:
            continue
        valid += 1
        correct[lang] += int(
            v.intent == label and v.language == lang and v.confidence >= 0.85
        )
    if skip:
        return dict(
            skip=skip,
            valid=valid,
            correct=dict(correct),
            tokens=tokens,
            latency_ms=latency,
        )
    return {
        "requests": len(latency),
        "tokens": tokens,
        "median_ms": statistics.median(latency),
        "p95_ms": sorted(latency)[37],
        "profiles": {
            provider: {
                "model": model,
                "quality": {k: correct[k] / len(SAMPLES) for k in LANG},
                "valid": valid / len(latency),
                "max_call_usd": 0,
            }
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--provider", choices=["groq", "gemini", "openrouter"], default="gemini"
    )
    parser.add_argument("--model")
    parser.add_argument("--free-plan-confirmed", action="store_true", required=True)
    parser.add_argument("--skip", type=int, default=0, choices=range(40))
    args = parser.parse_args()
    if not args.model:
        args.model = config.get(args.provider.upper() + "_MODEL") or (
            "gemini-3.1-flash-lite" if args.provider == "gemini" else ""
        )
    if not args.model:
        parser.error("Specify --model or configure the provider model")
    print(json.dumps(run(args.provider, args.model, args.skip)))
