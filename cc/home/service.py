# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
from sqlalchemy import select

from cc.applications.service import status
from cc.config import cfg
from cc.coverage.models import Area
from cc.customers.service import details, records
from cc.db import now
from cc.installations.models import Booking, Slot
from cc.installations.service import slot_details
from cc.packages.models import Package
from cc.packages.service import calculate_initial_cost


def home(s, owner):
    p = details(s, owner, private=True)
    _, addr, app = records(s, owner)
    areas = s.scalars(select(Area).order_by(Area.name))
    plans = s.scalars(select(Package).order_by(Package.speed))
    booked = select(Booking.slot_id).where(Booking.state == "scheduled")
    slots = s.scalars(
        select(Slot)
        .where(
            Slot.area == addr.area,
            Slot.start > now().replace(tzinfo=None),
            ~Slot.id.in_(booked),
        )
        .order_by(Slot.start)
        .limit(30)
    )
    return {
        "profile": p,
        "application": status(s, app) if app else None,
        "areas": [[a.name, a.ports, a.limit, a.survey] for a in areas],
        "quotes": [calculate_initial_cost(o) for o in plans],
        "slots": [slot_details(st) for st in slots],
        "mode": cfg.agent_mode,
        "geo": bool(cfg.geoapify_api_key),
        "greeting": "Good morning"
        if now().hour < 12
        else "Good afternoon"
        if now().hour < 18
        else "Good evening",
    }
