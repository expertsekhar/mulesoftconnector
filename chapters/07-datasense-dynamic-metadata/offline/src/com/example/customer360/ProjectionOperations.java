package com.example.customer360;
import java.util.Map;
import java.util.Objects;
public final class ProjectionOperations {
    private final Customer360Connection client;
    private final CustomerProjectionResolver metadata = new CustomerProjectionResolver();
    public ProjectionOperations(Customer360Connection client) {
        this.client = Objects.requireNonNull(client);
    }
    public Map<String, Object> getCustomerProjection(String projection, String customerId) {
        metadata.outputFields(projection);
        return metadata.project(projection, client.getCustomer(customerId));
    }
}
