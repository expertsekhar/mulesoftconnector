from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import subprocess
import sys
import unittest
from check_digest import check_digest, DigestError

class DigestTests(unittest.TestCase):
    def setUp(self):
        self.folder = TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.package = Path(self.folder.name) / "synthetic.jar"
        self.package.write_bytes(b"abc")
        self.expected = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    def test_known(self):
        self.assertEqual(check_digest(self.package, self.expected), self.expected)
    def test_changed(self):
        self.package.write_bytes(b"abcd")
        with self.assertRaises(DigestError):
            check_digest(self.package, self.expected)
    def test_invalid(self):
        for value in ("bad", "z"*64, "a"*63):
            with self.subTest(value=value), self.assertRaises(DigestError):
                check_digest(self.package, value)
    def test_missing(self):
        self.package.unlink()
        with self.assertRaises(DigestError):
            check_digest(self.package, self.expected)
    def test_directory(self):
        with self.assertRaises(DigestError):
            check_digest(Path(self.folder.name), self.expected)
    def test_uppercase(self):
        self.assertEqual(check_digest(self.package, self.expected.upper()), self.expected)
    def test_multichunk(self):
        data = b"0123456789" * 40000
        self.package.write_bytes(data)
        self.assertEqual(check_digest(self.package, hashlib.sha256(data).hexdigest()),
                         hashlib.sha256(data).hexdigest())
    def test_cli(self):
        script = Path(__file__).with_name("check_digest.py")
        for expected, code in ((self.expected,0), ("0"*64,1)):
            result = subprocess.run([sys.executable, script, self.package, expected],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, code)
