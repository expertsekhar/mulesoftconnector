package com.example.customer360;

import java.util.List;
import java.util.concurrent.atomic.AtomicBoolean;

public class Customer360Connection {
  private final CustomerRepository repository =
      new CustomerRepository();
  private final AtomicBoolean open =
      new AtomicBoolean(true);

  public boolean isOpen() { return open.get(); }
  public void close() { open.set(false); }

  Customer getCustomer(String id) {
    requireOpen();
    return repository.find(id);
  }
  List<Customer> listCustomers() {
    requireOpen();
    return repository.list();
  }
  private void requireOpen() {
    if (!isOpen()) {
      throw new IllegalStateException(
          "Connection is closed");
    }
  }
}
