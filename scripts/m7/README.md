# M7 isolated SDK starter qualification
Run on a clean checkout of the exact commit, with Java/Javac 17 and Maven >=3.9.8
running under Java 17:
```sh
python3 scripts/m7/qualify.py --source "$(git rev-parse HEAD)" --output qualification
```
Use --preflight to check only tools and tracked checkout. The script records
lane results even when blocked. It runs the offline suite with --release 17,
then the existing Chapter 4 starter's Maven clean verify and five added JUnit
repository tests. Inspect the actual generated plugin's descriptor, owned
class-file target and digest; capture dependency tree and CycloneDX SBOM.
It does not install/publish/deploy, call Exchange, configure credentials,
claim real integration, or scan vulnerabilities. Actual SDK scaffold comparison,
connected API assembly, generated model and consumer MUnit remain independent
gates. A SBOM is an inventory, not a security scan. The 4.11.0 POM minimum
is not a qualified runtime and cannot establish 4.9 support.
