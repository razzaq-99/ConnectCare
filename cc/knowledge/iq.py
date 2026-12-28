# Owner: Hamza | Branch: feature/foundry-iq
# Agent: cc-hamza-dev | Test: python -m scripts.team test hamza
# Work on the TODOs below. Keep the public interface and the owner header.
"""Foundry IQ policy source. Synthetic texts live in knowledge/policies."""

from azure.ai.projects.models import MCPTool
from azure.search.documents.indexes.models import (
    AzureBlobKnowledgeSource,
    AzureBlobKnowledgeSourceParameters,
    KnowledgeBase,
    KnowledgeSourceReference,
)

from cc.config import cfg


def iq_url():
    return f"{cfg.search_endpoint.rstrip('/')}/knowledgebases/{cfg.iq_base}/mcp?api-version={cfg.iq_mcp_version}"


def kb_definitions():
    source_name = f"{cfg.iq_base}-blob"
    source = AzureBlobKnowledgeSource(
        name=source_name,
        azure_blob_parameters=AzureBlobKnowledgeSourceParameters(
            connection_string=f"ResourceId={cfg.storage_resource_id};",
            container_name=cfg.policy_container,
        ),
    )
    kb = KnowledgeBase(
        name=cfg.iq_base,
        knowledge_sources=[KnowledgeSourceReference(name=source.name)],
    )
    return source, kb


def policy_tool():
    return MCPTool(
        server_label="policy_iq",
        server_url=iq_url(),
        project_connection_id=cfg.iq_connection,
        allowed_tools=["knowledge_base_retrieve"],
        require_approval="never",
    )
