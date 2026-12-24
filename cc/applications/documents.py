# Owner: Hamza | Branch: feature/foundry-iq
# Agent: cc-hamza-dev | Test: python -m scripts.team test hamza
# Work on the TODOs below. Keep the public interface and the owner header.
"""MCP 7 | get_document_checklist. The agent may read verification states only."""

from cc.pending import Pending


def documents(s, app):
    # TODO(Hamza): Use service.checklist(s, app) for this application's records.
    # Return documents, next, missing (alphabetical list of all names not verified)
    # and complete (true only when every required service.DOCUMENTS item is verified).
    # Include required names with no row in missing. An empty set is never verified.
    # Derive next from complete and missing. Do not mutate records or infer approval from IQ.
    raise Pending("document checklist")
