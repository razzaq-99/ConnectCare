# Owner: Dastageer | Branch: feature/openapi
# Agent: cc-dastageer-dev | Test: python -m scripts.team test dastageer
# Work on the TODOs below. Keep the public interface and the owner header.
"""MCP 3 | get_application_status. The dispatcher has already checked ownership."""

from cc.pending import Pending


def progress(s, app):
    # TODO(Dastageer): Load the current application including the active visit,
    # quote, version, documents and dates. Use service.status as a starting point.
    # Return its public fields plus verified_count (integer) and a machine-readable
    # next_step. Map documents -> verify_documents, approved -> select_slot,
    # scheduled -> manage_visit, active -> connected. Use contact_support otherwise.
    # Do not return a street address or login credentials.
    raise Pending("application progress")
