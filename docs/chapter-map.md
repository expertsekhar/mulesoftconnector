# Book-to-code map

Page numbers refer to the December 2026, 150-page interior.

| Ch. | Chapter | Page | Educational companion status |
|---|---|---:|---|
| 01 | [Modern MuleSoft and Anypoint Platform](../chapters/01-modern-anypoint/README.md) | 7 | Foundation exercise |
| 02 | [Anatomy of a MuleSoft Connector](../chapters/02-connector-anatomy/README.md) | 14 | Architecture blueprint exercise |
| 03 | [Development Environment and Toolchain](../chapters/03-toolchain/README.md) | 22 | Setup guide; pinned Maven 3.9.8 and JDK 17 build verified for Chapter 4 |
| 04 | [Building Your First Mule SDK Connector](../chapters/04-first-connector/README.md) | 29 | Offline and actual SDK starter packaging verified; Mule Runtime not tested |
| 05 | [Configurations and Connection Providers](../chapters/05-configurations-connections/README.md) | 39 | Offline verified; SDK fragments pending |
| 06 | [Operations, Parameters and Data Models](../chapters/06-operations-parameters-models/README.md) | 48 | Offline verified; SDK fragments pending |
| 07 | [DataSense and Dynamic Metadata](../chapters/07-datasense-dynamic-metadata/README.md) | 57 | Offline projection and schema checks; Studio pending |
| 08 | [Exception Handling and Resilience](../chapters/08-errors-resilience/README.md) | 64 | Offline verified; SDK error model and transport pending |
| 09 | [Authentication and Enterprise Security](../chapters/09-authentication-security/README.md) | 72 | Protected loopback fixture verified; OAuth/TLS pending |
| 10 | [Pagination, Streaming and Large Data](../chapters/10-pagination-streaming/README.md) | 81 | Offline traversal and byte-copy checks; SDK pending |
| 11 | [Message Sources and Event-Driven Connectors](../chapters/11-message-sources-events/README.md) | 89 | SQLite receipt simulation verified; real source and broker pending |
| 12 | [Testing and Debugging MuleSoft Connectors](../chapters/12-testing-debugging/README.md) | 97 | Local HTTP/JDK contract verified; SDK and MUnit pending |
| 13 | [Connector Packaging, Versioning and Anypoint Exchange](../chapters/13-packaging-exchange/README.md) | 104 | Synthetic gates verified; actual Chapter 4 package inspected; Exchange publication not performed |
| 14 | [CI/CD and DevOps for MuleSoft Connectors](../chapters/14-ci-cd-devops/README.md) | 110 | Digest gate verified; isolated SDK CI passed; manual offline workflow unrun; release inactive |
| 15 | [Connector Performance Optimization and Monitoring](../chapters/15-performance-monitoring/README.md) | 118 | Synthetic latency, bounded async and telemetry verified; Mule load pending |
| 16 | [REST Connect, XML SDK and Low-Code Connector Development](../chapters/16-rest-connect-xml-sdk/README.md) | 125 | Offline contract/fixture/XML structure verified; generation/runtime pending |
| 17 | [AI, Agentic Integration and MCP Connector Development](../chapters/17-ai-agentic-mcp/README.md) | 131 | Offline policy/stdio subset verified; real MCP runtime pending |
| 18 | [Enterprise Connector Case Study and Production Readiness](../chapters/18-enterprise-capstone/README.md) | 139 | Integrated offline capstone and structural release gate verified; educational capstone only; production release not authorized |

All 18 chapters have companion material: Chapters 1–3 are guided exercises/setup, Chapter 4 has a verified SDK starter, and the remaining chapters contain focused labs, simulations and illustrative fragments. See [educational completion review](educational-review.md). Runtime/production qualification is outside the educational scope.
