"""Bounded, closed-loop synthetic Python workload. Never calls an external service."""
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, sleep
from threading import Lock
import argparse
import json
from latency_lab import Sample, summarize

def trial(workers=4, requests=80, service_ms=5, fail_every=10):
    if (type(workers) is not int or not 1 <= workers <= 16
            or type(requests) is not int or not 1 <= requests <= 5000
            or type(service_ms) is not int or not 0 <= service_ms <= 50
            or type(fail_every) is not int or fail_every < 0):
        raise ValueError("Outside bounded local experiment limits")
    lock = Lock()
    active, peak = 0, 0

    def worker(indices):
        nonlocal active, peak
        samples = []
        for i in indices:
            with lock:
                active += 1
                peak = max(peak, active)
            start = perf_counter()
            try:
                sleep(service_ms / 1000)
                status = 503 if fail_every and (i + 1) % fail_every == 0 else 200
                samples.append(Sample((perf_counter() - start) * 1000, status))
            finally:
                with lock:
                    active -= 1
        return samples

    # Only one task per worker is submitted, not one queued task per request.
    start = perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        parts = list(pool.map(worker, [range(i, requests, workers) for i in range(workers)]))
    elapsed = perf_counter() - start
    result = summarize([sample for part in parts for sample in part], elapsed, requests)
    return dict(result, scope="synthetic-local-python", workers=workers,
                serviceMs=service_ms, peakInFlight=peak, observationSeconds=elapsed)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requests", type=int, default=80)
    parser.add_argument("--service-ms", type=int, default=5)
    args = parser.parse_args()
    # Tiny warmup, followed by separate closed-loop observations.
    trial(1, 8, args.service_ms)
    for concurrency in (1, 2, 4, 8):
        print(json.dumps(trial(concurrency, args.requests, args.service_ms)))
