# Shared starter code | Reviewer: Hamza and Rizwan. Coordinate interface changes before editing.
"""Idempotent resource setup for the synthetic development dataset. Run deliberately."""

import argparse
import contextlib

from azure.core.exceptions import ResourceExistsError
from azure.identity import DefaultAzureCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes import models as M
from azure.storage.blob import BlobServiceClient

from cc.config import ROOT, cfg
from cc.knowledge.iq import kb_definitions
from cc.knowledge.retrieval import cases, embeddings


def iq(cred, indexes):
    cfg.require("storage_account_url", "storage_resource_id")
    source, kb = kb_definitions()
    with BlobServiceClient(cfg.storage_account_url, credential=cred) as blob:
        container = blob.get_container_client(cfg.policy_container)
        with contextlib.suppress(ResourceExistsError):
            container.create_container()
        for p in sorted((ROOT / "knowledge/policies").glob("*.txt")):
            container.upload_blob(p.name, p.read_bytes(), overwrite=True)
    indexes.create_or_update_knowledge_source(source)
    indexes.create_or_update_knowledge_base(kb)
    print(
        "Knowledge base submitted. Check ingestion status before publishing.", kb.name
    )


def case_definition(dim):
    t = M.SearchFieldDataType
    fields = [
        M.SimpleField(name="id", type=t.String, key=True),
        M.SearchableField(name="text", type=t.String),
        M.SimpleField(name="delay_days", type=t.Int32),
        *[
            M.SimpleField(name=n, type=t.String, filterable=True)
            for n in ["area", "building", "technology"]
        ],
        M.SearchField(
            name="vector",
            type=t.Collection(t.Single),
            searchable=True,
            vector_search_dimensions=dim,
            vector_search_profile_name="cc-knn",
        ),
    ]
    vector = M.VectorSearch(
        algorithms=[M.HnswAlgorithmConfiguration(name="cc-hnsw")],
        profiles=[
            M.VectorSearchProfile(name="cc-knn", algorithm_configuration_name="cc-hnsw")
        ],
    )
    return M.SearchIndex(name=cfg.case_index, fields=fields, vector_search=vector)


def index_cases(cred, indexes):
    rows = cases()
    vec = embeddings([x["text"] for x in rows])
    indexes.create_or_update_index(case_definition(len(vec[0])))
    with SearchClient(cfg.search_endpoint, cfg.case_index, cred) as client:
        results = client.upload_documents(
            [{**r, "vector": v} for r, v in zip(rows, vec, strict=True)]
        )
        if not all(r.succeeded for r in results):
            raise RuntimeError("An upload failed. Check the index schema.")
        print("Indexed cases", len(results))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("target", choices=["iq", "cases", "both", "status"])
    p.add_argument(
        "--apply",
        action="store_true",
        help="Allow writes to shared development resources",
    )
    a = p.parse_args()
    if a.target != "status" and not a.apply:
        p.error("Coordinate with the team lead, then pass --apply to write to Azure.")
    cfg.require("search_endpoint")
    with (
        DefaultAzureCredential() as cred,
        SearchIndexClient(cfg.search_endpoint, cred) as indexes,
    ):
        if a.target in ("iq", "both"):
            iq(cred, indexes)
        if a.target in ("cases", "both"):
            index_cases(cred, indexes)
        if a.target == "status":
            print(indexes.get_knowledge_source_status(cfg.iq_base + "-blob"))
