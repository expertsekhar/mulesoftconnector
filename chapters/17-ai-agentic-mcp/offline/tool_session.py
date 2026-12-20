"""Bounded JSON-RPC/MCP-shaped teaching subset, not a certified MCP implementation."""
from pathlib import Path
import json
from policy_lab import Identity, authorize, lookup, validate_output, require_scope

PROTOCOL = "2025-06-18"  # Mule MCP Connector 1.7.4 documented compatibility.
MAX_LINE_BYTES = 8192
MAX_MESSAGES = 100
TOOL_NAME = "get-customer-status"
TOOL_FILE = Path(__file__).resolve().parents[1] / "schemas/get-customer-status.json"

def rpc_error(request_id, code, message):
    return {"jsonrpc":"2.0","id":request_id,"error":{"code":code,"message":message}}

def rpc_result(request_id, result):
    return {"jsonrpc":"2.0","id":request_id,"result":result}

def safe_tool_error():
    return {"content":[{"type":"text","text":"Lookup failed"}],"isError":True}

def decode_message(line):
    if len(line)>MAX_LINE_BYTES:
        raise ValueError("Message too large")
    def unique(pairs):
        result={}
        for key,value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON field")
            result[key]=value
        return result
    def reject_constant(_):
        raise ValueError("Invalid JSON constant")
    return json.loads(line,object_pairs_hook=unique,parse_constant=reject_constant)

class ToolSession:
    """One local serial session with fixed trusted-launch identity; no transport authentication."""
    def __init__(self, identity, backend=lookup, call_budget=5):
        if not isinstance(identity,Identity):
            raise PermissionError("Access denied")
        if type(call_budget) is not int or not 1<=call_budget<=20:
            raise ValueError("Invalid tool budget")
        self._identity=identity
        self._backend=backend
        self._remaining=call_budget
        self._state="new"
        self._messages=0
        self._ids=set()

    def handle(self,message):
        self._messages+=1
        if self._messages>MAX_MESSAGES:
            # Caller should retire the session; no unbounded processing.
            self._state="closed"
            return rpc_error(None,-32000,"Session limit reached")
        if (not isinstance(message,dict) or message.get("jsonrpc")!="2.0"
                or not isinstance(message.get("method"),str)):
            return rpc_error(None,-32600,"Invalid Request")
        notification="id" not in message
        rid=message.get("id")
        if not notification:
            if not (type(rid) is int or isinstance(rid,str) and 0<len(rid)<=128):
                return rpc_error(None,-32600,"Invalid Request")
            if rid in self._ids:
                return rpc_error(rid,-32600,"Duplicate request ID")
            self._ids.add(rid)
        method=message["method"]
        params=message.get("params",{})
        if notification:
            if method=="notifications/initialized" and self._state=="initializing" and params=={}:
                self._state="ready"
            return None
        if not isinstance(params,dict):
            return rpc_error(rid,-32602,"Invalid params")
        if method=="initialize":
            if self._state!="new" or params.get("protocolVersion")!=PROTOCOL:
                return rpc_error(rid,-32602,"Use the supported teaching protocol and a new session")
            if (not isinstance(params.get("capabilities"),dict) or not isinstance(params.get("clientInfo"),dict)
                    or not all(isinstance(params["clientInfo"].get(k),str) for k in ("name","version"))):
                return rpc_error(rid,-32602,"Invalid initialize params")
            self._state="initializing"
            return rpc_result(rid,{"protocolVersion":PROTOCOL,"capabilities":{"tools":{"listChanged":False}},
                                  "serverInfo":{"name":"Customer360 teaching subset","version":"0.1.0"}})
        if method=="ping":
            return rpc_result(rid,{})
        if self._state!="ready":
            return rpc_error(rid,-32002,"Session not initialized")
        if method=="tools/list":
            if params:
                return rpc_error(rid,-32602,"This fixture exposes one non-paginated tool list")
            try:
                require_scope(self._identity,"customer:read")
                tools=[json.loads(TOOL_FILE.read_text())]
            except PermissionError:
                tools=[]
            return rpc_result(rid,{"tools":tools})
        if method!="tools/call":
            return rpc_error(rid,-32601,"Method not found")
        if self._remaining<=0:
            return rpc_error(rid,-32000,"Tool call budget exhausted")
        self._remaining-=1  # Includes rejected tool calls.
        if set(params)!={"name","arguments"} or params["name"]!=TOOL_NAME:
            return rpc_error(rid,-32602,"Unapproved tool or parameters")
        try:
            cid,_=authorize(params["arguments"],self._identity)
            # Authorize independently of the backend, then validate minimal returned data.
            result=validate_output(self._backend(params["arguments"],self._identity),cid)
            return rpc_result(rid,{"content":[{"type":"text","text":json.dumps(result,separators=(",",":"))}],
                                   "structuredContent":result,"isError":False})
        except Exception:
            # Serialize no internal exception text, data or stack trace.
            # A deployed service also needs sanitized telemetry for unexpected failures.
            return rpc_result(rid,safe_tool_error())
