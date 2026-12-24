# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
"""Check the running API without modifying customer installations."""

import argparse
from contextlib import contextmanager
from getpass import getpass

import httpx

from cc.config import cfg


@contextmanager
def signed_in():
    with httpx.Client(
        base_url=cfg.api_url,
        trust_env=False,
        timeout=125,
        headers={"X-ConnectCare": "1"},
    ) as client:
        email = input("ConnectCare email: ").strip()
        result = client.post(
            "/auth/login", json={"email": email, "password": getpass("Password: ")}
        )
        if result.status_code != 200:
            raise SystemExit("Could not sign in. Check your credentials and API.")
        try:
            yield client
        finally:
            client.post("/auth/logout").raise_for_status()


def verify(cloud=False, geo=False):
    with signed_in() as client:

        def get(route, **params):
            return client.get(route, params=params).raise_for_status().json()

        def post(route, **data):
            return client.post(route, json=data).raise_for_status().json()

        mode = get("/health")["mode"]
        user = get("/me")["profile"]
        print("API and database OK ·", mode)
        response = client.post("/tools", json={"name": "get_customer_details"})
        if response.status_code == 501 and not cloud:
            print("MCP customer context pending. Identity checked through /me only.")
        else:
            assert (
                response.raise_for_status().json()["result"]["customer"]
                == user["customer"]
            )
            print("HTTP MCP identity and ownership OK")
        area = "Gulberg III"
        coverage = get("/coverage/check", city="Lahore", area=area)
        print("ISP inventory OK · available ports", coverage["free_ports"])
        if geo:
            loc = get("/location", area=area)
            print("Geoapify MCP matched", loc["label"])
        if cloud:
            if mode != "foundry":
                raise SystemExit("Set AGENT_MODE=foundry and restart the API first.")
            checks = [
                (
                    "Use knowledge_base_retrieve. What written permission does an apartment installation require? Cite source and section.",
                    "knowledge_base_retrieve",
                ),
                (
                    "Use calculate_initial_cost for package P75. What is the initial amount in PKR?",
                    "calculate_initial_cost",
                ),
                (
                    "Search historical apartment fiber cabinet delays in Gulberg III. Cite case IDs.",
                    "search_installation_cases",
                ),
                (
                    "Read my details and tell me my application stage. Do not change records.",
                    "get_customer_details",
                ),
            ]
            for q, tool in checks:
                reply = post("/chat", text=q, area=area)
                print(tool, reply["trace"], reply["calls"], reply["citations"])
                if tool not in reply["calls"] or reply["reviews"]:
                    raise SystemExit(
                        "Expected read-only tool evidence was missing. Inspect the Foundry trace."
                    )
                print(reply["answer"][:500])
            print(
                "Inspect answers against the synthetic policy and case files. Cloud calls were made."
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument(
        "--cloud",
        action="store_true",
        help="Run four synthetic prompts through the active Foundry agent, creating conversations.",
    )
    p.add_argument(
        "--geo", action="store_true", help="Use one external Geoapify lookup."
    )
    a = p.parse_args()
    verify(a.cloud, a.geo)
