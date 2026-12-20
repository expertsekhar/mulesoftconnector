package com.example.customer360;
import java.util.HashSet;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.Set;

/** Per-traversal paging state. Not a Mule PagingProvider. Not thread-safe. */
public final class CursorTraversal implements AutoCloseable {
    @FunctionalInterface public interface Fetcher { CustomerPage fetch(String cursor, int pageSize); }
    private final Fetcher fetcher;
    private final Runnable releaseOwnedResource;
    private final int pageSize, requestLimit;
    private final Set<String> seen = new HashSet<>();
    private String cursor;
    private int requests;
    private boolean finished, closed, invalid;

    public CursorTraversal(Fetcher fetcher, int pageSize, int requestLimit, Runnable releaseOwnedResource) {
        if (pageSize < 1 || pageSize > 200 || requestLimit < 1 || requestLimit > 10_000)
            throw new IllegalArgumentException("Invalid page size or request budget");
        this.fetcher = Objects.requireNonNull(fetcher);
        this.releaseOwnedResource = Objects.requireNonNull(releaseOwnedResource);
        this.pageSize = pageSize;
        this.requestLimit = requestLimit;
    }

    public List<Customer> getPage() {
        if (closed || invalid) throw new IllegalStateException("Traversal unavailable");
        if (finished) return List.of();
        if (requests >= requestLimit) throw new IllegalStateException("Page request limit");
        requests++; // Failed fetches also consume request budget; cursor remains unchanged.
        CustomerPage page = fetcher.fetch(cursor, pageSize);
        if (page == null || page.items().size() > pageSize) return reject();
        String next = page.nextCursor();
        if (next != null && (next.isBlank() || next.length() > 4096
                || page.items().isEmpty() || seen.contains(next))) return reject();
        for (Customer row : page.items()) {
            if (row.getCustomerId() == null || row.getCustomerId().isBlank()
                    || row.getCustomerName() == null || row.getStatus() == null) return reject();
        }
        if (next != null) seen.add(next);
        cursor = next;
        finished = next == null;
        return page.items();
    }

    private List<Customer> reject() {
        invalid = true;
        throw new IllegalStateException("Invalid page response");
    }

    public Optional<Integer> getTotalResults() { return Optional.empty(); }
    public int requests() { return requests; }

    @Override public void close() {
        if (!closed) {
            closed = true;
            releaseOwnedResource.run(); // No SDK-owned connection is closed here.
        }
    }
}
