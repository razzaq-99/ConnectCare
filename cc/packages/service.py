# Owner: Quratulain | Branch: feature/function-tools
# Agent: cc-quratulain-dev | Test: python -m scripts.team test quratulain
from sqlalchemy import select

from cc.coverage.service import area_row
from cc.db import require

from .models import Package


def estimate_bandwidth(work_sessions: int, streams: int, spare_mbps: int = 10):
    work_mbps = 10
    stream_mbps = 20
    required_mbps = work_sessions * work_mbps + streams * stream_mbps + spare_mbps
    return {
        "required_mbps": required_mbps,
        "assumptions": {
            "work_mbps": work_mbps,
            "stream_mbps": stream_mbps,
            "spare_mbps": spare_mbps,
        },
    }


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
    require(
        connection_type.lower().strip() == "fiber",
        "Only fiber connections are supported.",
        409,
    )
    a = area_row(s, area)
    rows = s.scalars(
        select(Package)
        .where(Package.speed <= a.limit)
        .order_by(Package.price, Package.speed)
    ).all()
    return {
        "area": a.name,
        "city": a.city,
        "packages": [calculate_initial_cost(p) for p in rows],
        "survey_required": a.survey,
        "free_ports": a.ports,
    }


def recommend_package(s, area, required_mbps, budget_pkr):
    data = catalog(s, area)
    if data["survey_required"]:
        return {
            "offer": None,
            "reason": "A site survey is required before recommending a package.",
        }
    if data["free_ports"] <= 0:
        return {
            "offer": None,
            "reason": "No free ports are currently available in this area.",
        }
    matches = [
        p
        for p in data["packages"]
        if p["speed_mbps"] >= required_mbps and p["monthly_pkr"] <= budget_pkr
    ]
    if not matches:
        return {
            "offer": None,
            "reason": (
                f"No matching package meets {required_mbps} Mbps "
                f"within PKR {budget_pkr} per month."
            ),
        }
    cheapest = min(matches, key=lambda p: (p["monthly_pkr"], p["speed_mbps"]))
    return {"offer": cheapest}