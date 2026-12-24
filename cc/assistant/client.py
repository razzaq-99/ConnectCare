# Shared starter code | Reviewer: Shahbaz. Coordinate interface changes before editing.
"""FastAPI and the SDK bridge use the same streamable HTTP contract as native Foundry."""

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

from cc.auth import capability
from cc.config import cfg
from cc.db import Rejected, require

from .mcp_server import TOOLS


async def invoke(owner, trace, name, args, approval=None):
    require(name in TOOLS, "Unknown tool.", 400)
    headers = {"X-ConnectCare-Context": capability(owner, trace, approval)}
    try:
        async with (
            httpx.AsyncClient(headers=headers, timeout=20, trust_env=False) as client,
            streamable_http_client(
                cfg.api_url.rstrip("/") + "/mcp/", http_client=client
            ) as (read, write, _),
            ClientSession(read, write) as session,
        ):
            await session.initialize()
            response = await session.call_tool(name, arguments=args)
    except Exception as exc:
        raise Rejected("MCP service unavailable. Check API_URL.", 503) from exc
    data = response.structuredContent
    require(
        not response.isError and isinstance(data, dict),
        "Invalid parameters for this operation.",
        422,
    )
    if "error" in data:
        raise Rejected(data["error"], data.get("code", 409))
    return data
