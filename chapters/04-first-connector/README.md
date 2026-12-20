# Chapter 4 — Building Your First Mule SDK Connector (page 29)

## Objective
Expose a deterministic, read-only customer lookup and customer list. The chapter's
fictional records are C1001 (ABC Manufacturing, ACTIVE) and C1002 (Delta Retail, INACTIVE).

## Hands-on path A: offline domain behavior
From the repository root, run `python3 scripts/verify.py`. No dependency downloads,
Mule installation, credentials, or cloud account are needed. It compiles the Java
domain classes for Java 17 and runs independent assertions.

## Hands-on path B: SDK starter (packaging verified)
`customer360-connector/` contains the source and candidate POM, pinned to the
documented SDK parent 1.11.0. The hosted build passed using a real JDK 17, checksum-pinned Maven 3.9.8 and the approved Mule repositories. Maven 3.10.2 failed in the extension-model plugin, so use the exact verified Maven version for this isolated exercise. See [toolchain and package evidence](../../docs/m7-qualification.md). Compare the candidate against the official scaffold from Chapter 3 before building:

```sh
cd chapters/04-first-connector/customer360-connector
mvn clean verify
mvn clean install
```

The Java SDK annotation entry point and POM compiled against actual Mule artifacts, extension-model generation and packaging completed, and five repository unit tests passed in hosted CI. The second command installs locally for your own consumer exercise; local installation and a real Mule app were not tested by the hosted build. Do not publish or deploy this candidate as production-qualified. If the generator
uses different imports, retain the generated framework imports and adapt the
entry point, rather than creating duplicate extension declarations.

Create a separate Mule application in Studio; import the locally installed
`com.example.customer360:customer360-connector:0.1.0-SNAPSHOT` plugin. Use the
generated namespace and schema locations. The file in `examples/` is a flow
fragment, not a complete standalone Mule app. Add a Scheduler or approved test
source in Studio, then verify **C1001:ACTIVE**, two list records and the missing-ID
error. No live customer data or credentials belong in this lab.

The offline assertions are run separately from Maven. The hosted run had no MUnit suites; SDK packaging does not certify Mule Runtime operation binding, configuration or compatibility. All subsequent chapter snippets are separate educational labs.
