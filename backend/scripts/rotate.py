"""Offline field-key migration. Default is a rollback-only verification."""

import argparse
from sqlalchemy import select
from app import config
from app.db import Session, Tenant, Message, Case, Action


def rewrap(session, old, new):
    count = 0
    for cls, column in [
        (Tenant, Tenant.credential),
        (Message, Message.body),
        (Case, Case.pending),
        (Action, Action.payload),
    ]:
        for record in session.scalars(
            select(cls).where(column != "").with_for_update()
        ):
            plaintext = old.decrypt(getattr(record, column.key).encode())
            value = new.encrypt(plaintext)
            if new.decrypt(value) != plaintext:
                raise ValueError("Verification failed")
            setattr(record, column.key, value.decode())
            count += 1
        session.flush()
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--commit-offline", action="store_true")
    args = parser.parse_args()
    new = config.get("NEXT_APP_SECRET")
    if len(new) < 32 or new == config.SECRET:
        raise SystemExit("A distinct NEXT_APP_SECRET is required")
    if args.commit_offline and config.get("MAINTENANCE_CONFIRMED") != "yes":
        raise SystemExit("Pause every writer and verify a backup first")
    with Session() as s:
        n = rewrap(s, config.cipher, config.field_cipher(new))
        if args.commit_offline:
            s.commit()
        else:
            s.rollback()
    print("Committed" if args.commit_offline else "Rolled back", n, "encrypted values")
