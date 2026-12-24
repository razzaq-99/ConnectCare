# Shared starter code | Reviewer: Iftikhar. Coordinate interface changes before editing.
"""Forward only the customer API. Never pass session credentials to component JS."""

import os
import re
from pathlib import Path
from urllib.parse import urlsplit

import httpx
from dotenv import load_dotenv
from starlette.responses import JSONResponse, Response

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
API = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
base = urlsplit(API)
if base.scheme != "https" and not (
    base.scheme == "http" and base.hostname in {"127.0.0.1", "localhost", "::1"}
):
    raise ValueError("Use HTTPS for a remote API_URL.")
PATHS = {
    "GET": {"me", "auth/session", "coverage/check", "location"},
    "POST": {"auth/register", "auth/login", "auth/logout", "tools", "chat"},
    "PATCH": {"me"},
}


async def customer_api(request):
    path = request.path_params["path"]
    method = request.method
    if path not in PATHS.get(method, set()) and not (
        method == "POST" and re.fullmatch(r"reviews/[0-9a-f]{32}", path)
    ):
        return Response(status_code=404)
    if (
        request.headers.get("x-connectcare") != "1"
        or request.headers.get("sec-fetch-site", "same-origin") != "same-origin"
    ):
        return Response(status_code=403)
    origin = request.headers.get("origin")
    if origin and origin != f"{request.url.scheme}://{request.url.netloc}":
        return Response(status_code=403)
    headers = {"X-ConnectCare": "1"}
    if view := request.headers.get("x-cc-view"):
        headers["X-CC-View"] = view
    if method != "GET":
        headers["Content-Type"] = "application/json"
    body = await request.body()
    if len(body) > 65536:
        return Response(status_code=413)
    cookies = {}
    if token := request.cookies.get("cc_login"):
        if not re.fullmatch(r"[a-zA-Z0-9._-]{1,2048}", token):
            return Response(status_code=401)
        cookies["cc_login"] = token
    try:
        # Never keep a shared HTTP client cookie jar between customers.
        async with httpx.AsyncClient(
            timeout=125, trust_env=False, cookies=cookies
        ) as client:
            upstream = await client.request(
                method,
                API + "/" + path,
                headers=headers,
                params=request.query_params,
                content=body,
            )
    except httpx.HTTPError:
        return JSONResponse(
            {"detail": "ConnectCare is unavailable. Check the API and try again."}, 503
        )
    response = Response(
        upstream.content,
        status_code=upstream.status_code,
        media_type="application/json",
        headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
    )
    if path in ("auth/login", "auth/register", "auth/logout"):
        for cookie in upstream.headers.get_list("set-cookie"):
            if cookie.startswith("cc_login="):
                # Scope the browser cookie to this route, away from Streamlit's WebSocket.
                response.headers.append(
                    "set-cookie", cookie.replace("Path=/;", "Path=/api;")
                )
    return response
