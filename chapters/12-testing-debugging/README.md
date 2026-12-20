# Chapter 12 — Testing and Debugging MuleSoft Connectors (page 97)

Run the regression suite from the repository root:

```sh
python3 scripts/verify.py
python3 chapters/12-testing-debugging/offline/http_test.py
```

The suite starts a temporary loopback HTTP server and runs both the book's
five HTTP scenarios and a JDK HttpClient consumer using the existing
OfflineFailure mapper. HTTP 200, 400, 404, 429 (Retry-After: 2), and 503 are
observed over a real local socket. The Java test checks the typed domain
exceptions, expected error kinds, safe messages, conservative 429 handling
and a redirect that is not followed. It uses a two-second connection/request
timeout and disables proxying. It does not exercise a real Mule transport,
timeout failure, TLS, OAuth or MUnit. The tiny fixture body is collected in
memory; do not copy this pattern for unbounded external responses.

## SDK test and MUnit exercises (uncompiled)

- Copy the JUnit example into the generated connector's test package and
  align JUnit/test dependencies with the SDK parent.
- Complete the functional test flow and fixture configuration; use
  MuleArtifactFunctionalTestCase to exercise generated binding without mocking
  the operation. Resolve imports from the actual archetype. The XML fragment
  requires the connected Chapter 5/8 extension, not the unconnected Chapter 4
  candidate alone.
- Add the example customer-summary flow and MUnit test to a separate Mule
  consumer with the generated namespaces and complete configuration; assert
  actual transformation and verify-call. The MUnit mock verifies consumer-flow
  behavior, not the connector itself.
- Test unknown/invalid IDs and error handling, lifecycle, metadata and stream
  closure in the running Mule environment. Record exact Java, SDK, runtime,
  MUnit and Maven versions and test reports. Select compatible versions rather
  than assuming every current version is compatible.

For diagnosis, reproduce on the fixture, inspect effective POM and dependency
tree, then use Studio local breakpoints. Never expose debugger ports or log
credentials, customer data or complete streamed payloads.

References: [SDK testing](https://docs.mulesoft.com/mule-sdk/latest/testing),
[first SDK test case](https://docs.mulesoft.com/mule-sdk/latest/testing-writing-your-first-test-case),
[MUnit](https://docs.mulesoft.com/munit/latest/).
