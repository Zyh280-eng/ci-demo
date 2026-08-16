"""A tiny demo REST API built on the Python standard library.

It exposes a small set of endpoints backed by :mod:`app.calculator` so the
requests-based test framework has something stable to run against locally and
in CI without depending on external services.
"""

import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from app.calculator import add, divide, multiply, subtract

USERS = [
    {"id": 1, "name": "Alice", "role": "admin"},
    {"id": 2, "name": "Bob", "role": "user"},
    {"id": 3, "name": "Carol", "role": "user"},
]

OPS = {
    "add": add,
    "subtract": subtract,
    "multiply": multiply,
    "divide": divide,
}


def compute(op: str, a: float, b: float) -> float:
    """Apply a calculator operation, raising ValueError on invalid input."""
    if op not in OPS:
        raise ValueError(f"unsupported operation: {op}")
    return OPS[op](a, b)


class _Handler(BaseHTTPRequestHandler):
    """Request handler for the demo API."""

    def log_message(self, _format, *_args):  # pylint: disable=arguments-differ
        """Suppress default request logging to keep test output clean."""

    # ---------- helpers ----------
    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b"{}"
        try:
            data = json.loads(raw or b"{}")
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSON body: {exc}") from exc
        if not isinstance(data, dict):
            raise ValueError("JSON body must be an object")
        return data

    # ---------- routes ----------
    def do_GET(self):  # noqa: N802 - http.server naming convention; pylint: disable=invalid-name
        parsed = urlparse(self.path)
        path, query = parsed.path, parse_qs(parsed.query)
        if path == "/api/health":
            self._send_json(200, {"status": "ok", "service": "ci-demo-api"})
        elif path == "/api/users":
            self._send_json(200, {"code": 0, "data": USERS})
        elif path.startswith("/api/users/"):
            self._get_user(path.rsplit("/", 1)[-1])
        elif path == "/api/calculate":
            self._calculate_get(query)
        else:
            self._send_json(404, {"code": 404, "message": "not found"})

    def do_POST(self):  # noqa: N802 - http.server naming convention; pylint: disable=invalid-name
        path = urlparse(self.path).path
        if path == "/api/users":
            self._create_user()
        elif path == "/api/calculate":
            self._calculate_post()
        else:
            self._send_json(404, {"code": 404, "message": "not found"})

    def do_PUT(self):  # noqa: N802 - not supported; pylint: disable=invalid-name
        self._send_json(404, {"code": 404, "message": "not found"})

    def do_DELETE(self):  # noqa: N802 - not supported; pylint: disable=invalid-name
        self._send_json(404, {"code": 404, "message": "not found"})

    def _get_user(self, user_id: str) -> None:
        try:
            uid = int(user_id)
        except ValueError:
            self._send_json(400, {"code": 400, "message": f"invalid user id: {user_id}"})
            return
        user = next((u for u in USERS if u["id"] == uid), None)
        if user is None:
            self._send_json(404, {"code": 404, "message": f"user {uid} not found"})
            return
        self._send_json(200, {"code": 0, "data": user})

    def _create_user(self) -> None:
        try:
            data = self._read_json()
            name = data.get("name")
            if not name:
                self._send_json(400, {"code": 400, "message": "name is required"})
                return
            user = {
                "id": max(u["id"] for u in USERS) + 1,
                "name": name,
                "role": data.get("role", "user"),
            }
            USERS.append(user)
            self.send_response(201)
            self.send_header("Location", f"/api/users/{user['id']}")
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            payload = json.dumps({"code": 0, "data": user}, ensure_ascii=False).encode("utf-8")
            self.wfile.write(payload)
        except ValueError as exc:
            self._send_json(400, {"code": 400, "message": str(exc)})

    def _calculate_get(self, query: dict) -> None:
        try:
            op = (query.get("op") or ["add"])[0]
            a = float((query.get("a") or ["0"])[0])
            b = float((query.get("b") or ["0"])[0])
            result = compute(op, a, b)
            self._send_json(200, {"code": 0, "data": {"op": op, "a": a, "b": b, "result": result}})
        except ValueError as exc:
            self._send_json(400, {"code": 400, "message": str(exc)})

    def _calculate_post(self) -> None:
        try:
            data = self._read_json()
            op = data.get("op", "add")
            a = float(data.get("a", 0))
            b = float(data.get("b", 0))
            result = compute(op, a, b)
            self._send_json(200, {"code": 0, "data": {"op": op, "a": a, "b": b, "result": result}})
        except ValueError as exc:
            self._send_json(400, {"code": 400, "message": str(exc)})


class DemoApiServer:
    """Run :class:`_Handler` in a background thread on a free port."""

    def __init__(self, host: str = "127.0.0.1", port: int = 0):
        self.host = host
        self.port = port
        self._httpd = None
        self._thread = None

    @property
    def base_url(self) -> str:
        return f"http://{self.host}:{self.port}"

    def start(self) -> None:
        self._httpd = ThreadingHTTPServer((self.host, self.port), _Handler)
        self.port = self._httpd.server_address[1]
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None


def main() -> None:  # pragma: no cover - manual entry point
    """Run the demo API in the foreground (useful for local debugging)."""
    server = DemoApiServer(port=int(os.getenv("PORT", "8000")))
    server.start()
    print(f"Demo API listening on {server.base_url}")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("shutting down...")
    finally:
        server.stop()


if __name__ == "__main__":
    main()
