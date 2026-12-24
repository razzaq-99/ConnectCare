# Owner: Shahbaz | Branch: feature/custom-mcp
# Agent: cc-shahbaz-dev | Test: python -m scripts.team test shahbaz
# Work on the TODOs below. Keep the public interface and the owner header.
"""MCP 5 | schedule_installation. Only the approval layer supplies commit=True."""

from cc.db import require
from cc.installations import rules
from cc.installations.models import Booking
from cc.installations.service import active


def schedule(s, app, area, params, commit):
    require(app.state == "approved", "Application approval is required.")
    require(app.approved is not None, "Application approval is required.")
    require(active(s, app) is None, "This application already has a booking.")
    require(
        app.version == params["version"],
        "Application changed. Review the latest version.",
    )

    target = rules.open_target(
        s, app, area, params, commit, reserved=False
    )
    booking = None
    if not commit:
        return rules.snapshot(s, booking, target, params)

    booking = Booking(app_id=app.id, slot_id=target.id, state="scheduled")
    s.add(booking)
    target.version += 1
    area.ports -= 1
    app.state = "scheduled"
    s.flush()
    return rules.receipt(s, app, booking)
