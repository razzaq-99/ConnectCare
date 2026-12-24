# Owner: Quratulain | Branch: feature/function-tools
# Agent: cc-quratulain-dev | Test: python -m scripts.team test quratulain
# Work on the TODOs below. Keep the public interface and the owner header.
from cc.db import require
from cc.pending import Pending

from .models import Package


def estimate_bandwidth(work_sessions: int, streams: int, spare_mbps: int = 10):
    # TODO(Quratulain): Return required_mbps using 10 Mbps per work call,
    # 20 per stream and spare_mbps. Include assumptions with work_mbps,
    # stream_mbps and spare_mbps. The provided Demand schema validates inputs.
    raise Pending("bandwidth estimate")


def calculate_initial_cost(p):
    return {
        "package_id": p.id,
        "name": p.name,
        "speed_mbps": p.speed,
        "quote_version": p.version,
        "monthly_pkr": p.price,
        "installation_pkr": p.install,
        "router_pkr": p.router,
        "discount_pkr": p.discount,
        "initial_pkr": p.price + p.install + p.router - p.discount,
    }


def offer(s, package_id, lock=False):
    p = s.get(Package, package_id, with_for_update=lock)
    require(p, "Unknown package.", 404)
    return calculate_initial_cost(p)


def catalog(s, area, connection_type="fiber"):
    # TODO(Quratulain): MCP 6 | list_internet_packages. Resolve area_row,
    # reject non-fiber requests, query Package rows within the area speed limit.
    # Return packages (quotes via calculate_initial_cost sorted by price),
    # survey_required and free_ports. Retain the shared quote helper for the UI.
    raise Pending("internet package catalog")


def recommend_package(s, area, required_mbps, budget_pkr):
    # TODO(Quratulain): Use catalog and return {"offer": cheapest_quote}
    # satisfying both speed and monthly budget. For no ports, survey or
    # no eligible plan return offer=None with a useful reason. Begin the
    # budget/speed mismatch reason with "No matching".
    raise Pending("plan recommendation")
