package com.example.customer360;

import java.util.Map;

/** Local metadata contract; Mule DataSense is not loaded. */
public final class CustomerProjectionResolver {
    public static final String CATEGORY = "CustomerProjection";
    public Map<String, String> keys() {
        return Map.of("SUMMARY", "Customer summary", "FULL", "Full customer");
    }
    public Map<String, Class<?>> outputFields(String key) {
        if ("SUMMARY".equals(key)) return Map.of("customerId", String.class,
                "customerName", String.class);
        if ("FULL".equals(key)) return Map.of("customerId", String.class,
                "customerName", String.class, "status", String.class);
        throw new IllegalArgumentException("Unknown customer projection");
    }
    public Map<String, Object> project(String key, Customer customer) {
        outputFields(key);
        if ("SUMMARY".equals(key)) return Map.of("customerId", customer.getCustomerId(),
                "customerName", customer.getCustomerName());
        return Map.of("customerId", customer.getCustomerId(),
                "customerName", customer.getCustomerName(), "status", customer.getStatus());
    }
    public boolean matches(String key, Map<String, Object> payload) {
        Map<String, Class<?>> fields = outputFields(key);
        return payload != null && fields.keySet().equals(payload.keySet())
                && fields.entrySet().stream().allMatch(e -> e.getValue().isInstance(payload.get(e.getKey())));
    }
}
