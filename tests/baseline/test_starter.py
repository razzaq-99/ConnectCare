# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
"""Always runnable, including before the first teammate implements a tool."""

import asyncio
import json
from pathlib import Path

import pytest

from cc.assistant.agent import definition
from cc.assistant.mcp_server import TOOLS, server
from cc.assistant.models import Action
from cc.config import cfg
from cc.db import Session
from cc.pending import Pending
from scripts.publish_agent import check_target
from scripts.team import TEAM, agent_name, files_for


def test_all_tools_assigned_once():
    claimed = [tool for row in TEAM.values() for tool in row[4]]
    assert len(TEAM) == 8 and len(claimed) == len(set(claimed)) == 9
    assert (
        set(TOOLS)
        == set(claimed)
        == {item.name for item in asyncio.run(server.list_tools())}
    )
    files = [path for key in TEAM for path in files_for(key)]
    assert len(set(files)) == len(files)
    for member in TEAM:
        for path in files_for(member):
            assert "Owner: " + TEAM[member][0] in Path(path).read_text(
                encoding="utf-8"
            ), path


def test_agent_preview_without_other_teams(monkeypatch):
    monkeypatch.setattr(cfg, "iq_connection", "")
    spec = asyncio.run(definition()).as_dict()
    assert {t["name"] for t in spec["tools"]} >= set(TOOLS) | {
        "checkCoverage",
        "estimate_bandwidth",
    }
    assert cfg.jwt_secret not in json.dumps(spec)
    assert cfg.mcp_secret not in json.dumps(spec)
    for t in spec["tools"]:
        assert not (
            {"owner", "customer_id", "jwt", "approval"}
            & set(t["parameters"]["properties"])
        )


def test_protect_shared_agent(monkeypatch):
    for member in TEAM:
        monkeypatch.setattr(cfg, "foundry_agent", "connectcare-lite")
        with pytest.raises(ValueError):
            check_target(member)
        monkeypatch.setattr(cfg, "foundry_agent", agent_name(member))
        assert check_target(member) == agent_name(member)


def test_ui_navigation_and_local_chat(users):
    old, new = users
    assert old.get("/me").json()["application"]["visit"]["booking_id"] == "B-1086"
    home = new.get("/me").json()
    assert home["application"] is None and len(home["quotes"]) == 3
    c = (
        new.post("/chat", json={"text": "Coverage in Gulberg III"})
        .raise_for_status()
        .json()
    )
    assert "12 free ports" in c["answer"]
    assert (
        old.post(
            "/chat", json={"text": "Hi", "conversation": c["conversation"]}
        ).status_code
        == 404
    )
    policy = new.post("/chat", json={"text": "Do I need building permission?"}).json()
    assert "CC-P02" in policy["citations"][0]
    assert new.post(
        "/chat", json={"text": "Similar apartment delays", "area": "Gulberg III"}
    ).json()["citations"]


def test_unfinished_write_is_safe(users, monkeypatch):
    from sqlalchemy import select

    import cc.assistant.approvals as approvals

    def unfinished(*args):
        raise Pending("test write")

    monkeypatch.setattr(approvals, "apply", unfinished)
    _, new = users
    response = new.post(
        "/tools",
        json={
            "name": "create_connection_application",
            "arguments": {
                "address_id": "A-2",
                "package_id": "P75",
                "quote_version": 1,
                "initial_pkr": 10800,
            },
        },
    )
    assert (
        response.status_code == 501
        and "awaiting implementation" in response.json()["detail"]
    )
    assert new.get("/me").json()["application"] is None
    with Session() as s:
        assert s.scalar(select(Action)) is None


def test_streamlit_component(users):
    from streamlit.testing.v1 import AppTest

    ui = AppTest.from_file(
        str(Path("frontend/page.py").resolve()), default_timeout=15
    ).run()
    assert not ui.exception and not ui.error
    comp = ui.get("component_instance")[0].proto
    assert json.loads(comp.json_args)["api"] == "/api"
    assert users[0].cookies.get("cc_login") not in comp.json_args
