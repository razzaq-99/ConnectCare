# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
"""Offline contract checks. None of these tests call a cloud resource."""

import asyncio
import json
from types import SimpleNamespace as Object

from cc.assistant.agent import definition
from cc.assistant.foundry import run_loop
from cc.assistant.functions import BUSINESS, dispatch
from cc.assistant.mcp_server import TOOLS
from cc.config import cfg
from cc.coverage import geoapify
from cc.knowledge.retrieval import cases
from scripts.index_knowledge import case_definition, kb_definitions


def test_agent_bridge():
    spec = asyncio.run(definition()).as_dict()
    functions = {x["name"] for x in spec["tools"] if x["type"] == "function"}
    assert (
        set(TOOLS) | set(BUSINESS) | {"checkCoverage", "search_installation_cases"}
        == functions
    )
    iq = spec["tools"][0]
    assert iq["allowed_tools"] == ["knowledge_base_retrieve"]
    assert iq["server_url"].startswith(
        "https://example.search.windows.net/knowledgebases/"
    )


def test_agent_native(monkeypatch):
    for name, val in {
        "tool_transport": "native",
        "public_api_url": "https://api.example.org",
        "coverage_audience": "api://test",
        "entra_tenant_id": "tenant",
        "foundry_principal_id": "principal",
        "mcp_connection": "cc",
        "geoapify_connection": "geo",
        "enable_code_interpreter": True,
        "enable_web_search": True,
    }.items():
        monkeypatch.setattr(cfg, name, val)
    spec = asyncio.run(definition()).as_dict()
    tools = spec["tools"]
    assert {"code_interpreter", "web_search", "mcp", "openapi", "function"} == {
        t["type"] for t in tools
    }
    mcps = {t["server_label"]: t for t in tools if t["type"] == "mcp"}
    assert set(mcps["connectcare"]["allowed_tools"]) == set(TOOLS)
    assert mcps["connectcare"]["headers"]["X-ConnectCare-Context"] == "{{cc_context}}"
    assert mcps["geoapify"]["allowed_tools"] == geoapify.GEO_TOOLS
    assert cfg.mcp_secret not in json.dumps(spec)
    op = next(t["openapi"] for t in tools if t["type"] == "openapi")
    assert op["auth"]["type"] == "managed_identity" and len(op["spec"]["paths"]) == 1


def test_azure_search_schema():
    source, kb = kb_definitions()
    assert kb.as_dict()["knowledgeSources"][0]["name"] == source.name
    vector = case_definition(1536).as_dict()["fields"][-1]
    assert vector["dimensions"] == 1536 and len(cases()) == 60


def test_foundry_tool_roundtrip(users):
    class Responses:
        def create(self, conversation, input, extra_body):
            assert extra_body["agent"]["type"] == "agent_reference"
            assert conversation == "demo"
            if input[0].get("type") == "function_call_output":
                assert json.loads(input[0]["output"])["required_mbps"] == 70
                assert json.loads(input[1]["output"])["initial_pkr"] == 10800
                assert json.loads(input[2]["output"])["stage"] == "scheduled"
                return Object(
                    output=[
                        Object(
                            type="message",
                            content=[Object(annotations=[Object(title="CC-P02 §1")])],
                        )
                    ],
                    output_text="Verified",
                )
            return Object(
                output=[
                    Object(
                        type="function_call",
                        name=name,
                        arguments=json.dumps(args),
                        call_id=str(i),
                    )
                    for i, (name, args) in enumerate(
                        [
                            ("estimate_bandwidth", {"work_sessions": 2, "streams": 2}),
                            ("calculate_initial_cost", {"package_id": "P75"}),
                            ("get_customer_details", {}),
                        ]
                    )
                ]
            )

    ans = asyncio.run(
        run_loop(
            Object(responses=Responses()),
            "CC-2048",
            "abc",
            "demo",
            "Test",
            "Gulberg III",
        )
    )
    assert ans["answer"] == "Verified"
    assert ans["citations"] == ["CC-P02 §1"] and len(ans["calls"]) == 3


def test_geo_mcp(monkeypatch):
    monkeypatch.setattr(cfg, "geoapify_api_key", "fake-key")

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {
                "result": {
                    "structuredContent": {
                        "results": [{"formatted": "Lahore", "lat": 31.5, "lon": 74.3}]
                    }
                }
            }

    async def post(self, url, json, headers):
        assert headers["x-api-key"] == "fake-key" and "fake-key" not in url
        assert (
            json["method"] == "tools/call"
            and json["params"]["name"] == "geocode_address"
        )
        assert json["params"]["arguments"]["query"] == "Gulberg III, Lahore, Pakistan"
        return Response()

    monkeypatch.setattr(geoapify.httpx.AsyncClient, "post", post)
    assert asyncio.run(geoapify.locate("Gulberg III"))["lat"] == 31.5


def test_bad_function_requests():
    for op, args in [
        ("estimate_bandwidth", {"work_sessions": -2, "streams": 1}),
        ("unknown", {}),
        ("calculate_initial_cost", {"package_id": "bad"}),
    ]:
        assert "error" in asyncio.run(dispatch("CC-2048", "test", op, args))


def test_agent_cannot_approve(users):
    # Even "yes" in chat cannot issue an API commit or change the booking.
    old, _ = users
    first = old.post("/chat", json={"text": "Please cancel my appointment"}).json()
    assert first["reviews"]
    old.post(
        "/chat", json={"text": "yes", "conversation": first["conversation"]}
    ).raise_for_status()
    assert old.get("/me").json()["application"]["stage"] == "scheduled"


def test_coverage_outage(monkeypatch):
    def fail(*args, **kw):
        raise TimeoutError()

    monkeypatch.setattr("cc.assistant.functions.coverage", fail)
    out = asyncio.run(
        dispatch(
            "CC-2048", "t", "checkCoverage", {"city": "Lahore", "area": "Gulberg III"}
        )
    )
    assert "error" in out and "free_ports" not in out


def test_real_projects_sdk_wire(monkeypatch, users):
    """Use the SDK's own serialization/auth client with an offline Azure transport."""
    import time

    import httpx2
    from azure.ai.projects import AIProjectClient
    from azure.core.credentials import AccessToken

    from cc.assistant.foundry import run_loop

    monkeypatch.setattr(cfg, "tool_transport", "native")

    class Cred:
        def get_token(self, *args, **kwargs):
            return AccessToken("test-only", int(time.time()) + 600)

    observed = []

    def service(req):
        body = json.loads(req.content)
        assert req.url.path.endswith("/openai/v1/responses")
        assert body["conversation"] == "conv_test"
        assert body["agent"] == {"type": "agent_reference", "name": cfg.foundry_agent}
        assert body["structured_inputs"]["cc_context"]
        observed.append(body)
        if len(observed) == 1:
            item = {
                "type": "function_call",
                "name": "calculate_initial_cost",
                "call_id": "call_1",
                "arguments": json.dumps({"package_id": "P75"}),
            }
        else:
            assert json.loads(body["input"][0]["output"])["initial_pkr"] == 10800
            item = {
                "id": "msg1",
                "type": "message",
                "role": "assistant",
                "status": "completed",
                "content": [
                    {"type": "output_text", "text": "PKR 10,800", "annotations": []}
                ],
            }
        return httpx2.Response(
            200,
            json={
                "id": "resp_1",
                "object": "response",
                "status": "completed",
                "output": [item],
            },
        )

    with (
        AIProjectClient(
            endpoint="https://example.services.ai.azure.com/api/projects/cc",
            credential=Cred(),
            allow_preview=True,
        ) as projects,
        projects.get_openai_client(
            http_client=httpx2.Client(transport=httpx2.MockTransport(service)),
            timeout=50,
            max_retries=1,
        ) as client,
    ):
        result = asyncio.run(
            run_loop(client, "CC-2048", "wire", "conv_test", "Cost?", "Gulberg III")
        )
    assert result["answer"] == "PKR 10,800" and len(observed) == 2
