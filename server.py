#!/usr/bin/env python3
"""
CBB Harness Web Server — built-in HTTP only, zero dependencies
"""

import json
import os
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

from engine import CBBEngine

ENGINE = CBBEngine()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass  # quiet

    def _send_json(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, rel_path, mime):
        full = os.path.join(BASE_DIR, rel_path)
        if not os.path.exists(full):
            self.send_error(404)
            return
        with open(full, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        if path == "/":
            self._send_file("static/index.html", "text/html")
        elif path == "/api/state":
            self._send_json({"state": ENGINE.get_state()})
        elif path.startswith("/static/"):
            ext = os.path.splitext(path)[1]
            mime = {
                ".html": "text/html", ".css": "text/css", ".js": "application/javascript",
                ".png": "image/png", ".jpg": "image/jpeg", ".svg": "image/svg+xml",
            }.get(ext, "application/octet-stream")
            self._send_file(path.lstrip("/"), mime)
        else:
            self.send_error(404)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        try:
            payload = json.loads(body) if body else {}
        except Exception:
            payload = {}

        if path == "/api/diagnose":
            result = ENGINE.run_diagnostic_cycle(payload)
            self._send_json(result)
        elif path == "/api/reset":
            ENGINE.reset()
            self._send_json({"ok": True, "state": ENGINE.get_state()})
        elif path == "/api/observer_prompt":
            query = payload.get("query", "")
            prompt = ENGINE.build_observer_prompt(query)
            self._send_json({"prompt": prompt})
        elif path == "/api/observer_response":
            text = payload.get("response", "")
            delta = ENGINE.process_llm_response(text)
            self._send_json({"delta": delta, "state": ENGINE.get_state()})
        else:
            self.send_error(404)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()


def run(port=8787):
    srv = HTTPServer(("0.0.0.0", port), Handler)
    print(f"CBB Harness running at http://0.0.0.0:{port}")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8787
    run(port)
