# Architecture and scope

Customer360 is fictional and read-only. Use C1001 and C1002 training records,
not CRM exports, credentials, or customer data.

```mermaid
flowchart LR
  A[Mule consuming application] --> B[Customer360 extension]
  B --> C[Operations and configuration]
  C --> D[Connection or fixture repository]
  D --> E[Customer API sandbox]
```

The offline lab exercises the Java domain and the connection policy without
Mule. The Chapter 5 mock implements an isolated HTTP contract. It is not yet
wired to Mule SDK HTTP connectivity. Milestone 2 adds typed operations, local metadata resolution, domain error
classification and deterministic retry simulation. Future work covers pagination,
event delivery, authentication, packaging, and AI tools.
Never retry mutations blindly or expose local fixtures on public interfaces.

Design decisions: explicit operation contracts; deterministic fixture data;
fresh model instances; shared settings separate from request arguments;
bounded local-only mock; no secrets in the repository.
