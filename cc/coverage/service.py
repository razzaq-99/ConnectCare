# Shared starter code | Reviewer: Dastageer. Coordinate interface changes before editing.
from sqlalchemy import func, select

from cc.db import now, require

from .models import Area


def area_row(s, area, city="Lahore", lock=False):
    q = select(Area).where(
        func.lower(Area.name) == area.lower().strip(),
        func.lower(Area.city) == city.lower().strip(),
    )
    a = s.scalar(q.with_for_update() if lock else q)
    require(a, "Coverage is unknown here. Choose a supported area.", 404)
    return a


def coverage(s, area, city="Lahore"):
    a = area_row(s, area, city)
    return {
        "city": a.city,
        "area": a.name,
        "fiber_available": bool(a.limit > 0 and not a.survey),
        "free_ports": a.ports,
        "max_mbps": a.limit,
        "survey_required": a.survey,
        "checked_at": now().isoformat(timespec="seconds"),
    }


def eligible(a, speed, reserved=False):
    require(not a.survey, "A site survey is required before booking.")
    require(0 < speed <= a.limit, "This speed is unavailable at your address.")
    require(
        reserved or a.ports > 0,
        "All ports are in use. Ask about a waitlist or try again later.",
    )
