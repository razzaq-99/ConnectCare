# Owner: Quratulain | Branch: feature/function-tools
# Agent: cc-quratulain-dev | Test: python -m scripts.team test quratulain
import asyncio

from cc.assistant.functions import dispatch
from cc.db import Session
from cc.packages.service import estimate_bandwidth, recommend_package
from tests.members.support import call, result


def test_bandwidth_and_sdk_dispatch():
    assert estimate_bandwidth(2, 2)["required_mbps"] == 70
    assert estimate_bandwidth(0, 1, 5)["required_mbps"] == 25
    assert (
        asyncio.run(
            dispatch(
                "CC-2048", "t", "estimate_bandwidth", {"work_sessions": 1, "streams": 1}
            )
        )["required_mbps"]
        == 40
    )


def test_eligible_packages(users):
    old, _ = users
    data = result(old, "list_internet_packages", area="Gulberg III")
    assert [p["package_id"] for p in data["packages"]] == ["P50", "P75", "P100"]
    assert data["packages"][1]["initial_pkr"] == 10800 and data["free_ports"] == 12
    assert (
        call(
            old, "list_internet_packages", area="Cantt", connection_type="dsl"
        ).status_code
        == 409
    )


def test_cheapest_and_unavailable():
    with Session() as s:
        assert (
            recommend_package(s, "Gulberg III", 70, 5000)["offer"]["package_id"]
            == "P75"
        )
        for place, budget in [
            ("Cantt", 9000),
            ("Jail Road", 9000),
            ("Gulberg III", 4000),
        ]:
            data = recommend_package(s, place, 70, budget)
            assert data["offer"] is None and data["reason"]


def test_edge_cases():
    bw = estimate_bandwidth(0, 0, 10)
    assert bw["required_mbps"] == 10
    assert bw["assumptions"] == {
        "work_mbps": 10,
        "stream_mbps": 20,
        "spare_mbps": 10,
    }
    with Session() as s:
        low_budget = recommend_package(s, "Gulberg III", 70, 4000)
        assert low_budget["offer"] is None
        assert low_budget["reason"].startswith("No matching")