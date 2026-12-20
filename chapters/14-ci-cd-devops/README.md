# Chapter 14 — CI/CD and DevOps for MuleSoft Connectors (page 110)

## Artifact integrity exercise

```sh
python3 scripts/verify.py
python3 chapters/14-ci-cd-devops/offline/check_digest.py PACKAGE_PATH APPROVED_SHA256
```

The SHA-256 gate reads a file in 64 KiB blocks and fails on invalid digest,
missing path or mismatch. Its tests use synthetic data, including the known
SHA-256 of abc and a multi-chunk file. The expected checksum must come from
an independent trusted release record. Matching bytes do not prove
provenance, correct functionality, or signature validity.

## Manual-only offline CI

The repository workflow at
[.github/workflows/offline-ci.yml](../../.github/workflows/offline-ci.yml)
is intended to be run manually from the GitHub Actions tab. It uses Java 17,
Python 3.12, read-only repository permissions, no credential persistence
and a fail-on-error regression command, then archives the offline log.
Action references were resolved to full commit SHAs from the corresponding
official action repositories; they have not been independently audited.
Runner image and JDK/Python patch levels can change; the log records versions.
No deployment or secrets are used. No push or PR trigger is enabled to
avoid unsolicited Actions consumption. The separate manual-only offline workflow was not executed. The isolated [M7.1 SDK qualification](../../docs/m7-qualification.md) did run in GitHub Actions and passed strict Java 17 offline checks, actual SDK starter packaging and SBOM generation.

## SDK CI and release templates — inactive

The two book examples under workflow-examples/ are deliberately **not**
active GitHub workflows. They assume a generated root SDK project and a
Maven Wrapper, neither of which is yet qualified. Adapt paths, pin and
check wrapper distribution/wrapper digests, SDK, plugins and compatible
runtime versions. Build the actual connector and a consumer app in a clean
trusted workspace. Archive real SDK, Surefire and MUnit reports. Generate
and scan an actual resolved-dependency SBOM; determine license compliance
and reconcile the contents of the packaged plugin. The Chapter 4 starter SBOM exists; no vulnerability or licensing scan is claimed. The integrated production artifact has not been built.

Do not enable the release example simply because its tag check succeeds:
the source tag, full tested artifact, provenance, GAV, target organization,
region, approval, protected environment and replay/rebuild equivalence all
need verification. Publication and application deployment remain separate.
See [release checklist](../../docs/release-checklist.md).

References: [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use),
[Maven Wrapper](https://maven.apache.org/tools/wrapper/),
[MUnit Maven plugin](https://docs.mulesoft.com/munit/latest/munit-maven-plugin),
[CycloneDX Maven plugin](https://cyclonedx.github.io/cyclonedx-maven-plugin/).
