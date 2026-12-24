# Owner: Bashkan | Branch: feature/geoapify
# Agent: cc-bashkan-dev | Test: python -m scripts.team test bashkan
# TODO(Bashkan): Add an edge case for your implementation. Keep these acceptance checks.
import asyncio

import pytest

from cc.assistant.catalog import catalog_tools
from cc.config import cfg
from cc.coverage import geoapify
from cc.db import Rejected
from tests.members.support import call, home, result


def test_slot_discovery(users):
    old, new = users
    current = home(old)["application"]["visit"]["slot_id"]
    rows = result(old, "get_available_slots", application_id="CC-1086")["slots"]
    assert 0 < len(rows) <= 60 and all(x["slot_id"] != current for x in rows)
    assert rows == sorted(rows, key=lambda x: x["start"])
    assert call(new, "get_available_slots", application_id="CC-1086").status_code == 404
    assert (
        call(
            old,
            "get_available_slots",
            application_id="CC-1086",
            start_date="2030-02-01",
            end_date="2030-01-01",
        ).status_code
        == 409
    )


def test_external_mcp(monkeypatch):
    monkeypatch.setattr(cfg, "geoapify_api_key", "offline-placeholder")
    data = [{"formatted": "Gulberg III", "lat": 31.5, "lon": 74.3}]

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {"result": {"structuredContent": {"results": data}}}

    async def post(self, url, json, headers):
        assert url == geoapify.URL and headers["x-api-key"] == "offline-placeholder"
        assert (
            json["method"] == "tools/call"
            and json["params"]["name"] == "geocode_address"
        )
        assert json["params"]["arguments"]["query"] == "Gulberg III, Lahore, Pakistan"
        return Response()

    monkeypatch.setattr(geoapify.httpx.AsyncClient, "post", post)
    assert asyncio.run(geoapify.locate("Gulberg III"))["lat"] == 31.5
    data.clear()
    with pytest.raises(Rejected) as failure:
        asyncio.run(geoapify.locate("Gulberg III"))
    assert failure.value.status == 502


def test_catalog_opt_in(monkeypatch):
    assert catalog_tools(cfg) == []
    monkeypatch.setattr(cfg, "enable_web_search", True)
    monkeypatch.setattr(cfg, "enable_code_interpreter", True)
    assert {t.as_dict()["type"] for t in catalog_tools(cfg)} == {
        "web_search",
        "code_interpreter",
    }
    monkeypatch.setattr(cfg, "outlook_connection", "test")
    monkeypatch.setattr(cfg, "outlook_draft_tool", "send_mail")
    with pytest.raises(ValueError):
        catalog_tools(cfg)
