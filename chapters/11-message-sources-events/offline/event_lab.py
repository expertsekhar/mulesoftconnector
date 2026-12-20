"""Transactional synthetic sink and pending queue demonstration. No Mule runtime."""
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
import sqlite3


@dataclass(frozen=True)
class Change:
    tenant: str
    event_id: str
    # Only a synthetic operation label; do not store real customer payloads.
    operation: str = "customer.updated"

    def __post_init__(self):
        for field in (self.tenant, self.event_id, self.operation):
            if not isinstance(field, str) or not field.strip() or len(field) > 128:
                raise ValueError("Invalid event identity or operation")


def open_store(path: Path):
    db = sqlite3.connect(path, timeout=3)
    try:
        db.executescript("""
          CREATE TABLE IF NOT EXISTS receipt(
            tenant TEXT NOT NULL, event_id TEXT NOT NULL, operation TEXT NOT NULL,
            PRIMARY KEY (tenant, event_id));
          CREATE TABLE IF NOT EXISTS effect(
            tenant TEXT PRIMARY KEY, count INTEGER NOT NULL CHECK(count >= 0));
        """)
        return db
    except BaseException:
        db.close()
        raise


def apply(db, change: Change, fail_before_commit=False):
    """Return True for a new committed effect, False for a matching replay."""
    if db.in_transaction:
        raise RuntimeError("Expected an independent transaction")
    with db:
        # Serialize receipt decisions across independent SQLite writers.
        db.execute("BEGIN IMMEDIATE")
        prior = db.execute(
            "SELECT operation FROM receipt WHERE tenant=? AND event_id=?",
            (change.tenant, change.event_id)).fetchone()
        if prior is not None:
            if prior[0] != change.operation:
                raise ValueError("Event identity conflict")
            return False
        db.execute("INSERT INTO receipt VALUES (?,?,?)",
                   (change.tenant, change.event_id, change.operation))
        db.execute("""INSERT INTO effect VALUES (?,1)
                      ON CONFLICT(tenant) DO UPDATE SET count=count+1""", (change.tenant,))
        if fail_before_commit:
            raise RuntimeError("Synthetic failure before commit")
        return True


def effect_count(db, tenant):
    row = db.execute("SELECT count FROM effect WHERE tenant=?", (tenant,)).fetchone()
    return row[0] if row else 0


class PendingQueue:
    """In-memory upstream stub, not a durable remote queue."""
    def __init__(self, changes):
        self._pending = {}
        for change in changes:
            key = (change.tenant, change.event_id)
            if key in self._pending and self._pending[key] != change:
                raise ValueError("Conflicting pending event")
            self._pending[key] = change

    def fetch(self, tenant, limit):
        if not 1 <= limit <= 100:
            raise ValueError("Batch limit must be 1..100")
        from itertools import islice
        return list(islice((c for c in self._pending.values() if c.tenant == tenant), limit))

    def ack(self, change):
        key = (change.tenant, change.event_id)
        if self._pending.get(key) != change:
            raise ValueError("Acknowledgement identity mismatch")
        del self._pending[key]


def poll_once(db, queue, tenant, limit=100, stopping=lambda: False,
              fail_before_commit=False, fail_after_commit=False):
    """Synchronous demo: acknowledge only after apply() commits or proves replay."""
    if stopping():
        return 0
    processed = 0
    for change in queue.fetch(tenant, limit):
        if stopping():
            break
        apply(db, change, fail_before_commit)
        if fail_after_commit:
            raise RuntimeError("Synthetic failure before acknowledgement")
        queue.ack(change)
        processed += 1
    return processed


if __name__ == "__main__":
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as folder:
        with closing(open_store(Path(folder) / "events.db")) as db:
            queue = PendingQueue([Change("tenantA", "E101")])
            try:
                poll_once(db, queue, "tenantA", fail_after_commit=True)
            except RuntimeError:
                pass
        with closing(open_store(Path(folder) / "events.db")) as db:
            assert poll_once(db, queue, "tenantA") == 1
            assert effect_count(db, "tenantA") == 1
            assert queue.fetch("tenantA", 100) == []
    print("PASS: post-commit replay produced exactly one local effect")
