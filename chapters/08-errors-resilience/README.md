# Chapter 8 — Exception Handling and Resilience (page 64)

Run `python3 scripts/verify.py`. Chapter 4 now distinguishes missing and blank
customer identifiers using internal exceptions that remain subclasses of
IllegalArgumentException. The offline ErrorAwareOperations maps only expected
domain failures and validates projection/filter inputs; other defects propagate.

| Condition | Offline failure | Retry |
|---|---|---|
| Missing/blank input, 400 | INVALID_PARAMETER | No |
| 404/unknown ID | NOT_FOUND | No |
| 401 / 403 | AUTHENTICATION / AUTHORIZATION | No |
| 429 | RATE_LIMIT | No blind retry; future Retry-After policy |
| 502/503/504 | SERVICE_ERROR | Eligible for bounded safe read only |
| Other 5xx | SERVICE_ERROR | No automatic retry |
| Broken connection (synthetic) | CONNECTIVITY | Eligible for bounded safe read only |

BoundedReadRetry is a synchronous policy demonstration with an injected
monotonic clock, sleeper, jitter source and transport callback. It takes
at most three attempts, passes a timeout no larger than 2 seconds or the
remaining budget, and schedules 250/500 ms backoff plus 0–100 ms jitter.
Late successes and delays exceeding the deadline are rejected. It does not
cancel a blocking callback: real transport must enforce its own timeouts.
The idempotent flag must be set truthfully by the owning operation; this is
not a mechanism that makes writes idempotent. No remote requests are made.
The 429 policy remains conservative until a service-specific Retry-After
contract is implemented. No circuit breaker or Mule reconnection is claimed.

## SDK migration (uncompiled excerpts)
Register the error enum at extension level; declare lookup errors with
LookupErrorsProvider and validation-only errors with a separate provider.
Apply the lookup helper to lookup, contextual lookup, and projection; map
invalid projection and filters to INVALID_PARAMETER. The offline HTTP
classification is an illustrative future vocabulary, not a registered SDK
error model. Genuine transport failures must use the SDK connection failure
mechanism, not business HTTP errors. Confirm the actual generated namespace
before using the XML error-handler fragment. Coordinate Mule reconnection
with flow-level retry; avoid multiplied retry schedules.

Official references:
- https://docs.mulesoft.com/mule-sdk/latest/errors
- https://docs.mulesoft.com/mule-sdk/latest/error-handling
- https://docs.mulesoft.com/mule-sdk/latest/reconnection
