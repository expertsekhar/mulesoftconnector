import unittest
from latency_lab import Sample, BOOK_SAMPLES, percentile, summarize
from load_lab import trial
from telemetry import new_correlation_id, safe_event, metric_labels

class PerformanceTests(unittest.TestCase):
    def test_book_percentiles(self):
        result = summarize(BOOK_SAMPLES, 1)
        self.assertEqual([result[k] for k in ("p50Ms","p95Ms","p99Ms")], [130,600,600])

    def test_book_rates(self):
        result = summarize(BOOK_SAMPLES, 1)
        self.assertEqual(result["usefulRequestsPerSecond"], 5)
        self.assertAlmostEqual(result["errorPct"], 16.6666666667)
        self.assertEqual(result["completedRequestsPerSecond"], 6)

    def test_unsorted_nearest_rank(self):
        self.assertEqual(percentile([4,1,3,2],.5),2)
        self.assertEqual(percentile([4,1,3,2],1),4)

    def test_zero_success(self):
        result=summarize([Sample(200,503),Sample(1000,None)],1)
        self.assertIsNone(result["p95Ms"])
        self.assertEqual(result["errorPct"],100)
        self.assertEqual(result["timeouts"],1)

    def test_empty_window(self):
        result=summarize([],1,offered=3)
        self.assertIsNone(result["errorPct"])
        self.assertEqual(result["unfinished"],3)
        self.assertEqual(result["usefulRequestsPerSecond"],0)

    def test_timeout_error_denominator(self):
        result=summarize([Sample(1,200),Sample(5,None)],1,offered=3)
        self.assertEqual(result["errorPct"],50)
        self.assertEqual(result["unfinished"],1)

    def test_invalid_percentile(self):
        for p in (0,1.1,float("nan"),True):
            with self.subTest(p=p), self.assertRaises(ValueError):
                percentile([1],p)

    def test_invalid_duration(self):
        for value in (-1,float("inf"),float("nan"),True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                Sample(value,200)

    def test_invalid_status(self):
        for status in (99,600,"200",True):
            with self.subTest(status=status), self.assertRaises(ValueError):
                Sample(1,status)

    def test_invalid_window(self):
        for duration in (0,-1,float("nan")):
            with self.subTest(duration=duration), self.assertRaises(ValueError):
                summarize([],duration)

    def test_invalid_offered(self):
        with self.assertRaises(ValueError):
            summarize([Sample(1,200)],1,offered=0)

    def test_bounded_trial(self):
        result=trial(workers=4,requests=20,service_ms=1,fail_every=5)
        self.assertEqual(result["completed"],20)
        self.assertEqual(result["successful"],16)
        self.assertEqual(result["failed"],4)
        self.assertLessEqual(result["peakInFlight"],4)
        self.assertGreater(result["observationSeconds"],0)

    def test_trial_no_failure(self):
        result=trial(1,5,0,0)
        self.assertEqual(result["successful"],5)
        self.assertEqual(result["peakInFlight"],1)

    def test_invalid_load_configuration(self):
        for params in ({"workers":17},{"requests":5001},{"service_ms":51},{"fail_every":-1}):
            with self.subTest(params=params), self.assertRaises(ValueError):
                trial(**params)

class TelemetryTests(unittest.TestCase):
    def fields(self):
        return dict(operation="getCustomer",correlation_id=new_correlation_id(),
                    duration_ms=142,outcome="SUCCESS",attempt=1)

    def test_log_fields(self):
        event=safe_event(**self.fields())
        self.assertEqual(set(event),{"operation","correlationId","durationMs","outcome","attempt"})

    def test_metric_labels_bounded(self):
        event=safe_event(**self.fields())
        self.assertEqual(metric_labels(event),{"operation":"getCustomer","outcome":"SUCCESS"})

    def test_customer_id_not_correlation(self):
        fields=self.fields(); fields["correlation_id"]="C1001"
        with self.assertRaises(ValueError):
            safe_event(**fields)

    def test_unapproved_dimension(self):
        for field,value in (("operation","/customers/C1001"),("outcome","token=secret")):
            args=self.fields();args[field]=value
            with self.subTest(field=field), self.assertRaises(ValueError):
                safe_event(**args)

    def test_no_raw_payload_argument(self):
        with self.assertRaises(TypeError):
            safe_event(**self.fields(),payload={"secret":"synthetic"})

    def test_invalid_attempt_and_duration(self):
        for field,value in (("attempt",4),("duration_ms",float("inf"))):
            args=self.fields();args[field]=value
            with self.subTest(field=field), self.assertRaises(ValueError):
                safe_event(**args)

if __name__ == "__main__":
    unittest.main()
