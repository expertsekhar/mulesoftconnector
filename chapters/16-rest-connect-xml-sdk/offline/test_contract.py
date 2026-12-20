import http.client
import json
import threading
import unittest
from contract import ROOT, MOD, MULE, HTTP, validate_oas, load_oas, valid_customer, read_module, normalize_status
from mock_rest_connect import make_server, EXPECTED

class ContractTests(unittest.TestCase):
    def test_openapi_contract(self):
        self.assertEqual(validate_oas(load_oas())["operationId"],"getCustomer")

    def test_missing_security(self):
        data=load_oas();del data["security"]
        with self.assertRaises(ValueError):
            validate_oas(data)

    def test_insecure_public_url(self):
        data=load_oas();data["servers"]=[{"url":"http://api.example.com/api/v1"}]
        with self.assertRaises(ValueError):
            validate_oas(data)

    def test_missing_error_status(self):
        data=load_oas();del data["paths"]["/customers/{id}"]["get"]["responses"]["401"]
        with self.assertRaises(ValueError):
            validate_oas(data)

    def test_bad_path_parameter(self):
        data=load_oas();data["paths"]["/customers/{id}"]["get"]["parameters"][0]["required"]=False
        with self.assertRaises(ValueError):
            validate_oas(data)

    def test_customer_schema_examples(self):
        self.assertTrue(valid_customer({"customerId":"C1001","status":"ACTIVE"}))
        self.assertFalse(valid_customer({"customerId":"C1001","status":"OTHER"}))
        self.assertFalse(valid_customer({"customerId":123,"status":"ACTIVE"}))
        self.assertFalse(valid_customer({"customerId":"C1001"}))

    def test_raml_training_surface(self):
        source=(ROOT/"api/customer360.raml").read_text()
        for marker in ("#%RAML 1.0","https://api.example.com/api/v1","Basic Authentication",
                       "securedBy: [basicAuth]","/customers/{id}:","displayName: getCustomer",
                       "enum: [ACTIVE, INACTIVE]","      200:","      401:","      404:"):
            self.assertIn(marker,source)

    def test_module_operations(self):
        root=read_module()
        self.assertEqual(root.tag,MOD+"module")
        self.assertEqual({op.attrib["name"] for op in root.findall(MOD+"operation")},
                         {"normalize-status","get-customer"})

    def test_normalize_contract(self):
        root=read_module()
        op=root.find(f"{MOD}operation[@name='normalize-status']")
        self.assertEqual(op.find(f"{MOD}parameters/{MOD}parameter").attrib,{"name":"status","type":"string"})
        self.assertEqual(op.find(f"{MOD}body/{MULE}set-payload").attrib["value"],"#[upper(trim(vars.status))]")
        self.assertEqual(op.find(MOD+"output").attrib["type"],"string")

    def test_get_contract(self):
        root=read_module()
        op=root.find(f"{MOD}operation[@name='get-customer']")
        self.assertEqual(op.find(f"{MOD}parameters/{MOD}parameter").attrib,{"name":"id","type":"string"})
        request=op.find(f"{MOD}body/{HTTP}request")
        self.assertEqual(request.attrib,{"method":"GET","config-ref":"customer-http","path":"/customers/{id}"})
        self.assertEqual(request.find(HTTP+"uri-params").text,"#[{id: vars.id}]")
        self.assertEqual(op.find(MOD+"output").attrib["type"],"any")

    def test_module_https_and_masking(self):
        root=read_module()
        password=root.find(f"{MOD}property[@name='password']")
        self.assertEqual(password.attrib["password"],"true")
        self.assertNotIn("defaultValue",password.attrib)
        config=root.find(HTTP+"request-config")
        self.assertEqual(config.attrib["basePath"],"/api/v1")
        connection=config.find(HTTP+"request-connection")
        self.assertEqual(connection.attrib["protocol"],"HTTPS")
        self.assertEqual(connection.attrib["port"],"443")
        self.assertEqual(connection.find(f"{HTTP}authentication/{HTTP}basic-authentication").attrib["password"],"#[vars.password]")

    def test_ascii_normalization(self):
        self.assertEqual(normalize_status(" active "), "ACTIVE")
        self.assertEqual(normalize_status("inactive"), "INACTIVE")
        self.assertEqual(normalize_status("  "), "")
        with self.assertRaises(ValueError):
            normalize_status(None)

class FixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=make_server()
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def request(self,path,token=EXPECTED,duplicate=False,method="GET"):
        connection=http.client.HTTPConnection("127.0.0.1",self.server.server_port,timeout=3)
        try:
            connection.putrequest(method,path)
            if token is not None: connection.putheader("Authorization",token)
            if duplicate: connection.putheader("Authorization",EXPECTED)
            connection.endheaders()
            response=connection.getresponse()
            return response.status,dict(response.getheaders()),json.loads(response.read())
        finally:
            connection.close()

    def test_active(self):
        code,_,body=self.request("/api/v1/customers/C1001")
        self.assertEqual(code,200)
        self.assertTrue(valid_customer(body))
        self.assertEqual(body["status"],"ACTIVE")

    def test_inactive(self):
        code,_,body=self.request("/api/v1/customers/C1002")
        self.assertEqual(code,200)
        self.assertTrue(valid_customer(body))
        self.assertEqual(body["status"],"INACTIVE")

    def test_missing(self):
        self.assertEqual(self.request("/api/v1/customers/C9999")[0],404)

    def test_missing_credential(self):
        code,headers,body=self.request("/api/v1/customers/C1001",None)
        self.assertEqual(code,401)
        self.assertIn("Basic",headers["WWW-Authenticate"])
        self.assertNotIn("customerId",body)

    def test_wrong_credential(self):
        self.assertEqual(self.request("/api/v1/customers/C1001",b"Basic invalid")[0],401)

    def test_duplicate_auth(self):
        self.assertEqual(self.request("/api/v1/customers/C1001",duplicate=True)[0],401)

    def test_read_only(self):
        self.assertEqual(self.request("/api/v1/customers/C1001",method="POST")[0],405)

    def test_loopback_no_store(self):
        self.assertEqual(self.server.server_address[0],"127.0.0.1")
        self.assertEqual(self.request("/api/v1/customers/C1001")[1]["Cache-Control"],"no-store")

if __name__=="__main__":
    unittest.main()
