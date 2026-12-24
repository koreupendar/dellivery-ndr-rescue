"""Create disposable sandbox events and verify writes without displaying PII."""

from app.config import KEY
from app.db import uid
from app.tms import Carrier, Failure, evidence, days
from time import sleep


def run():
    t = Carrier(KEY)
    print(
        "serviceable",
        t.serves("560038"),
        "reject 000000",
        not t.serves("000000"),
        flush=True,
    )
    for kind, reason, p in [
        (
            "address",
            "ADDRESS_ISSUE",
            dict(
                line1="Flat 22, Test Street",
                landmark="School",
                city="Bengaluru",
                pincode="560038",
            ),
        ),
        (
            "reattempt",
            "CUSTOMER_NOT_REACHABLE",
            dict(date=days()[1], slot="evening", note="Sandbox verification"),
        ),
        ("payment-mode", "COD_NOT_READY", dict(mode="prepaid")),
        ("rto", "CUSTOMER_REFUSED", dict(reason="Synthetic check")),
        ("opt-out", "CUSTOMER_NOT_REACHABLE", {}),
    ]:
        create = uid()
        nonce = uid()
        for i in range(5):
            try:
                record = t.request(
                    "/sandbox/ndr",
                    {
                        "reason_code": reason,
                        "language": "en",
                        "customer_name": "Sandbox Test",
                    },
                    create,
                )
                break
            except Failure as e:
                if not e.retryable or i == 4:
                    raise
                sleep(max(e.delay, 2**i))
        awb = record["awb"]
        for i in range(5):
            try:
                result = t.write(awb, kind, p, nonce)
                if kind == "reattempt":
                    t.write(awb, kind, p, nonce)
                v = t.shipment(awb)
                print(
                    kind,
                    "ack",
                    evidence(kind, p, result),
                    "verified",
                    evidence(kind, p, v),
                    "status",
                    v["status"],
                    "mode",
                    v["payment_mode"],
                    "fields",
                    list(v.get("address", {})),
                    "timeline",
                    [z["event"] for z in v["timeline"]],
                    flush=True,
                )
                break
            except Failure as e:
                print(kind, e.code, flush=True)
                if not e.retryable or i == 4:
                    raise
                sleep(max(e.delay, 2**i))


if __name__ == "__main__":
    run()
