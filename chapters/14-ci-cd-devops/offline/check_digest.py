"""Verify file identity against a separately trusted SHA-256, not provenance."""
import argparse
import hashlib
import hmac
from pathlib import Path
import re

class DigestError(ValueError):
    pass

def check_digest(path: Path, expected: str):
    if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", expected):
        raise DigestError("Invalid SHA-256")
    if not path.is_file():
        raise DigestError("Missing regular package file")
    digest = hashlib.sha256()
    try:
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(65536), b""):
                digest.update(chunk)
    except OSError as exc:
        raise DigestError("Package unreadable") from exc
    if not hmac.compare_digest(digest.hexdigest(), expected.lower()):
        raise DigestError("Package differs")
    return digest.hexdigest()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("expected")
    args = parser.parse_args()
    try:
        check_digest(args.package, args.expected)
    except DigestError as exc:
        parser.exit(1, f"FAIL: {exc}\n")
    print("PASS: package integrity (identity only)")
