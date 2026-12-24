# Owner: Hamza | Branch: feature/foundry-iq
# Agent: cc-hamza-dev | Test: python -m scripts.team test hamza
# Work on the TODOs below. Keep the public interface and the owner header.
"""Foundry IQ policy source. Synthetic texts live in knowledge/policies."""

from cc.config import cfg
from cc.pending import Pending


def iq_url():
    return f"{cfg.search_endpoint.rstrip('/')}/knowledgebases/{cfg.iq_base}/mcp?api-version={cfg.iq_mcp_version}"


def kb_definitions():
    # TODO(Hamza): Build (AzureBlobKnowledgeSource, KnowledgeBase) using the models
    # from azure.search.documents.indexes. Name the source cfg.iq_base + "-blob".
    # Use AzureBlobKnowledgeSourceParameters with container_name=cfg.policy_container
    # and connection_string="ResourceId=<cfg.storage_resource_id>;". Link it by name
    # with KnowledgeSourceReference. Return objects only, no network calls.
    raise Pending("policy knowledge base")


def policy_tool():
    # TODO(Hamza): Return an azure.ai.projects.models.MCPTool. Label policy_iq,
    # server_url=iq_url(), project_connection_id=cfg.iq_connection. Only allow
    # knowledge_base_retrieve and set require_approval="never" for this read-only tool.
    # Keep retrieval of current policy separate from historical cases.
    raise Pending("Foundry IQ tool")
