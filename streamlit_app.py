# Shared starter code | Reviewer: Iftikhar. Coordinate interface changes before editing.
"""Serve the Streamlit component and its same-origin customer routes."""

import streamlit as st
from starlette.routing import Route

from frontend.gateway import customer_api

app = st.App(
    "frontend/page.py",
    routes=[Route("/api/{path:path}", customer_api, methods=["GET", "POST", "PATCH"])],
)
