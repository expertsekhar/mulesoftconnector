package com.example.customer360;
import java.util.*;

public final class Chapter08Test {
    private static int passed;
    private static void check(boolean value, String name) {
        if (!value) throw new AssertionError(name);
        passed++;
        System.out.println("PASS ch08: " + name);
    }
    private static boolean rejects(Runnable action) {
        try { action.run(); return false; }
        catch (IllegalArgumentException expected) { return true; }
    }
    private static void expectKind(Runnable call, OfflineFailure.Kind kind) {
        try { call.run(); throw new AssertionError("expected " + kind); }
        catch (OfflineFailure ex) { check(ex.kind() == kind && ex.getMessage().equals(kind.name()), "mapped " + kind); }
    }
    public static void main(String[] args) throws Exception {

        var client = new Customer360Connection();
        var ops = new ErrorAwareOperations(client, true);
        check("C1001".equals(ops.getCustomer("C1001").getCustomerId()), "normal lookup");
        expectKind(() -> ops.getCustomer(" "), OfflineFailure.Kind.INVALID_PARAMETER);
        expectKind(() -> ops.getCustomer(null), OfflineFailure.Kind.INVALID_PARAMETER);
        expectKind(() -> ops.getCustomer("C9999"), OfflineFailure.Kind.NOT_FOUND);
        expectKind(() -> ops.getCustomerWithContext("C9999"), OfflineFailure.Kind.NOT_FOUND);
        expectKind(() -> ops.getCustomerProjection("FULL","C9999"), OfflineFailure.Kind.NOT_FOUND);
        expectKind(() -> ops.getCustomerProjection("INVALID","C1001"), OfflineFailure.Kind.INVALID_PARAMETER);
        var f = new CustomerSearchFilters(); f.setLimit(101);
        expectKind(() -> ops.searchCustomers(f), OfflineFailure.Kind.INVALID_PARAMETER);
        check(client.isOpen(), "business failures do not close connection");
        client.close();
        try { ops.getCustomer("C1001"); throw new AssertionError("closed connection accepted"); }
        catch (IllegalStateException expected) { check(true, "unexpected state not remapped"); }
        int[] statuses = {400,401,403,404,429,500,503,418};
        OfflineFailure.Kind[] kinds = {OfflineFailure.Kind.INVALID_PARAMETER, OfflineFailure.Kind.AUTHENTICATION,
            OfflineFailure.Kind.AUTHORIZATION, OfflineFailure.Kind.NOT_FOUND, OfflineFailure.Kind.RATE_LIMIT,
            OfflineFailure.Kind.SERVICE_ERROR, OfflineFailure.Kind.SERVICE_ERROR, OfflineFailure.Kind.UNEXPECTED_HTTP};
        for (int i=0;i<statuses.length;i++)
            check(OfflineFailure.fromHttpStatus(statuses[i]).kind() == kinds[i], "HTTP classification " + statuses[i]);
        check(!OfflineFailure.fromHttpStatus(429).retryable(), "rate limit not blindly retried");
        check(!OfflineFailure.fromHttpStatus(500).retryable(), "unclassified 500 not blindly retried");
        check(OfflineFailure.fromHttpStatus(503).retryable(), "503 retry eligible");
        check(rejects(() -> OfflineFailure.fromHttpStatus(200)), "success not classified");
        long[] time = {0};
        List<Long> delays = new ArrayList<>();
        int[] calls = {0};
        var retry = new BoundedReadRetry(() -> time[0], millis -> { delays.add(millis); time[0]+=millis; }, () -> 10);
        String value = retry.read(true, 7000, timeout -> {
            check(timeout == 2000, "per attempt timeout");
            if (++calls[0] < 3) throw OfflineFailure.fromHttpStatus(503);
            return "ok";
        });
        check(value.equals("ok") && calls[0] == 3, "two recoverable failures then success");
        check(delays.equals(List.of(260L,510L)), "bounded backoff plus jitter");
        calls[0]=0; delays.clear();
        try { retry.read(true,7000,t -> { calls[0]++; throw OfflineFailure.connectivity(); }); throw new AssertionError(); }
        catch (OfflineFailure expected) { check(calls[0]==3 && delays.size()==2, "hard attempt cap"); }
        calls[0]=0; delays.clear();
        try { retry.read(true,7000,t -> { calls[0]++; throw OfflineFailure.missing(); }); throw new AssertionError(); }
        catch (OfflineFailure expected) { check(calls[0]==1 && delays.isEmpty(), "no business failure retry"); }
        calls[0]=0;
        try { retry.read(false,7000,t -> { calls[0]++; return "write"; }); throw new AssertionError(); }
        catch (IllegalArgumentException expected) { check(calls[0]==0, "non-idempotent action never called"); }
        try { retry.read(true,200,t -> { check(t==200,"remaining budget caps timeout"); throw OfflineFailure.connectivity(); }); throw new AssertionError(); }
        catch (BoundedReadRetry.DeadlineExceeded expected) { check(true,"no backoff beyond deadline"); }
        try { retry.read(true,100,t -> { time[0]+=100; return "late"; }); throw new AssertionError(); }
        catch (BoundedReadRetry.DeadlineExceeded expected) { check(true,"late success rejected"); }
        var interrupted = new BoundedReadRetry(() -> 0,m -> { throw new InterruptedException(); }, () -> 0);
        try { interrupted.read(true,7000,t -> { throw OfflineFailure.connectivity(); }); throw new AssertionError(); }
        catch (InterruptedException expected) { check(true,"interruption propagates"); }
        try { retry.read(true,7000,t -> { throw new NullPointerException("defect"); }); throw new AssertionError(); }
        catch (NullPointerException expected) { check(true,"unexpected failure not retried"); }

        System.out.println("Chapter 8 checks passed: " + passed);
    }
}
