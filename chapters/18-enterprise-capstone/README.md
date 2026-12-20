# Chapter 18 — Enterprise Connector Case Study and Production Readiness (page 139)

## Integrated offline capstone

```sh
python3 chapters/18-enterprise-capstone/offline/capstone.py
python3 chapters/18-enterprise-capstone/offline/release_gate.py
python3 scripts/verify.py
```

This architecture deliberately uses synthetic customer records only.
The capstone reuses Chapter 17 authorization and tool session,
Chapter 16 loopback Basic-auth HTTP fixture, Chapter 15 safe telemetry
shape, and Chapter 11 SQLite receipt/queue implementation. It adds an
independent, three-record-per-tenant-or-smaller ordered reconciliation
feed and a transactional scoped checkpoint; it does not change earlier
chapter data. These are Python local integrations, not a packaged Mule
extension. The earlier Java offline operations and SDK examples remain
separate, and actual SDK assembly is still a release gate.

```mermaid
flowchart LR
  A[Trusted synthetic identity] --> P[Policy and tool contract]
  P --> H[Local read-only REST adapter]
  H --> S[Chapter 16 loopback API]
  H --> T[Chapter 15 safe telemetry]
  A --> R[Separate reconciliation scope]
  R --> D[(SQLite checkpoint and local effect)]
  A --> E[Separate events scope]
  E --> Q[Chapter 11 pending queue and receipts]
  Q --> D
```

| Vertical | Local acceptance |
|---|---|
| Authorized status | Actual local HTTP read; minimal validated result; safe metric labels |
| Agent tool | Initialized local protocol session invokes authorized loopback lookup |
| Cross-tenant read | Denied before sending downstream read; unknown ID indistinguishable at tool boundary |
| Reconciliation | Bounded ordered page; effect and checkpoint commit together; restart resumes |
| Failed reconciliation | Entire page rolls back; stale/gapped/cross-tenant page rejected |
| Events | Dedicated scope; tenant-separated receipt and pending queue; replay after commit/no ack |
| Release gate | All seven matching gate records required; actual evidence remains pending |

The local REST fixture uses one fictional service identity; it does not
provide downstream per-tenant access enforcement. The ordered feed is a
fixed synthetic snapshot, not a real remote cursor service; its sequences
must be trustworthy and contiguous per tenant. A real feed may require
different checkpoint semantics. SQLite's local transaction only covers
its own effects, not an external CRM/queue. The pending queue is intentionally
in memory, so restart evidence refers to closing/reopening the database,
not restoring a durable upstream after process failure. There is no
mutating agent tool, actual webhook, LLM or deployment.

The Mule consumer dependency and sub-flow snippets are reproduced from
the book as uncompiled examples. The 1.0.0 GAV is illustrative; the actual
Chapter 4 candidate is still a snapshot with min Mule 4.11.0. Complete and
build the generated SDK, implement the authentic transport, then prove
runtime compatibility on each supported lane before using those snippets.

## Release evidence gate: NO-GO

`release_gate.py` checks the structure of a manifest against a candidate
SHA-256: BUILD, CONTRACT, RESILIENCE, SECURITY, RUNTIME, PERFORMANCE,
OPERATIONS must occur exactly once with PASS and nonblank evidence
references. With no flags it runs the six synthetic assertions in the
book. A positive result means only structural validation, not trustworthy
evidence or publication approval. It cannot establish that evidence exists,
is accurate, is signed, or applies to all required runtime lanes. Independently
hash the actual artifact using Chapter 14's digest tool and verify signed
evidence, identity, provenance and human approvals. The checked-in
[evidence/current-gates.json](evidence/current-gates.json) deliberately
has null artifact hashes and PENDING status on all seven gates. Never
release based on synthetic fixtures.

See the [release checklist](../../docs/release-checklist.md) and
[operations handover](../../docs/operations-handover.md).
The book's p95 below 300 ms and 99.9% success at 50 requests/s are illustrative
service objectives only, not measured results. Confirm the actual SLI and
environment before signing off.

References: [SDK versions](https://docs.mulesoft.com/mule-sdk/latest/choosing-version),
[forward compatibility](https://docs.mulesoft.com/mule-sdk/latest/forward-compatibility),
[Exchange Maven](https://docs.mulesoft.com/exchange/to-publish-assets-maven),
[CloudHub 2.0 deploy](https://docs.mulesoft.com/cloudhub-2/ch2-deploy),
[connector certification guidelines](https://docs.mulesoft.com/mule-sdk/latest/certification-guidelines-for-connectors).
