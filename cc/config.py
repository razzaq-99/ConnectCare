# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ROOT / ".env",
        extra="ignore",
        env_file_encoding="utf-8",
        hide_input_in_errors=True,
    )
    database_url: str = Field(repr=False)
    api_url: str = "http://127.0.0.1:8000"
    jwt_secret: str = Field(min_length=40, repr=False)
    session_days: int = Field(7, ge=1, le=30)
    cookie_secure: bool = False
    mcp_secret: str = Field(min_length=40, repr=False)
    agent_mode: Literal["local", "foundry"] = "local"
    geoapify_api_key: str = Field("", repr=False)
    foundry_project_endpoint: str = ""
    foundry_model: str = ""
    foundry_agent: str = ""
    tool_transport: Literal["native", "bridge"] = "bridge"
    public_api_url: str = ""
    mcp_connection: str = ""
    coverage_audience: str = ""
    coverage_client_id: str = ""
    entra_tenant_id: str = ""
    foundry_principal_id: str = ""
    iq_connection: str = ""
    iq_base: str = "connectcare-policies"
    iq_mcp_version: str = "2026-11-01-preview"
    search_endpoint: str = ""
    case_index: str = "cc-installations-v1"
    azure_openai_endpoint: str = ""
    embedding_deployment: str = ""
    storage_account_url: str = ""
    storage_resource_id: str = ""
    policy_container: str = "cc-policies"
    geoapify_connection: str = ""
    enable_web_search: bool = False
    enable_code_interpreter: bool = False
    outlook_connection: str = ""
    outlook_draft_tool: str = ""

    def require(self, *fields):
        missing = [k.upper() for k in fields if not getattr(self, k).strip()]
        if missing:
            raise ValueError("Configure " + ", ".join(missing))


cfg = Settings()
if cfg.jwt_secret == cfg.mcp_secret:
    raise ValueError("Use different signing keys for customer sessions and MCP.")
