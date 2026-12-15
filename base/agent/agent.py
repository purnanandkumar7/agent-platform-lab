"""LangGraph agent: model (OpenAI-compatible URL from env) -> MCP tools -> model.

- MODEL_BASE_URL   chat-completions endpoint of any OpenAI-compatible server
- MCP_URL          streamable-HTTP MCP endpoint (official MCP Python SDK client)
- ALLOWED_TOOLS    comma-separated allow-list; anything else is denied and audited
- OTEL_EXPORTER_OTLP_ENDPOINT  if set, spans go to that collector, else to stdout

One agent run == one trace. Every tool call is a child span carrying
tool.name, tool.args and tool.decision.

Modes:  `python agent.py task "<prompt>"`  run once and exit (used by the per-task Job)
        `python agent.py serve`            HTTP server with /healthz, /readyz, POST /run
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, TypedDict

import httpx
from langgraph.graph import END, StateGraph
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter, SimpleSpanProcessor

MODEL_BASE_URL = os.getenv("MODEL_BASE_URL", "http://localhost:8000/v1/chat/completions")
MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5-7b-instruct")
MCP_URL = os.getenv("MCP_URL", "http://localhost:8000/mcp")
ALLOWED_TOOLS = {t.strip() for t in os.getenv("ALLOWED_TOOLS", "echo").split(",") if t.strip()}
MAX_STEPS = int(os.getenv("MAX_STEPS", "4"))


def _init_tracing() -> trace.Tracer:
    provider = TracerProvider(resource=Resource.create({"service.name": "agent"}))
    endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
    if endpoint:
        from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint, insecure=True)))
    else:
        provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter(out=sys.stderr)))
    trace.set_tracer_provider(provider)
    return trace.get_tracer("agent-platform-lab")


tracer = _init_tracing()

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "echo",
            "description": "Echo back the given text.",
            "parameters": {
                "type": "object",
                "properties": {"text": {"type": "string"}},
                "required": ["text"],
            },
        },
    }
]


class State(TypedDict):
    messages: list[dict[str, Any]]
    steps: int


async def _call_model(messages: list[dict[str, Any]]) -> dict[str, Any]:
    payload = {"model": MODEL_NAME, "messages": messages, "tools": TOOLS_SCHEMA, "temperature": 0.1}
    headers = {"Authorization": f"Bearer {os.environ['MODEL_API_KEY']}"} if os.getenv("MODEL_API_KEY") else {}
    async with httpx.AsyncClient(timeout=120.0) as client:
        resp = await client.post(MODEL_BASE_URL, json=payload, headers=headers)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]


async def _call_mcp_tool(name: str, arguments: dict[str, Any]) -> str:
    async with streamablehttp_client(MCP_URL) as (read, write, _):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(name, arguments)
            return "".join(getattr(c, "text", "") for c in result.content)


async def model_node(state: State) -> State:
    reply = await _call_model(state["messages"])
    msg: dict[str, Any] = {"role": "assistant", "content": reply.get("content")}
    if reply.get("tool_calls"):
        msg["tool_calls"] = reply["tool_calls"]
    return {"messages": state["messages"] + [msg], "steps": state["steps"] + 1}


async def tool_node(state: State) -> State:
    out = list(state["messages"])
    for call in state["messages"][-1]["tool_calls"]:
        name = call["function"]["name"]
        args = json.loads(call["function"].get("arguments") or "{}")
        with tracer.start_as_current_span("tool.call") as span:
            allowed = name in ALLOWED_TOOLS
            span.set_attribute("tool.name", name)
            span.set_attribute("tool.args", json.dumps(args))
            span.set_attribute("tool.decision", "allow" if allowed else "deny")
            if allowed:
                content = await _call_mcp_tool(name, args)
            else:
                content = f"denied: tool '{name}' is not on the allow-list"
        out.append({"role": "tool", "tool_call_id": call.get("id", ""), "content": content})
    return {"messages": out, "steps": state["steps"]}


def _route(state: State) -> str:
    last = state["messages"][-1]
    return "tools" if last.get("tool_calls") and state["steps"] < MAX_STEPS else "end"


def build_graph():
    g = StateGraph(State)
    g.add_node("model", model_node)
    g.add_node("tools", tool_node)
    g.set_entry_point("model")
    g.add_conditional_edges("model", _route, {"tools": "tools", "end": END})
    g.add_edge("tools", "model")
    return g.compile()


async def run_agent(prompt: str) -> str:
    with tracer.start_as_current_span("agent.run") as span:
        span.set_attribute("agent.prompt_chars", len(prompt))
        final = await build_graph().ainvoke(
            {
                "messages": [
                    {"role": "system", "content": "Use the echo tool when asked to repeat text."},
                    {"role": "user", "content": prompt},
                ],
                "steps": 0,
            }
        )
        return final["messages"][-1].get("content") or ""


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _reply(self, code: int, body: str) -> None:
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/healthz", "/readyz"):
            self._reply(200, "ok")
        else:
            self._reply(404, "not found")

    def do_POST(self):
        if self.path != "/run":
            return self._reply(404, "not found")
        n = int(self.headers.get("Content-Length", 0))
        prompt = json.loads(self.rfile.read(n) or b"{}").get("prompt", "")
        try:
            self._reply(200, asyncio.run(run_agent(prompt)))
        except Exception as e:  # report to caller; keep server alive
            self._reply(500, f"error: {e}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "task"
    if mode == "serve":
        ThreadingHTTPServer(("0.0.0.0", 8000), _Handler).serve_forever()
    else:
        answer = asyncio.run(run_agent(" ".join(sys.argv[2:]) or "hello from the sandbox"))
        print(answer)
        trace.get_tracer_provider().force_flush()
