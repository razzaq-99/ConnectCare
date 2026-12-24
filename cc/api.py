# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Query
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import text

from cc.accounts.routes import router as accounts
from cc.accounts.service import customer
from cc.assistant.approvals import decision, pending
from cc.assistant.client import invoke
from cc.assistant.mcp_server import server
from cc.auth import MCPGuard, coverage_access
from cc.config import cfg
from cc.coverage.geoapify import locate
from cc.coverage.openapi import specification
from cc.coverage.service import area_row, coverage
from cc.customers.service import ProfilePatch, update_profile
from cc.db import Rejected, Session, uid
from cc.home.service import home

Owner = Annotated[str, Depends(customer)]
mcp_app = server.streamable_http_app()


@asynccontextmanager
async def lifespan(app):
    async with server.session_manager.run():
        yield


app = FastAPI(title="ConnectCare Lite", version="1.1-starter", lifespan=lifespan)
app.mount("/mcp", MCPGuard(mcp_app))
app.include_router(accounts)


@app.middleware("http")
async def browser_safety(request, call_next):
    if request.url.path.startswith("/mcp/"):
        return await call_next(request)
    # Same-origin browser writes and programmatic clients must opt in.
    if request.method not in {"GET", "HEAD", "OPTIONS"} and (
        request.headers.get("x-connectcare") != "1"
        or request.headers.get("sec-fetch-site") in {"cross-site", "same-site"}
    ):
        return JSONResponse({"detail": "Untrusted request."}, 403)
    result = await call_next(request)
    result.headers["Cache-Control"] = "no-store"
    return result


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    # FastAPI's default validation body can echo submitted passwords.
    detail = "Check your details and try again."
    if request.url.path.startswith("/auth/"):
        fields = {
            "name": "Enter your full name.",
            "email": "Enter a valid email address.",
            "password": "Check your password length.",
            "phone": "Enter a valid mobile number.",
            "area": "Choose your service area.",
            "street": "Enter a street address.",
        }
        detail = fields.get(exc.errors()[0]["loc"][-1], detail)
    return JSONResponse({"detail": detail}, 422)


@app.exception_handler(Rejected)
async def rejected(request, exc):
    return JSONResponse(status_code=exc.status, content={"detail": exc.message})


@app.get("/health")
def health():
    with Session() as s:
        s.execute(text("SELECT 1 FROM customers LIMIT 1"))
    return {"status": "ok", "mode": cfg.agent_mode}


@app.get("/me")
def state(owner: Owner):
    with Session() as s:
        return home(s, owner)


@app.patch("/me")
def update(data: ProfilePatch, owner: Owner):
    with Session.begin() as s:
        return update_profile(s, owner, data)


@app.get(
    "/coverage/check",
    operation_id="checkCoverage",
    dependencies=[Depends(coverage_access)],
)
def check(
    city: str = Query(min_length=2, max_length=60),
    area: str = Query(min_length=2, max_length=60),
):
    with Session() as s:
        return coverage(s, area, city)


@app.get("/coverage/openapi.json")
def schema():
    return specification(cfg.public_api_url or cfg.api_url)


@app.get("/location")
async def geo(area: str, owner: Owner):
    with Session() as s:
        canonical = area_row(s, area).name
    return await locate(canonical)


class Call(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(max_length=60)
    arguments: dict = Field(default_factory=dict)


@app.post("/tools")
async def run(data: Call, owner: Owner):
    trace = uid()
    result = await invoke(owner, trace, data.name, data.arguments)
    with Session() as s:
        return {"result": result, "reviews": pending(s, owner, trace), "trace": trace}


class Choice(BaseModel):
    accept: bool = Field(strict=True)


@app.post("/reviews/{key}")
async def confirm(key: str, data: Choice, owner: Owner):
    with Session.begin() as s:
        next_action = decision(s, owner, key, data.accept)
    if isinstance(next_action, dict):
        return next_action
    op, args = next_action
    return await invoke(owner, uid(), op, args, key)


class Message(BaseModel):
    text: str = Field(min_length=1, max_length=1200)
    conversation: str | None = Field(None, max_length=64)
    area: str | None = Field(None, max_length=60)


@app.post("/chat")
async def chat(data: Message, owner: Owner):
    from cc.assistant.chat import respond

    return await respond(owner, data.text, data.conversation, data.area)
