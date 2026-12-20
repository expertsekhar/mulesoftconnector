package com.example.customer360;

import java.util.List;
import java.util.Map;
import java.util.Objects;

public final class ErrorAwareOperations {
    private final Customer360Connection client;
    private final TypedCustomerOperations typed;
    private final ProjectionOperations projection;
    public ErrorAwareOperations(Customer360Connection client, boolean includeInactive) {
        this.client = Objects.requireNonNull(client);
        this.typed = new TypedCustomerOperations(client, includeInactive);
        this.projection = new ProjectionOperations(client);
    }
    private <T> T lookup(java.util.function.Supplier<T> call) {
        try { return call.get(); }
        catch (InvalidCustomerIdException ex) { throw OfflineFailure.invalid(); }
        catch (CustomerNotFoundException ex) { throw OfflineFailure.missing(); }
    }
    public Customer getCustomer(String id) {
        return lookup(() -> client.getCustomer(id));
    }
    public LookupResult getCustomerWithContext(String id) {
        return lookup(() -> typed.getCustomerWithContext(id));
    }
    public Map<String, Object> getCustomerProjection(String key, String id) {
        if (!"SUMMARY".equals(key) && !"FULL".equals(key)) throw OfflineFailure.invalid();
        return lookup(() -> projection.getCustomerProjection(key, id));
    }
    public List<Customer> searchCustomers(CustomerSearchFilters filters) {
        // Validate only the contract inputs; unexpected internal exceptions remain visible.
        if (filters == null || filters.getStatus() == null ||
                !java.util.Set.of("ANY", "ACTIVE", "INACTIVE").contains(filters.getStatus())
                || filters.getLimit() < 1 || filters.getLimit() > 100)
            throw OfflineFailure.invalid();
        return typed.searchCustomers(filters);
    }
}
