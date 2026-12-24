# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
from sqlalchemy import select

from cc.installations.service import visit

from .models import Document

DOCUMENTS = ("Proof of identity", "Service address", "Building permission")


def checklist(s, app):
    rows = s.scalars(
        select(Document).where(Document.app_id == app.id).order_by(Document.name)
    )
    items = [{"name": d.name, "state": d.state} for d in rows]
    return {
        "documents": items,
        "next": "Await verification of missing items."
        if any(d["state"] != "verified" for d in items)
        else "Documents verified.",
    }


def status(s, app):
    return dict(
        application_id=app.id,
        stage=app.state,
        version=app.version,
        quote=app.quote,
        visit=visit(s, app),
        created=app.created.isoformat(),
        approved=app.approved.isoformat() if app.approved else None,
        **checklist(s, app),
    )
