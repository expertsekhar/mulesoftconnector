package com.example.customer360;

import java.util.List;

public final class Chapter04Test {
    private static int passed;
    private static void check(boolean condition, String name) {
        if (!condition) throw new AssertionError(name);
        passed++;
        System.out.println("PASS ch04: " + name);
    }
    private static boolean rejects(Runnable action) {
        try {
            action.run();
            return false;
        } catch (IllegalArgumentException expected) {
            return true;
        }
    }
    public static void main(String[] args) {
        Customer360Operations operations = new Customer360Operations();
        Customer customer = operations.getCustomer("C1001");
        check("C1001".equals(customer.getCustomerId()), "lookup id");
        check("ABC Manufacturing".equals(customer.getCustomerName()), "lookup name");
        check("ACTIVE".equals(customer.getStatus()), "active status");
        check("INACTIVE".equals(operations.getCustomer("C1002").getStatus()), "inactive lookup");
        List<Customer> customers = operations.listCustomers();
        check(customers.size() == 2, "list size");
        check(customers.stream().map(Customer::getCustomerId).toList()
                .equals(List.of("C1001", "C1002")), "deterministic list order");
        customer.setStatus("CORRUPTED");
        check("ACTIVE".equals(operations.getCustomer("C1001").getStatus()), "fresh record isolates mutations");
        check(rejects(() -> operations.getCustomer("C9999")), "unknown ID rejected");
        check(rejects(() -> operations.getCustomer(" ")), "blank ID rejected");
        check(rejects(() -> operations.getCustomer(null)), "null ID rejected");
        System.out.println("Chapter 4 checks passed: " + passed);
    }
}
