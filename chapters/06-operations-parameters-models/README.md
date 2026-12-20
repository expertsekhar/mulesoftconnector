# Chapter 6 — Operations, Parameters and Data Models (page 48)

Run `python3 scripts/verify.py` from the repository root. The exercises reuse
the Chapter 4 repository and Chapter 5 connection, but do not load Mule.

| Exercise | Expected result |
|---|---|
| Default filters, inactive enabled | C1001 and C1002 |
| Status INACTIVE, inactive disabled | Empty list |
| Limit 1, status ANY | C1001 |
| Limit outside 1–100 or unsupported status | Input rejected |
| Lookup C1001 with context | Customer output plus requestedId=C1001, source=training |
| Draft with a blank name | valid=false; reason=Missing required text |

The public Customer and CustomerLookupAttributes are serializable; the tests
round-trip both using Java serialization **for the local fixture only**. Do not
deserialize untrusted streams. The local LookupResult record models the
payload/attributes distinction, not the Mule SDK Result API.

## SDK exercise (candidate, uncompiled)
Use the book excerpts in `sdk-fragments/` in a generated SDK project. Apply
the parameter annotations and group, wire the configuration and connection,
return the real SDK Result with attributes, and inspect the generated schema.
The fragments do not contain all imports or constitute a standalone extension.
Retain the existing getCustomer and listCustomers contracts. The XML and
DataWeave fragments are consumer examples, not executed MUnit tests.

Official references:
- https://docs.mulesoft.com/mule-sdk/latest/parameters
- https://docs.mulesoft.com/mule-sdk/latest/define-parameters
