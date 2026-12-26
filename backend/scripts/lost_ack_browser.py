"""Offline browser run against a fake carrier that applies writes and loses every acknowledgement."""

import sys, httpx, datetime
from unittest.mock import patch
from scripts.browser_carrier import run

records = {}
writes = {}


def fake(self, method, url, **opts):
    path = url.split("/v1/")[1]
    body = opts.get("json")
    if path == "sandbox/tenants":
        return httpx.Response(
            201, json={"api_key": "test-only"}, request=httpx.Request(method, url)
        )
    if path == "sandbox/ndr":
        x = "SYN" + str(len(records))
        records[x] = dict(
            awb=x,
            ndr_id=x,
            brand="Synthetic",
            status="NDR",
            payment_mode="COD",
            cod_amount=150,
            reason_code=body["reason_code"],
            address={"city": "Bengaluru"},
            attempt_no=1,
            attempted_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            customer={},
        )
        return httpx.Response(200, json={"awb": x})
    if path == "ndr":
        return httpx.Response(200, json={"data": [records[opts["params"]["awb"]]]})
    if path.startswith("pincodes/"):
        return httpx.Response(200, json={"valid": True, "serviceable": True})
    row = records[path.split("/")[1]]
    if method == "GET":
        return httpx.Response(200, json=row)
    kind = path.split("/")[-1]
    nonce = opts["headers"]["Idempotency-Key"]
    if kind not in writes:
        writes[kind] = nonce
        if kind == "reattempt":
            row.update(next_attempt=body, status="REATTEMPT_SCHEDULED")
        elif kind == "address":
            row.update(address=body)
        elif kind == "payment-mode":
            row.update(payment_mode="PREPAID_PENDING")
        elif kind == "rto":
            row.update(status="RTO_CONFIRMED")
        elif kind == "opt-out":
            row.update(opted_out=True)
        else:
            raise AssertionError()
    assert writes[kind] == nonce
    return httpx.Response(500, json={})


if __name__ == "__main__":
    with (
        patch.object(httpx.Client, "request", fake),
        patch.object(sys, "argv", ["browser", "--create-five-test-events"]),
    ):
        run()
    assert len(writes) == len(records) == 5
    print("Offline lost-ack carrier drill verified", len(writes))
