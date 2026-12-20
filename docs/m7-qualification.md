# M7: qualification candidate, not a release

Status: release blocked. Main remains at M6 until the release gate is reviewed.

This isolated branch adds a Chapter 4 SDK starter qualification lane. It establishes a clean exact source checkout, Java/Javac 17 and Maven >=3.9.8; executes the strict offline suite; runs Maven clean verify; checks five named repository JUnit tests; verifies plugin descriptor and Java 17 bytecode; and captures a dependency tree and CycloneDX SBOM. The latter is an inventory, not confirmation of vulnerability clearance.

The branch workflow is deliberately scoped to a push changing its own workflow file on qualification/m7; it neither deploys nor publishes to Exchange. Logs and evidence are retained as an Actions artifact. The original main workflow remains unchanged.

Local limitations: this workspace has a reduced Java 21 environment without javac or Maven. Reduced-JRE tests verify a portable teaching subset and target bytecode only; do not certify Java 17 API compatibility. A hosted or suitably equipped local qualification is required.

Remaining release gates: actual SDK plugin build and inspection; assembled connector integration beyond the starter; licensed Mule runtime and MUnit or SDK functional tests; security/dependency advisory review; source and message source validation; documentation and version compatibility (4.9 is not established by the 4.11.0 starter minimum); Exchange acceptance; and a clean reproducible release. No production tag, deployment or publication is authorized by this candidate.
