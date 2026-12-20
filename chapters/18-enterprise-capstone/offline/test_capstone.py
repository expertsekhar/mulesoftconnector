from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from capstone import (Identity, LocalStatusClient, open_capstone_store, checkpoint,
    reconcile_once, apply_page, fetch_page, poll_events, Change, PendingQueue, effect_count)
from mock_rest_connect import make_server
from tool_session import PROTOCOL

A=Identity("tenant-a",frozenset({"customer:read","customer:reconcile","customer:events"}))
B=Identity("tenant-b",frozenset({"customer:read","customer:reconcile","customer:events"}))
READ=Identity("tenant-a",frozenset({"customer:read"}))
NONE=Identity("tenant-a",frozenset())

class CapstoneTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=make_server()
        cls.thread=Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.client=LocalStatusClient(f"http://127.0.0.1:{cls.server.server_port}")
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)
    def setUp(self):
        self.folder=TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path=Path(self.folder.name)/"capstone.db"
        self.db=open_capstone_store(self.path)
        self.addCleanup(self.db.close)
    def test_lookup_and_telemetry(self):
        result,event,labels=self.client.lookup_with_telemetry({"customerId":"C1001"},A)
        self.assertEqual(result,{"customerId":"C1001","status":"ACTIVE"})
        self.assertEqual(labels,{"operation":"getCustomer","outcome":"SUCCESS"})
        self.assertNotIn("C1001",str(event))
    def test_tenant_b(self):
        self.assertEqual(self.client.lookup({"customerId":"C1002"},B)["status"],"INACTIVE")
    def test_cross_tenant(self):
        with self.assertRaises(LookupError):self.client.lookup({"customerId":"C1002"},A)
    def test_missing_scope(self):
        with self.assertRaises(PermissionError):self.client.lookup({"customerId":"C1001"},NONE)
    def test_unapproved_origin(self):
        for base in ("http://example.com:80","http://127.0.0.1:8091/path","http://user@127.0.0.1:8091","https://127.0.0.1:8091"):
            with self.subTest(base=base),self.assertRaises(ValueError):LocalStatusClient(base)
    def test_mcp_to_loopback_api(self):
        s=self.client.tool_session(A)
        s.handle({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":PROTOCOL,"capabilities":{},"clientInfo":{"name":"lab","version":"1"}}})
        s.handle({"jsonrpc":"2.0","method":"notifications/initialized"})
        data=s.handle({"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"get-customer-status","arguments":{"customerId":"C1001"}}})
        self.assertEqual(data["result"]["structuredContent"],{"customerId":"C1001","status":"ACTIVE"})
    def test_reconcile_checkpoint_restart(self):
        self.assertEqual(reconcile_once(self.db,A,2),2)
        with closing(open_capstone_store(self.path)) as restarted:
            self.assertEqual(checkpoint(restarted,A),2)
            self.assertEqual(reconcile_once(restarted,A,2),3)
            self.assertEqual(reconcile_once(restarted,A,2),3)
            self.assertEqual(restarted.execute("SELECT status FROM reconcile_customer WHERE tenant='tenant-a'").fetchone(),("ACTIVE",))
    def test_reconcile_rollback(self):
        with self.assertRaises(RuntimeError):reconcile_once(self.db,A,2,True)
        self.assertEqual(checkpoint(self.db,A),0)
        self.assertEqual(self.db.execute("SELECT count(*) FROM reconcile_customer").fetchone(),(0,))
        self.assertEqual(reconcile_once(self.db,A,2),2)
    def test_no_gap(self):
        with self.assertRaises(ValueError):apply_page(self.db,A,[(2,"C1001","ACTIVE")])
        self.assertEqual(checkpoint(self.db,A),0)
    def test_stale_page(self):
        reconcile_once(self.db,A,1)
        with self.assertRaises(ValueError):apply_page(self.db,A,[(1,"C1001","ACTIVE")])
    def test_cross_tenant_page(self):
        with self.assertRaises(LookupError):apply_page(self.db,A,[(1,"C1002","INACTIVE")])
        self.assertEqual(checkpoint(self.db,A),0)
    def test_tenant_checkpoints_are_separate(self):
        reconcile_once(self.db,A,2);reconcile_once(self.db,B,1)
        self.assertEqual((checkpoint(self.db,A),checkpoint(self.db,B)),(2,1))
    def test_read_scope_cannot_reconcile(self):
        with self.assertRaises(PermissionError):reconcile_once(self.db,READ)
    def test_bounded_page(self):
        self.assertEqual(len(fetch_page(A,0,1)),1)
        with self.assertRaises(ValueError):fetch_page(A,0,101)
    def test_duplicate_event_after_commit_and_restart(self):
        queue=PendingQueue([Change("tenant-a","E101")])
        with self.assertRaises(RuntimeError):poll_events(self.db,A,queue,fail_after_commit=True)
        with closing(open_capstone_store(self.path)) as restarted:
            self.assertEqual(poll_events(restarted,A,queue),1)
            self.assertEqual(effect_count(restarted,"tenant-a"),1)
            self.assertEqual(queue.fetch("tenant-a",10),[])
    def test_event_tenant_boundary(self):
        queue=PendingQueue([Change("tenant-a","E101"),Change("tenant-b","E101")])
        self.assertEqual(poll_events(self.db,A,queue),1)
        self.assertEqual(effect_count(self.db,"tenant-b"),0)
        self.assertEqual(len(queue.fetch("tenant-b",100)),1)
    def test_event_requires_separate_scope(self):
        with self.assertRaises(PermissionError):poll_events(self.db,READ,PendingQueue([Change("tenant-a","E101")]))
