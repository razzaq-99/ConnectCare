# Owner: Rizwan | Branch: feature/rag-search
# Agent: cc-rizwan-dev | Test: python -m scripts.team test rizwan
# Work on the TODOs below. Keep the public interface and the owner header.
"""MCP 8 | reschedule_installation. Only the approval layer supplies commit=True."""

from cc.pending import Pending


def move(s, app, area, params, commit):
    # TODO(Rizwan): Use owned_booking to check booking ID/version. Validate the
    # new target with open_target using reserved=True (a move keeps its port).
    # On commit move the existing booking, increment both slot versions and booking
    # version, keep app scheduled and leave port count unchanged.
    # Preview first: return rules.snapshot(s, booking_or_none, target_or_none, params)
    # without writes if commit=False. Use rules.receipt(s, app, booking) on commit.
    # It increments app.version and flushes. Never call s.commit() in this handler.
    # Helpers live in cc.installations.rules. Test with a stale version and a replay.
    raise Pending("move installation")
