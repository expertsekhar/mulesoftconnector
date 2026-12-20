"""Synthetic evidence-parser tests, never evidence of a real SDK build."""
import json
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
from qualify import java17, maven_supported, unit_report, inspect_package, DESCRIPTOR

class QualificationTests(unittest.TestCase):
    def test_jdk(self):
        self.assertTrue(java17('openjdk version "17.0.15" 2025-04-15', 'javac 17.0.15'))
        self.assertFalse(java17('openjdk version "21.0.2"', 'javac 21.0.2'))
        self.assertFalse(java17('openjdk version "17.0.15"', ''))
        self.assertFalse(java17('openjdk version "17.0.15"', 'javac 21.0.2'))

    def test_maven(self):
        self.assertTrue(maven_supported('Apache Maven 3.9.8\nJava version: 17.0.15, vendor: Example'))
        self.assertFalse(maven_supported('Apache Maven 3.9.7\nJava version: 17.0.15'))
        self.assertFalse(maven_supported('Apache Maven 3.9.9\nJava version: 21.0.2'))
        self.assertFalse(maven_supported('Apache Maven 3.9.8\nJava version: 21.0.2'))
        self.assertFalse(maven_supported('Apache Maven 3.9.9\nJava version: 17.0.15'))
        self.assertFalse(maven_supported('Apache Maven 3.10.2\nJava version: 17.0.15'))
        self.assertFalse(maven_supported('Apache Maven 3.9.8-RC1\nJava version: 17.0.15'))

    def test_report(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            path = folder/'TEST-customer.xml'
            root = ET.Element('testsuite', name='com.example.customer360.CustomerRepositoryTest',
                              tests='5', failures='0', errors='0', skipped='0')
            for name in ('findsCustomer','listsFixtureRecords','rejectsBlank','rejectsUnknown','isolatesMutableResults'):
                ET.SubElement(root,'testcase',name=name)
            ET.ElementTree(root).write(path)
            self.assertEqual(5,unit_report(folder)['repositoryTests'])
            ET.SubElement(root[0],'skipped')
            ET.ElementTree(root).write(path)
            with self.assertRaises(ValueError): unit_report(folder)
            path.unlink()
            with self.assertRaises(ValueError): unit_report(folder)

    def test_packaging(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'example-mule-plugin.jar'
            valid={'supportedJavaVersions':['17'],'minMuleVersion':'4.11.0'}
            def write(meta, header=b'\xca\xfe\xba\xbe\x00\x00\x00\x3d', duplicate=False):
                with zipfile.ZipFile(path,'w') as jar:
                    jar.writestr(DESCRIPTOR, meta if isinstance(meta,str) else json.dumps(meta))
                    if duplicate:
                        with warnings.catch_warnings():
                            warnings.simplefilter('ignore',UserWarning)
                            jar.writestr(DESCRIPTOR,json.dumps(meta))
                    if header is not None:
                        jar.writestr('com/example/customer360/Fake.class',header)
            write(valid)
            self.assertEqual(1,inspect_package(path)['candidateClassFiles'])
            self.assertEqual(64,len(inspect_package(path)['sha256']))
            for meta, header, duplicate in (
                ({**valid,'minMuleVersion':'4.9.0'},b'\xca\xfe\xba\xbe\x00\x00\x00\x3d',False),
                ({**valid,'supportedJavaVersions':['21']},b'\xca\xfe\xba\xbe\x00\x00\x00\x3d',False),
                (valid,b'\xca\xfe\xba\xbe\x00\x00\x00\x41',False),
                (valid,None,False),
                (valid,b'\xca\xfe\xba\xbe\x00\x00\x00\x3d',True),
                ('{"supportedJavaVersions":["17"],"minMuleVersion":"4.11.0","minMuleVersion":"4.11.0"}',b'\xca\xfe\xba\xbe\x00\x00\x00\x3d',False)):
                write(meta,header,duplicate)
                with self.assertRaises(ValueError): inspect_package(path)

if __name__=='__main__':
    unittest.main()
