package com.example.customer360;

import java.util.List;

public class Customer360Operations {
  private final CustomerRepository repository =
      new CustomerRepository();

  public Customer getCustomer(String customerId) {
    return repository.find(customerId);
  }

  public List<Customer> listCustomers() {
    return repository.list();
  }
}
