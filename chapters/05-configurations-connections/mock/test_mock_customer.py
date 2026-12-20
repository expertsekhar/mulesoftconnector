import json
import threading
import unittest
from urllib.request import Request, build_opener, ProxyHandler
from urllib.error import HTTPError
from mock_customer import make_server

class FixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = make_server(0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"
        cls.opener = build_opener(ProxyHandler({}))

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def get(self, path):
        with self.opener.open(self.url + path, timeout=3) as response:
            return response.status, json.load(response)

    def test_health(self):
        self.assertEqual(self.get("/health"), (200, {"status": "UP"}))

    def test_customer(self):
        status, record = self.get("/api/v1/customers/C1001")
        self.assertEqual(status, 200)
        self.assertEqual(record, {"customerId":"C1001", "customerName":"ABC Manufacturing",
                                  "status":"ACTIVE"})

    def test_unknown(self):
        with self.assertRaises(HTTPError) as error:
            self.get("/api/v1/customers/C9999")
        self.assertEqual(error.exception.code, 404)
        self.assertEqual(json.load(error.exception), {"error":"Not found"})

    def test_read_only(self):
        req = Request(self.url + "/api/v1/customers", data=b"{}", method="POST")
        with self.assertRaises(HTTPError) as error:
            self.opener.open(req, timeout=3)
        self.assertEqual(error.exception.code, 405)

    def test_bind_loopback(self):
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
