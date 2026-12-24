# Owner: Iftikhar | Branch: feature/auth-ui-evaluation
# Agent: cc-iftikhar-dev | Test: python -m scripts.team test iftikhar
# Work on the TODOs below. Keep the public interface and the owner header.
"""MCP 1 | get_customer_details. Use only the authenticated identity."""

from cc.pending import Pending


def customer_context(s, owner):
    # TODO(Iftikhar): Use cc.customers.service.records(s, owner). Return exactly
    # customer, address_id, area, city, application_id and stage. The city is Lahore.
    # No open application => application_id=None, stage="new". Otherwise use app.state.
    # Keep email, name, street, phone, login data and notification preferences private.
    # Propagate Rejected for an unknown owner. Never take a customer ID from chat.
    raise Pending("customer context")
