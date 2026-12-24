# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
from time import monotonic

from cc.config import cfg
from cc.coverage.service import area_row
from cc.db import Session, require, uid

from .approvals import pending
from .models import Conversation


async def respond(owner, text, key, area):
    trace = uid()
    start = monotonic()
    with Session.begin() as s:
        if area:
            area = area_row(s, area).name
        if key:
            row = s.get(Conversation, key)
            require(
                row and row.owner == owner and row.mode == cfg.agent_mode,
                "Conversation unavailable.",
                404,
            )
        else:
            row = Conversation(owner=owner, mode=cfg.agent_mode)
            s.add(row)
            s.flush()
        cid, remote = row.id, row.remote
    if cfg.agent_mode == "foundry":
        from .foundry import ask

        result, remote = await ask(owner, trace, remote, text, area)
    else:
        from cc.db import Rejected

        from .local import answer

        try:
            result = await answer(owner, trace, text, area)
        except Rejected as exc:
            if exc.status != 501:
                raise
            result = {"answer": exc.message, "calls": [], "citations": []}
    with Session.begin() as s:
        row = s.get(Conversation, cid, with_for_update=True)
        row.remote = remote
        reviews = pending(s, owner, trace)
        if reviews:
            result["answer"] = (
                "Please review the proposed change. Nothing has been saved yet."
            )
        result.update(
            trace=trace,
            mode=cfg.agent_mode,
            elapsed_ms=round((monotonic() - start) * 1000),
        )
        row.messages = (row.messages + [{"question": text, **result}])[-40:]
        return {**result, "conversation": cid, "reviews": reviews}
