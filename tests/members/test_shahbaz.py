# Owner: Shahbaz | Branch: feature/custom-mcp
# Agent: cc-shahbaz-dev | Test: python -m scripts.team test shahbaz
# TODO(Shahbaz): Add an edge case for your implementation. Keep these acceptance checks.
import pytest

from cc.assistant.mcp_server import TOOLS
from cc.assistant.native import native_mcp
from scripts.operator import run
from tests.members.support import call, confirm, home, ports, preview, succeed


def test_remote_contract():
    t = native_mcp("https://api.example.org/", "my-connection", TOOLS).as_dict()
    assert (
        t["server_label"] == "connectcare"
        and t["server_url"] == "https://api.example.org/mcp/"
    )
    assert set(t["allowed_tools"]) == set(TOOLS)
    assert t["headers"] == {"X-ConnectCare-Context": "{{cc_context}}"}
    assert t["project_connection_id"] == "my-connection"
    with pytest.raises(ValueError):
        native_mcp("http://wrong.example.org", "dev", TOOLS)


def test_apply_after_review(users):
    old, new = users
    args = {
        "address_id": "A-2",
        "package_id": "P75",
        "quote_version": 1,
        "initial_pkr": 10800,
    }
    assert (
        call(
            new, "create_connection_application", **(args | {"initial_pkr": 0})
        ).status_code
        == 409
    )
    key = preview(new, "create_connection_application", **args)
    assert home(new)["application"] is None
    assert confirm(old, key).status_code == 404
    submitted = succeed(confirm(new, key))
    assert succeed(confirm(new, key)) == submitted
    state = home(new)["application"]
    assert state["stage"] == "documents" and len(state["documents"]) == 3
    assert all(r["state"] == "missing" for r in state["documents"])
    assert state["quote"]["initial_pkr"] == 10800


def test_schedule_after_verification(users):
    _, new = users
    key = preview(
        new,
        "create_connection_application",
        address_id="A-2",
        package_id="P75",
        quote_version=1,
        initial_pkr=10800,
    )
    ref = succeed(confirm(new, key))["application_id"]
    slot = home(new)["slots"][0]["slot_id"]
    assert (
        call(
            new, "schedule_installation", application_id=ref, version=1, slot_id=slot
        ).status_code
        == 409
    )
    run("CC-2049", ref, "verify")
    key = preview(
        new, "schedule_installation", application_id=ref, version=2, slot_id=slot
    )
    assert ports(new) == 12
    assert succeed(confirm(new, key))["visit"]["slot_id"] == slot
    assert ports(new) == 11


def test_create_rejects_address_mismatch(users):
    _, new = users
    assert (
        call(
            new,
            "create_connection_application",
            address_id="A-1",
            package_id="P75",
            quote_version=1,
            initial_pkr=10800,
        ).status_code
        == 404
    )
