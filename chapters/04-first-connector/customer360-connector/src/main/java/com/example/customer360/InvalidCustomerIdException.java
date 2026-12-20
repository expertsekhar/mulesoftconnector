package com.example.customer360;
final class InvalidCustomerIdException extends IllegalArgumentException {
    private static final long serialVersionUID = 1L;
    InvalidCustomerIdException() { super("customerId is required"); }
}
