# Owner: Abdul Razzaq | Branch: feature/agent-sdk
# Agent: cc-abdul-dev | Test: python -m scripts.team test abdul
# Work on the TODOs below. Keep the public interface and the owner header.
"""MCP 9 | cancel_installation. Only the approval layer supplies commit=True."""

from cc.pending import Pending


def cancel(s, app, area, params, commit):
    # TODO(Abdul Razzaq): Use owned_booking to check booking ID/version. Preserve the
    # reason in the preview. On commit set booking.state="cancelled", bump the old
    # slot and booking versions, return exactly one port, set app.state="approved".
    # Keep documents and approval date. Confirming twice must never release two ports.
    # Preview first: return rules.snapshot(s, booking_or_none, target_or_none, params)
    # without writes if commit=False. Use rules.receipt(s, app, booking) on commit.
    # It increments app.version and flushes. Never call s.commit() in this handler.
    # Helpers live in cc.installations.rules. Test with a stale version and a replay.
    raise Pending("cancel installation")
