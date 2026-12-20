# Chapter 10 — Pagination, Streaming and Large Data (page 81)

Run `python3 scripts/verify.py` from the root. The original five-check
Python exercise is also provided at `offline/paging_lab.py`. The Java cursor lab mirrors
section 10.7's three-ID traversal, extending the independent paging dataset
with synthetic C1003 without changing the earlier two-customer repository.

| Scenario | Expected |
|---|---|
| Page size 2 | C1001, C1002; then C1003; then terminal |
| Page size 1 | Three single-record pages |
| Empty terminal | Empty result, no further request |
| Empty continuation or repeated/cyclic cursor | Explicit failure |
| Injected transient failure on page 2 | Caller-controlled retry uses identical cursor |
| Early stop | Explicit close releases only owned resource |

CursorTraversal owns its cursor per traversal, validates returned records and
page shape before advancing, counts failed fetches against the request budget,
and detects cycles within the 10,000-attempt ceiling. The fixture's decoded
pages are already materialized; use a transport that bounds response size
before decoding. This lab rejects intermediate empty pages as the book's
contract requires. For a service that permits such pages, design a bounded
advance policy instead. No automatic retry occurs: the caller must classify
the failure and apply its own bounded, replay-safe policy. A successful page
fetch is not a durable destination checkpoint.

BoundedStreams copies at most 8 KiB per read using an explicit byte budget.
The 1 MiB test uses a generated input and discard sink, not an end-to-end
memory benchmark. Caller owns stream closure; a failed copy may leave a
partial destination and consumes one extra byte to detect oversize. Use a
transactional/staged sink, transport timeout and cancellation in production.
Open only a pre-authorized file, as illustrated with the fixed training CSV.

## SDK migration (uncompiled fragments)

Use the book's PagingProvider and binary streaming snippets in the generated
SDK project. Move owned cursor cleanup into close(), let Mule manage its
connection, and confirm runtime iteration, repeatability, spill cleanup,
aborted flows, connection changes and supported media types. The source book's
simpler copy fragment is not size-limited; use the separate bounded lab for
the extended exercise. Production performance and replay characteristics
are still unqualified.

References: [object streaming](https://docs.mulesoft.com/mule-sdk/latest/object-streaming),
[binary streaming](https://docs.mulesoft.com/mule-sdk/latest/binary-streaming),
[streaming strategies](https://docs.mulesoft.com/mule-runtime/latest/streaming-about).
