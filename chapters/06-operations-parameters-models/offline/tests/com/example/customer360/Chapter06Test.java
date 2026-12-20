package com.example.customer360;
import java.util.*;
import java.io.*;
public final class Chapter06Test {
    private static int passed;
    private static void check(boolean value, String name) {
        if (!value) throw new AssertionError(name);
        passed++;
        System.out.println("PASS ch06: " + name);
    }
    private static boolean rejects(Runnable action) {
        try { action.run(); return false; }
        catch (IllegalArgumentException expected) { return true; }
    }
    public static void main(String[] args) throws Exception {

        var connection = new Customer360Connection();
        var all = new TypedCustomerOperations(connection, true);
        var active = new TypedCustomerOperations(connection, false);
        var f = new CustomerSearchFilters();
        check("ANY".equals(f.getStatus()) && f.getLimit() == 50, "default filters");
        check(all.searchCustomers(f).size() == 2, "all customers");
        check(active.searchCustomers(f).size() == 1, "config filters inactive");
        f.setStatus("INACTIVE");
        check("C1002".equals(all.searchCustomers(f).get(0).getCustomerId()), "status filter");
        check(active.searchCustomers(f).isEmpty(), "config takes precedence");
        f.setStatus("ANY"); f.setLimit(1);
        check("C1001".equals(all.searchCustomers(f).get(0).getCustomerId()), "limit and stable order");
        f.setLimit(100);
        check(all.searchCustomers(f).size() == 2, "upper limit valid");
        f.setLimit(0);
        check(rejects(() -> all.searchCustomers(f)), "zero rejected");
        f.setLimit(101);
        check(rejects(() -> all.searchCustomers(f)), "101 rejected");
        f.setLimit(50); f.setStatus("UNKNOWN");
        check(rejects(() -> all.searchCustomers(f)), "unknown status rejected");
        f.setStatus(null);
        check(rejects(() -> all.searchCustomers(f)), "null status rejected");
        check(rejects(() -> all.searchCustomers(null)), "null filters rejected");
        var result = all.getCustomerWithContext("C1001");
        check("C1001".equals(result.output().getCustomerId()), "typed payload");
        check("C1001".equals(result.attributes().getRequestedId()) &&
              "training".equals(result.attributes().getSource()), "typed attributes");
        check(result.output() instanceof java.io.Serializable &&
              result.attributes() instanceof java.io.Serializable, "serializable models");
        var bytes = new ByteArrayOutputStream();
        try (var out = new ObjectOutputStream(bytes)) { out.writeObject(result.output()); out.writeObject(result.attributes()); }
        try (var in = new ObjectInputStream(new ByteArrayInputStream(bytes.toByteArray()))) {
            check(((Customer)in.readObject()).getCustomerName().equals("ABC Manufacturing"), "customer serialization roundtrip");
            check(((CustomerLookupAttributes)in.readObject()).getRequestedId().equals("C1001"), "attributes serialization roundtrip");
        }
        check(Boolean.TRUE.equals(all.validateCustomerDraft(Map.of("customerId","NEW","customerName","Example")).get("valid")), "valid draft");
        check(Boolean.FALSE.equals(all.validateCustomerDraft(Map.of("customerId","NEW")).get("valid")), "missing name");
        check(Boolean.FALSE.equals(all.validateCustomerDraft(Map.of("customerId",123,"customerName","Example")).get("valid")), "numeric id rejected");
        check(Boolean.FALSE.equals(all.validateCustomerDraft(Map.of("customerId","NEW","customerName"," ")).get("valid")), "blank name rejected");
        check(Boolean.FALSE.equals(all.validateCustomerDraft(null).get("valid")), "null draft rejected");
        check("Missing required text".equals(all.validateCustomerDraft(Map.of()).get("reason")), "safe reason");

        System.out.println("Chapter 6 checks passed: " + passed);
    }
}
