package com.example.customer360;
import java.util.*;

public final class Chapter07Test {
    private static int passed;
    private static void check(boolean value, String name) {
        if (!value) throw new AssertionError(name);
        passed++;
        System.out.println("PASS ch07: " + name);
    }
    private static boolean rejects(Runnable action) {
        try { action.run(); return false; }
        catch (IllegalArgumentException expected) { return true; }
    }
    public static void main(String[] args) throws Exception {

        var resolver = new CustomerProjectionResolver();
        var ops = new ProjectionOperations(new Customer360Connection());
        check(resolver.keys().keySet().equals(Set.of("SUMMARY","FULL")), "stable metadata keys");
        check("CustomerProjection".equals(CustomerProjectionResolver.CATEGORY), "shared category");
        var summary = ops.getCustomerProjection("SUMMARY","C1001");
        var full = ops.getCustomerProjection("FULL","C1001");
        check(summary.equals(Map.of("customerId","C1001","customerName","ABC Manufacturing")), "summary payload");
        check(full.equals(Map.of("customerId","C1001","customerName","ABC Manufacturing","status","ACTIVE")), "full payload");
        check(resolver.matches("SUMMARY",summary), "summary matches metadata");
        check(resolver.matches("FULL",full), "full matches metadata");
        check(!resolver.matches("SUMMARY",full), "extra field rejected");
        check(!resolver.matches("FULL",summary), "missing field rejected");
        check(!resolver.matches("SUMMARY",Map.of("customerId",1001,"customerName","ABC")), "wrong field type rejected");
        check(!resolver.matches("SUMMARY",null), "null payload rejected");
        check(rejects(() -> resolver.outputFields("UNKNOWN")), "bad key rejected at resolution");
        check(rejects(() -> ops.getCustomerProjection("UNKNOWN","C1001")), "bad key rejected at runtime");
        check(rejects(() -> ops.getCustomerProjection(null,"C1001")), "null key rejected");
        check(rejects(() -> ops.getCustomerProjection("FULL","C9999")), "unknown customer rejected");
        check("INACTIVE".equals(ops.getCustomerProjection("FULL","C1002").get("status")), "second fixture projection");

        System.out.println("Chapter 7 checks passed: " + passed);
    }
}
