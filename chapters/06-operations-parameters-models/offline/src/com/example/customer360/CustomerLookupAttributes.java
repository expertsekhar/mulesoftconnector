package com.example.customer360;
import java.io.Serializable;
public class CustomerLookupAttributes implements Serializable {
    private static final long serialVersionUID = 1L;
    private final String requestedId;
    private final String source;
    public CustomerLookupAttributes(String requestedId, String source) {
        this.requestedId = requestedId;
        this.source = source;
    }
    public String getRequestedId() { return requestedId; }
    public String getSource() { return source; }
}
