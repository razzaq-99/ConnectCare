# Shared starter code | Reviewer: Iftikhar. Coordinate interface changes before editing.
from fastapi import APIRouter, Request, Response
from sqlalchemy import select

from cc.config import cfg
from cc.coverage.models import Area
from cc.db import Rejected, Session

from .models import Account
from .service import (
    COOKIE,
    Credentials,
    Registration,
    attempts,
    identity,
    login,
    register,
    revoke,
)

router = APIRouter(prefix="/auth", tags=["Customer authentication"])


def limit(request):
    # UI traffic shares the loopback proxy. Apply an additional account throttle in login.
    address = request.client.host if request.client else "local"
    attempts.check(("client", address), 120)


@router.get("/session")
def session(request: Request):
    try:
        claims = identity(request)
    except Rejected:
        with Session() as s:
            return {
                "customer": None,
                "areas": list(s.scalars(select(Area.name).order_by(Area.name))),
            }
    with Session() as s:
        account = s.get(Account, claims["sub"])
        return {
            "customer": claims["sub"],
            "email": account.email,
            "expires": claims["exp"],
            "view": claims["jti"],
        }


@router.post("/register", status_code=201)
def signup(data: Registration, request: Request, response: Response):
    limit(request)
    return register(data, request, response)


@router.post("/login")
def signin(data: Credentials, request: Request, response: Response):
    limit(request)
    return login(data, request, response)


@router.post("/logout")
def logout(request: Request, response: Response):
    with Session.begin() as s:
        revoke(s, request)
    response.delete_cookie(
        COOKIE, path="/", secure=cfg.cookie_secure, httponly=True, samesite="strict"
    )
    return {"status": "signed_out"}
