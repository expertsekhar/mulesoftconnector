package com.example.customer360;
import java.util.List;
/** A decoded page; the opaque cursor belongs to the transport contract. */
public record CustomerPage(List<Customer> items, String nextCursor) {
    public CustomerPage { items = List.copyOf(items); }
}
