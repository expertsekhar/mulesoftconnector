"""Small, explicit Customer360 contract checks, not general OAS/RAML/XML SDK validation."""
from pathlib import Path
import json
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
MOD = "{http://www.mulesoft.org/schema/mule/module}"
MULE = "{http://www.mulesoft.org/schema/mule/core}"
HTTP = "{http://www.mulesoft.org/schema/mule/http}"

def load_oas():
    return json.loads((ROOT / "api/customer360.json").read_text())

def valid_customer(payload):
    return (isinstance(payload, dict) and isinstance(payload.get("customerId"), str)
            and isinstance(payload.get("status"), str)
            and payload["status"] in {"ACTIVE", "INACTIVE"})

def validate_oas(data):
    """Require the specific teaching contract and safe placeholder origin."""
    def require(condition):
        if not condition:
            raise ValueError("Customer360 teaching contract mismatch")
    try:
        require(data["openapi"] == "3.0.3")
        require(data["servers"] == [{"url":"https://api.example.com/api/v1"}])
        require(data["security"] == [{"basicAuth":[]}])
        require(data["components"]["securitySchemes"]["basicAuth"] == {"type":"http","scheme":"basic"})
        operation=data["paths"]["/customers/{id}"]["get"]
        require(operation["operationId"] == "getCustomer")
        require(operation["parameters"] == [{"name":"id","in":"path","required":True,"schema":{"type":"string"}}])
        require(set(operation["responses"]) == {"200","401","404"})
        require(operation["responses"]["200"]["content"]["application/json"]["schema"]["$ref"] == "#/components/schemas/Customer")
        schema=data["components"]["schemas"]["Customer"]
        require(schema["type"] == "object")
        require(set(schema["required"]) == {"customerId","status"})
        require(schema["properties"]["customerId"]["type"] == "string")
        require(schema["properties"]["status"]["type"] == "string")
        require(set(schema["properties"]["status"]["enum"]) == {"ACTIVE","INACTIVE"})
    except (KeyError, TypeError) as exc:
        raise ValueError("Customer360 teaching contract mismatch") from exc
    return operation

def read_module():
    return ET.parse(ROOT / "xml-module/module-Customer360Xml.xml").getroot()

def normalize_status(status):
    """ASCII sample semantics only; not a DataWeave engine."""
    if not isinstance(status,str) or not status.isascii():
        raise ValueError("Expected ASCII training status")
    return status.strip().upper()
