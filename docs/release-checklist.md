# Customer360 release readiness — NO-GO for Exchange/public deployment

Educational companion complete; this is a production-readiness teaching checklist, not a list of required educational work. At M7.1: the Chapter 4 SDK starter passed hosted packaging qualification; the full integrated connector and runtime gates remain open. A pass in a local fixture never substitutes for the corresponding SDK/runtime test. See [qualification evidence](m7-qualification.md).

| Gate | Required evidence | Current state |
|---|---|---|
| Offline regression | Recorded test output and source revision | PASS: 354 strict-JDK17 offline checks (M7.1) |
| JDK 17 | Full compiler --release 17 and runtime execution | PASS: full Temurin 17.0.21.1 (M7.1) |
| SDK toolchain | Pinned Maven/wrapper checksums, effective POM, SDK parent and dependency resolution | PARTIAL: checksum-pinned Maven 3.9.8 and SDK 1.11.0 build passed; effective POM and supported production Maven review pending |
| SDK package | Actual generated Mule plugin, GAV, descriptor, SHA-256 | PASS: actual starter plugin descriptor and SHA-256 verified; integrated package pending |
| Java and runtime compatibility | JDK and Mule patches, component minimums, actual tests per lane | Pending; no 4.9 support claim |
| Functional tests | Generated XML binding, errors, metadata, lifecycle, stream/source behavior | Pending |
| Consumer MUnit | Exact plugin resolved, real and mocked flow evidence | Pending |
| Performance and monitoring | Real workload, runtime capacity, saturation, resource cleanup and privacy-safe telemetry | Pending; synthetic metrics only |
| Alternate connector styles | Validated REST generation and XML module/consumer execution | Pending; contract structure only |
| MCP and integrated capstone | Real client/server/transport, identity binding, tool authorization, deployed flow/recovery | Pending; offline local subset and capstone verified |
| Security and licensing | Dependency/SBOM scan, license review, credential/transport controls | PARTIAL: CycloneDX SBOM generated (21 components); advisory and licensing scans pending |
| Reproducibility/provenance | Trusted build identity, source commit, artifact and independently trusted digest | PARTIAL: source commit and artifact SHA-256 verified; reproducible rebuild/attestation pending |
| Publication authorization | Explicit approval, exact release GAV, target region and business group, protected release controls | Not authorized |
| Remote validation and recovery | Fresh Exchange consumer verification, previous approved GAV and rollback rehearsal | Pending; no asset published |

Do not use the illustrative 1.0.0 coordinates as an approved version.
No license for the repository has yet been selected. The manual offline
workflow does not request Exchange credentials and cannot publish. Keep
the SDK and release example workflows inactive until their prerequisites
are met. Once enabled, require proper release approvals even if a GitHub
plan lacks protected environment reviewers. Record failure/skips separately
from passes, and stop publication on any missing required evidence.

The Chapter 18 [current manifest](../chapters/18-enterprise-capstone/evidence/current-gates.json) intentionally reports all seven real release gates PENDING and no candidate digest. The structural gate never grants release approval.
