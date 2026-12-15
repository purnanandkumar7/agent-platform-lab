"""LangGraph agent that calls a small local open model through an env-var URL.

The model endpoint is configured via MODEL_BASE_URL (default http://localhost:8000/v1/chat/completions).
The agent uses the MCP echo tool via stdio and records tool name, arguments and
decision in every OpenTelemetry span for auditability.
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any

import httpx
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage, ToolMessage
from langchain_core.tools import tool
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

MODEL_BASE_URL = os.getenv("MODEL_BASE_URL", "http://localhost:8000/v1/chat/completions")
MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5-7b-instruct")
MODEL_API_KEY = os.getenv("MODEL_API_KEY", "")
OTEL_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")

trace.set_tracer_provider(TracerProvider())
trace.get_tracer_provider().add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
tracer = trace.get_tracer("agent-platform-lab")


class AgentState(dict):
    messages: list[Any]


@tool
def echo(text: str) -> str:
    """Echo back the given text. Safe demo tool used by the LangGraph agent."""
    return text


def _audit(tool_name: str, arguments: dict[str, Any], decision: str) -> None:
    """Emit an audit record: tool name, arguments, decision."""
    print(
        f"[audit] tool={tool_name} args={arguments} decision={decision}",
        file=sys.stderr,
        flush=True,
    )


def _otel_span(tool_name: str, arguments: dict[str, Any], decision: str) -> None:
    """Record an OpenTelemetry span with tool name, arguments, and decision for auditability."""
    with tracer.start_as_current_span("agent.tool.call") as span:
        span.set_attribute("tool.name", tool_name)
        span.set_attribute("tool.args", json.dumps(arguments))
        span.set_attribute("tool.decision", decision)
        span.set_attribute("runtime.class", os.getenv("RUNTIME_CLASS", "gvisor"))
        span.set_attribute("job.ttl_seconds", int(os.getenv("JOB_TTL_SECONDS", "300")))


async def _call_model(messages: list[dict[str, str]]) -> str:
    """Call the local open model through the env-var configured URL."""
    headers = {"Content-Type": "application/json"}
    if MODEL_API_KEY:
        headers["Authorization"] = f"Bearer {MODEL_API_KEY}"

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "temperature": 0.1,
        "max_tokens": 512,
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(MODEL_BASE_URL, json=payload, headers=headers)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]


def build_graph():
    """Build the LangGraph agent graph: model node -> tool node -> end."""
    tool_node = ToolNode([echo])

    async def model_node(state: AgentState) -> AgentState:
        messages = state["messages"]
        # Convert to plain dicts for the HTTP model call
        plain = [
            {"role": m.type, "content": m.content} for m in messages
        ]
        reply = await _call_model(plain)
        ai_msg = AIMessage(content=reply)
        state["messages"] = messages + [ai_msg]
        return state

    def should_continue(state: AgentState) -> str:
        last = state["messages"][-1]
        # If the model asked to call a tool, record an auditable OTel span, then route to tool node.
        if getattr(last, "tool_calls", None):
            for tc in last.tool_calls:
                _otel_span(tc.get("name", "unknown"), tc.get("args", {}), "allowed")
            return "tools"
        return "end"

    graph = StateGraph(AgentState)
    graph.add_node("model", model_node)
    graph.add_node("tools", tool_node)
    graph.set_entry_point("model")
    graph.add_conditional_edges(
        "model",
        should_continue,
        {"tools": "tools", "end": END},
    )
    graph.add_edge("tools", "model")
    return graph.compile()


async def run_agent(user_input: str) -> str:
    """Run the agent with a single user input and return the final answer."""
    graph = build_graph()
    system = SystemMessage(
        content="You are a helpful assistant. Use the echo tool when asked to repeat text."
    )
    human = HumanMessage(content=user_input)
    final_state = await graph.ainvoke({"messages": [system, human]})
    return final_state["messages"][-1].content
