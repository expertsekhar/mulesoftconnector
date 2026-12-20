# Chapter 16 — REST Connect, XML SDK and Low-Code Connector Development (page 125)

## REST API contract

- `api/customer360.yaml`: book OpenAPI 3.0.3 contract, updated to explicitly
  document HTTP 401 in addition to 200 and 404.
- `api/customer360.json`: equivalent machine-readable OpenAPI representation
  tested using the Python standard library.
- `api/customer360.raml`: companion RAML 1.0 equivalent teaching contract.

All use the reserved example HTTPS origin, Basic authentication,
GET /customers/{id}, string customerId and ACTIVE/INACTIVE status.
The Python check tests a selected contract subset; it is not an OpenAPI or
RAML validator. YAML/JSON equivalence and selected RAML fields were checked
separately using PyYAML at development time; the dependency-free regression
only checks the JSON structure and RAML text markers. Review both formats
together and use actual API tools for full validation before publishing.

### Local contract fixture

```sh
python3 chapters/16-rest-connect-xml-sdk/offline/mock_rest_connect.py
# Another terminal (synthetic credentials ONLY):
curl -i -u synthetic-lab-reader:synthetic-lab-only http://127.0.0.1:8091/api/v1/customers/C1001
python3 scripts/verify.py
```

The fixture intentionally uses loopback HTTP for local tests only; it is
not an HTTPS backend or a generated REST connector. It uses fixed fictional
credentials, validates a single header, serves synthetic C1001/C1002,
returns 401 or 404 and rejects writes. It must never be exposed publicly or
used for real credentials. Production requires verified TLS, authorization,
error mapping, input constraints and service limits.

## REST Connect generation exercise (not executed)

Validate one reviewed specification in authorized API design tooling,
publish a REST asset to an approved Exchange group, download the generated
Mule 4 connector and inspect actual coordinates, generated operation names,
security, metadata and behavior. No API asset has been published, no
generation was performed, and no connector binary or backend exists here.

## XML SDK candidate module

The book excerpts in sdk-fragments/ are combined into
`xml-module/module-Customer360Xml.xml` with a candidate module root.
It contains normalize-status (string input/output) and get-customer
(HTTPS HTTP connector request with URI parameterization and provisional
any output). The offline tests parse XML and inspect the intended controls;
they do not validate SDK XSD, evaluate DataWeave or run Mule. The local
ASCII normalization helper demonstrates selected behavior only.

Generate the actual project from the documented XML SDK archetype and
qualify the compatible HTTP connector and build toolchain:

```sh
mvn archetype:generate -DarchetypeGroupId=org.mule.extensions \
  -DarchetypeArtifactId=mule-extensions-xml-archetype \
  -DarchetypeVersion=1.2.0 -DgroupId=com.example.customer360 \
  -DartifactId=customer360-xml -DmuleConnectorName=Customer360Xml
```

Use the secured official repository; review and upgrade the historical
archetype baseline to supported versions. Copy the resource into the
generated project, reconcile XML namespaces and schemas and add an approved
HTTP connector dependency and TLS/endpoint protections. Password masking
does not encrypt credentials. Qualify actual Maven packaging, output schema,
MUnit, runtime and security before release. XML SDK is outbound-only;
use Java SDK when source lifecycle or custom transport is required.

References: [REST Connect](https://docs.mulesoft.com/exchange/to-deploy-using-rest-connect),
[asset download](https://docs.mulesoft.com/exchange/to-download-an-asset),
[XML SDK](https://docs.mulesoft.com/mule-sdk/latest/xml-sdk),
[HTTP authentication](https://docs.mulesoft.com/http-connector/latest/http-authentication).
