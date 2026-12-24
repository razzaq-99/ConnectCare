# Shared starter code | Reviewer: Shahbaz. Coordinate interface changes before editing.
"""Call one member's MCP tool via FastAPI without depending on the assistant."""

import argparse
import json

from scripts.team import TEAM
from scripts.verify import signed_in


def arguments(tool, home):
    profile = home["profile"]
    app = home["application"]
    if tool == "get_customer_details":
        return {}
    if tool == "list_internet_packages":
        return {"area": profile["area"]}
    if tool == "create_connection_application":
        if app:
            raise SystemExit(
                "Use a newly registered test customer without an application."
            )
        plan = next(p for p in home["quotes"] if p["package_id"] == "P75")
        return {
            "address_id": profile["address_id"],
            **{k: plan[k] for k in ("package_id", "quote_version", "initial_pkr")},
        }
    if not app:
        raise SystemExit(
            "Use the returning test customer with an application. See TESTING.md."
        )
    ref = {"application_id": app["application_id"]}
    if tool in {
        "get_available_slots",
        "get_application_status",
        "get_document_checklist",
    }:
        return ref
    if tool == "schedule_installation":
        if app["stage"] != "approved":
            raise SystemExit(
                "Use a verified application without a booking. See TESTING.md."
            )
        args = {**ref, "version": app["version"]}
    else:
        booking = app.get("visit")
        if not booking:
            raise SystemExit("Choose a synthetic customer with a scheduled visit.")
        args = {k: booking[k] for k in ("booking_id", "version")}
    if tool == "cancel_installation":
        return {**args, "reason": "Preview only"}
    if not home["slots"]:
        raise SystemExit("No free slots. Run setup to add future sample slots.")
    return {**args, "slot_id": home["slots"][0]["slot_id"]}


def probe(client, tool):
    home = client.get("/me").raise_for_status().json()
    response = client.post(
        "/tools", json={"name": tool, "arguments": arguments(tool, home)}
    )
    if not response.is_success:
        raise SystemExit(
            f"{tool} ({response.status_code}) {response.json().get('detail', 'Request failed')}"
        )
    data = response.json()
    for review in data["reviews"]:
        client.post(
            "/reviews/" + review["id"], json={"accept": False}
        ).raise_for_status()
    print(tool, json.dumps(data["result"], indent=2))
    if data["reviews"]:
        print("Declined the preview. No business change was approved.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("member", choices=TEAM, type=str.casefold)
    parser.add_argument("--tool", help="Choose one of your assigned tool names")
    args = parser.parse_args()
    options = TEAM[args.member][4]
    name = args.tool or options[0]
    if name not in options:
        parser.error("Choose one of " + ", ".join(options))
    with signed_in() as client:
        probe(client, name)
