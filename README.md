# MuleSoft Connector Development: A Comprehensive Guide

**Companion repository for the book by Satya Sekhar Das Mandal**
First edition — December 2026 | 18 chapters | 150 interior pages

This companion grows the fictional Customer360 connector from a small Java
fixture to an SDK-based connector and an enterprise case study. Milestones 1–6
cover all 18 chapters: architecture exercises, toolchain setup,
Customer360 lookup and listing, connection lifecycle and configuration,
a local mock REST API, typed operations, projection metadata, error mapping
bounded read retry, a protected local API, cursor pagination, bounded byte
streams, durable SQLite event receipts, test layers, descriptor/version and
checksum gates, manual offline CI, performance/telemetry labs, and REST
Connect and XML SDK candidate contracts, an MCP-shaped local tool session,
and an integrated offline enterprise capstone. The educational companion is complete for the 18-chapter book. The separate chapter labs are not a single integrated production connector; Mule Runtime/production qualification is outside this educational scope.

## Start here

Requirements for the offline exercises: Python 3.10+ and a Java compiler and
runtime at least 17. Run from the repository root:

```sh
git clone https://github.com/expertsekhar/mulesoftconnector.git
cd mulesoftconnector
python3 scripts/verify.py
```

The default offline checks compile with `javac --release 17`, exercise the domain and
connection logic, then run loopback HTTP, schema and SQLite receipt tests. They do **not** build
or run Mule. The initial local qualification environment lacked a full JDK; the explicit `--reduced-jre` smoke mode compiled Java 17-target bytecode and ran it on Java 21, without Java 17 API-signature checking. The isolated M7.1 qualification passed 354 strict JDK 17 checks and built the Chapter 4 SDK starter using checksum-pinned Maven 3.9.8. The separate chapter fragments remain illustrative and are not claimed as an integrated Mule Runtime connector. See [M7 qualification evidence](docs/m7-qualification.md).

- [All 18 chapters and companion labs](docs/chapter-map.md)
- [Final educational completion review](docs/educational-review.md)
- [Architecture and safety boundaries](docs/architecture.md)
- [Toolchain and SDK scaffolding](chapters/03-toolchain/README.md)
- [First connector and offline tests](chapters/04-first-connector/README.md)
- [Connection configuration and mock API](chapters/05-configurations-connections/README.md)
- [Typed operations and data models](chapters/06-operations-parameters-models/README.md)
- [DataSense and metadata](chapters/07-datasense-dynamic-metadata/README.md)
- [Error contracts and resilience](chapters/08-errors-resilience/README.md)
- [Authentication and security](chapters/09-authentication-security/README.md)
- [Pagination and streaming](chapters/10-pagination-streaming/README.md)
- [Event delivery and durable receipts](chapters/11-message-sources-events/README.md)
- [Testing and debugging](chapters/12-testing-debugging/README.md)
- [Packaging and Exchange](chapters/13-packaging-exchange/README.md)
- [CI/CD and integrity gates](chapters/14-ci-cd-devops/README.md)
- [Performance and monitoring](chapters/15-performance-monitoring/README.md)
- [REST Connect and XML SDK](chapters/16-rest-connect-xml-sdk/README.md)
- [AI, agentic integration and MCP](chapters/17-ai-agentic-mcp/README.md)
- [Enterprise capstone](chapters/18-enterprise-capstone/README.md)
- [Operations handover](docs/operations-handover.md)
- [Release readiness checklist](docs/release-checklist.md)
- [Historical qualification evidence and optional production gates](docs/qualification.md)

The connector is teaching material using fictional records. Do not expose
the local mock to a public network, use real credentials or publish a connector
as production-ready without qualification. Repository licensing terms have not been selected; no open-source license has been asserted. Contact the author for any permissions beyond applicable rights. No certification or support commitment is implied.
