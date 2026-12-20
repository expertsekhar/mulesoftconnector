# M7.2 runtime qualification plan (not executed)

## Entry criteria
- M7.1 exact source, pinned toolchain, SDK build and candidate JAR all verified.
- Review dependency inventory and licenses; a generated SBOM is not a vulnerability scan.
- Use a dedicated non-production Mule runtime/test environment. Do not use real customer data, Exchange credentials or CloudHub credentials.
- Record the actual SDK parent, JDK patch, Maven version, Mule runtime patch, generated plugin GAV and JAR SHA-256. The 4.11.0 declared minimum is a candidate, not a runtime compatibility certification.

## Starter functional test matrix
| Test | Acceptance evidence |
|---|---|
| Module discovery | Actual Mule application starts and loads the generated Customer360 extension; capture runtime/model logs |
| Operation binding | The consumer flow binds connector parameters and maps output to the documented contract |
| Known lookup | Synthetic customer fixture is returned through an actual Mule flow |
| Listing | Defined fixture set returned through a Mule flow |
| Invalid or unknown key | Assert actual Mule error type and handling; compare to documented contract and correct discrepancies |
| Model and metadata | Inspect the SDK-generated model and parameter annotations; compare operation names, payload types and declared errors |
| Java/runtime lane | Record exact Java 17 and Mule runtime patch; run all functional cases on the target lane |
| Isolation | No public network/mock access, no real credentials, no privileged deployment |

First establish an SDK-native functional test based on a generated SDK archetype, using
`MuleArtifactFunctionalTestCase` with a Mule test-app XML flow. Then build a separate consumer app,
resolve the exact qualified plugin from a controlled local Maven repository, and exercise its flows
using MUnit or a documented equivalent. Do not treat the offline repository tests as runtime evidence.

For later chapters, qualify actual integrated configuration/connection lifecycle, authentication,
error mapping, retries, DataSense, pagination, bounded streaming, event source lifecycle, telemetry,
REST Connect/XML SDK and MCP transport/identity controls as separate implementation slices. Their
current teaching fragments and offline simulations are not an assembled SDK connector.

References:
- https://docs.mulesoft.com/mule-sdk/latest/testing-writing-your-first-test-case
- https://docs.mulesoft.com/mule-sdk/latest/forward-compatibility

Release decision remains NO-GO pending successful runtime, full integration, security,
license, reproducibility and publication-authorization evidence. Do not publish to Exchange,
create a stable release tag or claim Mule 4.9 compatibility at this gate.
