"""Local stdin/stdout protocol exercise. No sockets, real identities or auth credentials."""
import argparse
import json
import sys
from policy_lab import Identity
from tool_session import ToolSession, MAX_LINE_BYTES, MAX_MESSAGES, decode_message, rpc_error

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--identity",required=True,choices=("tenant-a","tenant-b","no-scope"))
    args=parser.parse_args()
    identity=Identity("tenant-a" if args.identity=="no-scope" else args.identity,
                      frozenset() if args.identity=="no-scope" else frozenset({"customer:read"}))
    session=ToolSession(identity)
    for _ in range(MAX_MESSAGES):
        line=sys.stdin.buffer.readline(MAX_LINE_BYTES+1)
        if not line:
            break
        if len(line)>MAX_LINE_BYTES:
            print(json.dumps(rpc_error(None,-32600,"Message too large")),flush=True)
            break
        try:
            response=session.handle(decode_message(line))
        except (ValueError,UnicodeError,RecursionError):
            response=rpc_error(None,-32700,"Parse error")
        if response is not None:
            print(json.dumps(response,separators=(",",":")),flush=True)

if __name__=="__main__":
    main()
