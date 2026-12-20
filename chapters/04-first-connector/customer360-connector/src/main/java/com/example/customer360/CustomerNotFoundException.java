package com.example.customer360;
final class CustomerNotFoundException extends IllegalArgumentException {
    private static final long serialVersionUID = 1L;
    CustomerNotFoundException() { super("Customer not found"); }
}
