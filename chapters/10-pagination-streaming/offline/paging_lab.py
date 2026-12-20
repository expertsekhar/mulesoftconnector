"""Book section 10.7: tiny data collection exercise, not a streaming implementation."""
def collect(fetch, limit=100):
    cursor, result = None, []
    for _ in range(limit):
        items, nxt = fetch(cursor)
        if nxt is not None and (not items or nxt == cursor):
            raise ValueError("invalid page")
        result.extend(items)
        if nxt is None:
            return result
        cursor = nxt
    raise ValueError("page limit")

pages = {None: (["C1001", "C1002"], "p2"),
         "p2": (["C1003"], None)}
assert collect(pages.__getitem__) == [
    "C1001", "C1002", "C1003"]
assert collect(lambda c: ([], None)) == []

def rejects(fetch, limit=100):
    try:
        collect(fetch, limit)
    except ValueError:
        return
    raise AssertionError("expected failure")

rejects(lambda c: ([], "p2"))
rejects(lambda c: (["X"], "p2"))
rejects(lambda c: (["X"], "b" if c == "a" else "a"), 4)
print("PASS: 5 cursor-contract checks")
