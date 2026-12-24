# Shared starter code | Reviewer: Shahbaz. Coordinate interface changes before editing.
import time
from functools import lru_cache

import jwt
from fastapi import Header, Request
from starlette.concurrency import run_in_threadpool
from starlette.responses import JSONResponse

from cc.accounts.service import COOKIE, active_session, current_session, identity
from cc.config import cfg
from cc.db import Rejected, Session, require


def still_active(owner, sid):
    with Session() as s:
        return active_session(s, owner, sid)


def capability(owner, trace, approval=None):
    return jwt.encode(
        {
            "sub": owner,
            "sid": current_session.get(),
            "trace": trace,
            "approval": approval,
            "aud": "connectcare-mcp",
            "exp": int(time.time()) + 180,
        },
        cfg.mcp_secret,
        algorithm="HS256",
    )


class MCPGuard:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            headers = dict(scope["headers"])
            try:
                claims = jwt.decode(
                    headers.get(b"x-connectcare-context", b""),
                    cfg.mcp_secret,
                    algorithms=["HS256"],
                    audience="connectcare-mcp",
                    options={"require": ["exp", "sub", "trace", "sid"]},
                )
            except jwt.PyJWTError:
                return await JSONResponse({"error": "Invalid MCP context."}, 401)(
                    scope, receive, send
                )
            if not await run_in_threadpool(still_active, claims["sub"], claims["sid"]):
                return await JSONResponse({"error": "MCP session ended."}, 401)(
                    scope, receive, send
                )
            scope.setdefault("state", {})["principal"] = claims
        return await self.app(scope, receive, send)


@lru_cache
def keys():
    return jwt.PyJWKClient(
        f"https://login.microsoftonline.com/{cfg.entra_tenant_id}/discovery/v2.0/keys"
    )


def coverage_access(request: Request, authorization: str = Header(default="")):
    if COOKIE in request.cookies:
        identity(request)
        return
    tenant = cfg.entra_tenant_id
    require(
        tenant
        and cfg.coverage_audience
        and cfg.foundry_principal_id
        and authorization.startswith("Bearer "),
        "Authentication required.",
        401,
    )
    token = authorization[7:]
    try:
        key = keys().get_signing_key_from_jwt(token)
        claims = jwt.decode(
            token,
            key.key,
            algorithms=["RS256"],
            audience=[a for a in (cfg.coverage_audience, cfg.coverage_client_id) if a],
            issuer=[
                f"https://login.microsoftonline.com/{tenant}/v2.0",
                f"https://sts.windows.net/{tenant}/",
            ],
            options={"require": ["exp", "tid", "oid"]},
        )
        require(
            claims["tid"] == tenant and claims["oid"] == cfg.foundry_principal_id,
            "Not authorized.",
            403,
        )
    except jwt.PyJWTError as exc:
        raise Rejected("Invalid access token.", 401) from exc
