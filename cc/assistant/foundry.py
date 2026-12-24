# Owner: Abdul Razzaq | Branch: feature/agent-sdk
# Agent: cc-abdul-dev | Test: python -m scripts.team test abdul
# Work on the TODOs below. Keep the public interface and the owner header.
"""Azure AI Projects + Responses SDK, with a bounded multi-tool conversation loop."""

import asyncio
import json
import logging

from cc.auth import capability
from cc.config import cfg
from cc.db import Rejected, now

from .agent import project
from .functions import dispatch


def evidence(item, result=None):
    # TODO(Abdul Razzaq): For function results emit each nonempty cases[].id.
    # For SDK message content walk annotations and take the first nonempty
    # title, filename, url or file_id per annotation. Limit labels to 220 chars.
    # Preserve order, remove duplicates and ignore missing fields. A missing
    # annotation must never break an otherwise valid answer.
    return []


async def run_loop(client, owner, trace, conversation, text, area):
    cfg.require("foundry_agent")
    inputs = [
        {
            "role": "user",
            "content": f"Today in PKT: {now().date()}. Lookup area: {area or 'unspecified'}.\n{text}",
        }
    ]
    calls = []
    citations = []
    tokens = 0
    for _ in range(10):
        extra = {"agent": {"type": "agent_reference", "name": cfg.foundry_agent}}
        if cfg.tool_transport == "native":
            extra["structured_inputs"] = {"cc_context": capability(owner, trace)}
        response = await asyncio.to_thread(
            client.responses.create,
            conversation=conversation,
            input=inputs,
            extra_body=extra,
        )
        tokens += getattr(getattr(response, "usage", None), "total_tokens", 0) or 0
        inputs = []
        for item in response.output:
            kind = item.type
            if kind == "function_call":
                calls.append(item.name)
                try:
                    args = json.loads(item.arguments)
                    if not isinstance(args, dict):
                        raise TypeError()
                    result = await dispatch(owner, trace, item.name, args)
                except (ValueError, TypeError):
                    result = {"error": "Invalid arguments"}
                inputs.append(
                    {
                        "type": "function_call_output",
                        "call_id": item.call_id,
                        "output": json.dumps(result),
                    }
                )
                citations.extend(evidence(item, result))
            elif kind == "mcp_approval_request":
                # Catalog writes have no approval path in this pilot. Deny even if prompted to send.
                inputs.append(
                    {
                        "type": "mcp_approval_response",
                        "approval_request_id": item.id,
                        "approve": False,
                        "reason": "Only in-app draft text is permitted.",
                    }
                )
                calls.append("catalog approval blocked")
            elif kind == "message":
                citations.extend(evidence(item))
            elif kind.endswith("_call"):
                calls.append(getattr(item, "name", None) or kind)
        if not inputs:
            if getattr(response, "status", None) in {
                "failed",
                "incomplete",
                "cancelled",
            }:
                raise Rejected("Foundry did not complete the request.", 502)
            return {
                "answer": response.output_text or "Please clarify your request.",
                "calls": calls,
                "citations": list(dict.fromkeys(citations)),
                "tokens": tokens,
            }
    raise Rejected("Tool limit reached. Please try a smaller request.", 502)


async def ask(owner, trace, remote, text, area):
    try:
        async with asyncio.timeout(110):
            with (
                project() as projects,
                projects.get_openai_client(timeout=50, max_retries=1) as client,
            ):
                if not remote:
                    remote = (await asyncio.to_thread(client.conversations.create)).id
                return await run_loop(client, owner, trace, remote, text, area), remote
    except Rejected:
        raise
    except Exception as exc:
        logging.getLogger(__name__).warning(
            "Foundry request %s failed (%s)", trace, type(exc).__name__
        )
        raise Rejected(
            "Foundry unavailable. Check the agent version, project settings and Azure sign-in. Reference "
            + trace[:10],
            502,
        ) from exc
