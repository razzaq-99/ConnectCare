# Shared starter code | Reviewer: Shahbaz. Coordinate interface changes before editing.
"""Shared validation under a locked customer and area. Members implement state transitions."""

from sqlalchemy import select

from cc.coverage.service import eligible
from cc.db import now, require

from .models import Booking, Slot
from .service import active, check_documents, slot_details, visit


def owned_booking(s, app, params):
    b = active(s, app)
    require(b and b.id == params["booking_id"], "Booking unavailable.", 404)
    require(b.version == params["version"], "Booking changed. Check its status.")
    return b


def open_target(s, app, area, params, commit, *, reserved):
    check_documents(s, app)
    eligible(area, app.quote["speed_mbps"], reserved)
    slot = s.get(Slot, params["slot_id"], with_for_update=commit)
    require(
        slot and slot.area == area.name and slot.start > now().replace(tzinfo=None),
        "Slot unavailable.",
    )
    taken = s.scalar(
        select(Booking.id).where(
            Booking.slot_id == slot.id, Booking.state == "scheduled"
        )
    )
    require(not taken, "Slot taken. Choose another time.")
    return slot


def snapshot(s, booking, target, params):
    return {
        "current": slot_details(s.get(Slot, booking.slot_id)) if booking else None,
        "proposed": slot_details(target) if target else None,
        "slot_version": target.version if target else None,
        "booking_id": booking.id if booking else None,
        "reason": params.get("reason"),
    }


def receipt(s, app, booking):
    app.version += 1
    s.flush()
    return {
        "booking_id": booking.id,
        "application_id": app.id,
        "stage": app.state,
        "version": booking.version,
        "visit": visit(s, app),
    }
