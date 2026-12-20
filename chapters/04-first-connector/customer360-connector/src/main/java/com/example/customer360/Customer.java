package com.example.customer360;

public class Customer implements java.io.Serializable {
  private static final long serialVersionUID = 1L;
  private String customerId;
  private String customerName;
  private String status;

  public Customer() {}

  public Customer(String id, String name,
                  String status) {
    this.customerId = id;
    this.customerName = name;
    this.status = status;
  }

  public String getCustomerId() { return customerId; }
  public void setCustomerId(String id) {
    this.customerId = id;
  }
  public String getCustomerName() { return customerName; }
  public void setCustomerName(String name) {
    this.customerName = name;
  }
  public String getStatus() { return status; }
  public void setStatus(String status) { this.status = status; }
}
