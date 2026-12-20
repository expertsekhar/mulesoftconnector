from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys
import unittest
import warnings
import zipfile
from check_descriptor import check_descriptor, GateError, DESCRIPTOR, MAX_DESCRIPTOR_BYTES


class DescriptorTests(unittest.TestCase):
    def setUp(self):
        self.folder = TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.jar = Path(self.folder.name) / "training-synthetic.jar"
        self.data = {"supportedJavaVersions": ["17"], "minMuleVersion": "4.11.0"}

    def write(self, data=None, name=DESCRIPTOR, raw=None):
        with zipfile.ZipFile(self.jar, "w", compression=zipfile.ZIP_DEFLATED) as jar:
            jar.writestr(name, raw if raw is not None else json.dumps(self.data if data is None else data))

    def test_valid(self):
        self.write()
        self.assertEqual(check_descriptor(self.jar, "4.11.0"), self.data)

    def test_java8(self):
        self.write(dict(self.data, supportedJavaVersions=["8"]))
        with self.assertRaises(GateError):
            check_descriptor(self.jar, "4.11.0")

    def test_runtime_mismatch(self):
        self.write()
        with self.assertRaises(GateError):
            check_descriptor(self.jar, "4.9.0")

    def test_missing_descriptor(self):
        self.write(name="not-the-descriptor.json")
        with self.assertRaises(GateError):
            check_descriptor(self.jar, "4.11.0")

    def test_wrong_type(self):
        self.write(dict(self.data, supportedJavaVersions="17"))
        with self.assertRaises(GateError):
            check_descriptor(self.jar, "4.11.0")

    def test_malformed_json(self):
        self.write(raw="{")
        with self.assertRaises(GateError):
            check_descriptor(self.jar, "4.11.0")

    def test_duplicate_entry(self):
        self.write()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            with zipfile.ZipFile(self.jar, "a") as jar:
                jar.writestr(DESCRIPTOR, json.dumps(self.data))
        with self.assertRaises(GateError):
            check_descriptor(self.jar, "4.11.0")

    def test_duplicate_field(self):
        self.write(raw='{"minMuleVersion":"4.9.0","minMuleVersion":"4.11.0","supportedJavaVersions":["17"]}')
        with self.assertRaises(GateError):
            check_descriptor(self.jar, "4.11.0")

    def test_oversized(self):
        self.write(raw=" " * (MAX_DESCRIPTOR_BYTES + 1))
        with self.assertRaises(GateError):
            check_descriptor(self.jar, "4.11.0")

    def test_missing_jar(self):
        with self.assertRaises(GateError):
            check_descriptor(self.jar, "4.11.0")

    def test_corrupt_jar(self):
        self.jar.write_bytes(b"not a jar")
        with self.assertRaises(GateError):
            check_descriptor(self.jar, "4.11.0")

    def test_invalid_baseline(self):
        self.write()
        with self.assertRaises(GateError):
            check_descriptor(self.jar, "latest")

    def test_cli(self):
        self.write()
        script = Path(__file__).with_name("check_descriptor.py")
        for baseline, code in (("4.11.0", 0), ("4.9.0", 1)):
            result = subprocess.run([sys.executable, script, self.jar, baseline],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, code)
