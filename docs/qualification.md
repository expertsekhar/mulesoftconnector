# Qualification and release policy

## Current educational status — December 2026

Educational companion complete: all 18 chapter guides and labs are present. The isolated [M7.1 build](m7-qualification.md) passed 354 strict JDK 17 offline checks, five Maven repository tests, actual SDK starter generation/packaging and dependency inventory/SBOM. No real Mule Runtime consumer, MUnit suite or production release was qualified. Further production gates are optional learning extensions, not requirements for reading the book. The entries below preserve the historical progression and earlier proposed production qualification targets; they are not the current build status.

## Status for initial increment (historical)
- Offline domain, configuration and connection simulation: verified using the reduced-runtime smoke mode of
  `scripts/verify.py` on Java 21. Java 17 API-signature and execution checks remain pending.
- Chapter 4 Mule SDK starter: **candidate**, SDK compilation and generated
  schema model pending. Chapter 5 SDK declarations are **fragments**.
- Local REST fixture: loopback-only contract checks; no actual Mule HTTP integration.
- No Exchange publication, CloudHub deployment, production credentials, or
  external system access. No certification claim.

## Original runtime qualification matrix (historical)
| Lane | Intended role | Qualification |
|---|---|---|
| JDK 17 | Production build/toolchain baseline | Class-file major 61 smoke; Java 17 API signature and execution pending |
| Mule 4.9 LTS / Java 17 | Long-lived runtime target | Pending; requires compatibility proof and minimum version review |
| Mule 4.13 Edge / Java 17 | Newer runtime target per December 2026 edition | Pending; pin exact supported patch |
| SDK parent 1.11.0 | Documented forward-compatible build baseline | Pending Maven/SDK build |

Do not claim 4.9 support while the candidate POM declares 4.11.0. Reconcile
component minimums, dependencies, extension metadata and consumers before
adjusting that property. Check release cadence before using an Edge line.

## Original proposed production qualification gate (historical)
1. Install JDK 17 and Maven >= 3.9.8; capture `mvn -version`.
2. Generate and build official SDK scaffold with approved repositories.
3. Build the candidate after comparing imports and packaging. Run domain and
   generated SDK tests separately, with actual test reports.
4. Inspect Mule plugin descriptor and operation model; run a real consumer
   MUnit/runtime smoke app. Confirm lookup, list, error and configuration behavior.
5. Qualify runtime lanes separately. Record exact runtime, Java, SDK, source
   commit, artifact digest, result and limitations. Publish only after approval.

Official sources:
- https://docs.mulesoft.com/mule-sdk/latest/getting-started
- https://docs.mulesoft.com/mule-sdk/latest/forward-compatibility
- https://docs.mulesoft.com/mule-sdk/latest/forward-compatibility-min-mule-version
- https://docs.mulesoft.com/mule-sdk/latest/connections
- https://docs.mulesoft.com/release-notes/mule-runtime/java-adoption

## Initial offline smoke evidence (2026-12-20)
Command: `python3 scripts/verify.py --reduced-jre`.

- Java 21.0.13.1 modular compiler; Java 17 source/target options, class-file major 61: 8 classes.
- Chapter 4: 10 checks passed.
- Chapter 5: 14 checks passed.
- Python local HTTP fixture: 5 tests passed.
- Total: 29 passed, 0 failed. A compiler warning confirmed system module
  signatures were not restricted to Java 17. This is **not** a successful
  `javac --release 17` qualification, actual JDK 17 execution, a Maven build,
  or MUnit/Mule SDK integration test.

## Milestone 2 offline smoke evidence (2026-12-20)

Command: `python3 scripts/verify.py --reduced-jre`.

| Lane | Passed |
|---|---:|
| Chapter 4 domain regression | 10 |
| Chapter 5 connection regression | 14 |
| Chapter 5 loopback HTTP tests | 5 |
| Chapter 6 operations and typed models | 23 |
| Chapter 7 projection contracts | 15 |
| Chapter 7 fixed-schema subset tests | 5 |
| Chapter 8 errors and retry | 35 |
| **Total** | **107** |

78 new checks passed; all 29 prior checks passed again. 26 compiled class
files had major version 61. The environment still lacked a full JDK 17
and Maven; Java 21.0.13.1 compiled with source/target 17, then executed
on Java 21, with no Java 17 API signature verification. This is only
offline smoke evidence. The JSON schema tests intentionally check the
small schema subset used here, not general JSON Schema compliance.

SDK annotation/import resolution, Maven packaging, Studio/DataSense,
real HTTP transport timeouts, Mule error namespace, reconnection,
MUnit, runtime/CI qualification and Exchange publication remain pending.
Retry tests use a synthetic clock and injected faults; the application
must supply a timeout-enforcing transport and coordinate retry ownership.

## Milestone 3 offline smoke evidence (2026-12-20)

Command: `python3 scripts/verify.py --reduced-jre`.

| Lane | Passed |
|---|---:|
| Milestone 1–2 regression | 107 |
| Chapter 9 protected loopback fixture | 12 |
| Chapter 10 Java paging and bounded byte-copy checks | 43 |
| Chapter 10 book Python cursor-contract checks | 5 |
| Chapter 11 transactional SQLite receipt tests | 16 |
| **Total** | **183** |

76 new checks passed; all 107 earlier checks passed again. 36 compiled
class files had major version 61. Java 21.0.13.1 source/target 17
smoke and execution on Java 21 only. The required full JDK 17 and Maven
toolchain are still absent; strict API signature checking, SDK packaging,
MUnit and Mule execution remain pending.

Chapter 9 tests only a synthetic loopback bearer-token resource, not
OAuth/TLS or actual multi-tenant authorization. Chapter 10 uses synthetic
pages, a fixed CSV and generated 1 MiB stream; real transport,
repeatability, timeouts, spill and memory qualification remain pending.
Chapter 11 tests SQLite transactions and independent connections with an
in-memory pending queue; durability of the upstream, actual Mule
callbacks, reconnection, watermark/replay, real broker and deployment
topology remain pending. No production deployment, Exchange publication,
or GitHub Actions run was initiated.

## Milestone 4 offline smoke evidence (2026-12-20)

Command: `python3 scripts/verify.py --reduced-jre`.

| Lane | Passed |
|---|---:|
| Milestone 1–3 regression | 183 |
| Chapter 12 book HTTP scenarios | 5 |
| Chapter 12 Java unit and live loopback HTTP contract checks | 23 |
| Chapter 13 synthetic descriptor and version-policy tests | 19 |
| Chapter 14 synthetic SHA-256 checks | 8 |
| **Total** | **238** |

55 new checks passed; all 183 earlier checks passed again. 37 Java
17-target compiled class files (major 61), compiled and run with Java
21.0.13.1 reduced-runtime mode. Full compiler --release 17/API signature
checking and actual JDK 17 execution are still pending.

The workflow and two inactive examples parsed locally using PyYAML BaseLoader;
the active manual-only workflow's readonly permissions, full action SHAs,
no secrets and full-JDK command were inspected. This check is separate
from the regression count; no hosted Actions job was started. Action SHAs
were resolved from official action repositories, not audited. The first
local compilation caught a malformed quoted Java fixture assertion; it was
corrected and the complete suite passed on rerun.

Actual Maven install/verify, generated artifact descriptor, SDK tests,
MUnit, runtime/transport qualification, dependency scanning and SBOM,
artifact promotion, Exchange and deployment remain pending. See
[release checklist](release-checklist.md) for the explicit NO-GO gates.

## Milestone 5 offline smoke evidence (2026-12-20)

Command: `python3 scripts/verify.py --reduced-jre`.

| Lane | Passed |
|---|---:|
| Milestone 1–4 regression | 238 |
| Chapter 15 Java bounded asynchronous lifecycle checks | 16 |
| Chapter 15 Python latency, load and telemetry tests | 20 |
| Chapter 16 contract, XML structure and loopback Basic-auth tests | 20 |
| **Total** | **294** |

56 new checks passed; all 238 earlier checks passed again. 40 Java
17-target class files (major 61) were compiled and executed using Java
21.0.13.1 reduced-runtime mode, not full JDK 17 --release qualification.
The original book percentile calculation was also executed as a separate
standalone exercise: p50 130 ms, p95/p99 600 ms, useful throughput 5/s,
error rate 16.67% for the six synthetic samples. Its three redundant
standalone assertions are not included in the regression total.

The synthetic local Python load sweep used 80 requests per trial with
a nominal 5 ms delay and a deliberate 10% failure rate. 72 successful and
8 failed attempts were observed for each of 1, 2, 4 and 8 workers; peak
in-flight work never exceeded the chosen worker count. Raw illustrative
observations are in
[synthetic-load-2026-12-20.jsonl](../chapters/15-performance-monitoring/evidence/synthetic-load-2026-12-20.jsonl).
This is not a Mule, real API, production capacity or SLA measurement.
Callback transport timeout, real concurrency and pool behavior, JVM and
spill performance, soak, and deployed telemetry remain pending.

PyYAML parsed the OpenAPI YAML and confirmed equality with its JSON
counterpart. Selected RAML origin, security, response status and enum
fields were compared locally; these checks are separate from the 294
dependency-free regression checks. XML parsing and selected structure
checks are not XSD validation or DataWeave execution. The local Basic-auth
fixture intentionally uses HTTP on loopback and fictional credentials.
REST Connect generation, Exchange asset publication, XML SDK build and
Mule integration, verified HTTPS and security qualification remain pending.
No GitHub Actions dispatch, real API calls, publication or deployment.

## Milestone 6 offline smoke evidence (2026-12-20)

Command: `python3 scripts/verify.py --reduced-jre`.

| Lane | Passed |
|---|---:|
| Milestone 1–5 regression | 294 |
| Chapter 17 policy, protocol subset, stdio and fragment checks | 26 |
| Chapter 18 capstone and structural manifest tests | 30 |
| **Total** | **350** |

56 new checks passed; all 294 prior checks passed again. 40 Java
17-target class files (major 61) compiled and executed using Java
21.0.13.1 reduced-runtime mode. Full JDK 17 --release signatures and
execution remain pending. The standalone capstone completed authorized
loopback lookup, durable database close/reopen checkpoint resume and
commit-before-ack replay; the book's six synthetic manifest assertions
also passed. Running the checker on the actual pending manifest returned
nonzero as expected. Standalone assertions are redundant demonstration
evidence, not counted again.

MCP Connector 1.7.4 release notes identify protocol 2025-06-18, Java
17 and Mule 4.9.6 minimum. The local teaching subset uses that protocol
label and tests a self-contained stdin/stdout exchange, not full protocol
conformance, Streamable HTTP, real LLM or Mule. The capstone reuses
four prior Python labs and adds a local scoped SQLite checkpoint; no
actual distributed system, downstream production authorization, real
SDK compilation, Maven artifact, MUnit, Mule runtime tests, dependency
scans, real performance acceptance, Exchange publication, deployment or
certification has been performed. No GitHub Actions dispatch or external
service calls were initiated. All seven real release gates remain pending;
there is no approved candidate digest or release approval.
