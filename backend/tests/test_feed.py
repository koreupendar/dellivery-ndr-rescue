from app.engine import ingest
from app.db import Session
from app import config as cfg


def test_null_preferred_language(client):
    with Session.begin() as s:
        row = dict(
            awb="null-lang",
            ndr_id="evt",
            brand="Test",
            reason_code="ADDRESS_ISSUE",
            address={"city": "Delhi"},
            attempted_at="2026-12-22T04:00:00Z",
            customer={"preferred_language": None},
            payment_mode="COD",
            cod_amount=899,
            attempt_no=1,
        )
        assert ingest(s, cfg.TENANT, row).lang == "en"
