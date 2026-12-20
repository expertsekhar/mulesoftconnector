package com.example.customer360;

/** Dependency-free policy simulation, not an SDK ConnectionProvider. */
public final class TrainingConnectionFactory {
    public Customer360Connection connect(String dataset) {
        if (!"training".equals(dataset)) {
            throw new IllegalArgumentException("Unsupported training dataset");
        }
        return new Customer360Connection();
    }

    public boolean validate(Customer360Connection connection) {
        return connection != null && connection.isOpen();
    }

    public void disconnect(Customer360Connection connection) {
        if (connection != null) connection.close();
    }
}
