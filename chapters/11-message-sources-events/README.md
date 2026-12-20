# Chapter 11 — Message Sources and Event-Driven Connectors (page 89)

Run the book-inspired SQLite simulation:

```sh
python3 chapters/11-message-sources-events/offline/event_lab.py
python3 scripts/verify.py
```

The local sink records a composite (tenant, event_id) receipt and increments
a synthetic effect counter in one SQLite transaction. Matching replay returns
an existing receipt; a conflicting operation label for the same ID fails.
The operation label is the entire synthetic event content, not a complete
production payload fingerprint.

1. Fetch at most 100 pending events for one tenant.
2. Commit the receipt and effect together, or roll both back.
3. Acknowledge the upstream stub only after commit or proof of matching replay.
4. Restart the local database and replay a pending event after simulated
   acknowledgement loss. The local effect count remains one.

The upstream PendingQueue is in memory (not a durable broker); the database
is durable across close/reopen of the demo connection. The test suite exercises
rollback, restart, tenant scoping, bounded batching, stop checks, conflicting
identities and two concurrent SQLite writers. It does not assert exactly-once
transport or guarantee crash recovery across two real independent systems.
A real durable upstream, authenticated event identities, full payload
identity/version validation, poisoned-event handling, monitoring and
multi-worker qualification are required before release.

## SDK migration (uncompiled fragments)

Register `@Sources`, implement the polling and listener lifecycle, and
inspect the generated XML. Use per-event callback context. SDK polling
item IDs help coordinate work; they do not substitute for the durable
destination receipt. Do not advance a watermark past unapplied changes.
An SDK acceptance or success callback alone is not proof of a business
commit. Test cleanup, stop/restart, callback outcomes, reconnection,
redelivery, backpressure, scheduling and actual deployment topology.

References: [sources](https://docs.mulesoft.com/mule-sdk/latest/sources),
[polling sources](https://docs.mulesoft.com/mule-sdk/latest/polling-sources),
[source lifecycle](https://docs.mulesoft.com/mule-sdk/latest/sources-lifecycle),
[source response](https://docs.mulesoft.com/mule-sdk/latest/sources-response).
