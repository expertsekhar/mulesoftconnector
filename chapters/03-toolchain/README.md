# Chapter 3 — Development Environment and Toolchain (page 22)

Install supported Java 17, Maven 3.9.8 or later, and Studio / Code Builder.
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
[Mule runtime qualification](../../docs/qualification.md). The SDK template in
Chapter 4 must be reconciled with the generated scaffold and compiled.

Official reference:
- https://docs.mulesoft.com/mule-sdk/latest/getting-started
- https://docs.mulesoft.com/mule-sdk/latest/forward-compatibility-setup
- https://docs.mulesoft.com/release-notes/mule-runtime/java-adoption
