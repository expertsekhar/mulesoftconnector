# Qualification and release policy

## Status for initial increment
- Offline domain, configuration and connection simulation: verified using the reduced-runtime smoke mode of
  `scripts/verify.py` on Java 21. Java 17 API-signature and execution checks remain pending.
- Chapter 4 Mule SDK starter: **candidate**, SDK compilation and generated
  schema model pending. Chapter 5 SDK declarations are **fragments**.
- Local REST fixture: loopback-only contract checks; no actual Mule HTTP integration.
- No Exchange publication, CloudHub deployment, production credentials, or
  external system access. No certification claim.

## Runtime qualification matrix
| Lane | Intended role | Qualification |
|---|---|---|
| JDK 17 | Production build/toolchain baseline | Class-file major 61 smoke; Java 17 API signature and execution pending |
| Mule 4.9 LTS / Java 17 | Long-lived runtime target | Pending; requires compatibility proof and minimum version review |
| Mule 4.13 Edge / Java 17 | Newer runtime target per December 2026 edition | Pending; pin exact supported patch |
| SDK parent 1.11.0 | Documented forward-compatible build baseline | Pending Maven/SDK build |

Do not claim 4.9 support while the candidate POM declares 4.11.0. Reconcile
component minimums, dependencies, extension metadata and consumers before
adjusting that property. Check release cadence before using an Edge line.

## Next qualification gate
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
