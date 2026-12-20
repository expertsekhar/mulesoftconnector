package com.example.customer360;
public class CustomerSearchFilters {
    private String status = "ANY";
    private int limit = 50;
    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }
    public int getLimit() { return limit; }
    public void setLimit(int limit) { this.limit = limit; }
}
