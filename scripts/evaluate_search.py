# Shared starter code | Reviewer: Rizwan. Coordinate interface changes before editing.
"""Paired benchmark. Uses Azure AI Search plus the configured embedding deployment."""

from statistics import median
from time import perf_counter

from cc.config import cfg
from cc.knowledge.retrieval import search_installation_cases

# Synthetic labels. Have a reviewer replace these with judged relevance sets for a formal evaluation.
PROBES = [
    ("Gulberg III", "apartment", "waiting for management approval", "CASE-001"),
    ("DHA Phase 5", "apartment", "no access to the locked cabinet", "CASE-012"),
    ("Model Town", None, "all ports already allocated", "CASE-023"),
    ("Cantt", None, "missing identity document", "CASE-034"),
    ("Garden Town", None, "equipment out of stock", "CASE-045"),
    ("Jail Road", None, "cable route blocked", "CASE-056"),
    ("Model Town", None, "proof has the wrong address", "CASE-027"),
    ("Gulberg III", None, "electric socket needed", "CASE-008"),
    ("DHA Phase 5", None, "booking conflict", "CASE-019"),
    ("Garden Town", "apartment", "old verbal approval exception", "CASE-050"),
]


def benchmark():
    if cfg.agent_mode != "foundry":
        raise SystemExit("AGENT_MODE=foundry is required for the Azure comparison.")
    for hybrid in (False, True):
        times = []
        hits = 0
        for area, building, text, target in PROBES:
            start = perf_counter()
            rows = search_installation_cases(text, area, building, hybrid)
            times.append(1000 * (perf_counter() - start))
            ids = [v["id"] for v in rows]
            print("target", target, "top 3", ids)
            hits += target in ids
        print(
            "hybrid" if hybrid else "keyword",
            f"hits {hits}/{len(PROBES)}, median {median(times):.0f} ms",
        )


if __name__ == "__main__":
    benchmark()
