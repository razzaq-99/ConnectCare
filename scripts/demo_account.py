# Shared starter code | Reviewer: Iftikhar. Coordinate interface changes before editing.
"""Enable a seeded customer once, with an operator-chosen password."""

import time
from argparse import ArgumentParser
from getpass import getpass

from sqlalchemy import select

from cc.accounts.models import Account
from cc.accounts.service import hash_password
from cc.customers.models import Customer
from cc.db import Session


def enable(persona, password):
    owner = {"returning": "CC-2048", "new": "CC-2049"}[persona]
    with Session.begin() as s:
        c = s.get(Customer, owner, with_for_update=True)
        if not c:
            raise SystemExit("Run setup first.")
        if s.get(Account, owner):
            raise SystemExit(
                "This account already has a login. Existing passwords are preserved."
            )
        email = c.email.strip().casefold()
        if s.scalar(select(Account.owner).where(Account.email == email)):
            raise SystemExit("The email is already assigned. No changes made.")
        s.add(
            Account(
                owner=owner,
                email=email,
                password_hash=hash_password(password),
                created=int(time.time()),
            )
        )
    return email


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("persona", choices=["returning", "new"])
    args = p.parse_args()
    password = getpass("Choose a test password (15 to 128 characters): ")
    if not 15 <= len(password) <= 128 or not password.strip():
        raise SystemExit("Choose 15 to 128 characters.")
    if password != getpass("Repeat password: "):
        raise SystemExit("Passwords did not match.")
    print("Login enabled for", enable(args.persona, password))
