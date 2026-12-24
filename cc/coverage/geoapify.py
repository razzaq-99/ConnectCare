# Owner: Bashkan | Branch: feature/geoapify
# Agent: cc-bashkan-dev | Test: python -m scripts.team test bashkan
# Work on the TODOs below. Keep the public interface and the owner header.
"""Live lookup is optional. Keep customer information out of all provider requests."""

import httpx

from cc.config import cfg
from cc.db import require
from cc.pending import Pending

URL = "https://api.geoapify.com/v1/mcp"
GEO_TOOLS = ["geocode_address", "reverse_geocode_coordinates", "get_timezone"]


async def locate(area):
    require(
        cfg.geoapify_api_key,
        "Geoapify is disabled. ISP inventory is still available.",
        503,
    )
    # TODO(Bashkan): Use httpx.AsyncClient with a short timeout and x-api-key header.
    # POST JSON-RPC 2.0 tools/call for geocode_address, query "<area>, Lahore, Pakistan",
    # country_codes=["pk"], limit=1. Parse result.structuredContent.results, reject
    # isError, empty data and malformed coordinates via Rejected(public_message,502).
    # Return label (formatted address), lat and lon as numbers for the public area.
    # Never send the saved address or leak tokens in the URL, errors or logs.
    # Use the supplied Client alias so the test can replace the transport.
    raise Pending("Geoapify lookup")


Client = httpx.AsyncClient
