# Owner: Bashkan | Branch: feature/geoapify
# Agent: cc-bashkan-dev | Test: python -m scripts.team test bashkan
# Work on the TODOs below. Keep the public interface and the owner header.
"""MCP 4 | get_available_slots. Read only. All stored slot times are naive PKT."""

from cc.pending import Pending


def available(s, app, area, start_date=None, end_date=None):
    # TODO(Bashkan): Require an approved/scheduled app, check_documents and eligible
    # (a scheduled app already owns a port). Parse inclusive ISO dates, default today
    # through +30 days. Reject reversed or >90-day ranges with Rejected(..., 409).
    # Query this area's future Slot rows, excluding actively scheduled Booking.slot_id
    # values. Return {"slots": [...]} using service.slot_details in time order, at most 60.
    # Import service helpers inside this function to avoid circular imports.
    raise Pending("technician availability")
