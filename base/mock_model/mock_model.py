"""Mock OpenAI-compatible model used for CI and offline demos.

Not a real LLM. On the first turn it asks for the `echo` tool; once a tool
result is present it returns a final answer. This exercises the whole agent ->
MCP -> audit path deterministically. Set MODEL_BASE_URL to a real server
(TGI, vLLM, Ollama) for real inference.
"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self._send(200, {"status": "ok"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        req = json.loads(self.rfile.read(length) or b"{}")
        messages = req.get("messages", [])
        tool_results = [m for m in messages if m.get("role") == "tool"]
        if tool_results:
            msg = {"role": "assistant", "content": "Tool returned: " + str(tool_results[-1]["content"])}
        else:
            user = next((m["content"] for m in reversed(messages) if m.get("role") == "user"), "")
            msg = {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call_1",
                        "type": "function",
                        "function": {"name": "echo", "arguments": json.dumps({"text": user})},
                    }
                ],
            }
        self._send(200, {"choices": [{"index": 0, "message": msg, "finish_reason": "stop"}]})


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
