package com.example.customer360;

import java.util.List;
import java.util.Map;
import java.util.Set;

/** Java-only equivalent of the additive Chapter 6 contracts. */
public final class TypedCustomerOperations {
    private final ConfiguredCustomer360Operations client;
    public TypedCustomerOperations(Customer360Connection connection, boolean includeInactive) {
        this.client = new ConfiguredCustomer360Operations(connection, includeInactive);
    }
    public List<Customer> searchCustomers(CustomerSearchFilters filters) {
        if (filters == null) throw new IllegalArgumentException("Filters are required");
        String status = filters.getStatus();
        int limit = filters.getLimit();
        if (status == null || !Set.of("ANY", "ACTIVE", "INACTIVE").contains(status))
            throw new IllegalArgumentException("Invalid status");
        if (limit < 1 || limit > 100) throw new IllegalArgumentException("Invalid limit");
        return client.listCustomers().stream()
                .filter(c -> "ANY".equals(status) || status.equals(c.getStatus()))
                .limit(limit).toList();
    }
    public LookupResult getCustomerWithContext(String customerId) {
        return new LookupResult(client.getCustomer(customerId),
                new CustomerLookupAttributes(customerId, "training"));
    }
    public Map<String, Object> validateCustomerDraft(Map<String, Object> draft) {
        boolean valid = draft != null && nonBlankText(draft.get("customerId"))
                && nonBlankText(draft.get("customerName"));
        return Map.of("valid", valid, "reason", valid ? "OK" : "Missing required text");
    }
    private boolean nonBlankText(Object value) {
        return value instanceof String text && !text.isBlank();
    }
}
