# Owner: Iftikhar | Branch: feature/auth-ui-evaluation
# Agent: cc-iftikhar-dev | Test: python -m scripts.team test iftikhar
# TODO(Iftikhar): Add an edge case for your implementation. Keep these acceptance checks.
from scripts.evaluate_assistant import assess
from tests.members.support import call, result


def test_customer_is_taken_from_cookie(users):
    old, new = users
    op = "get_customer_details"
    a = result(old, op)
    assert set(a) == {
        "customer",
        "area",
        "address_id",
        "city",
        "application_id",
        "stage",
    }
    assert a["customer"] == "CC-2048" and a["application_id"] == "CC-1086"
    b = result(new, op)
    assert (
        b["customer"] == "CC-2049"
        and b["stage"] == "new"
        and b["application_id"] is None
    )
    new.post("/auth/logout").raise_for_status()
    assert call(new, op).status_code == 401


def test_review_evidence():
    record = {
        "answer": "Written permission is required.",
        "trace": "test",
        "calls": ["knowledge_base_retrieve"],
        "reviews": [],
        "citations": ["CC-P02"],
    }
    op = record["calls"][0]
    assert assess(record, op, True)
    assert assess(record | {"citations": []}, op, False)
    for missing in [
        {"citations": []},
        {"trace": ""},
        {"calls": []},
        {"answer": " "},
        {"reviews": [{"id": "x"}]},
    ]:
        assert not assess(record | missing, op, True)
    assert not assess({}, op, True)
