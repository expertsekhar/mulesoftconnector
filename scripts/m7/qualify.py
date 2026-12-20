"""Read-only build qualification of the Chapter 4 SDK candidate (no deploy).
The evidence is for the candidate only, not the separate chapter fragments.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "chapters/04-first-connector/customer360-connector"
DESCRIPTOR = "META-INF/mule-artifact/mule-artifact.json"

def java17(java_text, javac_text):
    return bool(re.search(r'(?m)^(?:openjdk|java) version "17(?:[."+-])', java_text)
                and re.search(r'(?m)^javac 17(?:[.\s+-]|$)', javac_text))

def maven_supported(output):
    m = re.search(r"Apache Maven 3\.9\.8(?:\s|$)", output)
    j = re.search(r"Java version: 17(?:[.,\s+-]|$)", output)
    return bool(m and j)

def unit_report(directory):
    paths=list(directory.glob("TEST-*.xml"))
    reports=[]
    for path in sorted(paths):
        root=ET.parse(path).getroot()
        if root.tag!="testsuite":
            raise ValueError("Unexpected Surefire report")
        counts={k:int(root.get(k,"0")) for k in ("tests","failures","errors","skipped")}
        if any(v<0 for v in counts.values()):
            raise ValueError("Invalid test counts")
        reports.append((root,counts))
    matching=[(root,c) for root,c in reports if root.get("name")=="com.example.customer360.CustomerRepositoryTest"]
    if len(matching)!=1:
        raise ValueError("Expected repository test report missing or ambiguous")
    root,counts=matching[0]
    expected={"findsCustomer","listsFixtureRecords","rejectsBlank","rejectsUnknown","isolatesMutableResults"}
    names={case.get("name") for case in root.findall("testcase")
           if case.find("failure") is None and case.find("error") is None and case.find("skipped") is None}
    if counts["tests"]!=5 or names!=expected or any(c[k] for _,c in reports for k in ("failures","errors","skipped")):
        raise ValueError("Expected five passing repository tests and no failures/skips")
    return {"repositoryTests":5,"reportedTests":sum(c["tests"] for _,c in reports)}

def inspect_package(path):
    with zipfile.ZipFile(path) as jar:
        entries=[e for e in jar.infolist() if e.filename==DESCRIPTOR]
        if len(entries)!=1 or entries[0].file_size>65536:
            raise ValueError("Missing, duplicate or oversized Mule descriptor")
        with jar.open(entries[0]) as stream:
            raw=stream.read(65537)
        if len(raw)>65536:
            raise ValueError("Oversized Mule descriptor")
        def unique(pairs):
            value={}
            for k,v in pairs:
                if k in value: raise ValueError("Duplicate descriptor field")
                value[k]=v
            return value
        meta=json.loads(raw,object_pairs_hook=unique)
        if not isinstance(meta,dict) or not isinstance(meta.get("supportedJavaVersions"),list) or "17" not in meta["supportedJavaVersions"]:
            raise ValueError("Java 17 declaration not present")
        if meta.get("minMuleVersion")!="4.11.0":
            raise ValueError("Candidate minimum Mule metadata differs from declared POM")
        classes=[e for e in jar.infolist() if e.filename.startswith("com/example/customer360/") and e.filename.endswith(".class")]
        if not classes:
            raise ValueError("No candidate class files in plugin")
        for entry in classes:
            with jar.open(entry) as stream: header=stream.read(8)
            if len(header)!=8 or header[:4]!=b"\xca\xfe\xba\xbe" or int.from_bytes(header[6:8],"big")!=61:
                raise ValueError("Candidate class-file target not Java 17")
    with path.open("rb") as f:
        sha=hashlib.sha256()
        for chunk in iter(lambda: f.read(65536),b""):
            sha.update(chunk)
        digest=sha.hexdigest()
    return {"artifact":path.name,"sha256":digest,"descriptor":meta,"candidateClassFiles":len(classes),
            "scope":"Metadata/bytecode only; no Mule runtime compatibility claim"}

def run(output, name, *command, timeout=180):
    path=output/(name+".log")
    try:
        with path.open("wb") as log:
            process=subprocess.run([str(c) for c in command],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,
                                   timeout=timeout,check=False)
        return process.returncode, path.read_text(errors="replace")
    except (OSError,subprocess.TimeoutExpired) as exc:
        with path.open("a") as log: log.write("\n"+type(exc).__name__+"\n")
        return 124 if isinstance(exc,subprocess.TimeoutExpired) else 127,path.read_text(errors="replace")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=ROOT/"qualification")
    parser.add_argument("--preflight",action="store_true")
    parser.add_argument("--source",required=True,help="Expected reviewed Git source SHA")
    args=parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}",args.source):
        parser.error("Supply exact source commit")
    output=args.output.resolve(); output.mkdir(parents=True,exist_ok=True)
    report={"source":args.source,"scope":"Chapter 4 starter only; not release approval","lanes":{}}
    lanes=report["lanes"]
    def record(name,status,detail):
        lanes[name]={"status":status,"detail":detail}
    try:
        for name in ("jdk17","maven","offline","sdk_build","unit_reports","package_metadata","dependency_tree","sbom"):
            record(name,"PENDING","Not executed")
        # Source provenance is checked if a real Git checkout is available.
        head_rc,head=run(output,"source","git","rev-parse","HEAD")
        status_rc,dirty=run(output,"worktree","git","status","--porcelain","--untracked-files=no")
        clean=head_rc==0 and head.strip()==args.source and status_rc==0 and not dirty.strip()
        record("source_checkout","PASS" if clean else "BLOCKED",
               "Exact clean tracked checkout" if clean else "Not an exact clean tracked checkout")
        _,j=run(output,"java","java","-version")
        _,c=run(output,"javac","javac","-version")
        java_ok=java17(j,c)
        record("jdk17","PASS" if java_ok else "BLOCKED","Exact Java/Javac 17 required")
        _,m=run(output,"maven","mvn","-version")
        maven_ok=maven_supported(m)
        record("maven","PASS" if maven_ok else "BLOCKED","Exact Maven 3.9.8 running on Java 17 required")
        if args.preflight or not clean or not java_ok:
            return 0 if clean and java_ok and maven_ok and args.preflight else 1
        code,_=run(output,"offline",sys.executable,ROOT/"scripts/verify.py",timeout=180)
        record("offline","PASS" if code==0 else "FAIL",f"Exit {code}; strict JDK17 mode")
        if code or not maven_ok:
            return 1
        if not (PROJECT/"pom.xml").is_file():
            record("sdk_build","BLOCKED","Candidate POM missing")
            return 1
        mvn=["mvn","--batch-mode","--no-transfer-progress","-f",PROJECT/"pom.xml"]
        code,_=run(output,"sdk-build",*mvn,"clean","verify",timeout=600)
        record("sdk_build","PASS" if code==0 else "FAIL",f"Maven clean verify exit {code}")
        if code:
            return 1
        try:
            tests=unit_report(PROJECT/"target/surefire-reports")
            record("unit_reports","PASS",tests)
        except (ValueError,ET.ParseError,OSError) as exc:
            record("unit_reports","FAIL",str(exc)); return 1
        try:
            packages=[p for p in (PROJECT/"target").glob("*-mule-plugin.jar") if p.is_file()]
            if len(packages)!=1: raise ValueError("Expected one Mule plugin JAR")
            record("package_metadata","PASS",inspect_package(packages[0]))
        except (ValueError,OSError,zipfile.BadZipFile) as exc:
            record("package_metadata","FAIL",str(exc)); return 1
        code,_=run(output,"dependency-tree",*mvn,"org.apache.maven.plugins:maven-dependency-plugin:3.8.1:tree",timeout=120)
        record("dependency_tree","PASS" if code==0 else "FAIL",f"Exit {code}; dependency inventory only")
        code,_=run(output,"sbom",*mvn,"org.cyclonedx:cyclonedx-maven-plugin:2.9.1:makeAggregateBom",timeout=120)
        files=list((PROJECT/"target").glob("bom.*"))
        record("sbom","PASS" if code==0 and files else "FAIL",{"exit":code,"files":[p.name for p in files]})
        return 0 if all(lanes[n]["status"]=="PASS" for n in ("dependency_tree","sbom")) else 1
    finally:
        (output/"qualification.json").write_text(json.dumps(report,indent=2)+"\n")
        reports=PROJECT/"target/surefire-reports"
        if reports.is_dir():
            shutil.copytree(reports,output/"surefire-reports",dirs_exist_ok=True)
        # Archive the actual candidate, even if later metadata validation fails.
        # This is a diagnostic artifact, not a release asset.
        packages=sorted((PROJECT/"target").glob("*-mule-plugin.jar"))
        for file in packages:
            if file.is_file() and file.stat().st_size <= 100*1024*1024:
                (output/"candidate").mkdir(exist_ok=True)
                shutil.copy2(file,output/"candidate"/file.name)
        for file in (PROJECT/"target").glob("bom.*"):
            if file.is_file(): shutil.copy2(file,output/file.name)

if __name__=="__main__":
    raise SystemExit(main())
