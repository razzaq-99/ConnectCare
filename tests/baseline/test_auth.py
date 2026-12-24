# Shared starter code | Reviewer: Iftikhar. Coordinate interface changes before editing.
"""End-to-end API checks against disposable storage and the real MCP server."""

import secrets
import time

import httpx
import jwt
import pytest
from sqlalchemy import func, select

from cc.accounts.models import Account, LoginSession
from cc.accounts.service import COOKIE, decode, hasher
from cc.auth import capability
from cc.config import cfg
from cc.customers.models import Address, Customer
from cc.db import Session


@pytest.fixture
def customer():
    return {
        "name": "Test Customer",
        "email": "Tester@example.com",
        "password": secrets.token_urlsafe(24),
        "phone": "03001234567",
        "area": "Gulberg III",
        "street": "24 Sample Road",
    }


def credentials(data):
    return {"email": data["email"].upper(), "password": data["password"]}


def signup(client, data):
    response = client.post("/auth/register", json=data)
    assert response.status_code == 201, response.text
    assert data["password"] not in response.text
    assert client.cookies[COOKIE] not in response.text
    return response


def test_create_account_and_restore_session(visitor, customer):
    anon = visitor.get("/auth/session").json()
    assert anon["customer"] is None and "Gulberg III" in anon["areas"]
    result = signup(visitor, customer)
    assert result.headers["cache-control"] == "no-store"
    for value in ("HttpOnly", "SameSite=strict", "Max-Age=604800"):
        assert value in result.headers["set-cookie"]
    session = result.json()
    assert session["email"] == "tester@example.com"
    owner = session["customer"]
    assert owner not in {"CC-2048", "CC-2049"}
    with Session() as db:
        user = db.get(Account, owner)
        assert user.password_hash.startswith("$argon2id$")
        assert hasher.verify(user.password_hash, customer["password"])
        assert db.get(LoginSession, session["view"]).owner == owner
    # A new client has only the persistent browser cookie, no Streamlit state.
    with httpx.Client(
        base_url=visitor.base_url, cookies=visitor.cookies, trust_env=False
    ) as fresh:
        assert fresh.get("/auth/session").json() == session
        home = fresh.get("/me").json()
        assert home["profile"]["customer"] == owner
        assert home["profile"]["street"] == customer["street"]
        assert home["application"] is None
        assert "password" not in str(home)


def test_logout_revokes_only_this_session(visitor, customer):
    signup(visitor, customer)
    copied = visitor.cookies[COOKIE]
    with httpx.Client(
        base_url=visitor.base_url, headers={"X-ConnectCare": "1"}, trust_env=False
    ) as device:
        device.post("/auth/login", json=credentials(customer)).raise_for_status()
        assert device.cookies[COOKIE] != copied
        result = visitor.post("/auth/logout")
        assert result.status_code == 200 and "Max-Age=0" in result.headers["set-cookie"]
        assert COOKIE not in visitor.cookies
        assert visitor.get("/auth/session").json()["customer"] is None
        visitor.cookies.set(COOKIE, copied)
        assert visitor.get("/me").status_code == 401
        assert visitor.post("/chat", json={"text": "my plan"}).status_code == 401
        assert device.get("/me").status_code == 200
        assert visitor.post("/auth/logout").status_code == 200


def test_registration_rejects_duplicates_and_existing_customers(visitor, customer):
    for email in ["Abdul@example.com", "demo@example.com"]:
        assert (
            visitor.post("/auth/register", json=customer | {"email": email}).status_code
            == 409
        )
    first = signup(visitor, customer).json()
    reject = visitor.post("/auth/register", json=customer | credentials(customer))
    assert reject.status_code == 409
    assert visitor.get("/auth/session").json() == first
    with Session() as db:
        assert db.scalar(select(func.count()).select_from(Customer)) == 3
        assert db.scalar(select(func.count()).select_from(Address)) == 3
        assert db.scalar(select(func.count()).select_from(Account)) == 1


def test_contact_edits_do_not_change_signin(visitor, customer):
    owner = signup(visitor, customer).json()["customer"]
    changes = {"version": 1, "email": "contact@example.com"}
    visitor.patch("/me", json=changes).raise_for_status()
    assert visitor.get("/me").json()["profile"]["email"] == changes["email"]
    visitor.post("/auth/logout").raise_for_status()
    creds = credentials(customer)
    wrong_email = visitor.post("/auth/login", json=creds | {"email": changes["email"]})
    wrong_password = visitor.post(
        "/auth/login", json=creds | {"password": secrets.token_urlsafe(24)}
    )
    assert wrong_email.status_code == wrong_password.status_code == 401
    assert wrong_email.json() == wrong_password.json()
    assert COOKIE not in visitor.cookies
    assert visitor.post("/auth/login", json=creds).json()["customer"] == owner


def test_validation_never_reflects_credentials(visitor, customer):
    for patch in [
        {"password": "too-short"},
        {"password": "x" * 129},
        {"email": "bad email"},
        {"owner": "CC-2048"},
        {"phone": "--------"},
    ]:
        data = customer | patch
        r = visitor.post("/auth/register", json=data)
        assert r.status_code == 422
        assert data["password"] not in r.text
    assert COOKIE not in visitor.cookies


def test_untrusted_writes_and_stale_tabs_are_rejected(visitor, customer):
    assert (
        visitor.post(
            "/auth/register", json=customer, headers={"Sec-Fetch-Site": "cross-site"}
        ).status_code
        == 403
    )
    view = signup(visitor, customer).json()["view"]
    assert (
        visitor.post("/auth/logout", headers={"X-ConnectCare": ""}).status_code == 403
    )
    visitor.post("/auth/login", json=credentials(customer)).raise_for_status()
    old = {"X-CC-View": view}
    assert (
        visitor.patch(
            "/me", json={"version": 1, "name": "Stale tab"}, headers=old
        ).status_code
        == 401
    )
    assert visitor.post("/auth/logout", headers=old).status_code == 401
    assert visitor.get("/me").json()["profile"]["name"] == customer["name"]


@pytest.mark.parametrize(
    "condition", ["jwt_expiry", "wrong_audience", "database_expiry"]
)
def test_invalid_session_is_inactive(visitor, customer, condition):
    data = signup(visitor, customer).json()
    token = visitor.cookies[COOKIE]
    past = int(time.time()) - 10
    if condition == "database_expiry":
        with Session.begin() as db:
            db.get(LoginSession, data["view"]).expires = past
    else:
        claims = decode(token)
        if condition == "jwt_expiry":
            claims.update(iat=past - 60, exp=past)
        else:
            claims["aud"] = "other-service"
        visitor.cookies.clear()
        visitor.cookies.set(
            COOKIE, jwt.encode(claims, cfg.jwt_secret, algorithm="HS256")
        )
    assert visitor.get("/me").status_code == 401
    assert visitor.get("/auth/session").json()["customer"] is None
    assert (
        visitor.post("/tools", json={"name": "get_customer_details"}).status_code == 401
    )


def test_logout_invalidates_in_flight_mcp_credentials(users):
    client, _ = users
    packet = {"jsonrpc": "2.0", "method": "tools/list", "id": 1}
    h = {
        "accept": "application/json, text/event-stream",
        "X-ConnectCare-Context": capability("CC-2048", "check"),
    }
    assert client.post("/mcp/", json=packet, headers=h).status_code == 200
    client.post("/auth/logout").raise_for_status()
    assert client.post("/mcp/", json=packet, headers=h).status_code == 401


def test_login_attempt_limit(visitor, customer):
    email = secrets.token_hex(10) + "@example.com"
    creds = credentials(customer) | {"email": email}
    for _ in range(8):
        assert visitor.post("/auth/login", json=creds).status_code == 401
    assert visitor.post("/auth/login", json=creds).status_code == 429


def test_contact_address_is_independent_from_login(visitor, customer):
    original = signup(visitor, customer).json()
    visitor.patch(
        "/me", json={"version": 1, "email": "another@example.com"}
    ).raise_for_status()
    visitor.post("/auth/logout").raise_for_status()
    other = signup(
        visitor,
        customer
        | {"email": "another@example.com", "password": secrets.token_urlsafe(24)},
    ).json()
    assert original["customer"] != other["customer"]
    assert visitor.post("/auth/register", json=customer).status_code == 409
    assert visitor.get("/me").json()["profile"]["customer"] == other["customer"]


def test_same_origin_streamlit_proxy(customer, monkeypatch):
    from starlette.applications import Starlette
    from starlette.routing import Route
    from starlette.testclient import TestClient

    from frontend.gateway import customer_api

    monkeypatch.setattr(cfg, "cookie_secure", True)
    app = Starlette(
        routes=[
            Route("/api/{path:path}", customer_api, methods=["GET", "POST", "PATCH"])
        ]
    )
    with TestClient(app, base_url="https://app.example.com") as client:
        assert client.get("/api/auth/session").status_code == 403
        client.headers["X-ConnectCare"] = "1"
        assert client.get("/api/mcp/").status_code == 404
        assert (
            client.post(
                "/api/auth/register",
                json=customer,
                headers={"Origin": "https://other.example.com"},
            ).status_code
            == 403
        )
        r = client.post(
            "/api/auth/register",
            json=customer,
            headers={"Origin": "https://app.example.com"},
        )
        assert r.status_code == 201
        cookie = r.headers["set-cookie"]
        assert "Secure" in cookie and "HttpOnly" in cookie and "Path=/api;" in cookie
        assert (
            client.get("/api/me").json()["profile"]["customer"] == r.json()["customer"]
        )
        with TestClient(
            app, base_url="https://app.example.com", headers={"X-ConnectCare": "1"}
        ) as guest:
            assert guest.get("/api/me").status_code == 401
        signout = client.post("/api/auth/logout")
        assert (
            signout.status_code == 200 and "Path=/api;" in signout.headers["set-cookie"]
        )
        assert COOKIE not in client.cookies
        assert client.get("/api/me").status_code == 401
