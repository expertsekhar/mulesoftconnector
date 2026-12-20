# Chapter 17 — AI, Agentic Integration and MCP Connector Development (page 131)

## Run the tool policy and protocol exercise

```sh
python3 chapters/17-ai-agentic-mcp/offline/policy_lab.py
python3 chapters/17-ai-agentic-mcp/offline/stdio_demo.py --identity tenant-a \
  < chapters/17-ai-agentic-mcp/examples/client-requests.jsonl
python3 scripts/verify.py
```

The book's narrow **get-customer-status** capability exposes exactly one
customerId input (C followed by four ASCII digits) and minimal customerId
and status output. The JSON file in schemas/ contains the discovery contract.
Input/output validation is explicitly implemented for this schema subset,
not a full JSON Schema validator.

The local stdio demonstration implements a deliberately small, serial
JSON-RPC teaching subset: initialize with protocol 2025-06-18,
notifications/initialized, ping, tools/list and tools/call. The revision
matches the documented MCP Connector 1.7.4 baseline (Mule 4.9.6+, Java 17).
It does not negotiate other revisions, implement other MCP capabilities or
Streamable HTTP, and is **not** a conformant/certified MCP server. The
example runs a local subprocess with a fictional launch identity, not an
authentication provider. Do not connect to a production AI host or accept
a real credential. No LLM, external API or paid inference is used.

Policy is independent of the tool description and model. Tenant/scope
come from a trusted identity object, not tool arguments. The synthetic
C1001 and C1002 belong to different tenants; missing/cross-tenant data
returns the same generic failure. Unexpected backend output (extra fields,
wrong ID/status) is rejected. One read-only tool is allowlisted, every
tool attempt consumes the session budget, input line size and message
count are bounded, and errors expose no raw backend text. A deployed
service needs real identity binding, TLS, token audience/scope validation,
distributed rate/timeout limits, safe diagnostics and downstream object
authorization. A process launcher can choose any fictional identity;
this is not a security boundary for real access.

## Mule SDK integration (uncompiled book fragments)

Use the HTTP and MCP Connector configurations from sdk-fragments/ in an
authorized local generated Mule app. Pin a compatible MCP Connector patch;
the book's 1.7.4 is a baseline, not a claim that it is the latest version.
Use the actual generated schemas, initialize a supported client, discover
tools and test successful/error responses. The original book fixture is
loopback-only and **does not implement tenant enforcement**: replace it
with the independently authorized flow and verified downstream access before
any network exposure. Test actual handshake, transport negotiation,
schema, response codes, replication and gateway policies. Agent Fabric,
MCP Bridge, AI Chain and retrieval workflows are design alternatives, not
implemented or entitled in this project.

References: [Mule MCP Connector](https://docs.mulesoft.com/mcp-connector/latest/),
[release notes](https://docs.mulesoft.com/release-notes/connector/mcp-connector-release-notes-mule-4),
[MCP examples](https://docs.mulesoft.com/mcp-connector/latest/mcp-connector-examples),
[MCP specification](https://modelcontextprotocol.io/specification/2025-06-18).
