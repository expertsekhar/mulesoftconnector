package com.example.customer360;

import java.util.List;

final class CustomerRepository {
  Customer find(String id) {
    if (id == null || id.isBlank()) {
      throw new IllegalArgumentException(
          "customerId is required");
    }
    return switch (id) {
      case "C1001" -> new Customer("C1001",
          "ABC Manufacturing", "ACTIVE");
      case "C1002" -> new Customer("C1002",
          "Delta Retail", "INACTIVE");
      default -> throw new IllegalArgumentException(
          "Unknown customer");
    };
  }

  List<Customer> list() {
    return List.of(find("C1001"), find("C1002"));
  }
}
