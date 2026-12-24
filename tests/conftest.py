# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
"""Every test uses disposable storage. Never load the user's DB or customer credentials."""

import os
import secrets
import socket
import tempfile
import threading
import time
from pathlib import Path

import httpx
import pytest
import uvicorn
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url

tmp = tempfile.TemporaryDirectory()
schema = "cc_test_" + secrets.token_hex(8)
pg = os.getenv("CC_TEST_PG_URL")
if pg:
    db = make_url(pg)
    if db.drivername != "postgresql+psycopg":
        raise ValueError("Use a disposable postgresql+psycopg URL")
    db = db.update_query_dict({"options": f"-csearch_path={schema}"})
    url = db.render_as_string(hide_password=False)
else:
    url = "sqlite:///" + (Path(tmp.name) / "test.db").as_posix()

listener = socket.socket()
listener.bind(("127.0.0.1", 0))
base = "http://127.0.0.1:" + str(listener.getsockname()[1])
os.environ.update(
    DATABASE_URL=url,
    JWT_SECRET=secrets.token_hex(32),
    MCP_SECRET=secrets.token_hex(32),
    GEOAPIFY_API_KEY="",
    AGENT_MODE="local",
    API_URL=base,
    TOOL_TRANSPORT="bridge",
    COOKIE_SECURE="false",
    SESSION_DAYS="7",
    OUTLOOK_CONNECTION="",
    GEOAPIFY_CONNECTION="",
    ENABLE_WEB_SEARCH="false",
    ENABLE_CODE_INTERPRETER="false",
    FOUNDRY_MODEL="demo",
    FOUNDRY_AGENT="cc-abdul-dev",
    FOUNDRY_PROJECT_ENDPOINT="https://example.services.ai.azure.com/api/projects/test",
    PUBLIC_API_URL="",
    IQ_BASE="test-policies",
    IQ_MCP_VERSION="test",
    AZURE_OPENAI_ENDPOINT="https://example.openai.azure.com",
    SEARCH_ENDPOINT="https://example.search.windows.net",
    IQ_CONNECTION="iq",
)


@pytest.fixture(scope="session", autouse=True)
def live():
    from cc.api import app
    from cc.db import engine

    if pg:
        admin = create_engine(pg)
        with admin.begin() as s:
            s.exec_driver_sql("CREATE SCHEMA " + schema)
    server = uvicorn.Server(
        uvicorn.Config(app, log_level="error", access_log=False, ws="none")
    )
    thread = threading.Thread(
        target=server.run, kwargs={"sockets": [listener]}, daemon=True
    )
    thread.start()
    try:
        for _ in range(100):
            if server.started:
                break
            time.sleep(0.05)
        assert server.started
        yield
    finally:
        server.should_exit = True
        thread.join(timeout=6)
        engine.dispose()
        if pg:
            with admin.begin() as s:
                s.exec_driver_sql("DROP SCHEMA " + schema + " CASCADE")
            admin.dispose()
        tmp.cleanup()


@pytest.fixture(autouse=True)
def clean(live):
    from cc.accounts.service import attempts
    from cc.db import Base, engine
    from scripts.setup import seed

    assert engine.url == make_url(url)
    with attempts.lock:
        attempts.buckets.clear()
    Base.metadata.drop_all(engine)
    seed()


def browser():
    return httpx.Client(
        base_url=base, headers={"X-ConnectCare": "1"}, trust_env=False, timeout=22
    )


@pytest.fixture
def visitor():
    with browser() as c:
        yield c


@pytest.fixture
def users():
    from cc.accounts.service import current_session
    from scripts.demo_account import enable

    with browser() as old, browser() as new:
        for client, persona in [(old, "returning"), (new, "new")]:
            password = secrets.token_urlsafe(20)
            email = enable(persona, password)
            r = client.post("/auth/login", json={"email": email, "password": password})
            r.raise_for_status()
            client.headers["x-cc-view"] = r.json()["view"]
        # Bind the SDK-only test calls to the real session authenticated above.
        token = current_session.set(old.headers["x-cc-view"])
        try:
            yield old, new
        finally:
            current_session.reset(token)
