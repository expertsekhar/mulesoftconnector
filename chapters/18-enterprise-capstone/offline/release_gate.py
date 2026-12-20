"""Book 18.5 structural manifest gate. NOT a trusted evidence verifier or publisher."""
import argparse
import json
from pathlib import Path
import re

GATES={"BUILD","CONTRACT","RESILIENCE","SECURITY","RUNTIME","PERFORMANCE","OPERATIONS"}
SHA=re.compile(r"[0-9a-f]{64}")

def ready(candidate_sha,records):
    """True only for a matching seven-record shape; never authorizes release."""
    if not isinstance(candidate_sha,str) or not SHA.fullmatch(candidate_sha):
        return False
    if not isinstance(records,list) or len(records)!=len(GATES):
        return False
    seen=set()
    for record in records:
        if not isinstance(record,dict) or set(record)!={"gate","status","sha256","evidence"}:
            return False
        gate=record["gate"]
        if not isinstance(gate,str) or gate not in GATES or gate in seen:
            return False
        seen.add(gate)
        if (record["status"]!="PASS" or record["sha256"]!=candidate_sha
                or not isinstance(record["evidence"],str) or not record["evidence"].strip()):
            return False
    return seen==GATES

def demo():
    sha="a"*64
    records=[{"gate":g,"status":"PASS","sha256":sha,"evidence":f"fixture/{g}.json"} for g in sorted(GATES)]
    assert ready(sha,records)
    assert not ready(sha,records[:-1])
    assert not ready(sha,records+[records[0]])
    assert not ready("b"*64,records)
    records[0]["status"]="FAIL"
    assert not ready(sha,records)
    records[0]["status"]="PASS";records[0]["evidence"]=""
    assert not ready(sha,records)
    print("Six synthetic manifest checks passed; no release approval")

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest",type=Path)
    parser.add_argument("--candidate-sha")
    args=parser.parse_args()
    if args.manifest is None and args.candidate_sha is None:
        demo()
    else:
        if args.manifest is None or args.candidate_sha is None:
            parser.error("Supply both manifest and candidate SHA")
        try:
            data=json.loads(args.manifest.read_text())
        except (OSError,ValueError):
            parser.exit(1,"FAIL: manifest unreadable\n")
        if not ready(args.candidate_sha,data):
            parser.exit(1,"FAIL: manifest structure/evidence fields\n")
        print("PASS: structural manifest only. NOT release approval.")
