# Shared starter code | Reviewer: Iftikhar. Coordinate interface changes before editing.
"""Authentication and session lifecycle for customer requests."""

import secrets
import time
from collections import OrderedDict
from contextvars import ContextVar
from threading import Lock
from typing import Annotated

import jwt
from argon2 import PasswordHasher, Type
from argon2.exceptions import VerifyMismatchError
from fastapi import Request, Response
from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
    field_validator,
)
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError

from cc.config import cfg
from cc.coverage.service import area_row
from cc.customers.models import Address, Customer
from cc.db import Rejected, Session, require, uid

from .models import Account, LoginSession

COOKIE = "cc_login"
ISSUER = "connectcare-lite"
AUDIENCE = "connectcare-customer"
SESSION_ERROR = "Your session ended. Please sign in again."
# Propagate the verified session through async functions and Azure SDK tool callbacks.
current_session: ContextVar[str | None] = ContextVar("cc_session", default=None)
hasher = PasswordHasher(type=Type.ID, memory_cost=32768, time_cost=3, parallelism=1)
_dummy_hash = hasher.hash(secrets.token_urlsafe(32))
MIN_PASSWORD = 15


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True)
    email: EmailStr
    password: str = Field(min_length=1, max_length=128, repr=False)

    @field_validator("email")
    @classmethod
    def canonical(cls, v):
        email = v.casefold()
        if len(email) > 254:
            raise ValueError("Email too long")
        return email


class Registration(Credentials):
    name: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=2, max_length=38)
    ]
    street: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=3, max_length=40)
    ]
    phone: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=8,
            max_length=20,
            pattern=r"^[0-9 +()\-]+$",
        ),
    ]
    area: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=2, max_length=60)
    ]

    @field_validator("phone")
    @classmethod
    def phone_number(cls, v):
        if not 8 <= sum(c.isdigit() for c in v) <= 15:
            raise ValueError("Invalid mobile number")
        return v


def hash_password(password):
    require(
        MIN_PASSWORD <= len(password) <= 128 and bool(password.strip()),
        "Choose a password with 15 to 128 characters.",
        422,
    )
    return hasher.hash(password)


class AttemptLimit:
    """Small, bounded per-process throttle for a single-process pilot."""

    def __init__(self):
        self.lock = Lock()
        self.buckets = OrderedDict()

    def check(self, key, limit):
        with self.lock:
            now = time.monotonic()
            start, count = self.buckets.pop(key, (now, 0))
            if now - start >= 60:
                start, count = now, 0
            self.buckets[key] = (start, count + 1)
            if len(self.buckets) > 4096:
                self.buckets.popitem(last=False)
            require(count < limit, "Too many attempts. Try again in a minute.", 429)

    def clear(self, key):
        with self.lock:
            self.buckets.pop(key, None)


attempts = AttemptLimit()


def decode(token):
    try:
        claims = jwt.decode(
            token,
            cfg.jwt_secret,
            algorithms=["HS256"],
            issuer=ISSUER,
            audience=AUDIENCE,
            options={"require": ["sub", "jti", "iss", "aud", "exp", "iat"]},
        )
        return claims
    except (jwt.PyJWTError, TypeError, ValueError) as exc:
        raise Rejected(SESSION_ERROR, 401) from exc


def active_session(s, owner, sid):
    row = s.get(LoginSession, sid) if sid else None
    return bool(row and row.owner == owner and row.expires > time.time())


def identity(request):
    token = request.cookies.get(COOKIE)
    require(token, SESSION_ERROR, 401)
    claims = decode(token)
    with Session() as s:
        require(active_session(s, claims["sub"], claims["jti"]), SESSION_ERROR, 401)
    # Prevent a tab open under one account from accidentally acting as a second one.
    view = request.headers.get("x-cc-view")
    require(
        not view or view == claims["jti"],
        "The active account changed. Reload this page.",
        401,
    )
    return claims


async def customer(request: Request):
    from starlette.concurrency import run_in_threadpool

    claims = await run_in_threadpool(identity, request)
    token = current_session.set(claims["jti"])
    try:
        yield claims["sub"]
    finally:
        current_session.reset(token)


def revoke(s, request):
    raw = request.cookies.get(COOKIE)
    if not raw:
        return
    try:
        claims = decode(raw)
    except Rejected:
        return
    view = request.headers.get("x-cc-view")
    require(
        not view or view == claims["jti"],
        "The active account changed. Reload this page.",
        401,
    )
    s.execute(
        delete(LoginSession).where(
            LoginSession.id == claims["jti"], LoginSession.owner == claims["sub"]
        )
    )


def issue(s, account, request, response):
    now = int(time.time())
    life = cfg.session_days * 86400
    revoke(s, request)
    s.execute(delete(LoginSession).where(LoginSession.expires <= now))
    row = LoginSession(owner=account.owner, expires=now + life)
    s.add(row)
    s.flush()
    token = jwt.encode(
        {
            "sub": row.owner,
            "jti": row.id,
            "iat": now,
            "exp": row.expires,
            "iss": ISSUER,
            "aud": AUDIENCE,
        },
        cfg.jwt_secret,
        algorithm="HS256",
    )
    response.set_cookie(
        COOKIE,
        token,
        max_age=life,
        httponly=True,
        secure=cfg.cookie_secure,
        samesite="strict",
        path="/",
    )
    return {
        "customer": row.owner,
        "email": account.email,
        "expires": row.expires,
        "view": row.id,
    }


def register(data: Registration, request: Request, response: Response):
    digest = hash_password(data.password)
    try:
        with Session.begin() as s:
            area = area_row(s, data.area)
            # Reserve unclaimed legacy records. An editable contact address on an
            # existing account must never reserve another person's sign-in email.
            require(
                not s.scalar(
                    select(Customer.id)
                    .outerjoin(Account, Account.owner == Customer.id)
                    .where(
                        Account.owner.is_(None),
                        func.lower(Customer.email) == data.email,
                    )
                ),
                "This email is unavailable. Sign in or choose another email.",
                409,
            )
            owner = "CC-" + uid()[:10].upper()
            s.add(
                Customer(id=owner, email=data.email, name=data.name, phone=data.phone)
            )
            s.flush()
            account = Account(
                owner=owner,
                email=data.email,
                password_hash=digest,
                created=int(time.time()),
            )
            s.add_all(
                [
                    account,
                    Address(
                        id="A-" + uid(), owner=owner, area=area.name, street=data.street
                    ),
                ]
            )
            s.flush()
            return issue(s, account, request, response)
    except IntegrityError as exc:
        raise Rejected(
            "This email is unavailable. Sign in or choose another email.", 409
        ) from exc


def login(data: Credentials, request: Request, response: Response):
    key = ("login", data.email)
    attempts.check(key, 8)
    with Session() as s:
        account = s.scalar(select(Account).where(Account.email == data.email))
        digest = account.password_hash if account else _dummy_hash
    try:
        hasher.verify(digest, data.password)
    except VerifyMismatchError as exc:
        raise Rejected("Incorrect email or password.", 401) from exc
    require(account, "Incorrect email or password.", 401)
    with Session.begin() as s:
        current = s.get(Account, account.owner, with_for_update=True)
        require(
            current and current.password_hash == digest, "Please sign in again.", 401
        )
        if hasher.check_needs_rehash(digest):
            current.password_hash = hasher.hash(data.password)
        attempts.clear(key)
        return issue(s, current, request, response)
