# Owner: Dastageer | Branch: feature/openapi
# Agent: cc-dastageer-dev | Test: python -m scripts.team test dastageer
# Work on the TODOs below. Keep the public interface and the owner header.
"""The authenticated coverage handler already exists in cc/api.py."""

from cc.pending import Pending


def specification(base):
    # TODO(Dastageer): Build an OpenAPI 3.0.3 dict with info, servers (trim trailing /)
    # and exactly GET /coverage/check. operationId=checkCoverage. Require city and area
    # string query parameters. Document 200 application/json with string area, city,
    # checked_at, boolean fiber_available, survey_required, integer max_mbps, free_ports.
    # Include a 404 response for unknown locations. No profile, write or auth operations.
    # The native agent supplies managed identity separately. Test without deploying.
    raise Pending("coverage OpenAPI specification")
