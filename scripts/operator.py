# Shared starter code | Reviewer: Shahbaz. Coordinate interface changes before editing.
"""Explicit test fixture changes. This is never exposed to an agent or to customers."""

import argparse

from sqlalchemy import select

from cc.applications.models import Document
from cc.assistant import models  # noqa: F401
from cc.customers.service import records
from cc.db import Session, now, require
from cc.installations.service import active
from cc.packages import models as package_models  # noqa: F401


def run(owner, app_id, operation):
    with Session.begin() as s:
        _, _, app = records(s, owner, True)
        require(app and app.id == app_id, "Unknown application.")
        if operation == "verify":
            require(
                app.state == "documents", "Expected an application awaiting documents."
            )
            for row in s.scalars(select(Document).where(Document.app_id == app.id)):
                row.state = "verified"
            app.state = "approved"
            app.approved = now().date()
        else:
            require(app.state == "scheduled", "Expected a scheduled application.")
            visit = active(s, app)
            visit.state = "completed"
            visit.version += 1
            app.state = "active"
        app.version += 1
        print(app.id, app.state)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("operation", choices=["verify", "activate"])
    p.add_argument("application")
    p.add_argument("--owner", default="CC-2049")
    a = p.parse_args()
    run(a.owner, a.application, a.operation)
