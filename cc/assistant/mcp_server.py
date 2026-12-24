# Shared starter code | Reviewer: Shahbaz. Coordinate interface changes before editing.
"""A stateless HTTP server with exactly nine explicitly registered operations."""

from typing import Any
from urllib.parse import urlsplit

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from sqlalchemy.exc import IntegrityError

from cc.applications.documents import documents
from cc.applications.progress import progress
from cc.config import cfg
from cc.coverage.service import area_row
from cc.customers.context import customer_context
from cc.customers.service import records
from cc.db import Rejected, Session, require
from cc.installations.availability import available
from cc.packages.service import catalog

from .approvals import WRITES, process

hosts = ["localhost:*", "127.0.0.1:*", "[::1]:*", "testserver"]
if cfg.public_api_url:
    hosts.append(urlsplit(cfg.public_api_url).netloc)
server = FastMCP(
    "connectcare-mcp",
    stateless_http=True,
    json_response=True,
    streamable_http_path="/",
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=True, allowed_hosts=hosts
    ),
)


def execute(op, args):
    who = server.get_context().request_context.request.state.principal
    owner = who["sub"]
    try:
        with Session.begin() as s:
            if op in WRITES:
                return process(s, who, op, args)
            require(not who.get("approval"), "Invalid scope.", 403)
            if op == "get_customer_details":
                return customer_context(s, owner)
            if op == "list_internet_packages":
                return catalog(s, **args)
            _, addr, app = records(s, owner)
            require(
                app and app.id == args["application_id"],
                "Application unavailable.",
                404,
            )
            if op == "get_application_status":
                return progress(s, app)
            if op == "get_document_checklist":
                return documents(s, app)
            return available(
                s, app, area_row(s, addr.area), args["start_date"], args["end_date"]
            )
    except Rejected as e:
        return {"error": e.message, "code": e.status}
    except (ValueError, OverflowError):
        return {"error": "Use valid dates in YYYY-MM-DD format.", "code": 422}
    except IntegrityError:
        return {"error": "Availability changed. Review your selection.", "code": 409}


# Iftikhar implements this tool in cc/customers/context.py. Keep its signature stable.
@server.tool()
def get_customer_details() -> dict[str, Any]:
    """Get the signed-in customer's saved area, address ID and current application reference."""
    return execute("get_customer_details", {})


# Shahbaz implements this tool in cc/applications/create.py. Keep its signature stable.
@server.tool()
def create_connection_application(
    address_id: str, package_id: str, quote_version: int, initial_pkr: int
) -> dict[str, Any]:
    """Propose a new application for the saved address and exact quote. Requires a separate UI confirmation."""
    return execute("create_connection_application", locals())


# Dastageer implements this tool in cc/applications/progress.py. Keep its signature stable.
@server.tool()
def get_application_status(application_id: str) -> dict[str, Any]:
    """Read stage, version, document progress, quote and booking for your application."""
    return execute("get_application_status", locals())


# Bashkan implements this tool in cc/installations/availability.py. Keep its signature stable.
@server.tool()
def get_available_slots(
    application_id: str, start_date: str | None = None, end_date: str | None = None
) -> dict[str, Any]:
    """List open technician slots for your approved application, inclusive YYYY-MM-DD dates in PKT."""
    return execute("get_available_slots", locals())


# Shahbaz implements this tool in cc/installations/schedule.py. Keep its signature stable.
@server.tool()
def schedule_installation(
    application_id: str, version: int, slot_id: str
) -> dict[str, Any]:
    """Propose booking an open slot with the current application version. Requires UI confirmation."""
    return execute("schedule_installation", locals())


# Quratulain implements this tool in cc/packages/service.py. Keep its signature stable.
@server.tool()
def list_internet_packages(area: str, connection_type: str = "fiber") -> dict[str, Any]:
    """Get the current catalog and quote versions in a Lahore service area."""
    return execute("list_internet_packages", locals())


# Hamza implements this tool in cc/applications/documents.py. Keep its signature stable.
@server.tool()
def get_document_checklist(application_id: str) -> dict[str, Any]:
    """Read document names, verification states and next step for your application."""
    return execute("get_document_checklist", locals())


# Rizwan implements this tool in cc/installations/move.py. Keep its signature stable.
@server.tool()
def reschedule_installation(
    booking_id: str, version: int, slot_id: str
) -> dict[str, Any]:
    """Propose moving your booking to another slot using the booking version. Requires UI confirmation."""
    return execute("reschedule_installation", locals())


# Abdul Razzaq implements this tool in cc/installations/cancel.py. Keep its signature stable.
@server.tool()
def cancel_installation(booking_id: str, version: int, reason: str) -> dict[str, Any]:
    """Propose cancelling one specific visit using its booking version and a reason. Requires UI confirmation."""
    if not 1 <= len(reason.strip()) <= 200:
        return {"error": "Supply a short cancellation reason.", "code": 422}
    return execute("cancel_installation", locals())


READS = (
    "get_customer_details",
    "get_application_status",
    "get_available_slots",
    "list_internet_packages",
    "get_document_checklist",
)
TOOLS = READS + WRITES
