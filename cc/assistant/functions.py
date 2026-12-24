# Shared starter code | Reviewer: Quratulain. Coordinate interface changes before editing.
"""Schemas and dispatch for the three business functions plus separate RAG and bridge adapters."""

import asyncio

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from cc.config import cfg
from cc.coverage.geoapify import locate
from cc.coverage.service import area_row, coverage
from cc.db import Rejected, Session, require
from cc.knowledge.retrieval import search_installation_cases
from cc.packages.service import estimate_bandwidth, offer, recommend_package

from .client import invoke
from .mcp_server import TOOLS


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Demand(Input):
    work_sessions: int = Field(ge=0, le=100)
    streams: int = Field(ge=0, le=100)
    spare_mbps: int = Field(10, ge=0, le=1000)


class Recommend(Input):
    area: str = Field(min_length=2, max_length=60)
    required_mbps: int = Field(ge=1, le=10000)
    budget_pkr: int = Field(ge=0, le=10000000)


class Price(Input):
    package_id: str = Field(max_length=50)


class Cases(Input):
    query: str = Field(min_length=2, max_length=400)
    area: str | None = Field(None, max_length=60)
    building: str | None = Field(None, max_length=60)


class Location(Input):
    area: str = Field(min_length=2, max_length=60)


class Coverage(Location):
    city: str = Field(min_length=2, max_length=60)


BUSINESS = {
    "estimate_bandwidth": (
        Demand,
        "Estimate Mbps for simultaneous work sessions and streams.",
    ),
    "recommend_package": (
        Recommend,
        "Select the cheapest eligible live offer within a monthly PKR budget.",
    ),
    "calculate_initial_cost": (
        Price,
        "Calculate the initial PKR total and quote version for a package ID.",
    ),
}
RETRIEVAL = {
    "search_installation_cases": (
        Cases,
        "Search up to three anonymized past cases. Optional building apartment or house. Never policy.",
    )
}
BRIDGE = {
    "checkCoverage": (
        Coverage,
        "Check synthetic ISP coverage by city and area using the same service as GET /coverage/check.",
    )
}
GEOCODE = {
    "resolve_service_area": (
        Location,
        "Resolve a public service area via Geoapify MCP. Never pass street or customer details.",
    )
}


def schemas():
    result = {**BUSINESS, **RETRIEVAL}
    if cfg.tool_transport == "bridge":
        result.update(BRIDGE)
    if cfg.geoapify_api_key and not cfg.geoapify_connection:
        result.update(GEOCODE)
    return result


async def dispatch(owner, trace, name, args):
    try:
        if name in TOOLS:
            require(cfg.tool_transport == "bridge", "Unexpected MCP function.")
            return await invoke(owner, trace, name, args)
        require(name in schemas(), "Unknown tool.")
        values = schemas()[name][0].model_validate(args).model_dump()
        if name == "estimate_bandwidth":
            return estimate_bandwidth(**values)
        if name == "search_installation_cases":
            return {
                "cases": await asyncio.to_thread(search_installation_cases, **values)
            }
        if name == "resolve_service_area":
            with Session() as s:
                canonical = area_row(s, **values).name
            return await locate(canonical)
        with Session() as s:
            if name == "checkCoverage":
                return coverage(s, **values)
            if name == "recommend_package":
                return recommend_package(s, **values)
            if name == "calculate_initial_cost":
                return offer(s, **values)
        return {"error": "Unsupported tool."}
    except ValidationError:
        return {"error": "Invalid tool input. Ask for clarification."}
    except Rejected as e:
        return {"error": e.message}
    except Exception as exc:
        # Do not forward provider exception bodies or request credentials to the model.
        import logging

        logging.getLogger(__name__).warning(
            "Tool %s failed for %s (%s)", name, trace, type(exc).__name__
        )
        return {"error": "Service unavailable. Do not infer a result."}
