"""Teaching policy for stable versions; does not compare actual Mule models."""
import re

def parse(version):
    if not isinstance(version, str) or not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", version):
        raise ValueError("Expected stable semantic version")
    return tuple(map(int, version.split(".")))

def required_version(previous, change):
    major, minor, patch = parse(previous)
    if change == "fix":
        candidate = (major, minor, patch + 1)
    elif change == "additive":
        candidate = (major, minor + 1, 0)
    elif change in {"breaking", "drop-runtime"}:
        candidate = (major + 1, 0, 0)
    else:
        raise ValueError("Classify compatibility change explicitly")
    return ".".join(map(str, candidate))
