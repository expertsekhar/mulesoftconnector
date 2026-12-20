"""Check descriptor metadata only; this is not Mule or artifact authenticity validation."""
import argparse
import json
import re
import zipfile
from pathlib import Path

DESCRIPTOR = "META-INF/mule-artifact/mule-artifact.json"
MAX_DESCRIPTOR_BYTES = 65536
VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")


class GateError(ValueError):
    pass


def check_descriptor(path: Path, tested_minimum: str):
    if not VERSION.fullmatch(tested_minimum):
        raise GateError("Expected a tested major.minor.patch runtime baseline")
    try:
        with zipfile.ZipFile(path) as jar:
            entries = [entry for entry in jar.infolist() if entry.filename == DESCRIPTOR]
            if len(entries) != 1:
                raise GateError("Expected exactly one Mule descriptor")
            if entries[0].file_size > MAX_DESCRIPTOR_BYTES:
                raise GateError("Descriptor too large")
            with jar.open(entries[0]) as source:
                raw = source.read(MAX_DESCRIPTOR_BYTES + 1)
            if len(raw) > MAX_DESCRIPTOR_BYTES:
                raise GateError("Descriptor too large")
        def unique_object(pairs):
            result = {}
            for key, value in pairs:
                if key in result:
                    raise GateError("Duplicate descriptor field")
                result[key] = value
            return result
        data = json.loads(raw, object_pairs_hook=unique_object)
    except (OSError, RuntimeError, zipfile.BadZipFile, UnicodeError, json.JSONDecodeError) as exc:
        raise GateError("Invalid or unreadable package/descriptor") from exc
    if not isinstance(data, dict):
        raise GateError("Descriptor must be an object")
    versions = data.get("supportedJavaVersions")
    if (not isinstance(versions, list) or not all(isinstance(v, str) for v in versions)
            or "17" not in versions):
        raise GateError("Java 17 not declared")
    if data.get("minMuleVersion") != tested_minimum:
        raise GateError("Runtime baseline mismatch")
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jar", type=Path)
    parser.add_argument("tested_minimum")
    args = parser.parse_args()
    try:
        check_descriptor(args.jar, args.tested_minimum)
    except GateError as exc:
        parser.exit(1, f"FAIL: {exc}\n")
    print("PASS: descriptor policy (metadata only)")
