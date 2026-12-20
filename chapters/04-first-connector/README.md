# Chapter 4 — Building Your First Mule SDK Connector (page 29)

## Objective
Expose a deterministic, read-only customer lookup and customer list. The chapter's
fictional records are C1001 (ABC Manufacturing, ACTIVE) and C1002 (Delta Retail, INACTIVE).

## Hands-on path A: offline domain behavior
From the repository root, run `python3 scripts/verify.py`. No dependency downloads,
Mule installation, credentials, or cloud account are needed. It compiles the Java
domain classes for Java 17 and runs independent assertions.

## Hands-on path B: SDK starter (qualification pending)
`customer360-connector/` contains the source and candidate POM, pinned to the
documented SDK parent 1.11.0. Use a real JDK 17, Maven 3.9.8+ and the approved
Mule repositories. Compare the candidate against the official generated scaffold
from Chapter 3 before building:

```sh
cd chapters/04-first-connector/customer360-connector
mvn clean verify
mvn clean install
```

The Java SDK annotation entry point and POM are candidate integration code,
not yet compiled against Mule artifacts. Do not publish or deploy this candidate
until it has passed SDK model generation and Mule runtime tests. If the generator
uses different imports, retain the generated framework imports and adapt the
entry point, rather than creating duplicate extension declarations.

Create a separate Mule application in Studio; import the locally installed
`com.example.customer360:customer360-connector:0.1.0-SNAPSHOT` plugin. Use the
generated namespace and schema locations. The file in `examples/` is a flow
fragment, not a complete standalone Mule app. Add a Scheduler or approved test
source in Studio, then verify **C1001:ACTIVE**, two list records and the missing-ID
error. No live customer data or credentials belong in this lab.

The offline assertions are run separately from Maven; green Maven output alone
does not qualify the connector.
