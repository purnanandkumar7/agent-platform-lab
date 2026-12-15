"""MCP tool server built on the official MCP Python SDK.

Exposes a single deterministic tool (`echo`) that the LangGraph agent can call.
Each invocation records the tool name, arguments and decision for auditability.
"""

from __future__ import annotations

import asyncio
import os
import sys
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    CallToolRequest,
    CallToolResult,
    ListToolsRequest,
    ListToolsResult,
    Tool,
    TextContent,
)

server = Server("agent-platform-mcp")


@server.list_tools()
async def list_tools() -> ListToolsResult:
    return ListToolsResult(
        tools=[
            Tool(
                name="echo",
                description="Echo back the given text. Safe demo tool used by the LangGraph agent.",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "text": {"type": "string", "description": "Text to echo back"},
                    },
                    "required": ["text"],
                },
            )
        ]
    )


@server.call_tool()
async def call_tool(request: CallToolRequest) -> CallToolResult:
    name = request.name
    arguments = request.arguments or {}

    # Auditability: every tool call logs name, arguments and the decision.
    print(
        f"[audit] tool={name} args={arguments} decision=allowed",
        file=sys.stderr,
        flush=True,
    )

    if name != "echo":
        return CallToolResult(
            content=[TextContent(type="text", text=f"unknown tool: {name}")],
            isError=True,
        )

    text = arguments.get("text", "")
    return CallToolResult(
        content=[TextContent(type="text", text=text)]
    )


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )


if __name__ == "__main__":
    asyncio.run(main())
