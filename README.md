# MuleSoft Connector Development: A Comprehensive Guide

**Companion repository for the book by Satya Sekhar Das Mandal**
First edition — December 2026 | 18 chapters | 150 interior pages

This companion grows the fictional Customer360 connector from a small Java
fixture to an SDK-based connector and an enterprise case study. The first
increment covers Chapters 1–5: architecture exercises, toolchain setup,
Customer360 lookup and listing, connection lifecycle and configuration,
and a local mock REST API. Later chapters are mapped, not yet implemented.

## Start here

Requirements for the offline exercises: Python 3.10+ and a Java compiler and
runtime at least 17. Run from the repository root:

```sh
git clone https://github.com/expertsekhar/mulesoftconnector.git
cd mulesoftconnector
python3 scripts/verify.py
```

The default offline checks compile with `javac --release 17`, exercise the domain and
connection logic, then run loopback HTTP fixture tests. They do **not** build
or run Mule. This initial environment lacked a full JDK; the explicit `--reduced-jre` smoke mode compiled Java 17-target bytecode and ran it on Java 21, without Java 17 API-signature checking. Full JDK 17 validation is pending. The SDK project candidate and XML fragments need actual Maven,
Mule SDK and runtime qualification.

- [All 18 chapters and planned labs](docs/chapter-map.md)
- [Architecture and safety boundaries](docs/architecture.md)
- [Toolchain and SDK scaffolding](chapters/03-toolchain/README.md)
- [First connector and offline tests](chapters/04-first-connector/README.md)
- [Connection configuration and mock API](chapters/05-configurations-connections/README.md)
- [Runtime qualification and next gates](docs/qualification.md)

The connector is teaching material using fictional records. Do not expose
the local mock to a public network, use real credentials or publish a connector
as production-ready without qualification. Repository licensing terms have
not been selected; no open-source license has been asserted.
