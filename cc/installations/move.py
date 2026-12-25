# Owner: Rizwan | Branch: feature/rag-search
# Agent: cc-rizwan-dev | Test: python -m scripts.team test rizwan
# Work on the TODOs below. Keep the public interface and the owner header.
"""MCP 8 | reschedule_installation. Only the approval layer supplies commit=True."""

from cc.installations import rules
from cc.installations.models import Slot


def move(s, app, area, params, commit):
    booking = rules.owned_booking(s, app, params)
    target = rules.open_target(s, app, area, params, commit, reserved=True)
    if not commit:
        return rules.snapshot(s, booking, target, params)

    old_slot = s.get(Slot, booking.slot_id, with_for_update=True)
    booking.slot_id = target.id
    booking.version += 1
    if old_slot:
        old_slot.version += 1
    target.version += 1
    return rules.receipt(s, app, booking)


