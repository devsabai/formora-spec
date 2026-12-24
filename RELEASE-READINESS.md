# Release Readiness — Initial 1.0.0 Candidates

- Status: **Not ready for normative release**
- Reviewed: 2026-12-24
- Candidates: Core 1.0.0, Document Extension 1.0.0, Sheet Extension 1.0.0
- Latest CI: [Run #2 — success](https://github.com/devsabai/formora-spec/actions/runs/51565005347)
- Verified commit: `fcb3f8c26415f1c72f97d7fb6cf53d15b234cef8`

## Release gate assessment

| Area | Current evidence | Status |
|---|---|---|
| Accepted architecture | ADR-012 and ADR-023 reconciled | Pass |
| Repository/discovery | README, FORMORA.md, index and index schema authored | Draft complete |
| Core contract | Root, metadata, manifest, types, IDs/references, preservation, security described | Draft; compatibility evaluator and independent-reader tests incomplete |
| Core validation | XSD and Schematron compile and CI fixtures pass | Initial structural/semantic baseline passes |
| Document contract | Main capability groups reconciled | **Blocker:** exhaustive nested content models, cardinality, referenceability and semantic rules incomplete |
| Sheet contract | Data model, types, views and major behaviors described | **Blocker:** formula EBNF, precedence, coercion, function signatures and deterministic evaluation semantics incomplete |
| Error registry/report | Initial registry and report schema authored; Schematron assertion IDs checked against registry | Draft; broader code/report behavior requires test review |
| Conformance | Positive/negative fixtures and lxml-based XSD/Schematron runner pass CI | Initial suite passes |
| Preservation | Unknown namespace, comment, PI, CDATA and DTD fixtures authored | **Blocker:** no real preservation-capable Reader/Writer round-trip harness exists |
| Security | Secure parser profile documented and CI parser configured | Draft; adversarial resource-limit, XInclude and external-access tests incomplete |
| Independent interoperability | No independent third-party implementation has been tested | **Blocker** |
| Public license/IP policy | No repository license or formal IP/trademark policy selected | **Blocker** |

## Decision

Do not create or push normative release tags for Core 1.0.0, Document 1.0.0, or Sheet 1.0.0 yet. Keep the index and all candidate artifacts marked `draft`.

The initial repository CI verifies:
- JSON parsing and index artifact references.
- Error-code registry uniqueness and Schematron assertion-code coverage.
- XML declaration, UTF-8 decoding, XML well-formedness, and DTD fixture isolation.
- Compilation of Core, Document, Sheet, and Validation Report XSDs.
- Compilation of Core, Document, and Sheet ISO Schematron rule sets.
- Positive and negative fixture expectations.

CI does **not** prove full nested Document/Sheet semantics, Core range satisfiability/dependency resolution, hostile-input resource limits, or preservation through an actual external writer.

This is not a rejection of the approved roadmap. Phase 7's readiness assessment is complete and has found specific release blockers. The next work is to close those blockers, rerun CI, and repeat the release assessment. The owner delegated gate decisions; this decision protects the accepted requirement that published standards be precise, testable, and safe for independent writers.

## Required work before release

1. Complete Document nested content models, cardinalities, references, and validation rules.
2. Complete the Sheet formula language: EBNF, precedence, typing/coercion, function signatures, date/time behavior, and deterministic test vectors.
3. Implement and test Core version-range evaluation, compatibility checking, extension dependency resolution, and cycle detection.
4. Add a preservation-capable Reader/Writer round-trip harness for unknown elements/attributes/namespaces, comments, processing instructions, and CDATA character content.
5. Complete adversarial security tests for DTD/entity expansion, XInclude, resource limits, and external access prohibition.
6. Have an independent implementer review the standards and build/read representative files without Formora runtime.
7. Settle and publish a repository license and IP/trademark policy.
8. Reconcile normative requirements, error codes, schemas, fixtures, and machine index.
9. Only then update status to released and create immutable tags.
