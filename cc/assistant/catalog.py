# Owner: Bashkan | Branch: feature/geoapify
# Agent: cc-bashkan-dev | Test: python -m scripts.team test bashkan
# Work on the TODOs below. Keep the public interface and the owner header.
"""Optional Foundry tools. Leave all settings off during local development."""

from cc.pending import Pending


def catalog_tools(settings):
    if not (
        settings.enable_web_search
        or settings.enable_code_interpreter
        or settings.outlook_connection
    ):
        return []
    # TODO(Bashkan): Return SDK tools for the enabled flags only. Use WebSearchTool
    # and CodeInterpreterTool with an auto container. If Outlook is configured, allow
    # exactly the configured draft operation via MCPTool connector_outlookemail,
    # require_approval="always". Reject absent, non-draft or send operations with ValueError.
    # The supplied runtime refuses catalog write approvals. Keep that protection intact.
    raise Pending("optional catalog tools")
