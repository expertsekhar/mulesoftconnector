"""Book section 17.7, hardened teaching policy. No real authentication service."""
from dataclasses import dataclass
import re

RECORDS = {
    "C1001": ("tenant-a", "ACTIVE", "internal-a"),
    "C1002": ("tenant-b", "INACTIVE", "internal-b"),
}

@dataclass(frozen=True)
class Identity:
    """Populate from trusted authentication in production, never from tool arguments."""
    tenant: str
    scopes: frozenset[str]

    def __post_init__(self):
        if self.tenant not in {"tenant-a","tenant-b"} or not isinstance(self.scopes, frozenset):
            raise PermissionError("Access denied")
        if not all(isinstance(scope,str) for scope in self.scopes):
            raise PermissionError("Access denied")

def require_scope(identity, scope):
    if not isinstance(identity, Identity) or scope not in identity.scopes:
        raise PermissionError("Access denied")

def authorize(args, identity):
    if (not isinstance(args, dict) or set(args) != {"customerId"}
            or not isinstance(args["customerId"], str)
            or not re.fullmatch(r"C[0-9]{4}",args["customerId"])):
        raise ValueError("Invalid arguments")
    require_scope(identity,"customer:read")
    cid=args["customerId"]
    record=RECORDS.get(cid)
    if record is None or record[0] != identity.tenant:
        raise LookupError("Customer unavailable")
    return cid, record

def lookup(args, identity):
    cid,record=authorize(args,identity)
    return {"customerId":cid,"status":record[1]}

def validate_output(value, expected_id):
    if (not isinstance(value,dict) or set(value)!={"customerId","status"}
            or value["customerId"]!=expected_id or not isinstance(value["status"],str)
            or value["status"] not in {"ACTIVE","INACTIVE"}):
        raise ValueError("Invalid tool output")
    return dict(value)

if __name__ == "__main__":
    alice=Identity("tenant-a",frozenset({"customer:read"}))
    assert lookup({"customerId":"C1001"},alice)=={"customerId":"C1001","status":"ACTIVE"}
    print(lookup({"customerId":"C1001"},alice))
