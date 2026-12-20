from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from event_lab import Change, PendingQueue, apply, effect_count, open_store, poll_once

class EventTests(unittest.TestCase):
    def setUp(self):
        self.folder = TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / "events.db"
        self.db = open_store(self.path)
        self.addCleanup(self.db.close)
        self.change = Change("tenantA", "E101")

    def test_commit(self):
        self.assertTrue(apply(self.db, self.change))
        self.assertEqual(effect_count(self.db, "tenantA"), 1)

    def test_duplicate(self):
        apply(self.db, self.change)
        self.assertFalse(apply(self.db, self.change))
        self.assertEqual(effect_count(self.db, "tenantA"), 1)

    def test_rollback_and_retry(self):
        with self.assertRaises(RuntimeError):
            apply(self.db, self.change, True)
        self.assertEqual(effect_count(self.db, "tenantA"), 0)
        self.assertEqual(self.db.execute("SELECT count(*) FROM receipt").fetchone(), (0,))
        self.assertTrue(apply(self.db, self.change))

    def test_restart(self):
        apply(self.db, self.change)
        with closing(open_store(self.path)) as restarted:
            self.assertFalse(apply(restarted, self.change))
            self.assertEqual(effect_count(restarted, "tenantA"), 1)

    def test_scope(self):
        apply(self.db, self.change)
        self.assertTrue(apply(self.db, Change("tenantB", "E101")))
        self.assertEqual(effect_count(self.db, "tenantA"), 1)
        self.assertEqual(effect_count(self.db, "tenantB"), 1)

    def test_conflict(self):
        apply(self.db, self.change)
        with self.assertRaises(ValueError):
            apply(self.db, Change("tenantA", "E101", "customer.deleted"))
        self.assertEqual(effect_count(self.db, "tenantA"), 1)

    def test_failure_before_commit(self):
        queue = PendingQueue([self.change])
        with self.assertRaises(RuntimeError):
            poll_once(self.db, queue, "tenantA", fail_before_commit=True)
        self.assertEqual(queue.fetch("tenantA", 100), [self.change])
        self.assertEqual(effect_count(self.db, "tenantA"), 0)

    def test_failure_before_ack_and_restart(self):
        queue = PendingQueue([self.change])
        with self.assertRaises(RuntimeError):
            poll_once(self.db, queue, "tenantA", fail_after_commit=True)
        self.assertEqual(queue.fetch("tenantA", 100), [self.change])
        with closing(open_store(self.path)) as restarted:
            self.assertEqual(poll_once(restarted, queue, "tenantA"), 1)
            self.assertEqual(effect_count(restarted, "tenantA"), 1)
        self.assertEqual(queue.fetch("tenantA", 100), [])

    def test_success(self):
        queue = PendingQueue([self.change])
        self.assertEqual(poll_once(self.db, queue, "tenantA"), 1)
        self.assertEqual(queue.fetch("tenantA", 100), [])
        self.assertEqual(effect_count(self.db, "tenantA"), 1)

    def test_bounded_batch_and_tenant(self):
        second = Change("tenantA", "E102")
        other = Change("tenantB", "E101")
        queue = PendingQueue([self.change, second, other])
        self.assertEqual(poll_once(self.db, queue, "tenantA", limit=1), 1)
        self.assertEqual(queue.fetch("tenantA", 100), [second])
        self.assertEqual(queue.fetch("tenantB", 100), [other])

    def test_stop_before_fetch(self):
        queue = PendingQueue([self.change])
        self.assertEqual(poll_once(self.db, queue, "tenantA", stopping=lambda: True), 0)
        self.assertEqual(queue.fetch("tenantA", 100), [self.change])

    def test_stop_mid_batch(self):
        second = Change("tenantA", "E102")
        queue = PendingQueue([self.change, second])
        decisions = iter([False, False, True])
        self.assertEqual(poll_once(self.db, queue, "tenantA", stopping=lambda: next(decisions)), 1)
        self.assertEqual(queue.fetch("tenantA", 100), [second])

    def test_bad_ack(self):
        queue = PendingQueue([self.change])
        with self.assertRaises(ValueError):
            queue.ack(Change("tenantB", "E101"))
        self.assertEqual(queue.fetch("tenantA", 100), [self.change])

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            Change("", "E101")
        with self.assertRaises(ValueError):
            PendingQueue([self.change]).fetch("tenantA", 101)

    def test_concurrent_receipts(self):
        def deliver(_):
            with closing(open_store(self.path)) as db:
                return apply(db, self.change)
        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(deliver, range(2)))
        self.assertEqual(sorted(outcomes), [False, True])
        self.assertEqual(effect_count(self.db, "tenantA"), 1)

    def test_nested_transaction_rejected(self):
        self.db.execute("BEGIN")
        try:
            with self.assertRaises(RuntimeError):
                apply(self.db, self.change)
        finally:
            self.db.rollback()

if __name__ == "__main__":
    unittest.main()
