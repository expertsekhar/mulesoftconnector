# Architecture and scope

Customer360's customer API is fictional and read-only. Use synthetic customer records,
not CRM exports, credentials, or customer data.

```mermaid
flowchart LR
  A[Mule consuming application] --> B[Customer360 extension]
  B --> C[Operations and configuration]
  C --> D[Connection or fixture repository]
  D --> E[Customer API sandbox]
```

The offline lab exercises the Java domain and the connection policy without
Mule. The Chapter 5 mock implements an isolated HTTP contract. It is not yet
wired to Mule SDK HTTP connectivity. Milestone 2 adds typed operations, local metadata resolution, domain error
classification and deterministic retry simulation. Milestone 3 adds a protected loopback resource, independent cursor
traversals, bounded byte copying, and a separate SQLite sink receipt lab.
The queue stub is in memory; no remote broker or real customer writes occur.
Milestone 4 connects a JDK HTTP test client to a local fault fixture,
adds synthetic descriptor/version and checksum checks, and configures
manual-only offline CI. No actual SDK artifact or remote publication exists.
Milestone 5 adds a bounded asynchronous lookup simulation, synthetic load
observations, safe telemetry shapes, a local Basic-auth contract fixture and
OpenAPI/RAML/XML SDK candidate resources. No generated connector exists.
Milestone 6 adds deterministic tool policy and a bounded local MCP-shaped
session. The Python capstone reuses the protected REST fixture, telemetry
and SQLite receipt lab, and adds scoped transactional reconciliation.
Actual Java SDK assembly, Mule and real MCP qualification remain open.
Never retry mutations blindly or expose local fixtures on public interfaces.

Design decisions: explicit operation contracts; deterministic fixture data;
fresh model instances; shared settings separate from request arguments;
bounded local-only mock; no secrets in the repository.
