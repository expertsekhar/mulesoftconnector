package com.example.customer360;

import java.util.Objects;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * Dependency-free capacity and CompletionStage lifecycle lab, not Mule SDK.
 * Inject an actually asynchronous transport in real integration.
 */
public final class BoundedAsyncLookup {
    @FunctionalInterface public interface Transport { CompletionStage<Customer> fetch(String id); }
    private final Transport transport;
    private final Semaphore permits;

    public BoundedAsyncLookup(Transport transport, int limit) {
        if (limit < 1 || limit > 1000) throw new IllegalArgumentException("Invalid concurrency limit");
        this.transport = Objects.requireNonNull(transport);
        permits = new Semaphore(limit);
    }
    public int available() { return permits.availablePermits(); }

    public CompletableFuture<Customer> fetch(String id) {
        if (id == null || id.isBlank()) return CompletableFuture.failedFuture(OfflineFailure.invalid());
        if (!permits.tryAcquire()) return CompletableFuture.failedFuture(new RejectedExecutionException("Lookup capacity exhausted"));
        CompletableFuture<Customer> result = new CompletableFuture<>();
        AtomicBoolean completed = new AtomicBoolean();
        try {
            CompletionStage<Customer> pending = Objects.requireNonNull(transport.fetch(id), "No transport stage");
            pending.whenComplete((customer, error) -> finish(result, completed, customer, error));
        } catch (RuntimeException error) {
            finish(result, completed, null, error);
        } catch (Error fatal) {
            if (completed.compareAndSet(false,true)) permits.release();
            throw fatal;
        }
        // Cancellation of the caller's result does not imply cancellation of transport I/O.
        // Retain the permit until the underlying stage terminates.
        return result;
    }

    private void finish(CompletableFuture<Customer> result, AtomicBoolean completed, Customer value, Throwable error) {
        if (!completed.compareAndSet(false,true)) return;
        permits.release();
        if (error != null) result.completeExceptionally(error);
        else if (value == null) result.completeExceptionally(new IllegalStateException("Empty transport result"));
        else result.complete(value);
    }
}
