package com.example.customer360;

import org.junit.Test;
import static org.junit.Assert.*;
import java.util.List;

/** Actual Maven unit-test candidate; no Mule runtime is started by this test. */
public class CustomerRepositoryTest {
    private final CustomerRepository repository = new CustomerRepository();

    @Test public void findsCustomer() {
        Customer c = repository.find("C1001");
        assertEquals("C1001",c.getCustomerId());
        assertEquals("ABC Manufacturing",c.getCustomerName());
        assertEquals("ACTIVE",c.getStatus());
    }

    @Test public void listsFixtureRecords() {
        assertEquals(List.of("C1001","C1002"),
                repository.list().stream().map(Customer::getCustomerId).toList());
    }

    @Test public void rejectsBlank() {
        assertThrows(InvalidCustomerIdException.class,()->repository.find(" "));
    }

    @Test public void rejectsUnknown() {
        assertThrows(CustomerNotFoundException.class,()->repository.find("C9999"));
    }

    @Test public void isolatesMutableResults() {
        repository.find("C1001").setStatus("CORRUPTED");
        assertEquals("ACTIVE",repository.find("C1001").getStatus());
    }
}
