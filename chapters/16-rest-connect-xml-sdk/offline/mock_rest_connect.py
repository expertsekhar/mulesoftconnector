"""Loopback-only Basic-auth contract stub, not the generated connector or HTTPS."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from base64 import b64encode
import hmac
import json

SYNTHETIC_USER = "synthetic-lab-reader"
SYNTHETIC_PASSWORD = "synthetic-lab-only"
EXPECTED = b"Basic " + b64encode(f"{SYNTHETIC_USER}:{SYNTHETIC_PASSWORD}".encode("ascii"))
DATA = {"C1001":{"customerId":"C1001","status":"ACTIVE"},
        "C1002":{"customerId":"C1002","status":"INACTIVE"}}

class Handler(BaseHTTPRequestHandler):
    timeout = 5

    def send_json(self, code, payload):
        data=json.dumps(payload).encode()
        self.send_response(code)
        if code == 401:
            self.send_header("WWW-Authenticate",'Basic realm="training-only"')
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        headers=self.headers.get_all("Authorization",[])
        supplied=headers[0].encode("latin-1") if len(headers)==1 else b""
        if not hmac.compare_digest(EXPECTED,supplied):
            self.send_json(401,{"error":"Unauthorized"})
            return
        item=DATA.get(self.path.removeprefix("/api/v1/customers/")) if self.path.startswith("/api/v1/customers/") else None
        if item is None:
            self.send_json(404,{"error":"Not found"})
        else:
            self.send_json(200,item)

    def do_POST(self):
        self.send_json(405,{"error":"Read-only fixture"})

    def log_message(self, format, *args):
        return

def make_server(port=0):
    return HTTPServer(("127.0.0.1",port),Handler)

if __name__=="__main__":
    with make_server(8091) as server:
        print(f"Synthetic fixture at http://127.0.0.1:{server.server_port}",flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
