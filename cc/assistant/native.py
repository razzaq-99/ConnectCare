# Owner: Shahbaz | Branch: feature/custom-mcp
# Agent: cc-shahbaz-dev | Test: python -m scripts.team test shahbaz
# Work on the TODOs below. Keep the public interface and the owner header.
"""Native Foundry transport only. Laptop development runs in bridge mode."""

from cc.pending import Pending


def native_mcp(base, connection, tools):
    # TODO(Shahbaz): Return an azure.ai.projects.models.MCPTool for the HTTPS
    # base + /mcp/ with server_label="connectcare", project_connection_id=connection,
    # allowed_tools=list(tools) and headers={"X-ConnectCare-Context":"{{cc_context}}"}.
    # Reject non-HTTPS base with ValueError. Use require_approval="never" only for
    # this server: its writes stage proposals, and a separate customer approval is required.
    # No signing keys, session JWTs or commit capabilities belong in the agent definition.
    raise Pending("native MCP connection")
