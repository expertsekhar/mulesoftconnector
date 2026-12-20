"""Integrated offline vertical using earlier local fixtures. No Mule/deployed service."""
from pathlib import Path
import sys
from contextlib import closing
import http.client
import time
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[2]
# Reuse the actual prior labs rather than copying their implementations.
for name in ("17-ai-agentic-mcp","16-rest-connect-xml-sdk","15-performance-monitoring","11-message-sources-events"):
    sys.path.insert(0,str(ROOT/name/"offline"))

from policy_lab import Identity, authorize, require_scope, validate_output
from tool_session import ToolSession, decode_message
from mock_rest_connect import EXPECTED
from event_lab import open_store, Change, PendingQueue, poll_once, effect_count
from telemetry import safe_event, new_correlation_id, metric_labels

class LocalStatusClient:
    """Read-only adapter to the Chapter 16 synthetic loopback fixture."""
    def __init__(self, base):
        parts=urlsplit(base)
        if (parts.scheme!="http" or parts.hostname!="127.0.0.1"
                or parts.netloc!=f"127.0.0.1:{parts.port}" or not parts.port
                or parts.path or parts.query or parts.fragment):
            raise ValueError("Expected local training service origin")
        self._port=parts.port

    def lookup(self,args,identity):
        cid,_=authorize(args,identity)
        # Validate tenant/object access before using the synthetic service identity.
        conn=http.client.HTTPConnection("127.0.0.1",self._port,timeout=2)
        try:
            conn.request("GET",f"/api/v1/customers/{cid}",headers={"Authorization":EXPECTED.decode("ascii")})
            response=conn.getresponse()
            if response.status!=200:
                raise LookupError("Customer unavailable")
            data=response.read(8193)
            if len(data)>8192:
                raise ValueError("Invalid service response")
            return validate_output(decode_message(data),cid)
        except (OSError,http.client.HTTPException,ValueError) as exc:
            raise RuntimeError("Service unavailable") from None
        finally:
            conn.close()

    def lookup_with_telemetry(self,args,identity):
        start=time.perf_counter()
        output=self.lookup(args,identity)
        event=safe_event(operation="getCustomer",correlation_id=new_correlation_id(),
                         duration_ms=(time.perf_counter()-start)*1000,outcome="SUCCESS",attempt=1)
        return output,event,metric_labels(event)

    def tool_session(self,identity,budget=5):
        return ToolSession(identity,self.lookup,budget)

# Synthetic ordered per-tenant feed. Separate from the two-record API and not a live change stream.
FEED={
    "tenant-a":((1,"C1001","ACTIVE"),(2,"C1001","INACTIVE"),(3,"C1001","ACTIVE")),
    "tenant-b":((1,"C1002","INACTIVE"),(2,"C1002","ACTIVE")),
}

def open_capstone_store(path):
    db=open_store(path)
    try:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS reconcile_checkpoint(
              tenant TEXT PRIMARY KEY, sequence INTEGER NOT NULL CHECK(sequence>=0));
            CREATE TABLE IF NOT EXISTS reconcile_customer(
              tenant TEXT NOT NULL, customer_id TEXT NOT NULL, status TEXT NOT NULL,
              PRIMARY KEY(tenant,customer_id));
        """)
        return db
    except BaseException:
        db.close()
        raise

def checkpoint(db,identity):
    require_scope(identity,"customer:reconcile")
    row=db.execute("SELECT sequence FROM reconcile_checkpoint WHERE tenant=?",(identity.tenant,)).fetchone()
    return row[0] if row else 0

def fetch_page(identity,after,limit):
    require_scope(identity,"customer:reconcile")
    require_scope(identity,"customer:read")
    if type(after) is not int or after<0 or type(limit) is not int or not 1<=limit<=100:
        raise ValueError("Invalid reconciliation cursor/limit")
    return [row for row in FEED[identity.tenant] if row[0]>after][:limit]

def apply_page(db,identity,rows,fail_before_commit=False):
    """Commit effects and scoped checkpoint in one SQLite transaction."""
    require_scope(identity,"customer:reconcile")
    require_scope(identity,"customer:read")
    if not isinstance(rows,list) or len(rows)>100:
        raise ValueError("Invalid reconciliation page")
    if db.in_transaction:
        raise RuntimeError("Expected independent transaction")
    with db:
        db.execute("BEGIN IMMEDIATE")
        seq=checkpoint(db,identity)
        for row in rows:
            if not isinstance(row,(tuple,list)) or len(row)!=3:
                raise ValueError("Invalid reconciliation record")
            next_seq,cid,status=row
            if type(next_seq) is not int or next_seq!=seq+1:
                raise ValueError("Non-contiguous reconciliation page")
            authorize({"customerId":cid},identity)
            validate_output({"customerId":cid,"status":status},cid)
            db.execute("""INSERT INTO reconcile_customer VALUES (?,?,?)
                       ON CONFLICT(tenant,customer_id) DO UPDATE SET status=excluded.status""",
                       (identity.tenant,cid,status))
            seq=next_seq
        if rows:
            db.execute("""INSERT INTO reconcile_checkpoint VALUES (?,?)
                          ON CONFLICT(tenant) DO UPDATE SET sequence=excluded.sequence""",
                       (identity.tenant,seq))
        if fail_before_commit:
            raise RuntimeError("Synthetic reconciliation failure")
        return seq

def reconcile_once(db,identity,limit=2,fail_before_commit=False):
    return apply_page(db,identity,fetch_page(identity,checkpoint(db,identity),limit),fail_before_commit)

def poll_events(db,identity,queue,**kwargs):
    require_scope(identity,"customer:events")
    # Trusted identity, no tenant override from caller/tool arguments.
    return poll_once(db,queue,identity.tenant,**kwargs)

if __name__=="__main__":
    from tempfile import TemporaryDirectory
    from threading import Thread
    from mock_rest_connect import make_server
    reader=Identity("tenant-a",frozenset({"customer:read","customer:reconcile","customer:events"}))
    with make_server() as server, TemporaryDirectory() as folder:
        worker=Thread(target=server.serve_forever,daemon=True)
        worker.start()
        try:
            client=LocalStatusClient(f"http://127.0.0.1:{server.server_port}")
            output,event,labels=client.lookup_with_telemetry({"customerId":"C1001"},reader)
            assert output=={"customerId":"C1001","status":"ACTIVE"}
            path=Path(folder)/"capstone.db"
            queue=PendingQueue([Change("tenant-a","E101")])
            with closing(open_capstone_store(path)) as db:
                assert reconcile_once(db,reader)==2
                try:
                    poll_events(db,reader,queue,fail_after_commit=True)
                except RuntimeError:
                    pass
            with closing(open_capstone_store(path)) as db:
                assert reconcile_once(db,reader)==3
                assert poll_events(db,reader,queue)==1
                assert effect_count(db,"tenant-a")==1
            print("PASS: local authorized lookup, checkpoint resume and duplicate-safe event replay")
        finally:
            server.shutdown()
            worker.join(timeout=5)
