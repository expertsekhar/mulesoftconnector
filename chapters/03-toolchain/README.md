# Chapter 3 — Development Environment and Toolchain (page 22)

Install a Java 17 JDK and Studio / Code Builder. For reproducing the Chapter 4 diagnostic build, the verified Maven version is exactly 3.9.8. A hosted Maven 3.10.2 attempt failed during SDK extension-model generation; the pinned 3.9.8 retry passed. See the [qualification evidence](../../docs/m7-qualification.md). Use the verified version only in an isolated training/build environment; review supported tooling and advisories before other uses.
Run `java -version`, `javac -version` and `mvn -version`. Verify Maven
reports JDK 17, not simply that a JDK is installed.

From a clean directory generate the official SDK project:

```sh
mvn org.mule.extensions:mule-extensions-archetype-maven-plugin:1.11.0:generate
```

Choose Customer360, group `com.example.customer360`, artifact
`customer360-connector`, package `com.example.customer360`, version
`0.1.0-SNAPSHOT` and SDK parent 1.11.0 where prompted. Build the unchanged
scaffold first with `mvn clean install`, recording the output.

The SDK minimum property 4.11.0 is the documented generator baseline, not a
recommendation to deploy an unsupported Edge runtime. See the plan for
[Mule runtime qualification](../../docs/qualification.md). The Chapter 4 SDK starter has been compiled and packaged in the hosted qualification; scaffold comparison and actual Mule Runtime execution were not demonstrated.

Official reference:
- https://docs.mulesoft.com/mule-sdk/latest/getting-started
- https://docs.mulesoft.com/mule-sdk/latest/forward-compatibility-setup
- https://docs.mulesoft.com/release-notes/mule-runtime/java-adoption
