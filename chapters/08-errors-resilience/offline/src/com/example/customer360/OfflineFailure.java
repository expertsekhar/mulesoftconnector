package com.example.customer360;

/** Offline domain failure, not a Mule ModuleException. Never embeds a remote response. */
public final class OfflineFailure extends RuntimeException {
    private static final long serialVersionUID = 1L;
    public enum Kind {
        INVALID_PARAMETER, NOT_FOUND, AUTHENTICATION, AUTHORIZATION,
        RATE_LIMIT, SERVICE_ERROR, CONNECTIVITY, UNEXPECTED_HTTP
    }
    private final Kind kind;
    private final boolean retryable;
    private OfflineFailure(Kind kind, boolean retryable) {
        super(kind.name());
        this.kind = kind;
        this.retryable = retryable;
    }
    public Kind kind() { return kind; }
    public boolean retryable() { return retryable; }
    public static OfflineFailure invalid() { return new OfflineFailure(Kind.INVALID_PARAMETER, false); }
    public static OfflineFailure missing() { return new OfflineFailure(Kind.NOT_FOUND, false); }
    public static OfflineFailure connectivity() { return new OfflineFailure(Kind.CONNECTIVITY, true); }
    /** Classify failed HTTP responses only. HTTP 429 needs an explicit Retry-After policy. */
    public static OfflineFailure fromHttpStatus(int code) {
        return switch (code) {
            case 400 -> invalid();
            case 401 -> new OfflineFailure(Kind.AUTHENTICATION, false);
            case 403 -> new OfflineFailure(Kind.AUTHORIZATION, false);
            case 404 -> missing();
            case 429 -> new OfflineFailure(Kind.RATE_LIMIT, false);
            case 502, 503, 504 -> new OfflineFailure(Kind.SERVICE_ERROR, true);
            default -> {
                if (code < 400 || code > 599) throw new IllegalArgumentException("Not a failed HTTP status");
                yield new OfflineFailure(code >= 500 ? Kind.SERVICE_ERROR : Kind.UNEXPECTED_HTTP, false);
            }
        };
    }
}
