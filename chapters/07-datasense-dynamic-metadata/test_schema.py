"""Check the exact small schema subset used for the book's summary example.

Not a general JSON Schema validator. Use a standards-compliant validator
for production contracts and more complex schemas.
"""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent / "sdk-fragments"

class SummarySchemaTests(unittest.TestCase):
    def setUp(self):
        self.schema = json.loads((ROOT / "customer-summary.json").read_text())
        self.sample = json.loads((ROOT / "sample-customer-summary.json").read_text())

    def accepts(self, payload):
        properties = self.schema["properties"]
        return (isinstance(payload, dict)
                and set(self.schema["required"]).issubset(payload)
                and (self.schema["additionalProperties"] or set(payload) <= set(properties))
                and all(properties[k]["type"] == "string" and isinstance(v, str)
                        for k, v in payload.items() if k in properties))

    def test_contract(self):
        self.assertEqual(self.schema["type"], "object")
        self.assertEqual(set(self.schema["required"]), {"customerId", "customerName"})
        self.assertFalse(self.schema["additionalProperties"])
        self.assertEqual(self.schema["properties"],
                         {"customerId": {"type": "string"}, "customerName": {"type": "string"}})

    def test_valid(self):
        self.assertTrue(self.accepts(self.sample))

    def test_extra(self):
        self.assertFalse(self.accepts(dict(self.sample, status="ACTIVE")))

    def test_missing(self):
        self.assertFalse(self.accepts({"customerId": "C1001"}))

    def test_wrong_type(self):
        self.assertFalse(self.accepts(dict(self.sample, customerId=1001)))

if __name__ == "__main__":
    unittest.main()
