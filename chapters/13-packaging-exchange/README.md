# Chapter 13 — Connector Packaging, Versioning and Anypoint Exchange (page 104)

Run `python3 scripts/verify.py` from the root. This milestone verifies
the descriptor and version policy against temporary **synthetic** ZIP/JAR
fixtures. The separate M7.1 hosted run created and inspected the actual Chapter 4 starter plugin; see [evidence](../../docs/m7-qualification.md). Neither exercise publishes a connector.

Use the book's metadata gate on an actual generated package with the declared minimum under review (4.11.0 for this starter). The command checks metadata, not a tested runtime minimum:

```sh
python3 chapters/13-packaging-exchange/offline/check_descriptor.py PACKAGE_PATH 4.11.0
```

The gate checks exactly one descriptor at
`META-INF/mule-artifact/mule-artifact.json`, a bounded descriptor size,
JSON shape, duplicate fields, string-list Java support (must contain 17)
and an exact minimum Mule version. It does not establish actual compatibility,
authenticity or full JAR integrity, nor does it extract any ZIP members. Run
only on trusted build candidates; the descriptor alone cannot prove a package
is safe or compatible. The version-policy lab implements section 13.2's stable
major/minor/patch examples. A person must classify the change using the actual
extension model and consumer regression; the script is not a model diff.

## Maven and Exchange exercise — NOT enabled

The Chapter 4 candidate remains `com.example.customer360:customer360-connector:0.1.0-SNAPSHOT`
with minimum Mule 4.11.0. No release coordinates, remote deploy configuration
or organization ID have been applied. Use the actual generated SDK POM;
verify Maven/JDK setup, packaging, descriptor and Java support, dependency
inventory, SDK tests and separate consumer MUnit. Do not edit the JAR to
manufacture compatibility.

The book-derived fragments show illustrative producer GAV, regional Exchange
repository, environment-injected connected-app credentials and pinned
consumer dependency. Verify the region/business group and permissions before
creating credentials. Do not execute a deploy or upload any artifact before
release approval. See [release gates](../../docs/release-checklist.md).

References: [SDK publishing](https://docs.mulesoft.com/mule-sdk/latest/publishing-connectors-exchange),
[Exchange Maven publication](https://docs.mulesoft.com/exchange/to-publish-assets-maven),
[connected-app authentication](https://docs.mulesoft.com/exchange/connected-app-authentication),
[SDK minimum versions](https://docs.mulesoft.com/mule-sdk/latest/forward-compatibility-min-mule-version).
