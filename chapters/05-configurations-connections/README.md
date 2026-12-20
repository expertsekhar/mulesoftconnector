# Chapter 5 — Configurations and Connection Providers (page 39)

The dependency-free code simulates a cached training connection, validation,
closure and the list filter. This is not a real Mule SDK provider or socket:
the local boolean cannot validate a remote connection. Run
`python3 scripts/verify.py` from the repository root.

The tests cover active/inactive filtering, unsupported datasets, separation of
business failures from connectivity, close behavior and fresh connections.

## Local mock API (optional)
```sh
python3 chapters/05-configurations-connections/mock/mock_customer.py
# In a second terminal:
curl -i http://127.0.0.1:8089/health
curl -i http://127.0.0.1:8089/api/v1/customers/C1001
curl -i http://127.0.0.1:8089/api/v1/customers/C9999
```
The HTTP fixture deliberately exposes only C1001 as in section 5.10; the
Java repository separately includes C1002. The mock uses synthetic data,
binds to loopback and performs no external calls. Do not expose publicly.

## SDK migration (pending integration)
Retain Chapter 4 as the working baseline; generate a new version in a new
folder for Chapter 5. The `sdk-fragments/` directory reproduces the class
declarations from sections 5.2, 5.6 and 5.7. Use the imports from the real
generated SDK, copy the Customer model, repository and connection wrapper,
then apply the declarations. Do not treat the fragments as a complete
compile-ready project. Check `connect`, `validate`, `disconnect` and
the generated XML configuration in an actual Mule application. Section 5.9's
managed HTTP client design will be implemented and verified in a later phase.
