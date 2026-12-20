package com.example.customer360;
/** Offline analogue, not org.mule.runtime.extension.api.runtime.operation.Result. */
public record LookupResult(Customer output, CustomerLookupAttributes attributes) {}
