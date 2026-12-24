# Owner: Shahbaz | Branch: feature/custom-mcp
# Agent: cc-shahbaz-dev | Test: python -m scripts.team test shahbaz
# Work on the TODOs below. Keep the public interface and the owner header.
"""MCP 2 | create_connection_application. Approval is enforced in assistant/approvals.py."""

from cc.pending import Pending


def apply(s, addr, area, args, commit):
    # TODO(Shahbaz): Check args["address_id"] matches addr.id (404). Load the offer
    # through cc.packages.service.offer(s, package_id, lock=commit). Compare quote_version
    # and initial_pkr against args (409). Call cc.coverage.service.eligible for the speed.
    # Preview (commit=False) must return {"quote": quote} with zero writes.
    # On confirmed execution create Application(state="documents", quote=..., created=now().date())
    # for this address and plan. Flush, add a missing Document per service.DOCUMENTS entry.
    # Return application_id, stage and version. The caller handles locks, replay and commit.
    raise Pending("new connection application")
