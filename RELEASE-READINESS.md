# Release Readiness — Initial 1.0.0 Candidates

- Status: **Not ready for normative release**
- Reviewed: 2026-12-24
- Candidates: Core 1.0.0, Document Extension 1.0.0, Sheet Extension 1.0.0
- Latest CI: [Run #4 — success](https://github.com/devsabai/formora-spec/actions/runs/51569090784)
- Verified commit: `c0e7c47b7a0ae2333b46182b9820a9c50a76b5cc`

## Release gate assessment

| Area | Current evidence | Status |
|---|---|---|
| Accepted architecture | ADR-012 and ADR-023 reconciled | Pass |
| Repository/discovery | README, FORMORA.md, index and index schema authored | Draft complete |
| Core contract | Root, metadata, SemVer compatibility evaluator, transitive dependency resolver, preservation, and security contract described; 17 Core compatibility tests pass (30 total unit tests) | WP-1 complete; G1 passed. Independent interoperability review remains WP-7 |
| Core validation | XSD and Schematron compile; compatibility and dependency semantic tests pass in CI Run #4 | Draft validation baseline passes |
| Document contract | Main capability groups reconciled | **Blocker:** exhaustive nested content models, cardinality, referenceability and semantic rules incomplete |
| Sheet contract | Data model, types, views and major behaviors described | **Blocker:** formula EBNF, precedence, coercion, function signatures and deterministic evaluation semantics incomplete |
| Error registry/report | Initial registry and report schema authored; Schematron assertion IDs checked against registry | Draft; broader code/report behavior requires test review |
| Conformance | Positive/negative fixtures, Core range vectors, and dependency graph tests pass in CI Run #4 | Initial suite passes; preservation Writer harness remains a blocker |
| Preservation | Unknown namespace, comment, PI, CDATA and DTD fixtures authored | **Blocker:** no real preservation-capable Reader/Writer round-trip harness exists |
| Security | Secure parser profile documented and CI parser configured | Draft; adversarial resource-limit, XInclude and external-access tests incomplete |
| Independent interoperability | No independent third-party implementation has been tested | **Blocker** |
| Public license/IP policy | No repository license or formal IP/trademark policy selected | **Blocker** |

## WP-1 completion record

- Status: **Complete — G1 passed**
- Commit: `c0e7c47b7a0ae2333b46182b9820a9c50a76b5cc`
- CI: [Run #4 — success](https://github.com/devsabai/formora-spec/actions/runs/51569090784)
- Added deterministic SemVer/Core Version Range evaluation, prerelease/build precedence, satisfiability checks, transitive dependency resolution, explicit Draft selection, optional/required behavior, cycle detection, index/manifest consistency checks, and stable diagnostic codes.
- 17 Core compatibility tests and 30 total unit tests passed locally. Full XML/XSD/Schematron validation is pending CI because lxml is unavailable in the local Serena environment.
- Core remains Draft pending the independent interoperability review and the remaining release gates.

## Decision

Do not create or push normative release tags for Core 1.0.0, Document 1.0.0, or Sheet 1.0.0 yet. Keep the index and all candidate artifacts marked `draft`.

The initial repository CI verifies:
- JSON parsing and index artifact references.
- Error-code registry uniqueness and Schematron assertion-code coverage.
- XML declaration, UTF-8 decoding, XML well-formedness, and DTD fixture isolation.
- Compilation of Core, Document, Sheet, and Validation Report XSDs.
- Compilation of Core, Document, and Sheet ISO Schematron rule sets.
- Positive and negative fixture expectations.

CI does **not** prove full nested Document/Sheet semantics, hostile-input resource limits, independent interoperability, or preservation through an actual external Writer.

This is not a rejection of the approved roadmap. Phase 7's readiness assessment is complete and has found specific release blockers. The next work is to close those blockers, rerun CI, and repeat the release assessment. The owner delegated gate decisions; this decision protects the accepted requirement that published standards be precise, testable, and safe for independent writers.

## Required work before release

1. Complete Document nested content models, cardinalities, references, and validation rules.
2. Complete the Sheet formula language: EBNF, precedence, typing/coercion, function signatures, date/time behavior, and deterministic test vectors.
3. [x] Implement and test Core version-range evaluation, compatibility checking, extension dependency resolution, and cycle detection (WP-1; CI Run #4 passed).
4. Add a preservation-capable Reader/Writer round-trip harness for unknown elements/attributes/namespaces, comments, processing instructions, and CDATA character content.
5. Complete adversarial security tests for DTD/entity expansion, XInclude, resource limits, and external access prohibition.
6. Have an independent implementer review the standards and build/read representative files without Formora runtime.
7. Settle and publish a repository license and IP/trademark policy.
8. Reconcile normative requirements, error codes, schemas, fixtures, and machine index.
9. Only then update status to released and create immutable tags.
