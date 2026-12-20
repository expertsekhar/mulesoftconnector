# Chapter 15 — Connector Performance Optimization and Monitoring (page 118)

## Reproduce the book's latency calculation

```sh
python3 chapters/15-performance-monitoring/offline/latency_lab.py
python3 chapters/15-performance-monitoring/offline/load_lab.py
python3 scripts/verify.py
```

The six samples in the book yield successful-only p50/p95/p99 of
130/600/600 ms, useful throughput 5 requests/s, and 16.67% errors over
six completed attempts. The lab uses nearest-rank percentiles, tracks
offered/completed/unfinished work and treats completed timeouts as
failures. A window with no successes reports absent latency percentiles;
an empty completed window has no error-rate estimate. Do not treat
unfinished work as successful or compare unlike windows.

The load sweep uses 1, 2, 4 and 8 fixed workers with a 5 ms synthetic delay,
80 operations per trial and deliberately injected failure every tenth call.
No HTTP, Mule or production target is exercised. Each worker repeats
requests sequentially; there is no unbounded executor submission queue.
This is closed-loop measured local work, not an open-loop arrival-rate
capacity test. Its latency excludes dispatch queues; rates include executor
startup/teardown. The example is not a benchmark of a Mule runtime,
connection pool, sustained workload, or actual API. Real performance
acceptance requires equivalent workload, runtime, JVM resources, saturation,
soak, failure, and mixed-workload measurements.

## Asynchronous lookup and telemetry labs

BoundedAsyncLookup is a Java-only capacity simulation using a semaphore
and an injected CompletionStage. It refuses new work when full, releases
permits after the underlying stage terminates and handles normal completion,
setup failure and exceptional completion. Cancellation of the caller-facing
future does not cancel underlying I/O or free capacity early. A real client
must enforce timeouts/cancellation and complete all stages; do not create
an unbounded executor to simulate non-blocking transport. Actual SDK
CompletionCallback and execution type behavior remain untested.

The telemetry helper allows a fixed operation/outcome vocabulary, a generated
UUIDv4-format correlation ID, duration and bounded attempt count. Metric
labels contain only operation and outcome, not correlation or customer IDs.
It is a safe field-shape demonstration, not a complete log sanitizer,
authorization boundary, OpenTelemetry exporter, or proof of privacy.
Never supply real customer data or credentials to logs. The book's sample
log has an illustrative correlation ID; the runnable helper generates UUIDs.

The book's async SDK fragment is uncompiled. Integrate genuine non-blocking
transport and qualified SDK callbacks before runtime benchmarking. Verify
Anypoint Monitoring/Direct Telemetry Stream availability and entitlement
for each supported runtime lane.

References: [non-blocking SDK operations](https://docs.mulesoft.com/mule-sdk/latest/non-blocking-operations),
[connections](https://docs.mulesoft.com/mule-sdk/latest/connections),
[monitoring](https://docs.mulesoft.com/monitoring/),
[OpenTelemetry support](https://docs.mulesoft.com/mule-runtime/latest/otel-support).
