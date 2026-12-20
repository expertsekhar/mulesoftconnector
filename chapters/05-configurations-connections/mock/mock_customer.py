"""Local-only synthetic REST fixture corresponding to Chapter 5, section 5.10."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import argparse
import json

CUSTOMER = {"customerId": "C1001",
            "customerName": "ABC Manufacturing", "status": "ACTIVE"}

class Handler(BaseHTTPRequestHandler):
    timeout = 5
    def _send(self, status, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"status": "UP"})
        elif self.path == "/api/v1/customers/C1001":
            self._send(200, CUSTOMER)
        else:
            self._send(404, {"error": "Not found"})

    def do_POST(self):
        self._send(405, {"error": "Read-only fixture"})

    def log_message(self, format, *args):
        # No request paths or headers in logs.
        return

def make_server(port=8089):
    return HTTPServer(("127.0.0.1", port), Handler)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8089)
    args = parser.parse_args()
    with make_server(args.port) as server:
        print(f"Local fixture: http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
