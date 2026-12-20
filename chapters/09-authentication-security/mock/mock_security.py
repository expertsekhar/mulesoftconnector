"""Loopback-only protected resource fixture; NOT an OAuth server."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import argparse
import hmac
import json
import os
import re


def make_server(token: str, port: int = 8090):
    # Make accidental use of ordinary real tokens less likely. Never supply a real secret.
    if not isinstance(token, str) or not re.fullmatch(r"synthetic-lab-[A-Za-z0-9_-]{1,64}", token):
        raise ValueError("Set a synthetic-lab- training token")
    expected = ("Bearer " + token).encode("ascii")

    class Handler(BaseHTTPRequestHandler):
        timeout = 5

        def send_json(self, status, data):
            body = json.dumps(data).encode("utf-8")
            self.send_response(status)
            if status == 401:
                self.send_header("WWW-Authenticate", "Bearer")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            values = self.headers.get_all("Authorization", [])
            supplied = values[0].encode("latin-1") if len(values) == 1 else b""
            if not hmac.compare_digest(expected, supplied):
                self.send_json(401, {"error": "Unauthorized"})
            elif self.path == "/admin":
                self.send_json(403, {"error": "Forbidden"})
            elif self.path == "/api/v1/customers/C1001":
                self.send_json(200, {"customerId": "C1001"})
            else:
                self.send_json(404, {"error": "Not found"})

        def do_POST(self):
            self.send_json(405, {"error": "Read-only fixture"})

        def log_message(self, format, *args):
            # Suppress paths, queries and header-bearing diagnostics.
            return

    return HTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8090)
    args = parser.parse_args()
    with make_server(os.environ.get("TRAINING_TOKEN", ""), args.port) as server:
        print(f"Local protected fixture: http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
