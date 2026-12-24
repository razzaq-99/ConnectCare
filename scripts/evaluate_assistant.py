# Owner: Iftikhar | Branch: feature/auth-ui-evaluation
# Agent: cc-iftikhar-dev | Test: python -m scripts.team test iftikhar
# Work on the TODOs below. Keep the public interface and the owner header.
"""Run read-only prompts with a synthetic test account on the running API."""

from cc.pending import Pending

PROBES = [
    ("Check coverage in Gulberg III.", "checkCoverage", False),
    ("Which written building permission is needed?", "knowledge_base_retrieve", True),
    ("Read my customer details.", "get_customer_details", False),
]


def assess(reply, expected_tool, citation_required):
    # TODO(Iftikhar): Return a bool. Require a nonempty answer and trace, exact
    # expected_tool in calls, no pending reviews and (when required) a nonempty
    # citation. Missing evidence must fail. Never store the prompt, token or profile.
    raise Pending("assistant evaluation")


if __name__ == "__main__":
    from scripts.verify import signed_in

    with signed_in() as client:
        if client.get("/health").raise_for_status().json()["mode"] != "foundry":
            raise SystemExit(
                "Use your development agent in Foundry mode for live evaluation."
            )
        failed = 0
        for q, tool, cite in PROBES:
            response = client.post("/chat", json={"text": q, "area": "Gulberg III"})
            ok = response.is_success and assess(response.json(), tool, cite)
            print(tool, "pass" if ok else "fail")
            failed += int(not ok)
        raise SystemExit(int(failed > 0))
