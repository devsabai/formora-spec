# Release Readiness — Initial 1.0.0 Candidates

- Status: **Not ready for normative release**
- Reviewed: 2026-12-25
- Candidates: Core 1.0.0, Document Extension 1.0.0, Sheet Extension 1.0.0
- Latest CI: [Run #21 — success](https://github.com/devsabai/formora-spec/actions/runs/51756754095)
- Verified commit: `f60520c9fb816087dda9c91a5a0bd464bae94cdc`

## Release gate assessment

| Area | Current evidence | Status |
|---|---|---|
| Accepted architecture | ADR-012 and ADR-023 reconciled | Pass |
| Repository/discovery | README, FORMORA.md, index and index schema authored | Draft complete |
| Core contract | Root, metadata, SemVer compatibility evaluator, transitive dependency resolver, preservation, and security contract described; 17 Core compatibility tests pass | WP-1 complete; G1 passed. Independent interoperability review remains WP-7 |
| Core validation | XSD and Schematron compile; Core, Document, and Sheet semantic tests pass in CI Run #13 | Draft validation baseline passes |
| Document contract | Complete content model, cardinality, referenceability, nested structures, and semantic rules; 14 Document semantic tests | WP-2 complete; G2 passed jointly with WP-3 |
| Sheet contract | Formula grammar, precedence, Decimal arithmetic, coercion, function signatures, date/time context, references, cycle rules, typed values, and formula vectors; 19 formula and 17 Sheet semantic tests | WP-3 complete; G2 passed. Style/rule/chart/pivot validation remains WP-4 |
| Error registry/report | Initial registry and report schema authored; Schematron assertion IDs checked against registry | Draft; broader code/report behavior requires test review |
| Conformance | Core range, Document semantic, Sheet formula, and Sheet semantic vectors pass in CI Run #13 | Initial suites pass; preservation Writer harness remains a blocker |
| Preservation | Unknown namespace, comment, PI, CDATA and DTD fixtures authored | **Blocker:** no real preservation-capable Reader/Writer round-trip harness exists |
| Security | Secure parser profile documented and CI parser configured | Draft; adversarial resource-limit, XInclude and external-access tests incomplete |
| Independent interoperability | No independent third-party implementation has been tested | **Blocker** |
| Public license/IP policy | No repository license or formal IP/trademark policy selected | **Blocker** |

## WP-1 completion record

- Status: **Complete — G1 passed**
- Commit: `c0e7c47b7a0ae2333b46182b9820a9c50a76b5cc`
- CI: [Run #4 — success](https://github.com/devsabai/formora-spec/actions/runs/51569090784)
- Added deterministic SemVer/Core Version Range evaluation, prerelease/build precedence, satisfiability checks, transitive dependency resolution, explicit Draft selection, optional/required behavior, cycle detection, index/manifest consistency checks, and stable diagnostic codes.
- 17 Core compatibility tests passed locally. Full XML/XSD/Schematron validation passed in CI Run #11.
- Core remains Draft pending the independent interoperability review and the remaining release gates.

## WP-2 completion record

- Status: Complete — Document content model and semantic baseline implemented
- Commit: 1a9bc97661f3049970561dcdd2f615f3577277c2
- CI: [Run #11 — success](https://github.com/devsabai/formora-spec/actions/runs/51593860412)
- The specification defines the root envelope/order, addressable objects and references, nested content/cardinality, inline/block models, styles, lists, tables/grid spans, assets, Text Boxes, page/layout inheritance, headers/footers, footnotes/citations/generated content, extension points, and validation rules.
- Added namespace-scoped semantic validation and regression coverage for foreign extension name collisions and malformed table column indexes.
- 14 Document semantic tests and 31 total unit tests pass locally; CI Run #11 passed repository validation, including XSD/Schematron compilation and fixture checks.
- G2 passed after WP-3 completed the Sheet format contract.

## WP-3 completion record

- Status: Complete — Sheet Formula Language and typed data semantic baseline implemented; G2 passed.
- Commit: 593f3330c249378da2c1bfdc8f455ae0d16b0c75
- CI: [Run #13 — success](https://github.com/devsabai/formora-spec/actions/runs/51597883298)
- Published the Formula Language 1.0 grammar, precedence/associativity, strict typed operators, Decimal precision/range, Blank/error behavior, standard function catalogue, explicit fixed-offset date/time context, stable-ID references, named ranges, and cycle semantics.
- Added a standard-library reference parser/evaluator and deterministic formula vectors. Parsing remains separate from evaluation; formulas are not executed on open or structural validation.
- Added Sheet semantic validation for normalized names, typed values, required/unique fields, references, formula grammar/bindings/cycles, and default views.
- 19 Formula tests and 17 Sheet semantic tests pass; 67 total unit tests pass locally. CI Run #13 passed the full repository validation job.
- Remaining Sheet style/rule/chart/pivot binding validation is assigned to WP-4; actual preservation Writer behavior remains WP-5.

## WP-4 execution status — 2026-12-25

- Status: **In progress — audit baseline established**. See [WP-4-PLAN.md](WP-4-PLAN.md) for work packages and acceptance criteria.
- Current local unit/semantic suite: **116 tests passed**. GitHub Actions Run #21 passed on commit `f60520c9fb816087dda9c91a5a0bd464bae94cdc`. Full repository validation passes in the isolated `/tmp/formora-spec-venv` environment with lxml/jsonschema.
- Current diagnostic coverage inventory: 195 registered codes — **189 covered**, 0 positive-only, 0 implemented-untested, 4 pending (preservation/security), and 2 deprecated.
- Core: 38 covered, 4 pending, 2 deprecated; all active Core codes have direct coverage. Document: all 80 codes covered with no active gaps. Legacy Sheet: all 40 active codes covered, including `SHEET-FORMULA-006`. Spreadsheet: all 31 active codes covered.
- All 118 Schematron assertions now have negative diagnostic test coverage; all assertion IDs map to registered diagnostics. The inventory is reproducibly generated and a regression test detects drift.
- Local full repository validation passes: index, JSON Schema/registry/coverage, 30 XML-family files, four XSDs, four Schematron sets, validation reports, and positive/negative fixtures.
- All 28 Sheet Schematron assertions and all active Core/Document Schematron assertions have exact failed-diagnostic-ID tests. Document overlapping rule contexts were separated into independent patterns so all assertions execute.
- WP-4.2 (Core/Document diagnostics) **Complete**. WP-4.3 has closed the `SHEET-FORMULA-006` test gap, but style/rule/chart/pivot semantic behavior remains deferred because the current normative specification does not define their XML structures/binding contracts and the registry has no dedicated diagnostics. WP-4.3 is therefore still **In progress**. WP-4.4 Validation Report contract verification is **Complete**: every report vector and Builder outcome is checked through XSD, Schematron, and semantic contract, and the repository validator/CI consumes the report vector catalog. WP-4.5 has an initial requirement inventory and candidate-link audit, but exhaustive semantic traceability remains open: 75 Core requirement IDs are inventoried; Document, Sheet, and Validation Report still lack stable requirement IDs. Candidate links are explicitly unverified. G3 remains **Pending**. No release status or normative version tags are changed.

## Gate assessment

- G1 — Core Contract: **Passed** (WP-1).
- G2 — Format Contracts: **Passed** (WP-2 and WP-3).
- G3 — Validation & Diagnostics: Pending WP-4.
- G4 — Conformance & Interoperability: Pending WP-5, WP-6, and WP-7.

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

1. [x] Complete Document nested content models, cardinalities, references, and validation rules (WP-2; CI Run #11 passed).
2. [x] Complete the Sheet formula language, typing/coercion, function signatures, date/time behavior, and deterministic test vectors (WP-3; CI Run #13 passed).
3. [x] Implement and test Core version-range evaluation, compatibility checking, extension dependency resolution, and cycle detection (WP-1; CI Run #4 passed).
4. Add a preservation-capable Reader/Writer round-trip harness for unknown elements/attributes/namespaces, comments, processing instructions, and CDATA character content.
5. Complete adversarial security tests for DTD/entity expansion, XInclude, resource limits, and external access prohibition.
6. Have an independent implementer review the standards and build/read representative files without Formora runtime.
7. Settle and publish a repository license and IP/trademark policy.
8. Reconcile normative requirements, error codes, schemas, fixtures, and machine index.
9. Only then update status to released and create immutable tags.

### WP-4.3 semantic coverage update — 2026-12-25

- Local unit/semantic suite: **113 tests passed**. Full repository validator and `git diff --check` pass.
- Coverage: **189/195 covered**, 4 pending preservation/security, 2 deprecated; no positive-only or implemented-untested codes. All 40 legacy Sheet and 31 Spreadsheet active codes are covered.
- Added positive/negative semantic tests for `SHEET-FORMULA-006`.
- Style/rule/chart/pivot validation remains an explicit gap: the specification currently provides high-level prose only, the Sheet XSD uses a broad wildcard for Sheet vocabulary, and the registry defines no dedicated diagnostics. Normative XML structures and binding semantics must be designed before implementation.
- WP-4.3 remains in progress; G3 remains pending.

### WP-4.4 Validation Report contract update — 2026-12-25

- All published report vectors now run through XSD, Schematron, semantic contract, and expected status assertions.
- Builder-generated valid, invalid, indeterminate, and optional-skip reports are checked against all three contract layers.
- `tools/validate_repo.py` now reads `conformance/validation/report-vectors.json` rather than a hard-coded fixture list and checks each vector end-to-end. The existing CI workflow executes both the full test suite and repository validator.
- Registry severity, historical deprecated-code acceptance, current Builder deprecated-code rejection, replacement integrity, stage/profile/status/summary constraints are covered.
- Verification: 113 tests pass; repository validator and `git diff --check` pass. WP-4.4 complete; WP-4.5 remains open.

### WP-4.5 requirement traceability audit baseline — 2026-12-25

- Added a reproducible requirement inventory at `validation/rules/requirement-traceability.json`; it records all 75 unique Core requirement IDs with source line and statement.
- Document, Sheet, and Validation Report contain 51, 21, and 29 normative keyword occurrences respectively but currently no stable requirement IDs. These counts are keyword occurrences, not unique requirement counts.
- Diagnostic links are candidate family-prefix matches only and remain unverified; 24 Core requirements have no family-matched diagnostic candidate. The audit and test suite prevent candidate links from being mistaken for verified mappings.
- `tools/validate_repo.py` now rejects stale traceability audit output. Full semantic review, stable IDs for the three remaining normative specifications, and explicit dispositions for unmapped requirements remain required.
- Current local suite: **116 tests passed**; full repository validator and `git diff --check` pass. GitHub Actions [Run #21](https://github.com/devsabai/formora-spec/actions/runs/51756754095) passed on `f60520c9fb816087dda9c91a5a0bd464bae94cdc`. WP-4.5 and G3 remain pending.


## Latest handoff revalidation — 2026-12-25

The preceding WP-4 metrics above are historical snapshots and are superseded by this revalidation of commit `cbf2047`:

- Local unit/semantic suite: **142 tests passed** using the isolated `/tmp/formora-spec-venv` environment.
- Full repository validator: **passed** — index, JSON Schema/registry/coverage, 46 XML-family files, five XSDs, five Schematron sets, validation reports, and positive/negative fixtures.
- `git diff --check`: passed.
- Diagnostic registry: **195 codes** — 189 covered, 4 pending preservation/security, 2 deprecated; zero positive-only and zero implemented-untested codes.
- Requirement inventory: **151 unique IDs** — 75 Core, 32 Document, 11 legacy Sheet, 19 Spreadsheet, 14 Validation Report; no duplicates and no normative source without IDs.
- Requirement mapping audit remains incomplete: 51 links are family-based candidates requiring semantic review; 100 requirements have no family match and require an explicit reviewed disposition. No candidate is treated as verified.
- G3 remains **Pending** until WP-4.5 semantic traceability is complete and CI passes on the exact resulting commit. G4/G5 blockers remain unchanged; all candidates remain Draft and no release tags are authorized.


### WP-4.5 progress update — 2026-12-25

- The reviewed traceability register now contains **3 exact mappings**: 1 complete and 2 partial. Each is checked against the assertion inventory's exact normative fragment, Schematron source path, and test paths; the generator also verifies evidence-file existence.
- Partial mappings are explicitly scoped to one clause and do not imply complete parent-requirement coverage.
- Local suite: **144 tests passed**; repository validator passed; `git diff --check` passed.
- WP-4.5 remains open and G3 remains Pending. The rest of the requirement inventory still needs semantic mappings or explicit reviewed dispositions; no Stable release or tag is authorized.
