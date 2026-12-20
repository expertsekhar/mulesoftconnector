# Chapter 7 — DataSense and Dynamic Metadata (page 57)

Run `python3 scripts/verify.py`. The Java resolver models metadata with a map
of field names and Java classes; it does not perform DataSense discovery in Studio.

| Stable key | Fields |
|---|---|
| SUMMARY | customerId, customerName |
| FULL | customerId, customerName, status |

Both projections use string-valued fields and the same category
`CustomerProjection`. The output contract is verified against actual Java
payloads, including negative cases (missing, extra and incorrectly typed
fields). Unknown keys are rejected before lookup.

## SDK exercise (pending runtime qualification)
Use `sdk-fragments/CustomerProjectionKeysResolver.java.fragment` and
`CustomerProjectionOutputResolver.java.fragment` to implement the SDK
resolvers. Bind the key to the operation using `@MetadataKeyId` and the
resolver using `@OutputResolver`. Copy `customer-summary.json` into the SDK
project's src/main/resources and use the static JSON operation fragment.
The sample JSON and schema test are local-only. The future input resolver is
intentionally incomplete. Verify the key IDs and output structures in Studio,
then compare against real execution; design-time metadata is not runtime
validation.

Official references:
- https://docs.mulesoft.com/mule-sdk/latest/metadata
- https://docs.mulesoft.com/mule-sdk/latest/metadata-keys
- https://docs.mulesoft.com/mule-sdk/latest/metadata-output
- https://docs.mulesoft.com/mule-sdk/latest/metadata-input
