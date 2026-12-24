# Owner: Dastageer | Branch: feature/openapi
# Agent: cc-dastageer-dev | Test: python -m scripts.team test dastageer
# TODO(Dastageer): Add an edge case for your implementation. Keep these acceptance checks.
from cc.coverage.openapi import specification
from tests.members.support import call, result, succeed


def test_coverage_contract_matches_fastapi(users):
    old, _ = users
    spec = specification("https://dev.example.org/")
    assert spec["openapi"] == "3.0.3" and spec["servers"] == [
        {"url": "https://dev.example.org"}
    ]
    assert list(spec["paths"]) == ["/coverage/check"]
    endpoint = spec["paths"]["/coverage/check"]
    assert set(endpoint) == {"get"}
    op = endpoint["get"]
    assert op["operationId"] == "checkCoverage"
    assert {
        p["name"] for p in op["parameters"] if p["in"] == "query" and p["required"]
    } == {"city", "area"}
    assert "404" in op["responses"]
    props = op["responses"]["200"]["content"]["application/json"]["schema"][
        "properties"
    ]
    live = succeed(
        old.get("/coverage/check", params={"city": "Lahore", "area": "Cantt"})
    )
    assert props.keys() == live.keys() and live["free_ports"] == 0
    assert (
        props["free_ports"]["type"] == "integer"
        and props["survey_required"]["type"] == "boolean"
    )
    assert succeed(old.get("/coverage/openapi.json"))["paths"] == spec["paths"]


def test_private_application_progress(users):
    old, new = users
    assert (
        call(new, "get_application_status", application_id="CC-1086").status_code == 404
    )
    data = result(old, "get_application_status", application_id="CC-1086")
    assert data["stage"] == "scheduled" and data["next_step"] == "manage_visit"
    assert data["verified_count"] == 3 and data["visit"]["booking_id"] == "B-1086"
    assert data["quote"]["initial_pkr"] == 10800 and "street" not in data
