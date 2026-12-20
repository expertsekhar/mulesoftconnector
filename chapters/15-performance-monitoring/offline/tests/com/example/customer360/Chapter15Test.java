package com.example.customer360;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicInteger;

public final class Chapter15Test {
    private static int passed;
    private static void check(boolean ok, String desc) {
        if (!ok) throw new AssertionError(desc);
        passed++; System.out.println("PASS ch15: " + desc);
    }
    private static boolean failed(CompletableFuture<Customer> future, Class<? extends Throwable> type) {
        try { future.join(); return false; }
        catch (CompletionException ex) { return type.isInstance(ex.getCause()); }
    }
    public static void main(String[] args) {
        var repo = new CustomerRepository();
        var pending = new CompletableFuture<Customer>();
        var calls = new AtomicInteger();
        var lookup = new BoundedAsyncLookup(id -> { calls.incrementAndGet(); return pending; }, 1);
        var first = lookup.fetch("C1001");
        var callbackCount = new AtomicInteger();
        first.whenComplete((value, error) -> callbackCount.incrementAndGet());
        check(!first.isDone() && lookup.available()==0,"asynchronous pending consumes permit");
        check(failed(lookup.fetch("C1002"), RejectedExecutionException.class),"capacity rejected without blocking");
        check(calls.get()==1,"rejected request not sent downstream");
        pending.complete(repo.find("C1001"));
        check(first.join().getCustomerId().equals("C1001"),"success delivered");
        check(callbackCount.get()==1 && lookup.available()==1,"callback and permit completed once");
        check(!pending.complete(repo.find("C1002")) && callbackCount.get()==1 && lookup.available()==1,"second completion ignored");
        check(failed(lookup.fetch(" "), OfflineFailure.class) && calls.get()==1,"blank id rejected before transport");

        var exceptional = new CompletableFuture<Customer>();
        var failedLookup = new BoundedAsyncLookup(id -> exceptional, 1);
        var failedResult = failedLookup.fetch("C1001");
        exceptional.completeExceptionally(OfflineFailure.missing());
        check(failed(failedResult, OfflineFailure.class) && failedLookup.available()==1,"async failure releases permit");

        var sync = new BoundedAsyncLookup(id -> { throw new IllegalStateException("synthetic fault"); }, 1);
        check(failed(sync.fetch("C1001"), IllegalStateException.class) && sync.available()==1,"sync setup failure releases permit");
        var nullStage = new BoundedAsyncLookup(id -> null, 1);
        check(failed(nullStage.fetch("C1001"), NullPointerException.class) && nullStage.available()==1,"null stage releases permit");
        var nullResult = new BoundedAsyncLookup(id -> CompletableFuture.completedFuture(null),1);
        check(failed(nullResult.fetch("C1001"),IllegalStateException.class) && nullResult.available()==1,"null result rejected");

        var cancellation = new CompletableFuture<Customer>();
        var cancelLookup = new BoundedAsyncLookup(id -> cancellation, 1);
        var cancelled = cancelLookup.fetch("C1001");
        check(cancelled.cancel(false) && cancelLookup.available()==0,"caller cancellation does not release active I/O");
        check(failed(cancelLookup.fetch("C1002"),RejectedExecutionException.class),"no admission while cancelled transport pending");
        cancellation.complete(repo.find("C1001"));
        check(cancelled.isCancelled() && cancelLookup.available()==1,"late completion releases permit without overriding cancellation");

        var complete = new BoundedAsyncLookup(id -> CompletableFuture.completedFuture(repo.find(id)),2);
        check(complete.fetch("C1001").join().getCustomerId().equals("C1001") && complete.available()==2,"already-completed stage handled");
        try { new BoundedAsyncLookup(id -> pending,0); throw new AssertionError(); }
        catch (IllegalArgumentException expected) { check(true,"invalid concurrency limit rejected"); }
        System.out.println("Chapter 15 checks passed: " + passed);
    }
}
