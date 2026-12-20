import unittest
from version_policy import required_version, parse

class VersionPolicyTests(unittest.TestCase):
    def test_fix(self):
        self.assertEqual(required_version("1.2.3", "fix"), "1.2.4")
    def test_additive(self):
        self.assertEqual(required_version("1.2.3", "additive"), "1.3.0")
    def test_breaking(self):
        self.assertEqual(required_version("1.2.3", "breaking"), "2.0.0")
    def test_drop_runtime(self):
        self.assertEqual(required_version("1.2.3", "drop-runtime"), "2.0.0")
    def test_unknown_change(self):
        with self.assertRaises(ValueError):
            required_version("1.2.3", "unknown")
    def test_invalid_version(self):
        for version in ("1.2", "01.2.3", "1.2.3-SNAPSHOT", "v1.2.3", "1.2.3+build"):
            with self.subTest(version=version), self.assertRaises(ValueError):
                parse(version)
