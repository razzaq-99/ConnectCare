# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
"""Run from the repository root. No Azure login or .env needed for these commands."""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Each entry is (display name, branch suffix, assignment, owned paths, MCP tool names).
TEAM = {
    "abdul": [
        "Abdul Razzaq",
        "agent-sdk",
        "Foundry orchestration, citations and cancellations",
        [
            "cc/assistant/foundry.py",
            "cc/assistant/agent.py",
            "cc/installations/cancel.py",
        ],
        ["cancel_installation"],
    ],
    "shahbaz": [
        "Shahbaz",
        "custom-mcp",
        "Native MCP, applications and scheduling",
        [
            "cc/assistant/native.py",
            "cc/applications/create.py",
            "cc/installations/schedule.py",
        ],
        ["create_connection_application", "schedule_installation"],
    ],
    "hamza": [
        "Hamza",
        "foundry-iq",
        "Foundry IQ and document verification status",
        ["cc/knowledge/iq.py", "cc/applications/documents.py"],
        ["get_document_checklist"],
    ],
    "rizwan": [
        "Rizwan",
        "rag-search",
        "Azure AI Search hybrid retrieval and rescheduling",
        ["cc/knowledge/retrieval.py", "cc/installations/move.py"],
        ["reschedule_installation"],
    ],
    "dastageer": [
        "Dastageer",
        "openapi",
        "Coverage OpenAPI contract and application status",
        ["cc/coverage/openapi.py", "cc/applications/progress.py"],
        ["get_application_status"],
    ],
    "quratulain": [
        "Quratulain",
        "function-tools",
        "Custom functions, recommendations and package catalog",
        ["cc/packages/service.py"],
        ["list_internet_packages"],
    ],
    "bashkan": [
        "Bashkan",
        "geoapify",
        "Geoapify, optional catalog tools and slot discovery",
        [
            "cc/coverage/geoapify.py",
            "cc/assistant/catalog.py",
            "cc/installations/availability.py",
        ],
        ["get_available_slots"],
    ],
    "iftikhar": [
        "Iftikhar",
        "auth-ui-evaluation",
        "Customer context, session UI and agent evaluation",
        [
            "cc/customers/context.py",
            "scripts/evaluate_assistant.py",
            "frontend/component/bridge.mjs",
        ],
        ["get_customer_details"],
    ],
}


def agent_name(member):
    return f"cc-{member}-dev"


def files_for(member):
    return [*TEAM[member][3], f"tests/members/test_{member}.py"]


def show(member):
    person, branch, topic, _, tools = TEAM[member]
    print(f"{person} | feature/{branch} | {agent_name(member)}")
    print(topic)
    print("MCP", ", ".join(tools))
    for name in files_for(member):
        print("  ", name)
    print(f"  python -m scripts.team test {member}")


def test(members):
    if members == ["all"]:
        targets = ["tests"]
    else:
        targets = [f"tests/members/test_{m}.py" for m in members]
    if not targets:
        print("No assigned files changed. Baseline checks run separately.")
        return
    raise SystemExit(
        subprocess.call(
            [sys.executable, "-m", "pytest", "-q", "--tb=short", *targets], cwd=ROOT
        )
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="op", required=True)
    sub.add_parser("list")
    sub.add_parser("show").add_argument("member", type=str.casefold, choices=TEAM)
    sub.add_parser("test").add_argument(
        "member", type=str.casefold, choices=[*TEAM, "all"]
    )
    sub.add_parser("changed").add_argument("base", help="Git base commit for PR checks")
    args = p.parse_args()
    if args.op == "list":
        for key, entry in TEAM.items():
            print(f"{key:12} {entry[0]:16} feature/{entry[1]:21} {entry[2]}")
    elif args.op == "show":
        show(args.member)
    elif args.op == "test":
        test([args.member])
    else:
        paths = set(
            subprocess.check_output(
                ["git", "diff", "--name-only", args.base, "HEAD", "--"],
                cwd=ROOT,
                text=True,
            ).splitlines()
        )
        members = [m for m in TEAM if set(files_for(m)) & paths]
        for m in members:
            show(m)
        test(members)


if __name__ == "__main__":
    main()
