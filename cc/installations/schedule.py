# Owner: Shahbaz | Branch: feature/custom-mcp
# Agent: cc-shahbaz-dev | Test: python -m scripts.team test shahbaz
# Work on the TODOs below. Keep the public interface and the owner header.
"""MCP 5 | schedule_installation. Only the approval layer supplies commit=True."""

from cc.pending import Pending


def schedule(s, app, area, params, commit):
    # TODO(Shahbaz): Require an approved app without a booking, matching application
    # version and verified documents. Validate the target with open_target using
    # reserved=False. On commit add a scheduled Booking, increase target.version,
    # consume one port and set app.state to "scheduled". Flush for the new ID.
    # Preview first: return rules.snapshot(s, booking_or_none, target_or_none, params)
    # without writes if commit=False. Use rules.receipt(s, app, booking) on commit.
    # It increments app.version and flushes. Never call s.commit() in this handler.
    # Helpers live in cc.installations.rules. Test with a stale version and a replay.
    raise Pending("schedule installation")
