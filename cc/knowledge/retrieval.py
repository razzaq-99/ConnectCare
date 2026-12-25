# Owner: Rizwan | Branch: feature/rag-search
# Agent: cc-rizwan-dev | Test: python -m scripts.team test rizwan
# Work on the TODOs below. Keep the public interface and the owner header.
"""Historical evidence is distinct from current IQ policy evidence."""

import json
import re
from functools import lru_cache

from cc.config import ROOT, cfg


@lru_cache
def cases():
    return json.loads((ROOT / "knowledge/cases.json").read_text(encoding="utf-8"))


def embeddings(texts):
    from azure.identity import DefaultAzureCredential, get_bearer_token_provider
    from openai import OpenAI

    cfg.require("azure_openai_endpoint", "embedding_deployment")
    with DefaultAzureCredential() as credential:
        token = get_bearer_token_provider(
            credential, "https://cognitiveservices.azure.com/.default"
        )
        with OpenAI(
            base_url=cfg.azure_openai_endpoint.rstrip("/") + "/openai/v1/",
            api_key=token,
            timeout=25,
            max_retries=1,
        ) as client:
            rows = client.embeddings.create(
                input=texts, model=cfg.embedding_deployment
            ).data
            return [r.embedding for r in sorted(rows, key=lambda x: x.index)]


def search_installation_cases(
    query: str, area: str | None = None, building: str | None = None, hybrid=True
):
    filters = {k: v for k, v in {"area": area, "building": building}.items() if v}
    if cfg.agent_mode == "local":
        terms = set(re.findall(r"\w+", query.lower()))
        rows = [
            r
            for r in cases()
            if all(r[k].lower() == v.lower() for k, v in filters.items())
        ]

        def score(row):
            return len(terms & set(re.findall(r"\w+", row["text"].lower())))

        return sorted((r for r in rows if score(r)), key=score, reverse=True)[:3]
    from azure.identity import DefaultAzureCredential
    from azure.search.documents import SearchClient

    cfg.require("search_endpoint")
    with (
        DefaultAzureCredential() as cred,
        SearchClient(cfg.search_endpoint, cfg.case_index, cred) as client,
    ):
        return search_index(client, query, filters, hybrid)


ALLOWED_FILTERS = ("area", "building")
PUBLIC_FIELDS = ("id", "area", "building", "text", "delay_days", "technology")


def _escape_odata(value: str) -> str:
    return str(value).replace("'", "''")


def search_index(client, query, filters, hybrid=True):
    clauses = [
        f"{key} eq '{_escape_odata(value)}'"
        for key, value in (filters or {}).items()
        if key in ALLOWED_FILTERS and value
    ]
    kwargs = {"search_text": query, "top": 3}
    if clauses:
        kwargs["filter"] = " and ".join(clauses)
    if hybrid:
        from azure.search.documents.models import VectorizedQuery

        vector = embeddings([query])[0]
        kwargs["vector_queries"] = [
            VectorizedQuery(
                vector=vector,
                k_nearest_neighbors=20,
                fields="vector",
            )
        ]
    results = client.search(**kwargs)
    return [
        {field: row[field] for field in PUBLIC_FIELDS if field in row}
        for row in list(results)[:3]
    ]


def local_policy(name):
    path = ROOT / "knowledge" / "policies" / (name + ".txt")
    lines = path.read_text(encoding="utf-8").splitlines()
    return {"source": lines[0], "answer": " ".join(lines[2:])}
