import contextlib
import http.client
import io
import json
import threading
import unittest
from mock_security import make_server

TOKEN = "synthetic-lab-reader"
RESOURCE = "/api/v1/customers/C1001"

class SecurityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server(TOKEN, 0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def request(self, path=RESOURCE, token=None, duplicate=False, method="GET"):
        conn = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=3)
        try:
            conn.putrequest(method, path)
            if token is not None:
                conn.putheader("Authorization", "Bearer " + token)
            if duplicate:
                conn.putheader("Authorization", "Bearer " + TOKEN)
            conn.endheaders()
            response = conn.getresponse()
            return response.status, dict(response.getheaders()), json.loads(response.read())
        finally:
            conn.close()

    def test_missing_token(self):
        code, headers, body = self.request()
        self.assertEqual((code, body), (401, {"error": "Unauthorized"}))
        self.assertEqual(headers["WWW-Authenticate"], "Bearer")

    def test_wrong_token(self):
        self.assertEqual(self.request(token="synthetic-lab-other")[::2],
                         (401, {"error": "Unauthorized"}))

    def test_valid_token(self):
        self.assertEqual(self.request(token=TOKEN)[::2], (200, {"customerId": "C1001"}))

    def test_forbidden(self):
        self.assertEqual(self.request("/admin", TOKEN)[::2], (403, {"error": "Forbidden"}))

    def test_unknown(self):
        self.assertEqual(self.request("/missing", TOKEN)[::2], (404, {"error": "Not found"}))

    def test_auth_before_route(self):
        self.assertEqual(self.request("/admin")[0], 401)

    def test_duplicate_auth(self):
        self.assertEqual(self.request(token=TOKEN, duplicate=True)[0], 401)

    def test_no_cache(self):
        self.assertEqual(self.request(token=TOKEN)[1]["Cache-Control"], "no-store")

    def test_read_only(self):
        self.assertEqual(self.request(token=TOKEN, method="POST")[0], 405)

    def test_loopback(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")

    def test_invalid_fixture_credential(self):
        for token in ("", "ordinary-secret", "synthetic-lab-"):
            with self.subTest(token=token), self.assertRaises(ValueError):
                make_server(token, 0)

    def test_no_token_in_logs_or_errors(self):
        capture = io.StringIO()
        with contextlib.redirect_stderr(capture):
            status, _, body = self.request("/missing?secret=synthetic-lab-other", "synthetic-lab-other")
        self.assertEqual(status, 401)
        self.assertNotIn("synthetic-lab-other", str(body))
        self.assertEqual(capture.getvalue(), "")

if __name__ == "__main__":
    unittest.main()
