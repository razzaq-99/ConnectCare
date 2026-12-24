# Owner: Quratulain | Branch: feature/function-tools
# Agent: cc-quratulain-dev | Test: python -m scripts.team test quratulain
# TODO(Quratulain): Add an edge case for your implementation. Keep these acceptance checks.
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
