# Owner: Hamza | Branch: feature/foundry-iq
# Agent: cc-hamza-dev | Test: python -m scripts.team test hamza
# Work on the TODOs below. Keep the public interface and the owner header.
"""MCP 7 | get_document_checklist. The agent may read verification states only."""

from cc.applications import service


def documents(s, app):
    checklist = service.checklist(s, app)
    items = checklist["documents"]
    states = {d["name"]: d["state"] for d in items}

    missing = sorted(
        {name for name in service.DOCUMENTS if states.get(name) != "verified"}
        | {d["name"] for d in items if d["state"] != "verified"}
    )
    complete = (
        bool(items)
        and bool(service.DOCUMENTS)
        and all(states.get(name) == "verified" for name in service.DOCUMENTS)
        and not missing
    )
    next_step = (
        "Documents verified."
        if complete
        else f"Await verification of missing items: {', '.join(missing)}."
    )

    return {
        "documents": items,
        "missing": missing,
        "complete": complete,
        "next": next_step,
    }
