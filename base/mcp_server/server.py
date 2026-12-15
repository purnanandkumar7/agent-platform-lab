"""MCP tool server built on the official MCP Python SDK (FastMCP, streamable HTTP).

Exposes one deterministic tool, `echo`. Every call is logged with tool name and
arguments so the server side of the audit trail exists independently of the agent.
"""

from __future__ import annotations

import json
import os
import sys

from mcp.server.fastmcp import FastMCP

mcp = FastMCP(
    "agent-platform-mcp",
    host=os.getenv("MCP_HOST", "0.0.0.0"),
    port=int(os.getenv("MCP_PORT", "8000")),
)


@mcp.tool()
def echo(text: str) -> str:
    """Echo back the given text."""
    print(
        "[mcp-audit] " + json.dumps({"tool": "echo", "args": {"text": text}}),
        file=sys.stderr,
        flush=True,
    )
    return text


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
