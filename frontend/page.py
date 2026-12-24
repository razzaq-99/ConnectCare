# Shared starter code | Reviewer: Iftikhar. Coordinate interface changes before editing.
"""Only public rendering configuration enters Streamlit component arguments."""

import mimetypes
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

mimetypes.add_type("text/javascript", ".mjs")
st.set_page_config(
    page_title="ConnectCare Lite",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="collapsed",
)
st.markdown(
    """<style>
[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stDecoration"],footer{display:none!important}
[data-testid="stMainBlockContainer"],.block-container{max-width:100%!important;padding:0!important}
[data-testid="stVerticalBlock"]{gap:0!important}
div[data-testid="stElementContainer"]:has(>div.stMarkdown){height:0}
iframe{display:block;border:none!important;width:100%}
</style>""",
    unsafe_allow_html=True,
)

render = components.declare_component(
    "connectcare", path=str(Path(__file__).parent / "component")
)
render(api="/api", key="customer_view", default=None)
