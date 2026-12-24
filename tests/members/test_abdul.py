# Owner: Abdul Razzaq | Branch: feature/agent-sdk
# Agent: cc-abdul-dev | Test: python -m scripts.team test abdul
# TODO(Abdul Razzaq): Add an edge case for your implementation. Keep these acceptance checks.
from types import SimpleNamespace as Item

from cc.assistant.agent import INSTRUCTIONS
from cc.assistant.foundry import evidence
from tests.members.support import call, confirm, home, ports, preview, succeed


def test_source_labels():
    item = Item(
        type="message",
        content=[
            Item(
                annotations=[
                    Item(title="CC-P02", url="ignored"),
                    Item(filename="fees.txt"),
                    Item(),
                    Item(title="CC-P02"),
                    Item(url="x" * 230),
                ]
            ),
            Item(),
        ],
    )
    assert evidence(item) == ["CC-P02", "fees.txt", "x" * 220]
    cases = {"cases": [{"id": "CASE-002"}, {}, {"id": "CASE-002"}, {"id": "CASE-001"}]}
    assert evidence(Item(type="function_call"), cases) == ["CASE-002", "CASE-001"]


def test_routing_instructions():
    for key in [
        "knowledge_base_retrieve",
        "search_installation_cases",
        "get_document_checklist",
        "estimate_bandwidth",
        "recommend_package",
        "calculate_initial_cost",
    ]:
        assert key in INSTRUCTIONS, key


def test_cancel_after_review_only(users):
    old, new = users
    params = {"booking_id": "B-1086", "version": 1, "reason": "Travel"}
    assert (
        call(old, "cancel_installation", **(params | {"version": 2})).status_code == 409
    )
    key = preview(old, "cancel_installation", **params)
    assert home(old)["application"]["visit"] and ports(old) == 12
    assert confirm(new, key).status_code == 404
    first = succeed(confirm(old, key))
    assert succeed(confirm(old, key)) == first
    assert first["stage"] == "approved" and first["visit"] is None
    assert ports(old) == 13 and home(old)["application"]["approved"]
