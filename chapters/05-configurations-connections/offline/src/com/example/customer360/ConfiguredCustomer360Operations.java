package com.example.customer360;

import java.util.List;
import java.util.Objects;

/** Offline equivalent of Chapter 5 configuration and injected connection. */
public final class ConfiguredCustomer360Operations {
    private final Customer360Connection client;
    private final boolean includeInactive;

    public ConfiguredCustomer360Operations(Customer360Connection client, boolean includeInactive) {
        this.client = Objects.requireNonNull(client, "connection");
        this.includeInactive = includeInactive;
    }

    public Customer getCustomer(String customerId) {
        return client.getCustomer(customerId);
    }

    public List<Customer> listCustomers() {
        return client.listCustomers().stream()
                .filter(c -> includeInactive || "ACTIVE".equals(c.getStatus()))
                .toList();
    }
}
