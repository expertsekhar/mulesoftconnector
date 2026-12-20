# Customer360 operating and recovery checklist (design exercise)

No operational owners, deployment target, SLA or production support
coverage have been assigned. This document describes proposed duties,
not accepted production obligations.

| Role | Ownership |
|---|---|
| Connector maintainer | SDK model, version compatibility, dependency fixes and release notes |
| Consuming application owner | Flow authorization, transformations, retries, checkpoint and idempotent writes |
| API/service owner | Object access, service quotas, contract evolution and incident reconciliation |
| Platform/SRE owner | Approved runtime, TLS/secret rotation, telemetry, capacity and rollback |
| Independent release approver | Exact immutable candidate, evidence and target approval |

## Triage
1. Identify affected artifact and app versions, runtime/Java patch, failure
   categories, time window and correlation IDs. Do not record tokens,
   raw customer content or full streams.
2. Isolate whether the failure is binding, authentication/authorization,
   transport, data contract, downstream service, saturation or destination
   commit. Never interpret a business 404 as a broken connection.
3. Check error and latency trends, pool/queue resources, retries and
   upstream rate limits; reduce load or stop promotion if objectives fail.
4. For reconciliation, compare scoped persisted checkpoint against trusted
   feed state. For events, reconcile durable receipts and actual business
   effects before replay. Never reset progress just to clear an alert.
5. For rollback, pin the last independently qualified connector and app
   artifacts, restore compatible configuration and preserve persistent
   state. Re-run health, authorization, lookup, recovery and duplicate
   checks. Confirm affected records before resuming normal processing.

## Handover gate
Require a real approved target and access model, assigned owners and
escalation contacts, agreed SLI/window and quotas, signed runbook,
tested alerts, compatibility matrix and rehearsed recovery. For
multi-replica runtime use persistent shared storage with proven concurrency
semantics; local fixture SQLite is not an approved distributed store.
Mule deployment and private Exchange asset publication are separate.
Certification requires the applicable formal program; publishing a
private asset does not certify it.
