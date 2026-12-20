"""Chapter 12 local fault fixture. No external calls, real credentials or Mule."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
from urllib.request import build_opener, ProxyHandler
from urllib.error import HTTPError
import json

ROUTES = {"/C1001": 200, "/invalid": 400, "/C9999": 404, "/quota": 429, "/fault": 503}


class Fixture(BaseHTTPRequestHandler):
    timeout = 5

    def do_GET(self):
        status = ROUTES.get(self.path, 404)
        # An additional test route deliberately points only to the same local server.
        if self.path == "/redirect":
            status = 302
        data = json.dumps({"fixture": True}).encode("utf-8")
        self.send_response(status)
        if status == 429:
            self.send_header("Retry-After", "2")
        if status == 302:
            self.send_header("Location", "/C1001")
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format, *args):
        return


def make_server():
    return HTTPServer(("127.0.0.1", 0), Fixture)


def check_fixture(base):
    opener = build_opener(ProxyHandler({}))
    for path, expected in ROUTES.items():
        try:
            with opener.open(base + path, timeout=2) as response:
                actual = response.status
                assert json.load(response) == {"fixture": True}
        except HTTPError as err:
            with err:
                actual = err.code
                if actual == 429:
                    assert err.headers["Retry-After"] == "2"
        assert actual == expected, (path, actual, expected)
    print("PASS: five HTTP scenarios", flush=True)


if __name__ == "__main__":
    with make_server() as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            check_fixture(f"http://127.0.0.1:{server.server_port}")
        finally:
            server.shutdown()
            worker.join(timeout=5)
