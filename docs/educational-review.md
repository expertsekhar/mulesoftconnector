# Final educational companion review — 20 December 2026

**Education scope: COMPLETE.** All 18 chapter guides have corresponding learning material. Chapters 1–3 are foundation/setup exercises; Chapter 4 is an actual SDK starter; Chapters 5–18 use separate offline labs, demonstrations, fixtures and illustrative SDK/XML fragments. The project is not a single integrated production connector or an official certification course.

## Verified evidence
| Check | Outcome |
|---|---|
| Book alignment | All 18 chapter titles, order and start pages reconciled with the 150-page December 2026 book table of contents; Chapter 2 map corrected |
| Chapter material | 18/18 chapter directories and README guides |
| Offline regression | 354 checks passed on full Temurin Java 17 in the hosted M7.1 run; local reduced-JRE regression repeated successfully as a separate smoke check |
| SDK starter | Actual Maven 3.9.8 / SDK parent 1.11.0 clean verify, extension-model generation, packaging and extension validation passed |
| Maven repository unit tests | 5/5 passed, no errors, failures or skips; no MUnit suites executed |
| Actual Chapter 4 plugin | SHA-256 and descriptor independently verified, six Java 17 class files; both Chapter 13 metadata and Chapter 14 digest exercises passed on this JAR |
| Dependency inventory | Dependency tree and CycloneDX 1.6 JSON/XML SBOM, 21 components; not a vulnerability or license scan |
| Repository consistency | Chapter map rows and local Markdown paths checked; tracked JSON/XML/YAML files parsed; basic obvious-credential pattern screen reported no matches (not a full security scan) |
| Reader instructions | Updated current status, exact diagnostic Maven baseline and distinction between verified package and illustrative/runtime examples |

[Exact hosted run](https://github.com/expertsekhar/mulesoftconnector/actions/runs/50627535677) • [Qualification evidence](m7-qualification.md) • [All chapter labs](chapter-map.md)

Download the diagnostic archive from the hosted run while retained (expires 3 January 2027), or rebuild the starter using the instructions in Chapter 4. The example JAR is a SNAPSHOT, not a stable commercial release.

## Scope closure

No further connector features, hosted workflow runs, Mule Runtime or MUnit implementation, Exchange publication, cloud deployment or production release are required for the educational companion. Optional production-readiness topics and [runtime-test plan](m7-runtime-test-plan.md) are kept as learning references, not unfinished educational deliverables. No license has been selected; no open-source or certification claim is made. The book's printed GitHub URL points to this repository; any earlier statement that the repository is empty reflects its initial state and is now obsolete.

Use fictional data and isolated training systems only. Do not deploy the sample as a production connector. The declared Mule minimum 4.11.0 is metadata, not demonstrated runtime compatibility; no Mule 4.9 support is asserted.
