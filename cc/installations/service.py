# Shared starter code | Reviewer: Shahbaz. Coordinate interface changes before editing.
from datetime import timedelta

from sqlalchemy import select

from cc.applications.models import Document
from cc.db import require

from .models import Booking, Slot


def active(s, app):
    return (
        s.scalar(
            select(Booking).where(
                Booking.app_id == app.id, Booking.state == "scheduled"
            )
        )
        if app
        else None
    )


def slot_details(st):
    start = st.start

    def hour(t):
        return t.strftime("%I %p").lstrip("0")

    return {
        "slot_id": st.id,
        "day": start.strftime("%A"),
        "date": start.date().isoformat(),
        "time": hour(start) + " – " + hour(start + timedelta(hours=2)),
        "timezone": "PKT",
        "start": start.isoformat() + "+05:00",
    }


def visit(s, app):
    b = active(s, app)
    if not b:
        return None
    return dict(
        booking_id=b.id, version=b.version, **slot_details(s.get(Slot, b.slot_id))
    )


def check_documents(s, app):
    rows = s.scalars(select(Document).where(Document.app_id == app.id)).all()
    require(
        bool(rows) and all(d.state == "verified" for d in rows),
        "Complete document verification first.",
    )


def plan_visit(s, app, area, op, params, commit):
    from .cancel import cancel
    from .move import move
    from .schedule import schedule

    handlers = {
        "schedule_installation": schedule,
        "reschedule_installation": move,
        "cancel_installation": cancel,
    }
    return handlers[op](s, app, area, params, commit)
