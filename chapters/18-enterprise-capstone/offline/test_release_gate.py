import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET
from release_gate import ready,GATES

SHA="a"*64

def records():
    return [{"gate":g,"status":"PASS","sha256":SHA,"evidence":f"synthetic/{g}.json"} for g in sorted(GATES)]

class GateTests(unittest.TestCase):
    def test_synthetic_complete(self):self.assertTrue(ready(SHA,records()))
    def test_missing(self):self.assertFalse(ready(SHA,records()[:-1]))
    def test_duplicate(self):
        r=records();r[-1]=r[0];self.assertFalse(ready(SHA,r))
    def test_extra(self):self.assertFalse(ready(SHA,records()+[records()[0]]))
    def test_digest_mismatch(self):self.assertFalse(ready("b"*64,records()))
    def test_invalid_digest(self):
        for digest in (None,"bad","z"*64):
            self.assertFalse(ready(digest,records()))
    def test_fail(self):
        r=records();r[0]["status"]="FAIL";self.assertFalse(ready(SHA,r))
    def test_skipped(self):
        r=records();r[0]["status"]="SKIP";self.assertFalse(ready(SHA,r))
    def test_empty_evidence(self):
        r=records();r[0]["evidence"]=" ";self.assertFalse(ready(SHA,r))
    def test_unknown_gate(self):
        r=records();r[0]["gate"]="OTHER";self.assertFalse(ready(SHA,r))
    def test_bad_shape(self):
        for r in (None,{},[None]*7):
            self.assertFalse(ready(SHA,r))
    def test_actual_pending_manifest_denied(self):
        path=Path(__file__).resolve().parents[1]/"evidence/current-gates.json"
        self.assertFalse(ready(SHA,json.loads(path.read_text())))
    def test_xml_fragments(self):
        root=Path(__file__).resolve().parents[1]/"sdk-fragments"
        dep=ET.fromstring((root/"consumer-dependency.xml.fragment").read_text())
        self.assertEqual(dep.find("classifier").text,"mule-plugin")
        flow=ET.fromstring('<root xmlns:customer360="http://www.mulesoft.org/schema/mule/customer360" xmlns:ee="http://www.mulesoft.org/schema/mule/ee/core">'+
                           (root/"customer-status.xml.fragment").read_text()+'</root>')
        self.assertEqual(flow.find("sub-flow").get("name"),"customer-status")
