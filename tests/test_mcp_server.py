"""The video MCP server must start on a bare python3 and speak JSON-RPC correctly."""

from __future__ import annotations

import ast
import json
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT / "mcp_server" / "server.py"


def test_imports_standard_library_only():
    # .mcp.json launches it with plain python3, which may lack third-party deps.
    tree = ast.parse(SERVER.read_text())
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            mods.add(node.module.split(".")[0])
    mods.discard("__future__")
    assert mods <= set(sys.stdlib_module_names), mods - set(sys.stdlib_module_names)


class _Gateway(BaseHTTPRequestHandler):
    seen: list[tuple[str, str, str | None]] = []

    def do_GET(self):  # noqa: N802
        self.seen.append(("GET", self.path, self.headers.get("X-API-Key")))
        if self.path == "/health":
            self._send(200, {"status": "ok", "generation_available": False})
        else:
            self._send(401, {"detail": "invalid API key"})

    def _send(self, code, body):
        raw = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, *args):
        pass


def _run(messages, gateway_url):
    stdin = "\n".join(json.dumps(m) for m in messages) + "\n"
    proc = subprocess.run(
        [sys.executable, "-m", "mcp_server.server"],
        input=stdin,
        capture_output=True,
        text=True,
        cwd=ROOT,
        env={"VIDEO_GATEWAY_URL": gateway_url, "API_KEY": "k1", "PATH": "/usr/bin:/bin"},
        timeout=30,
    )
    assert proc.returncode == 0, proc.stderr
    return [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]


def test_stdio_session_against_gateway():
    httpd = HTTPServer(("127.0.0.1", 0), _Gateway)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{httpd.server_address[1]}"
    try:
        out = _run(
            [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {"requestId": 9}},
                {"jsonrpc": "2.0", "id": 2, "method": "ping"},
                {"jsonrpc": "2.0", "id": 3, "method": "tools/list"},
                {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
                 "params": {"name": "video_gateway_health", "arguments": {}}},
                {"jsonrpc": "2.0", "id": 5, "method": "tools/call",
                 "params": {"name": "video_status", "arguments": {"job_id": "x"}}},
            ],
            url,
        )
    finally:
        httpd.shutdown()

    # Notifications get no reply; every request gets exactly one.
    assert [m["id"] for m in out] == [1, 2, 3, 4, 5]
    assert out[1]["result"] == {}
    assert "video_generate" in {t["name"] for t in out[2]["result"]["tools"]}
    health = json.loads(out[3]["result"]["content"][0]["text"])
    assert health["generation_available"] is False
    assert "401" in out[4]["error"]["message"] and "invalid API key" in out[4]["error"]["message"]
    assert all(key == "k1" for _, _, key in _Gateway.seen)
