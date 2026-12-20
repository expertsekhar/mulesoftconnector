"""Chapter 15 nearest-rank latency lab; synthetic samples, not capacity evidence."""
from dataclasses import dataclass
from math import ceil, isfinite
import json

@dataclass(frozen=True)
class Sample:
    duration_ms: float
    status: int | None  # None denotes a completed timeout attempt.
    def __post_init__(self):
        if isinstance(self.duration_ms, bool) or not isinstance(self.duration_ms, (int, float)) or not isfinite(self.duration_ms) or self.duration_ms < 0:
            raise ValueError("Invalid duration")
        if self.status is not None and (type(self.status) is not int or not 100 <= self.status <= 599):
            raise ValueError("Invalid HTTP status")

def percentile(values, p):
    if isinstance(p, bool) or not isinstance(p, (int, float)) or not isfinite(p) or not 0 < p <= 1:
        raise ValueError("Percentile must be in (0, 1]")
    values = list(values)
    if not values:
        return None
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not isfinite(v) or v < 0 for v in values):
        raise ValueError("Invalid latency values")
    return sorted(values)[ceil(p * len(values)) - 1]

def summarize(samples, duration_s, offered=None):
    samples = list(samples)
    if isinstance(duration_s, bool) or not isinstance(duration_s, (float, int)) or not isfinite(duration_s) or duration_s <= 0:
        raise ValueError("Observation window must be positive")
    if offered is None:
        offered = len(samples)
    if type(offered) is not int or offered < len(samples):
        raise ValueError("Offered count cannot be below completed attempts")
    if not all(isinstance(s, Sample) for s in samples):
        raise TypeError("Expected Sample records")
    success = [s.duration_ms for s in samples if s.status is not None and 200 <= s.status < 300]
    failures = len(samples) - len(success)
    return {
        "offered": offered, "completed": len(samples), "unfinished": offered - len(samples),
        "successful": len(success), "failed": failures,
        "timeouts": sum(s.status is None for s in samples),
        "p50Ms": percentile(success, .50), "p95Ms": percentile(success, .95),
        "p99Ms": percentile(success, .99),
        "usefulRequestsPerSecond": len(success) / duration_s,
        "completedRequestsPerSecond": len(samples) / duration_s,
        "errorPct": 100 * failures / len(samples) if samples else None
    }

BOOK_SAMPLES = [Sample(ms, status) for ms, status in
                [(100,200),(120,200),(130,200),(150,200),(600,200),(900,503)]]

if __name__ == "__main__":
    result = summarize(BOOK_SAMPLES, 1.0)
    assert (result["p50Ms"], result["p95Ms"], result["p99Ms"]) == (130,600,600)
    assert result["usefulRequestsPerSecond"] == 5
    assert round(result["errorPct"], 2) == 16.67
    print(json.dumps(result, indent=2))
    print("PASS: 3 book percentile and throughput checks")
