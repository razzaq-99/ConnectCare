# Owner: Hamza | Branch: feature/foundry-iq
# Agent: cc-hamza-dev | Test: python -m scripts.team test hamza
# TODO(Hamza): Add an edge case for your implementation. Keep these acceptance checks.

from sqlalchemy import delete

from cc.applications import service
from cc.applications.models import Document
from cc.config import cfg
from cc.db import Session
from cc.knowledge.iq import iq_url, kb_definitions, policy_tool
from tests.members.support import call, result


def test_build_iq_source(monkeypatch):
    monkeypatch.setattr(
        cfg,
        "storage_resource_id",
        "/subscriptions/test/resourceGroups/cc/providers/Microsoft.Storage/storageAccounts/demo",
    )
    source, kb = kb_definitions()
    assert source.name == cfg.iq_base + "-blob"
    assert kb.name == cfg.iq_base
    assert kb.as_dict()["knowledgeSources"] == [{"name": source.name}]
    assert cfg.storage_resource_id in str(source.as_dict())


def test_iq_retrieval_only():
    tool = policy_tool().as_dict()
    assert tool["allowed_tools"] == ["knowledge_base_retrieve"]
    assert tool["server_label"] == "policy_iq"
    assert tool["server_url"] == iq_url()
    assert tool["project_connection_id"] == cfg.iq_connection
    assert tool["require_approval"] == "never"


def test_documents_require_real_verification(users):
    old, new = users
    op = "get_document_checklist"
    assert call(new, op, application_id="CC-1086").status_code == 404
    ok = result(old, op, application_id="CC-1086")
    assert ok["complete"] is True and not ok["missing"] and len(ok["documents"]) == 3
    with Session.begin() as s:
        s.execute(
            delete(Document).where(
                Document.app_id == "CC-1086", Document.name == "Building permission"
            )
        )
    partial = result(old, op, application_id="CC-1086")
    assert partial["complete"] is False and partial["missing"] == [
        "Building permission"
    ]


def test_empty_checklist_is_incomplete(users):
    old, _ = users
    with Session.begin() as s:
        s.execute(delete(Document).where(Document.app_id == "CC-1086"))
    empty = result(old, "get_document_checklist", application_id="CC-1086")
    assert empty["documents"] == []
    assert empty["complete"] is False
    assert empty["missing"] == sorted(service.DOCUMENTS)
