package com.example.customer360;
import java.util.ArrayList;
import java.util.List;

/** Independent 3-record example from section 10.7. Synthetic cursor encoding. */
public final class TrainingPageService implements CursorTraversal.Fetcher {
    private final CustomerRepository repository = new CustomerRepository();
    @Override public CustomerPage fetch(String cursor, int pageSize) {
        if (pageSize < 1 || pageSize > 200) throw new IllegalArgumentException("Invalid page size");
        int start = cursor == null ? 0 : switch(cursor) {
            case "fixture-p2" -> 1;
            case "fixture-p3" -> 2;
            default -> throw new IllegalArgumentException("Unknown cursor");
        };
        List<Customer> rows = new ArrayList<>(repository.list());
        rows.add(new Customer("C1003","Gamma Services","ACTIVE"));
        int end = Math.min(start + pageSize, rows.size());
        return new CustomerPage(rows.subList(start,end),
                end == rows.size() ? null : end == 1 ? "fixture-p2" : "fixture-p3");
    }
}
