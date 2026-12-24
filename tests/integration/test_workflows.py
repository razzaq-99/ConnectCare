# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
from concurrent.futures import ThreadPoolExecutor

from cc.assistant.mcp_server import TOOLS
from cc.assistant.models import Action
from cc.auth import capability
from cc.coverage.models import Area
from cc.db import Session
from cc.packages.models import Package
from scripts.operator import run


def tool(c, name, **kw):
    return c.post("/tools", json={"name": name, "arguments": kw})


def propose(c, name, **kw):
    r = tool(c, name, **kw)
    assert r.status_code == 200, r.text
    assert r.json()["result"]["saved"] is False
    return r.json()["reviews"][0]["id"]


def approve(c, ref, accept=True):
    return c.post("/reviews/" + ref, json={"accept": accept})


def create(c):
    return propose(
        c,
        "create_connection_application",
        address_id="A-2",
        package_id="P75",
        quote_version=1,
        initial_pkr=10800,
    )


def me(c):
    return c.get("/me").raise_for_status().json()


def cancel(c):
    return propose(
        c,
        "cancel_installation",
        booking_id="B-1086",
        version=1,
        reason="Change of plans",
    )


def allowed(c):
    return c.get(
        "/coverage/check", params={"area": "Gulberg III", "city": "Lahore"}
    ).json()["free_ports"]


def test_discovery_and_auth(users, visitor):
    c, _ = users
    assert visitor.get("/me").status_code == 401
    packet = {"jsonrpc": "2.0", "method": "tools/list", "id": 1}
    assert c.post("/mcp/", json=packet).status_code == 401
    h = {
        "accept": "application/json, text/event-stream",
        "X-ConnectCare-Context": capability("CC-2048", "test"),
    }
    tools = c.post("/mcp/", json=packet, headers=h).json()["result"]["tools"]
    assert len(tools) == 9 and {t["name"] for t in tools} == set(TOOLS)
    assert all("customer_id" not in t["inputSchema"]["properties"] for t in tools)
    assert tool(c, "run_sql").status_code == 400


def test_scope_and_decline(users):
    old, new = users
    assert (
        tool(new, "get_application_status", application_id="CC-1086").status_code == 404
    )
    r = cancel(old)
    assert approve(new, r).status_code == 404
    assert approve(old, r, False).json()["status"] == "declined"
    assert approve(old, r).status_code == 409
    assert me(old)["application"]["visit"]["booking_id"] == "B-1086"
    assert allowed(old) == 12


def test_activation(users):
    _, new = users
    key = create(new)
    r = approve(new, key)
    assert r.status_code == 200, r.text
    assert r.json() == approve(new, key).json()
    app = r.json()["application_id"]
    assert tool(new, "get_available_slots", application_id=app).status_code == 409
    assert (
        tool(new, "get_document_checklist", application_id=app).json()["result"][
            "documents"
        ][0]["state"]
        == "missing"
    )
    slot = me(new)["slots"][0]["slot_id"]
    assert (
        tool(
            new, "schedule_installation", application_id=app, version=1, slot_id=slot
        ).status_code
        == 409
    )
    run("CC-2049", app, "verify")
    ref = propose(
        new, "schedule_installation", application_id=app, version=2, slot_id=slot
    )
    assert allowed(new) == 12
    assert approve(new, ref).json()["visit"]["slot_id"] == slot
    assert allowed(new) == 11
    run("CC-2049", app, "activate")
    assert me(new)["application"]["stage"] == "active"


def test_concurrent_cancel(users):
    c, _ = users
    review = cancel(c)
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(lambda _: approve(c, review), range(2)))
    assert [v.status_code for v in results] == [200, 200]
    assert results[0].json() == results[1].json()
    assert allowed(c) == 13
    assert me(c)["application"]["stage"] == "approved"


def test_taken_slot_preserves_old(users):
    c, n = users
    a = approve(n, create(n)).json()["application_id"]
    run("CC-2049", a, "verify")
    current = me(c)["application"]["visit"]
    slots = tool(c, "get_available_slots", application_id="CC-1086").json()["result"][
        "slots"
    ]

    def move(i):
        return propose(
            c,
            "reschedule_installation",
            booking_id="B-1086",
            version=1,
            slot_id=slots[i]["slot_id"],
        )

    pending = move(0)
    chosen = propose(
        n,
        "schedule_installation",
        application_id=a,
        version=2,
        slot_id=slots[0]["slot_id"],
    )
    assert approve(n, chosen).status_code == 200
    assert approve(c, pending).status_code == 409
    assert me(c)["application"]["visit"] == current
    assert approve(c, move(1)).status_code == 200
    assert me(c)["application"]["visit"]["slot_id"] == slots[1]["slot_id"]
    assert allowed(c) == 11


def test_race_last_port_and_slot(users):
    c, n = users
    approve(c, cancel(c))
    app = approve(n, create(n)).json()["application_id"]
    run("CC-2049", app, "verify")
    with Session.begin() as s:
        s.get(Area, "Gulberg III").ports = 1
    slot = me(c)["slots"][0]["slot_id"]
    keys = [
        propose(
            user, "schedule_installation", application_id=aid, version=2, slot_id=slot
        )
        for user, aid in [(c, "CC-1086"), (n, app)]
    ]
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(approve, users, keys))
    assert sorted(r.status_code for r in results) == [200, 409]
    assert allowed(c) == 0
    assert sum(bool(me(user)["application"]["visit"]) for user in users) == 1


def test_expired_and_price_change(users):
    _, n = users
    expired = create(n)
    with Session.begin() as s:
        s.get(Action, expired).expires = 1
    assert approve(n, expired).status_code == 409
    key = create(n)
    with Session.begin() as s:
        s.get(Package, "P75").price = 5000
    assert approve(n, key).status_code == 409
    assert not me(n)["application"]


def test_no_capacity_and_survey(users):
    old, n = users
    assert old.get("/coverage/check", params={"city": "Lahore"}).status_code == 422
    for area in ["Cantt", "Jail Road"]:
        assert (
            n.patch(
                "/me", json={"version": me(n)["profile"]["version"], "area": area}
            ).status_code
            == 200
        )
        assert (
            tool(
                n,
                "create_connection_application",
                address_id="A-2",
                package_id="P75",
                quote_version=1,
                initial_pkr=10800,
            ).status_code
            == 409
        )
    assert n.get("/location", params={"area": "Gulberg III"}).status_code == 503
    assert old.patch("/me", json={"area": "Cantt", "version": 1}).status_code == 409


def test_profile_and_openapi(users):
    old, new = users
    assert old.patch("/me", json={"version": 1, "sms": False}).status_code == 200
    assert not me(old)["profile"]["sms"] and me(new)["profile"]["sms"]
    assert old.patch("/me", json={"version": 1, "sms": True}).status_code == 409
    assert list(old.get("/coverage/openapi.json").json()["paths"]) == [
        "/coverage/check"
    ]
    assert me(old)["application"]["quote"]["initial_pkr"] == 10800


def test_agent_workflow(users):
    c, n = users

    def ask(text, area="Gulberg III"):
        return (
            c.post("/chat", json={"text": text, "area": area}).raise_for_status().json()
        )

    price = ask(
        "We have two work sessions and two TVs, recommend a plan under PKR 5,000"
    )
    assert all(k in price["answer"] for k in ["70 Mbps", "10,800", "4,800"])
    assert "No matching" in ask("Recommend under PKR 500")["answer"]
    assert "which" in ask("coverage", None)["answer"].lower()
    assert "CC-P02" in ask("Do I need permission?")["citations"][0]
    assert ask("Similar apartment delays")["citations"][0].startswith("CASE-")
    assert (
        n.post(
            "/chat", json={"text": "Hello", "conversation": price["conversation"]}
        ).status_code
        == 404
    )
    assert ask("When is my technician visit?")["calls"] == [
        "get_customer_details",
        "get_application_status",
    ]
    assert (
        ask("Cancel my visit")["reviews"]
        and me(c)["application"]["stage"] == "scheduled"
    )


def test_streamlit(users):
    import json

    from streamlit.testing.v1 import AppTest

    ui = AppTest.from_file("../../frontend/page.py", default_timeout=15).run()
    assert not ui.error and not ui.exception
    comp = ui.get("component_instance")[0].proto
    assert json.loads(comp.json_args)["api"] == "/api"
    assert "CC-2048" not in comp.json_args
    assert users[0].cookies.get("cc_login") not in comp.json_args
