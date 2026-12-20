# Chapter 9 — Authentication and Enterprise Security (page 72)

## Run the protected API exercise

From the repository root:

```sh
TRAINING_TOKEN=synthetic-lab-reader python3 chapters/09-authentication-security/mock/mock_security.py
```

In a separate terminal, use only the synthetic token:

```sh
curl -i http://127.0.0.1:8090/api/v1/customers/C1001
curl -i -H 'Authorization: Bearer synthetic-lab-reader' http://127.0.0.1:8090/api/v1/customers/C1001
curl -i -H 'Authorization: Bearer synthetic-lab-reader' http://127.0.0.1:8090/admin
```

Expected HTTP results: 401, 200, 403; an unknown path with a valid token
returns 404. Stop with Ctrl+C. Run the complete regression suite using
`python3 scripts/verify.py`. The fixture checks one synthetic bearer token,
rejects duplicate Authorization headers, avoids access logs, sends no-store,
and binds to loopback. It is not an OAuth authorization server, a tenant
authorization model, or a TLS-enabled transport. Never use real tokens.
The prefix requirement is a guardrail, not secret detection.

## SDK migration (uncompiled fragments)

- Apply the masked API-key or SDK client-credentials/authorization-code
  provider declarations from `sdk-fragments/`. Resolve the actual SDK
  imports and generated parameters before building.
- Use the SDK token state on each authorized request. Only classify expiry
  according to the identity/resource provider contract; do not automatically
  refresh on every 401 or 403 and never blindly replay writes.
- Configure verified HTTPS and scoped credentials. The TLS, secure
  configuration, and logging excerpts contain placeholders only; perform
  actual secret injection at deployment, never into Git.
- Qualify certificate validation and expiry, token renewal/revocation,
  endpoint allowlisting, tenant/client isolation and credential redaction
  using a controlled identity provider and real Mule transport.

References: [SDK OAuth](https://docs.mulesoft.com/mule-sdk/latest/oauth),
[client credentials](https://docs.mulesoft.com/mule-sdk/latest/client-credentials),
[authorization code](https://docs.mulesoft.com/mule-sdk/latest/authorization-code),
[TLS](https://docs.mulesoft.com/mule-sdk/latest/tls),
[secure configuration properties](https://docs.mulesoft.com/mule-runtime/latest/secure-configuration-properties).
