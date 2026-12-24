# Owner: Rizwan | Branch: feature/rag-search
# Agent: cc-rizwan-dev | Test: python -m scripts.team test rizwan
# TODO(Rizwan): Add an edge case for your implementation. Keep these acceptance checks.
from cc.knowledge import retrieval
from tests.members.support import call, confirm, home, ports, preview, succeed


def test_keyword_and_vector_search(monkeypatch):
    calls = []

    def encode(texts):
        calls.append(texts)
        return [[0.1, 0.2]]

    monkeypatch.setattr(retrieval, "embeddings", encode)
    rows = retrieval.cases()[:3]

    class Client:
        def search(self, **kwargs):
            self.args = kwargs
            return [dict(item, vector=[0.1], score=2) for item in rows]

    client = Client()
    filters = {"area": "King's Road", "building": "house"}
    for hybrid in (False, True):
        hits = retrieval.search_index(client, "cabinet", filters, hybrid)
        assert hits == rows
        assert client.args["top"] == 3 and client.args["search_text"] == "cabinet"
        assert (
            "King''s Road" in client.args["filter"] and "house" in client.args["filter"]
        )
        if hybrid:
            vector = client.args["vector_queries"][0]
            assert vector.fields == "vector" and vector.k_nearest_neighbors == 20
            assert calls == [["cabinet"]]
        else:
            assert not calls and not client.args.get("vector_queries")


def test_move_preserves_port_and_booking(users):
    old, _ = users
    before = home(old)["application"]["visit"]
    target = home(old)["slots"][0]["slot_id"]
    args = {
        "booking_id": before["booking_id"],
        "version": before["version"],
        "slot_id": target,
    }
    key = preview(old, "reschedule_installation", **args)
    assert home(old)["application"]["visit"] == before
    after = succeed(confirm(old, key))
    assert after == succeed(confirm(old, key))
    assert (
        after["visit"]["slot_id"] == target
        and after["booking_id"] == before["booking_id"]
    )
    assert after["version"] == before["version"] + 1 and ports(old) == 12
    assert call(old, "reschedule_installation", **args).status_code == 409
