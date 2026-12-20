package com.example.customer360;

import org.mule.sdk.api.annotation.Extension;
import org.mule.sdk.api.annotation.Operations;
import org.mule.sdk.api.annotation.JavaVersionSupport;
import org.mule.sdk.api.meta.JavaVersion;

/** SDK entry point. Compile and validate against the real generated SDK project. */
@Extension(name = "Customer360")
@Operations(Customer360Operations.class)
@JavaVersionSupport({JavaVersion.JAVA_17})
public class Customer360Extension {
}
