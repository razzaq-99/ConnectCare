# Owner: Shahbaz | Branch: feature/custom-mcp
# Agent: cc-shahbaz-dev | Test: python -m scripts.team test shahbaz
# Work on the TODOs below. Keep the public interface and the owner header.
"""MCP 2 | create_connection_application. Approval is enforced in assistant/approvals.py."""

from cc.applications.models import Application, Document
from cc.applications.service import DOCUMENTS
from cc.coverage.service import eligible
from cc.db import now, require
from cc.packages.service import offer


def apply(s, addr, area, args, commit):
    require(args["address_id"] == addr.id, "Address unavailable.", 404)

    quote = offer(s, args["package_id"], lock=commit)
    require(
        args["quote_version"] == quote["quote_version"],
        "The package quote changed. Refresh the offer.",
    )
    require(
        args["initial_pkr"] == quote["initial_pkr"],
        "The initial price changed. Refresh the offer.",
    )
    eligible(area, quote["speed_mbps"])

    if not commit:
        return {"quote": quote}

    app = Application(
        address_id=addr.id,
        package_id=args["package_id"],
        state="documents",
        quote=quote,
        created=now().date(),
    )
    s.add(app)
    s.flush()
    s.add_all(Document(app_id=app.id, name=name, state="missing") for name in DOCUMENTS)
    s.flush()
    return {
        "application_id": app.id,
        "stage": app.state,
        "version": app.version,
    }
