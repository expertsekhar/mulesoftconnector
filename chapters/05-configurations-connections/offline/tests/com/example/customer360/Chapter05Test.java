package com.example.customer360;

import java.util.List;

public final class Chapter05Test {
    private static int passed;
    private static void check(boolean condition, String name) {
        if (!condition) throw new AssertionError(name);
        passed++;
        System.out.println("PASS ch05: " + name);
    }
    private static boolean rejects(Class<? extends RuntimeException> type, Runnable action) {
        try {
            action.run();
            return false;
        } catch (RuntimeException error) {
            return type.isInstance(error);
        }
    }
    public static void main(String[] args) {
        TrainingConnectionFactory factory = new TrainingConnectionFactory();
        Customer360Connection connection = factory.connect("training");
        check(factory.validate(connection), "open connection validates");
        check(!factory.validate(null), "null connection invalid");
        var activeOnly = new ConfiguredCustomer360Operations(connection, false);
        var all = new ConfiguredCustomer360Operations(connection, true);
        check(activeOnly.listCustomers().stream().map(Customer::getCustomerId).toList()
                .equals(List.of("C1001")), "inactive filtering");
        check(all.listCustomers().size() == 2, "include inactive");
        check("INACTIVE".equals(activeOnly.getCustomer("C1002").getStatus()),
                "list setting does not change direct lookup");
        check(rejects(IllegalArgumentException.class, () -> all.getCustomer("C9999")),
                "unknown ID business failure");
        check(factory.validate(connection), "business failure does not invalidate connection");
        check(rejects(IllegalArgumentException.class, () -> factory.connect("production")),
                "unsupported dataset denied");
        check(rejects(IllegalArgumentException.class, () -> factory.connect(null)),
                "missing dataset denied");
        factory.disconnect(connection);
        check(!factory.validate(connection), "closed connection invalid");
        check(rejects(IllegalStateException.class, () -> all.getCustomer("C1001")),
                "closed connection blocks lookup");
        check(rejects(IllegalStateException.class, all::listCustomers),
                "closed connection blocks list");
        factory.disconnect(connection);
        factory.disconnect(null);
        check(!connection.isOpen(), "disconnect idempotent and null-safe");
        var fresh = factory.connect("training");
        check(factory.validate(fresh) && !factory.validate(connection),
                "new connection does not reopen closed one");
        factory.disconnect(fresh);
        System.out.println("Chapter 5 checks passed: " + passed);
    }
}
