"""Run the dependency-free companion checks. Python 3.10+ and javac 17+."""
from pathlib import Path
import argparse
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CH4 = ROOT / "chapters/04-first-connector"
CH5 = ROOT / "chapters/05-configurations-connections"

def run(*args, cwd=ROOT):
    print("+", " ".join(str(x) for x in args), flush=True)
    subprocess.run([str(x) for x in args], cwd=cwd, check=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reduced-jre", action="store_true",
                        help="Local smoke only: no Java 17 API signature checking.")
    args = parser.parse_args()
    if args.reduced_jre:
        javac = ["java", "-m", "jdk.compiler/com.sun.tools.javac.Main"]
        flags = ["-source", "17", "-target", "17"]
        print("LIMITED smoke: target bytecode 17 only; API signature check pending.")
    else:
        javac = ["javac"]
        flags = ["--release", "17"]
    run(*javac, "-version")
    run("java", "-version")
    core = CH4 / "customer360-connector/src/main/java/com/example/customer360"
    source = [core / f"{name}.java" for name in (
        "Customer", "CustomerRepository", "Customer360Operations",
        "InvalidCustomerIdException", "CustomerNotFoundException")]
    source += sorted((CH4 / "tests").rglob("*.java"))
    source += sorted((CH5 / "offline/src").rglob("*.java"))
    source += sorted((CH5 / "offline/tests").rglob("*.java"))
    for folder in ("06-operations-parameters-models", "07-datasense-dynamic-metadata",
                   "08-errors-resilience", "10-pagination-streaming", "12-testing-debugging",
                   "15-performance-monitoring"):
        for section in ("src", "tests"):
            source += sorted((ROOT / "chapters" / folder / "offline" / section).rglob("*.java"))
    with tempfile.TemporaryDirectory(prefix="mulesoft-lab-") as out:
        run(*javac, *flags, "-encoding", "UTF-8", "-d", out, *source)
        classes = list(Path(out).rglob("*.class"))
        if not classes or any(int.from_bytes(p.read_bytes()[6:8], "big") != 61 for p in classes):
            raise RuntimeError("Expected Java 17 class-file major version 61")
        print(f"PASS: {len(classes)} Java 17-target class files")
        run("java", "-cp", out, "com.example.customer360.Chapter04Test")
        run("java", "-cp", out, "com.example.customer360.Chapter05Test")
        for chapter in ("06", "07", "08", "10", "15"):
            run("java", "-cp", out, f"com.example.customer360.Chapter{chapter}Test")
        run(sys.executable, ROOT / "chapters/12-testing-debugging/offline/run_http_contract.py", out)
    run(sys.executable, "-m", "unittest", "discover", "-s", CH5 / "mock",
        "-p", "test_*.py", "-v")
    run(sys.executable, "-m", "unittest", "discover", "-s",
        ROOT / "chapters/07-datasense-dynamic-metadata", "-p", "test_*.py", "-v")
    run(sys.executable, ROOT / "chapters/10-pagination-streaming/offline/paging_lab.py")
    for folder in ("09-authentication-security/mock", "11-message-sources-events/offline",
                   "13-packaging-exchange/offline", "14-ci-cd-devops/offline",
                   "15-performance-monitoring/offline", "16-rest-connect-xml-sdk/offline",
                   "17-ai-agentic-mcp/offline", "18-enterprise-capstone/offline"):
        run(sys.executable, "-m", "unittest", "discover", "-s",
            ROOT / "chapters" / folder, "-p", "test_*.py", "-v")
    run(sys.executable, "-m", "unittest", "discover", "-s", ROOT / "scripts/m7",
        "-p", "test_*.py", "-v")
    print("PASS: offline companion checks (SDK/Mule runtime excluded)")

if __name__ == "__main__":
    main()
