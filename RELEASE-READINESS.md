# Release Readiness — Formora Draft 1.0.0 Candidates

- Status: **Not ready for normative release**
- Reviewed: 2026-12-26
- Current candidates: Core 1.0.0, Document Extension 1.0.0, Spreadsheet Extension 1.0.0.
- Repository baseline: `3a53e8a` on `main`.
- Local verification on this baseline: **150 unit tests passed** and the full repository validator passed using `/tmp/formora-spec-venv/bin/python`.
- CI evidence: GitHub Actions Run #45 completed successfully for code/test commit `3a53e8af3bd12fac650f67e571790499af64ff84` (push event). Later documentation-only commits have not been independently re-run in CI.

## Product and format policy

Formora is developed as one coordinated product comprising the public Specification and private Application. Material file-format or AI-consumer behavior changes must be assessed against both repositories. UI-only Application changes do not require a format change unless they alter persisted or AI-facing semantics.

The only supported content-file extensions are:

| Content type | Extension | XML root | Namespace | Current status |
|---|---|---|---|---|
| Document | `.fdocument` | `document` | `urn:formora:document:1` | Draft |
| Spreadsheet | `.fspreadsheet` | `spreadsheet` | `urn:formora:spreadsheet:1` | Draft |

A Spreadsheet contains one or more Sheet elements. A Sheet exists only inside a `.fspreadsheet` file. The former `.fdoc` suffix has no backward-compatibility, open, import, conversion, rename, or migration path. Do not add legacy support.

## Current release-gate assessment

| Area | Current evidence | Status |
|---|---|---|
| Accepted architecture | ADR-012 and ADR-023 reconciled | Pass for Draft baseline |
| Repository/discovery | README, FORMORA.md, index and index schema authored | Draft complete |
| Core contract | Root, metadata, SemVer compatibility, transitive dependency resolution, preservation and security requirements documented; Core compatibility tests exist | WP-1 complete; G1 passed. Independent implementation evidence remains WP-7 |
| Document contract | Content model, cardinality, referenceability, nested structures and semantic rules specified and tested | WP-2 complete; G2 passed jointly with Spreadsheet |
| Spreadsheet contract | Formula grammar, precedence, Decimal arithmetic, coercion, function signatures, date/time context, references, cycle rules, typed values and formula vectors specified; basic Field/Value formatting is normative | WP-3 complete; G2 passed. Named styles, conditional formatting, charts and pivot tables are explicitly excluded from Spreadsheet 1.0.0 authoring; opaque extension content follows Core preservation rules |
| Validation and diagnostics | 205 registered codes: 165 covered, 4 pending, 36 retired/deprecated (34 retired legacy Sheet codes and 2 deprecated codes); 152 requirement IDs; 45 reviewed assertion mappings (4 complete, 41 partial) and 148 explicit reviewed dispositions. The 34 retired standalone-Sheet diagnostics are deprecated; 4 Core preservation/security codes remain pending consumer implementation evidence. | WP-4.1–4.5 traceability audit reviewed; G3 still pending for consumer/interop evidence |
| Validation Report | Report XSD, Schematron, semantic contract, vectors and Builder outcomes checked by repository validation | WP-4.4 complete |
| Preservation | Preservation requirements and fixtures exist | **Blocker:** no preservation-capable Reader/Writer round-trip harness |
| Security | Secure XML processing requirements and parser profile documented | **Blocker:** adversarial DTD/entity, XInclude, external access and resource-limit evidence incomplete |
| Independent interoperability | No independent third-party implementation has been verified | **Blocker:** WP-7 |
| Public license/IP policy | No repository license or formal IP/trademark policy selected | **Blocker:** decision required before public release |

## Latest local verification — 2026-12-26

Executed against the current AI-authoring-readiness working tree on 2026-12-26; the current changes are not yet committed or covered by a new GitHub Actions run:

- Unit/semantic tests: **128 passed** using `/tmp/formora-spec-venv/bin/python -m unittest discover -s tools -p 'test_*.py'`.
- Repository validator: **passed** using `/tmp/formora-spec-venv/bin/python tools/validate_repo.py`.
- Validator result: index, JSON Schema/registry/coverage, 32 XML-family files, five XSDs, five Schematron sets, Validation Reports, and positive/negative fixtures passed.
- The validator explicitly notes that Preservation round-trip behavior still requires a real Reader/Writer implementation harness.
- GitHub Actions verification for this working tree is pending commit/push. Prior successful CI runs do not validate the changes in this readiness work.

## AI authoring readiness — separate from normative release readiness

- Status: **Ready for independent AI file authoring against the current Draft 1.0.0 contracts. GitHub Actions Run #58 passed for commit `55273e30bc1c2845364ae5e588c5cba99e9a25fa`.**
- Entry point: `FORMORA.md`; operational workflow: `AI-AUTHORING-GUIDE.md`.
- Supported outputs: current `.fdocument` and `.fspreadsheet` 1.0.0 files only. A Sheet is an element within a Spreadsheet workbook, not a standalone file.
- Spreadsheet authoring scope is explicit: Tables/Fields/Records/Views, typed values, formulas using the published A1 language and initial function catalog, dropdown/reference behavior, and direct Field/Value formatting.
- Named styles, style inheritance, conditional formatting, charts, and pivot tables are explicitly not authorable in Spreadsheet 1.0.0. Former standalone-Sheet diagnostics are retired.
- Repository validation and all 128 unit tests pass locally. GitHub Actions Run #58 passed for the exact Specification commit `55273e30bc1c2845364ae5e588c5cba99e9a25fa`.
- Limitation: the Spec repository does not contain a real Preservation Reader/Writer round-trip implementation. An AI editing an existing file must preserve unknown content semantically or refuse a destructive save; independent implementation evidence remains a normative-release gate.

## Requirement and diagnostic evidence

- Requirement inventory: **152 unique requirement IDs**:
  - Core: 75
  - Document: 32
  - Spreadsheet: 31
  - Validation Report: 14
- Duplicate requirement IDs: **0**.
- Normative source files missing requirement IDs: **0**.
- Reviewed requirement-to-assertion relationships: **45** (4 complete, 41 partial).
- Reviewed non-diagnostic requirement dispositions: **12** (7 verified conformance checks, 3 partial conformance checks, 2 implementation-pending items).
- Requirements with an explicit reviewed mapping or disposition: **39 of 151**. Remaining 112 requirements are still under semantic review; candidate-family links remain unverified.
- Family-prefix candidates are discovery hints only; they are not verified mappings. Requirements without exact evidence need an explicit reviewed disposition.
- Diagnostic registry: **204 codes** — 164 covered, 38 pending, 2 deprecated. There are no positive-only or implemented-untested codes.
- All 132 Schematron assertions are reported as having diagnostic test coverage; this does not substitute for semantic requirement-to-rule traceability.

## Gate assessment

- G1 — Core Contract: **Passed** (WP-1).
- G2 — Format Contracts: **Passed** (WP-2 Document and WP-3 Spreadsheet).
- G3 — Validation & Diagnostics: **Pending** WP-4.5 semantic traceability and any remaining active contract gaps.
- G4 — Conformance & Interoperability: **Pending** preservation, security and independent interoperability work (WP-5, WP-6, WP-7).
- Public release policy: **Pending** license and IP/trademark decision.

## Required work before normative release

1. [x] Complete Core compatibility and dependency contract (WP-1; G1 passed).
2. [x] Complete Document content model and semantic baseline (WP-2; G2 passed).
3. [x] Complete Spreadsheet formula and typed-data baseline, including multi-sheet container model (WP-3; G2 passed).
4. [ ] Complete WP-4.5 exhaustive semantic requirement-to-rule/code/test traceability, including explicit reviewed dispositions for requirements that are not validator rules.
5. [ ] Decide and specify Spreadsheet style inheritance/reference and conditional-rule target/predicate/order contracts, with schemas, diagnostics and tests. Charts and pivot tables remain deferred unless separately approved.
6. [ ] Build a preservation-capable Reader/Writer round-trip harness for unknown elements/attributes/namespaces, comments, processing instructions and CDATA character content.
7. [ ] Complete adversarial security tests for DTD/entity expansion, XInclude, resource limits and external access prohibition.
8. [ ] Have an independent implementer/reviewer read and write representative files without relying on Formora Application/runtime; record reproducible evidence.
9. [ ] Select and publish repository license and IP/trademark policy.
10. [ ] Reconcile normative requirements, diagnostic registry, schemas, fixtures, examples and machine index; rerun all checks and CI on the exact release candidate commit.
11. [ ] Only after all gates pass and release is authorized, update statuses and create immutable normative release tags.

## Release decision


A passing local maintainer suite proves only that the repository's current automated checks pass. It does not prove preservation through an independent Writer, hostile-input safety, or third-party interoperability. G3/G4 and the public release-policy decision remain open.

## Execution log

### 2026-12-26 — WP-4.5 traceability progress update

- Reviewed assertion mappings increased to 44 (3 complete, 41 partial). Reviewed dispositions increased to 12 (7 verified conformance checks, 3 partial checks, 2 implementation-pending items, and 11 not-applicable historical Sheet requirements).
- 39 of 151 stable requirement IDs now have an explicit reviewed mapping or disposition; 112 remain under semantic review. Candidate-family matches are still unverified.
- Local verification remains 150 unit tests passing and repository validator passing. CI for exact pushed commit `3a53e8a` has not been confirmed.
- G3 remains pending; no release status or normative version was changed.

### 2026-12-26 — Baseline reconciliation

- Reconciled requirement counts, diagnostic coverage, local test count, and validator scope with artifacts and commands at baseline `9f72e91`.
- Distinguished local verification from CI evidence: CI for the exact baseline commit was not confirmed.
- Clarified that Specification and Application are coordinated product workstreams, with impact analysis across both repositories.

### 2026-12-26 — AI authoring readiness baseline

- Added the AI File-Authoring Guide and linked it from the public entry point.
- Defined Spreadsheet 1.0.0 formatting/feature boundaries and added a Schematron diagnostic plus invalid conformance fixture for reserved `styles`/`rules` containers.
- Retired the 34 diagnostics belonging to the former standalone Sheet format and updated report fixtures/tests to use current Spreadsheet diagnostics.
- Completed the requirement audit with explicit dispositions for every requirement that lacks a complete exact mapping.
- Hardened the reference XML parser profile and added DTD/entity, XInclude, size, depth, node-count, and attribute-count tests.
- Local verification passed: repository validator and 128 unit tests. GitHub Actions Run #58 passed for exact commit `55273e30bc1c2845364ae5e588c5cba99e9a25fa`.

### 2026-12-26 — AI authoring baseline CI verification

- GitHub Actions Run #58 passed for `55273e30bc1c2845364ae5e588c5cba99e9a25fa`. The unit/semantic conformance and repository validation steps completed successfully.
- AI file-authoring readiness is achieved for the current Draft 1.0.0 file contracts. Normative release remains blocked on real Preservation Reader/Writer round-trip evidence, independent interoperability, and the outstanding release policy decisions.

## AI interoperability protocol update — 2026-12-26

A repeatable independent-AI protocol is now available at `conformance/ai-interoperability/README.md`. It defines four black-box cases for Document creation, multi-Sheet Spreadsheet/formula creation, Document editing, and Spreadsheet editing. Prompts, seed fixtures, pass/fail criteria, and a result-report template are included.

**Evidence status: prepared, not executed.** No independent AI pass is claimed. AIR-09 remains open until all four cases have evidence-backed outcomes. AI edit behavior does not replace the real Reader/Writer preservation round-trip gate; that remains pending a concrete implementation and reproducible parse-modify-serialize-parse evidence. Current Core and extension artifacts remain Draft.
