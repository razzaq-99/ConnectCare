# Shared starter code | Reviewer: Shahbaz. Coordinate interface changes before editing.
"""Only a human decision from the authenticated REST route can issue a commit capability."""

import time

from sqlalchemy import select

from cc.applications.create import apply
from cc.coverage.service import area_row
from cc.customers.service import records
from cc.db import Rejected, require
from cc.installations.service import plan_visit

from .models import Action

WRITES = (
    "create_connection_application",
    "schedule_installation",
    "reschedule_installation",
    "cancel_installation",
)


def action_for(s, owner, key, lock=False):
    q = select(Action).where(Action.id == key, Action.owner == owner)
    a = s.scalar(q.with_for_update() if lock else q)
    require(a, "Review unavailable.", 404)
    return a


def review(a):
    return {
        "id": a.id,
        "operation": a.operation,
        "expires": a.expires,
        "status": a.status,
        "details": a.snapshot,
    }


def process(s, principal, op, args):
    owner = principal["sub"]
    approval = principal.get("approval")
    if approval:
        a = action_for(s, owner, approval, True)
        require(
            a.operation == op and a.args == args, "The approved action does not match."
        )
        if a.status == "done":
            return a.result
        require(
            a.status == "pending" and a.expires > time.time(),
            "Approval expired or declined. Request another review.",
        )
    _, addr, app = records(s, owner, True)
    area = area_row(s, addr.area, lock=True)

    def evaluate(commit):
        if op == "create_connection_application":
            require(not app, "You already have an open application for this address.")
            return apply(s, addr, area, args, commit)
        require(
            app and args.get("application_id", app.id) == app.id,
            "Application unavailable.",
            404,
        )
        return plan_visit(s, app, area, op, args, commit)

    snap = dict(
        area=addr.area,
        address_version=addr.version,
        street=addr.street,
        application_id=app.id if app else None,
        version=app.version if app else None,
        **evaluate(False),
    )
    if not approval:
        a = Action(
            owner=owner,
            operation=op,
            trace=principal["trace"],
            args=args,
            snapshot=snap,
            expires=int(time.time()) + 600,
        )
        s.add(a)
        s.flush()
        # The model sees no confirmation token and no street address.
        return {"status": "awaiting_customer_review", "operation": op, "saved": False}
    require(snap == a.snapshot, "The details changed. Request a fresh review.")
    result = evaluate(True)
    a.status = "done"
    a.result = {**result, "status": "confirmed", "operation": op}
    return a.result


def pending(s, owner, trace):
    return [
        review(a)
        for a in s.scalars(
            select(Action).where(
                Action.owner == owner,
                Action.trace == trace,
                Action.status == "pending",
                Action.expires > int(time.time()),
            )
        )
    ]


def decision(s, owner, key, accept):
    a = action_for(s, owner, key, True)
    if a.status == "done":
        return a.result
    if not accept:
        if a.status == "pending":
            a.status = "declined"
        return {"status": "declined"}
    if a.status != "pending" or a.expires <= time.time():
        raise Rejected("Approval expired or declined. Request another review.")
    return (a.operation, a.args)
