# M7: qualification candidate, not a release

Status: release blocked. Main remains at M6 until the release gate is reviewed.

This isolated branch adds a Chapter 4 SDK starter qualification lane. It establishes a clean exact source checkout, Java/Javac 17 and Maven >=3.9.8; executes the strict offline suite; runs Maven clean verify; checks five named repository JUnit tests; verifies plugin descriptor and Java 17 bytecode; and captures a dependency tree and CycloneDX SBOM. The latter is an inventory, not confirmation of vulnerability clearance.

The branch workflow is deliberately scoped to a push changing its own workflow file on qualification/m7; it neither deploys nor publishes to Exchange. Logs and evidence are retained as an Actions artifact. The original main workflow remains unchanged.

Local limitations: this workspace has a reduced Java 21 environment without javac or Maven. Reduced-JRE tests verify a portable teaching subset and target bytecode only; do not certify Java 17 API compatibility. A hosted or suitably equipped local qualification is required.

Remaining release gates: actual SDK plugin build and inspection; assembled connector integration beyond the starter; licensed Mule runtime and MUnit or SDK functional tests; security/dependency advisory review; source and message source validation; documentation and version compatibility (4.9 is not established by the 4.11.0 starter minimum); Exchange acceptance; and a clean reproducible release. No production tag, deployment or publication is authorized by this candidate.

## Hosted qualification result — 20 December 2026

- Candidate: `3256a77e75335a450bf259029af4f24b4e5c051e`.
- [Run 50626731254](https://github.com/expertsekhar/mulesoftconnector/actions/runs/50626731254): **FAIL** at SDK extension-model generation.
- Exact clean tracked checkout: PASS.
- Temurin Java/Javac 17.0.21.1: PASS.
- Maven 3.10.2 on Java 17: preflight PASS (version floor only; actual SDK compatibility FAIL).
- Strict offline regression: PASS, 354 offline checks including five HTTP scenarios and four synthetic qualification parser tests.
- SDK Java compile, descriptor goal, test compile, and Surefire: completed. Five repository tests ran, with zero failures, errors or skips, corroborated by Surefire output and Maven log.
- Maven clean verify: FAIL. The `mule-extensions-maven-plugin:1.11.0:extension-model` goal reports `NoSuchMethodError` for the six-argument `org.eclipse.aether.util.repository.DefaultMirrorSelector.add` method. The exact failure is Maven/plugin API incompatibility, not a failed repository unit test. The generated model, verified Mule plugin package, dependency tree and SBOM remain unqualified.
- [Diagnostic archive](https://github.com/expertsekhar/mulesoftconnector/actions/runs/50626731254/artifacts/17366795613), 16,580 bytes; independently downloaded and SHA-256 matched the Actions artifact digest: `d8a2331b805f5ffab7c52dc6b68a2200af3ceb28d389fca639182b415b7eae47`. Listed expiry: 3 January 2027. Preserve the archive separately if needed.
- Next gate: pin a checksum-verified Maven 3.9.x distribution (start with the documented minimum 3.9.8) and rerun the isolated qualification; do not assume that downgrading fixes the SDK until the run passes. Review setup-java and artifact action deprecation warnings before establishing a permanent release workflow. Subsequent SDK/runtime functional, security, full assembly, and publication gates remain open.
- No changes to main, no Exchange or deployment, no release tag. The starter does not establish Mule 4.9 compatibility.

## M7.1 compatibility retry

The branch workflow downloads the exact Maven 3.9.8 binary distribution,
checks the pinned SHA-512 from the official
[Apache checksum](https://archive.apache.org/dist/maven/maven-3/3.9.8/binaries/apache-maven-3.9.8-bin.tar.gz.sha512),
and checks that Maven reports exactly 3.9.8 running with Java 17 before
the SDK build. This tests the documented minimum version as an isolated
diagnostic, not a production recommendation. The earlier run remains
the historical baseline; a new run must demonstrate a fix. The actual
candidate JAR is archived (when produced), not deployed or published.
