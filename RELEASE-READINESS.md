# Release Readiness — Initial 1.0.0 Candidates

- Status: **Not ready for normative release**
- Reviewed: 2026-12-24
- Candidates: Core 1.0.0, Document Extension 1.0.0, Sheet Extension 1.0.0

## Release gate assessment

| Area | Current evidence | Status |
|---|---|---|
| Accepted architecture | ADR-012 and ADR-023 reconciled | Pass |
| Repository/discovery | README, FORMORA.md, index and index schema authored | Draft complete |
| Core contract | Root, metadata, manifest, types, IDs/references, preservation, security described | Draft; compatibility evaluator tests incomplete |
| Core validation | XSD and Schematron authored | Awaiting CI execution and independent schema review |
| Document contract | Main capability groups reconciled | **Blocker:** exhaustive nested content models, cardinality, referenceability and semantic rules incomplete |
| Sheet contract | Data model, types, views and major behaviors described | **Blocker:** formula EBNF, precedence, coercion, function signatures and deterministic evaluation semantics incomplete |
| Error registry/report | Initial registry and report schema authored | Draft; code coverage and report behavior require test review |
| Conformance | Positive/negative XML fixtures and runner authored | Awaiting CI execution |
| Preservation | Unknown namespace, comment, PI, CDATA and DTD fixtures authored | **Blocker:** no real preservation-capable Reader/Writer round-trip harness exists |
| Security | Secure parser profile documented and CI parser configured | Draft; adversarial resource-limit test coverage incomplete |
| Independent interoperability | No independent third-party implementation has been tested | **Blocker** |

## Decision

Do not create or push normative release tags for Core 1.0.0, Document 1.0.0, or Sheet 1.0.0 yet. Keep the index and all candidate artifacts marked `draft`.

This is not a rejection of the approved roadmap. Phase 7's readiness assessment is complete and has found specific release blockers. The next work is to close those blockers, rerun CI, and repeat the release assessment. The project owner delegated gate decisions; this decision protects the accepted requirement that published standards be precise, testable, and safe for independent writers.

## Required work before release

1. Run the repository CI and resolve all XSD/Schematron/fixture failures.
2. Complete the Document nested content model and its schemas/rules.
3. Complete the Sheet formula language and conformance vectors.
4. Add a preservation-capable read/write round-trip harness and verify unknown-content semantic preservation.
5. Complete security tests for DTD/entity expansion, XInclude, resource limits, and external access prohibition.
6. Have an independent implementer review the standards and build/read representative files without Formora runtime.
7. Reconcile all normative requirements, error codes, schemas, fixtures, and machine index.
8. Only then update status to released and create immutable tags.
