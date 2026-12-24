# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
"""Print a definition offline. Creating a development version is an explicit opt-in."""

import argparse
import asyncio
import json

from cc.assistant.agent import definition, project
from cc.config import cfg
from cc.pending import Pending
from scripts.team import TEAM, agent_name


def check_target(member):
    expected = agent_name(member)
    if cfg.foundry_agent != expected:
        raise ValueError(f"Set FOUNDRY_AGENT={expected} in your own .env first.")
    cfg.require("foundry_project_endpoint", "foundry_model")
    return expected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--publish",
        action="store_true",
        help="Create a version of your personal dev agent",
    )
    parser.add_argument("--member", choices=TEAM)
    args = parser.parse_args()
    if args.publish and not args.member:
        parser.error(
            "--publish requires --member and a matching development agent in .env"
        )
    try:
        if args.publish:
            target = check_target(args.member)
        elif not cfg.foundry_model:
            cfg.foundry_model = "preview-only"
        spec = asyncio.run(definition())
    except (Pending, ValueError) as exc:
        parser.error(str(exc))
    if not args.publish:
        print(json.dumps(spec.as_dict(), indent=2))
        return
    print("Project", cfg.foundry_project_endpoint, "Agent", target)
    with project() as client:
        agent = client.agents.create_version(agent_name=target, definition=spec)
        print("Created development version", agent.name, agent.version)


if __name__ == "__main__":
    main()
