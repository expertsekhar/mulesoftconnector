"""Privacy-bounded example: fixed metric dimensions, generated correlation IDs."""
from math import isfinite
from uuid import UUID, uuid4

OPERATIONS = frozenset({"getCustomer", "listCustomersPaged", "onCustomerChange"})
OUTCOMES = frozenset({"SUCCESS", "INVALID_PARAMETER", "NOT_FOUND", "RATE_LIMIT",
                      "SERVICE_ERROR", "CONNECTIVITY", "TIMEOUT", "REJECTED"})

def new_correlation_id():
    return str(uuid4())

def safe_event(*, operation, correlation_id, duration_ms, outcome, attempt):
    if operation not in OPERATIONS or outcome not in OUTCOMES:
        raise ValueError("Unapproved telemetry dimension")
    try:
        parsed = UUID(correlation_id)
        if parsed.version != 4 or str(parsed) != correlation_id:
            raise ValueError()
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError("Expected generated UUIDv4 correlation ID") from exc
    if (isinstance(duration_ms, bool) or not isinstance(duration_ms, (int, float))
            or not isfinite(duration_ms) or duration_ms < 0 or type(attempt) is not int
            or not 1 <= attempt <= 3):
        raise ValueError("Unapproved telemetry value")
    return {"operation": operation, "correlationId": correlation_id,
            "durationMs": duration_ms, "outcome": outcome, "attempt": attempt}

def metric_labels(event):
    if event["operation"] not in OPERATIONS or event["outcome"] not in OUTCOMES:
        raise ValueError("Unapproved telemetry dimension")
    return {"operation": event["operation"], "outcome": event["outcome"]}
