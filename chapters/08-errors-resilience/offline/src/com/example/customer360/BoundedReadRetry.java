package com.example.customer360;

import java.util.Objects;
import java.util.function.LongSupplier;

/** Deterministic retry lab. The transport must honor the supplied timeout;
 * this class cannot interrupt a blocking transport. Only safe reads are accepted. */
public final class BoundedReadRetry {
    @FunctionalInterface public interface Attempt<T> { T read(long timeoutMillis); }
    @FunctionalInterface public interface Sleeper { void sleep(long milliseconds) throws InterruptedException; }
    private final LongSupplier clockMillis;
    private final Sleeper sleeper;
    private final LongSupplier jitterMillis;
    public BoundedReadRetry(LongSupplier monotonicMillis, Sleeper sleeper, LongSupplier jitterMillis) {
        this.clockMillis = Objects.requireNonNull(monotonicMillis);
        this.sleeper = Objects.requireNonNull(sleeper);
        this.jitterMillis = Objects.requireNonNull(jitterMillis);
    }
    public <T> T read(boolean idempotent, long budgetMillis, Attempt<T> action)
            throws InterruptedException {
        if (!idempotent) throw new IllegalArgumentException("Replay not approved for writes");
        if (budgetMillis <= 0 || budgetMillis > 60_000)
            throw new IllegalArgumentException("Budget must be 1..60000 ms");
        long start = clockMillis.getAsLong();
        for (int attempt = 1; attempt <= 3; attempt++) {
            long remaining = budgetMillis - (clockMillis.getAsLong() - start);
            if (remaining <= 0) throw new DeadlineExceeded();
            try {
                T value = action.read(Math.min(2_000, remaining));
                if (clockMillis.getAsLong() - start >= budgetMillis) throw new DeadlineExceeded();
                return value;
            } catch (OfflineFailure ex) {
                if (!ex.retryable() || attempt == 3) throw ex;
                long jitter = jitterMillis.getAsLong();
                if (jitter < 0 || jitter > 100) throw new IllegalArgumentException("Jitter must be 0..100 ms");
                long delay = (attempt == 1 ? 250 : 500) + jitter;
                remaining = budgetMillis - (clockMillis.getAsLong() - start);
                if (delay >= remaining) throw new DeadlineExceeded();
                sleeper.sleep(delay);
            }
        }
        throw new AssertionError("unreachable");
    }
    public static final class DeadlineExceeded extends RuntimeException {
        private static final long serialVersionUID = 1L;
        DeadlineExceeded() { super("Read deadline exhausted"); }
    }
}
