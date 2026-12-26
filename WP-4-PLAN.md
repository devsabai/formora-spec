# WP-4 — Validation and Diagnostics Completion Plan

- Status: **In progress — WP-4.5 semantic traceability review**
- Started: 2026-12-25
- Release gate: G3
- Scope: Core, Document, Sheet, validation-report contracts, diagnostic registry, Schematron assertions, semantic validators, conformance fixtures, and coverage metadata.

## Goal

Make every active normative validation requirement traceable to its specification text, machine-checkable artifact where applicable, stable diagnostic code, and at least one deterministic negative test (plus positive coverage where meaningful). Ensure the repository's validation report and CI accurately reflect the implemented checks. This work does not claim XML preservation round-trip or adversarial security completion; those remain WP-5 and WP-6.

## Baseline (2026-12-25)

- Python unit/semantic suite: **104 tests passed** (python -m unittest discover -s tools -p 'test_*.py' -v).
- Local repository validator: **passed** in an isolated virtual environment with lxml 6.2.1 and jsonschema 4.26.0; the default managed Python environment remains unchanged.
- Diagnostic registry coverage: **164 codes** — 57 covered, 8 positive-only, 93 implemented-untested, 4 pending, 2 deprecated.
- Coverage areas: 3 covered, 4 partial, 4 pending. Document and Sheet have the largest direct-test gaps.
- Working tree was clean at start; base commit: 1b8f7f50b63821dad25f418f0a0492e925f3a649.

## Work plan and acceptance criteria

### WP-4.1 — Reproducible validation environment and inventory

- [x] Record current test and coverage baseline.
- [x] Run repository validation with the same dependency set as CI (isolated virtual environment with lxml/jsonschema).
- [x] Generate a deterministic assertion inventory for Core, Document, Sheet, and Validation Report Schematron.
- [x] Verify every Schematron assertion ID maps to a registered code; inventory currently reports zero unregistered assertions.
- Acceptance: deterministic inventory; no unregistered assertions, missing source references, or stale coverage claims.

### WP-4.2 — Core and Document diagnostic coverage

- [x] Add focused negative diagnostic tests for all active Core and Document Schematron assertions.
- [x] Where semantic validators own rules, assert exact stable diagnostic codes in unit tests.
- [x] Cover nested structures, cardinality, references, style inheritance, tables/grid spans, assets, layout, and extension boundaries.
- [x] Resolve overlapping Document Schematron contexts that prevented header/footer and list/numbering assertions from executing.
- Acceptance: every active Core/Document code is covered by a direct test, semantic vector, or negative conformance fixture; positive-only and implemented-untested counts are zero. **Met:** Core 38 covered (4 pending preservation/security codes and 2 deprecated); Document 80 covered, no active gaps.

### WP-4.3 — Sheet diagnostic coverage

- [x] Add direct negative diagnostic tests for all 28 current Sheet Schematron assertions (root/order, schema, options, data references, IDs, and views).
- [x] Add exact-code positive/negative semantic tests for `SHEET-FORMULA-006` (calculated Fields cannot contain persisted Record values).
- [ ] Define and test normative style inheritance/reference, conditional-rule target/predicate/order, chart source binding, and pivot source/dimension/measure contracts. The current specification only states high-level behavior; the XSD wildcard does not define these structures and the diagnostic registry has no corresponding codes. Do not invent XML shapes or silently treat these requirements as implemented.
- [x] Explicitly record the style/rule/chart/pivot contract gap as deferred pending normative schema and diagnostic design.
- Acceptance: every active Sheet code is covered and style/rule/chart/pivot behavior has explicit tests. **Partially met:** all 40 active Sheet diagnostic codes are covered, including `SHEET-FORMULA-006`; style/rule/chart/pivot behavior remains deferred because its normative XML contracts and stable diagnostics are not yet specified.

### WP-4.4 — Validation report and registry contract

- [x] Verify report XSD, Schematron, semantic contract, and every report vector run in the local repository validator and CI.
- [x] Test diagnostic severity, stage, status, summary counts, deprecation, and replacement behavior against the registry.
- [x] Ensure report examples cover valid, invalid, and indeterminate outcomes.
- Acceptance: report artifacts and executable contract agree; no registry/report mismatch.

### WP-4.5 — Requirement traceability and release gate

- [ ] Build exhaustive, semantically reviewed requirement-to-rule-to-code-to-test traceability (not only code-to-file coverage).
- [x] Generate an initial requirement inventory and candidate-link audit; add regression tests and make the repository validator detect stale audit output.
- [x] Regenerate and validate `validation/rules/coverage.json` from current sources and fixtures (current inventory: 195 codes — 189 covered, 4 pending, 2 deprecated).
- [x] Assign stable requirement IDs across Core (75), Document (32), retired standalone Sheet (11), Spreadsheet (19), and Validation Report (14): 151 unique IDs total.
- [ ] Semantically review each requirement against exact rule/code/test evidence or an explicit reviewed disposition. Current reviewed register: 44 assertion mappings (3 complete, 41 partial) plus 23 reviewed dispositions; family-prefix candidates remain unverified.
- [x] Update RELEASE-READINESS.md with measured counts and CI Run #21 / verified commit evidence.
- [x] Re-run unit tests and full repository validation locally; CI evidence remains pending for the resulting commit.
- Acceptance: G3 passes only when active-code gaps are closed, required traceability is complete, and CI passes on the exact commit.

### 2026-12-26 — File extension policy and AI/maintainer boundary

- Recorded the current supported-format policy: `.fdocument` and `.fspreadsheet` only. `.fdoc` and `.fsheet` have no open, import, conversion, rename, migration, or backward-compatibility path.
- Marked the former standalone Sheet extension `urn:formora:sheet:1` as retired in spec-index.json. Its specification and test artifacts remain historical maintainer material and are not current AI-consumer inputs.
- Removed legacy migration fixtures/vectors and their migration tests. Renamed all active Document conformance fixtures to .fdocument; the active conformance manifest now contains only current Core, Document, and Spreadsheet cases.
- Updated Document/Spreadsheet normative extension policies, current AI entry point, examples/conformance guides, handoff, and the historical transition-plan supersession notice. Added FORMAT-POLICY.md.
- Added MAINTAINER-TOOLS.md to define Python scripts as maintainer/CI utilities, not AI-consumer dependencies or normative format sources. Updated FORMORA.md to direct AI consumers to the normative specifications and published machine-readable contracts.
- Updated the repository validator's supported extension registry to contain only .fdocument and .fspreadsheet; added regression tests that reject .fdoc and .fsheet as unsupported.
- Regenerated requirement traceability, assertion inventory, and diagnostic coverage. Inventory remains 151 requirement records with zero duplicate IDs and zero normative sources missing IDs; 132 Schematron assertions are covered; 195 diagnostic codes remain 189 covered, 4 pending, and 2 deprecated.
- Verification: **144 unit tests passed**; repository validator passed (31 XML-family files, five XSDs, five Schematron sets, index/JSON Schema/registry/coverage, report contracts, and positive/negative fixtures); git diff --check passed. Preservation round-trip still requires a real Reader/Writer harness. WP-4.5 and G3 remain open.

## Execution log

### 2026-12-26 — Handoff/release baseline reconciliation and Core namespace correction

- Reconciled `SESSION-HANDOFF.md` and `RELEASE-READINESS.md` against current repository artifacts and local verification at `9f72e91`; pushed documentation update `e213241`.
- Revalidated the baseline: 144 unit tests passed and the repository validator passed using `/tmp/formora-spec-venv/bin/python`; CI for the exact baseline commit was not confirmed.
- Confirmed the current requirement inventory has 151 unique IDs and the reviewed mapping register has 7 assertion mappings (2 complete, 5 partial). WP-4.5 remains open; family-prefix links are discovery candidates, not verified traceability.
- Corrected the Core XML profile namespace statement: current Document and Spreadsheet namespaces are `urn:formora:document:1` and `urn:formora:spreadsheet:1`; Sheet is an element inside Spreadsheet, not a standalone namespace/file format.
- This namespace correction is Specification-only: the Application repository already contains the current Spreadsheet namespace in its active format guidance and examples; no Application file-format behavior change is proposed.
- Began the next WP-4.5 review slice for `REQ-CORE-XML-001` through `REQ-CORE-XML-006`: added direct parser/profile tests for XML 1.0 declaration, UTF-8 decoding, single-root parsing, registered extension-root matching, and namespace-prefix independence.
- Extended the reviewed traceability register and generator to support evidence-backed dispositions for non-diagnostic conformance checks and implementation-pending requirements. Added six Core XML-profile dispositions: four verified conformance checks, one partial check (UTF-8 Reader behavior; Writer/BOM evidence still outstanding), and one implementation-pending preservation requirement assigned to WP-5.
- Added regression tests to validate disposition IDs, status values, rationale, and evidence paths. The overall audit remains incomplete; these six dispositions do not close WP-4.5 or G3.

### 2026-12-26 — Validation Report requirement traceability review

- Reviewed Validation Report Schematron assertions against the stable `REQ-REPORT-*` statements and their exact test evidence.
- Added six exact assertion mappings: stage uniqueness, issue-to-stage referential integrity, summary-count consistency, UTC-offset presence, skipped-optional-stage informational issue, and required-stage profile declaration.
- Marked only the summary-count mapping complete; the other five mappings are partial because each parent requirement contains additional clauses not established by the linked assertion.
- Reviewed assertion mappings now total 13 (3 complete, 10 partial); six Core XML-profile dispositions remain. The 151-requirement audit is still incomplete; no extension-wide or global traceability pass is claimed.
- Regenerated `validation/rules/requirement-traceability.json`. The focused test initially exposed a hard-coded prior mapping count; updated the regression to assert the new count and key Report mapping scopes.
- Verification is being rerun for the complete unit suite and repository validator before commit.

### 2026-12-26 — Document requirement traceability review

- Reviewed Document requirements against the exact Document Schematron assertion inventory and test paths.
- Added 21 partial mappings covering Document identity uniqueness; generic/cross/footnote/citation references; Section child ordering and section-break placement; hyperlink target/scheme rules; custom numbering marker-text constraints; List numbering-definition and continuation references; and custom-style uniqueness, inheritance, reference resolution, and style-kind compatibility.
- Every mapping is partial: the parent requirements contain additional identity, serialization, content-model, target-class, or semantic clauses not established by the linked assertion. Existing complete/partial claims were not broadened.
- Reviewed assertion mappings now total 34 (3 complete, 31 partial); six Core XML-profile dispositions remain. Document coverage is a first increment only; the remaining Document requirements and all Spreadsheet/retired-Sheet/other Core obligations remain under review.
- Regenerated the requirement traceability artifact and extended the regression test to lock the mapping count and representative partial scopes.
- Verification: **150 unit tests passed**; repository validator passed (31 XML-family files, five XSDs, five Schematron sets, report contracts, and positive/negative fixtures); `git diff --check` passed. Preservation round-trip remains outside this work package and requires the WP-5 Reader/Writer harness.

### 2026-12-26 — Spreadsheet requirement traceability review

- Reviewed the Spreadsheet root, Sheet collection, table/container, stable-ID, reference declaration/scope, and deletion-policy requirements against exact `SHEET-SPREADSHEET-*` assertions and test evidence.
- Added eight partial mappings: root format-version; minimum Sheet count; addressable-ID uniqueness; required Sheet containers; minimum Table count; reference target declaration; same-Spreadsheet reference scope; and allowed on-delete policy values.
- All eight are partial. In particular, the deletion-policy assertion does not prove atomic Writer behavior, and reference declarations do not prove full target resolution.
- Reviewed assertion mappings now total 42 (3 complete, 39 partial); six Core XML-profile dispositions remain. The Spreadsheet review is only a first slice; operation semantics, formatting, extension policy, and other requirements still need separate evidence/dispositions.
- Verification pending for this increment.

### 2026-12-26 — Core metadata, extension declarations, and root identity

- Added two exact partial mappings: `REQ-CORE-META-003` → `CORE-META-003` (explicit timezone syntax only; local-time inference behavior remains outside the assertion) and `REQ-CORE-EXT-005` → `CORE-EXT-005-DUP` (duplicate namespace rejection only; invalid-range handling remains separate).
- Added an explicit `implementation-pending` disposition for `REQ-CORE-ROOT-005`: root-ID stability across edits requires Writer identity-preservation evidence and is assigned to WP-5. This is not a conformance claim.
- Reviewed assertion mappings now total 44 (3 complete, 41 partial); reviewed dispositions total 23, including 11 `not-applicable` dispositions for the retired standalone Sheet extension and five Core Version Range checks.
- Verification: **150 unit tests passed**; repository validator passed; `git diff --check` passed.

### 2026-12-26 — Core Version Range semantic checks

- Reviewed `REQ-CORE-VERSION-001` through `REQ-CORE-VERSION-005` against `tools/core_compatibility.py`, direct tests, and published range vectors.
- Added three `verified-conformance-check` dispositions for restricted grammar, unsatisfiable-range rejection, and SemVer precedence/build-metadata behavior.
- Added two `partial-conformance-check` dispositions for pre-edit compatibility and write rejection. The helper is tested, but this Spec repository does not contain a real consumer workflow or Writer transaction proving no mutation.
- Reviewed dispositions now total 23; assertion mappings remain 44 (3 complete, 41 partial).

### 2026-12-26 — Retired standalone Sheet dispositions

- Reviewed all 11 `REQ-SHEET-*` requirement records and confirmed they belong exclusively to the retired standalone Sheet extension (`urn:formora:sheet:1`), which remains historical maintainer material rather than a current consumer format.
- Added explicit `not-applicable` dispositions referencing the Spec index and retired specification. These dispositions do not define migration, import, or backward compatibility; the current supported format is Spreadsheet (`urn:formora:spreadsheet:1`, `.fspreadsheet`).
- Extended regression tests to require all 11 retired Sheet requirements to have `not-applicable` dispositions.
- Reviewed assertion mappings remain 44 (3 complete, 41 partial); reviewed dispositions now total 18 (four verified checks, one partial check, two implementation-pending, and eleven not-applicable).
- Verification: **150 unit tests passed**; repository validator passed; `git diff --check` passed.

### 2026-12-25

- Created this plan after inspecting the current Spec repository.
- Confirmed 104 unit/semantic tests pass.
- Identified 93 implemented-untested and 8 positive-only active diagnostic codes; this is the principal WP-4 workload.
- Found local full validation blocked by missing lxml; CI workflow already installs lxml and jsonschema.
- Added `tools/generate_assertion_inventory.py` and committed generated `validation/rules/assertion-inventory.json`; 118 Schematron assertions are mapped to registry and coverage data, with zero unregistered IDs.
- Added a regression test proving the published assertion inventory is reproducible and current.
- Full validation now passes locally: 105 unit/semantic tests; repository validator passes index, JSON Schema/registry/coverage, 30 XML-family files, four XSDs, four Schematron sets, validation reports, and positive/negative fixtures.
- Added 27 focused negative Sheet Schematron cases and corrected the Sheet ordering assertions so rules/analysis order checks are compiled as independent patterns. All 28 Sheet Schematron assertion IDs now have negative diagnostic test coverage.
- Regenerated coverage: 164 diagnostic codes — 84 covered, 6 positive-only, 68 implemented-untested, 4 pending, 2 deprecated. Across 118 Schematron assertions: 48 covered, 6 positive-only, 64 implemented-untested.
- Full suite now passes: 106 unit/semantic tests and full repository validation.
- Remaining WP-4 work: Core/Document Schematron diagnostics, remaining Sheet semantic features (especially styles/rules/charts/pivots), report contract integration/traceability, and pending diagnostic implementations.

## Scope boundaries

- WP-5 owns an actual preservation-capable Reader/Writer round-trip harness.
- WP-6 owns hostile XML/resource-limit testing (DTD/entity expansion, XInclude, depth/size/expansion limits, and external access).
- WP-7 owns independent implementation/interoperability review.
- WP-8 owns license, IP, trademark, and release policy.

### 2026-12-25 — Sheet Schematron coverage increment

- Added `tools/test_sheet_schematron.py` with 27 negative mutation cases asserting exact failed-assert IDs against the Sheet Schematron. Together with existing coverage, all 28 Sheet Schematron assertions are now covered.
- Fixed Sheet Schematron pattern organization: the rules-order and analysis-order assertions are now separate patterns, and tests prove their diagnostics fire for invalid ordering.
- Regenerated `validation/rules/coverage.json` and `validation/rules/assertion-inventory.json`. Diagnostic coverage improved from 57 to 84 covered codes; positive-only decreased from 8 to 6; implemented-untested decreased from 93 to 68.
- Assertion coverage improved from 21 to 48 covered; positive-only decreased from 8 to 6; implemented-untested decreased from 89 to 64.
- Verification: 106 unit/semantic tests pass; full repository validator passes.

### 2026-12-25 — Core and Document diagnostic coverage increment

- Added `tools/test_core_schematron.py` with exact failed-assert ID checks for all seven Core Schematron assertions, including extension manifest namespace, duplicate/missing namespace, and timestamp timezone cases.
- Added `tools/test_document_schematron.py` with exact failed-assert ID checks for all active Document Schematron assertions not already covered by existing fixtures/semantic tests.
- Fixed overlapping Document Schematron rule contexts: isolated header/footer content and linked-header checks, list numbering references, and custom/non-custom numbering marker checks into independent patterns. The new negative tests prove these assertions now execute.
- Added exact-code semantic tests for `CORE-VAL-001`, `DOC-NUM-007`, and `DOC-STYLE-008`.
- Regenerated coverage and assertion inventory: all 118 Schematron assertions are covered; 157/164 diagnostic codes are covered, 1 implemented diagnostic remains untested (`SHEET-FORMULA-006`), 4 codes remain pending (preservation/security), and 2 are deprecated. Core: 38 covered, 4 pending, 2 deprecated. Document: all 80 codes covered.
- Verification: 111 unit/semantic tests pass; full repository validator passes (30 XML-family files, four XSDs, four Schematron sets, registry/coverage, validation reports, and positive/negative fixtures); `git diff --check` passes.

### 2026-12-25 — Sheet semantic coverage increment (WP-4.3)

- Added negative and positive semantic tests for `SHEET-FORMULA-006`: a calculated Field with a persisted Record value is rejected; a calculated Field without a persisted value is accepted.
- Regenerated `validation/rules/coverage.json`: 158 covered, 4 pending, 2 deprecated (164 registered codes total). All 40 active Sheet codes are now covered; `SHEET-FORMULA-006` moved from implemented-untested to covered.
- Verification: 113 unit/semantic tests pass; full repository validator passes; `git diff --check` passes.
- Contract audit found the current Sheet specification describes style inheritance, conditional rules, chart and pivot references only at a high level. The Sheet XSD accepts these through a namespace wildcard, and the diagnostic registry has no dedicated style/rule/chart/pivot codes. Their XML structures, binding rules, and diagnostics must be normatively designed before semantic validators/tests can be added without inventing format behavior. These areas remain explicitly deferred; WP-4.3 is not complete.

### 2026-12-25 — Validation Report contract verification (WP-4.4)

- Upgraded report-vector tests to validate every published vector through XSD, Schematron, semantic contract, and expected outcome status.
- Upgraded Builder tests so generated valid, invalid, and indeterminate reports (including optional-stage info behavior) must pass all three contract layers.
- Updated the repository validator to load `conformance/validation/report-vectors.json` as the source of report fixtures and check fixture existence, XSD, Schematron, expected status, and semantic contract. CI already runs both the unit suite and repository validator, so these checks execute in CI.
- Existing tests cover registry severity matching, unknown/retired codes, historical deprecated-code recognition, current Builder rejection of deprecated codes, active replacement integrity, stage references/order/profile completeness, status semantics, and summary counts.
- Verification: 113 unit/semantic tests pass; full repository validator passes; `git diff --check` passes. WP-4.4 complete.

### 2026-12-25 — Requirement traceability audit baseline (WP-4.5)

- Added `tools/generate_requirement_traceability.py` and generated `validation/rules/requirement-traceability.json` with source line and statement for every stable Core requirement ID.
- Inventory contains 75 unique Core requirement IDs and no duplicates. Document, Sheet, and Validation Report normative specifications currently contain no stable requirement IDs (51, 21, and 29 normative keyword occurrences respectively; keyword occurrences are not a count of distinct requirements).
- Candidate links include matching diagnostic family, registry status, coverage status, rule/implementation source paths, and test paths. They are deliberately marked unverified because family-prefix matching is not proof of semantic traceability. 24 Core requirements have no family-matched diagnostic candidate.
- Added `requirement-traceability-audit.md`, regression tests, and repository-validator freshness enforcement. The artifact remains `audit-incomplete`; WP-4.5 is not complete until extension requirements receive IDs and all candidate links are semantically reviewed with explicit dispositions.
- Verification: 116 unit/semantic tests pass; full repository validator and `git diff --check` pass.

- GitHub Actions Run #21 passed for commit `f60520c9fb816087dda9c91a5a0bd464bae94cdc`; readiness record updated with this evidence.

### 2026-12-25 — Stable Document, Sheet, and Validation Report requirement IDs

- Added stable `REQ-DOC-*`, `REQ-SHEET-*`, and `REQ-REPORT-*` identifiers to normative statement lines while preserving original requirement wording and normative strength.
- Inventory: 75 Core + 32 Document + 11 Sheet + 14 Validation Report = 132 unique requirement IDs; no duplicates and no normative sources without IDs.
- Updated traceability generator output, regression assertions, and audit documentation. Candidate diagnostic links remain unverified; exact rule/code/test mapping and explicit dispositions are the next WP-4.5 task.
- Verification pending in this increment.


### 2026-12-25 — Spreadsheet 1.0 validation increment

- Added 28 Spreadsheet diagnostics covering the multi-Sheet envelope, identity, names, table/data bindings, values, views, enum options, and cross-Sheet reference dropdowns.
- Added 14 Spreadsheet Schematron assertions and semantic validators/tests for Sheet/Table/Field/Record IDs and references.
- Coverage now reports 195 diagnostic codes: 189 covered, 4 pending preservation/security, 2 deprecated; no positive-only or implemented-untested codes. All 132 Schematron assertions across Core, Document, legacy Sheet, Spreadsheet, and Validation Report are covered.
- Full suite: 141 tests pass; repository validator passes 45 XML-family files, five XSDs, and five Schematron sets.

### 2026-12-25 — Legacy format compatibility fixtures

- Added legacy `.fdoc` and `.fsheet` fixtures, including a legacy reference that lacks the Spreadsheet `display-field-ref`; migration vectors require user selection.
- Added suffix/root mapping tests and verified the Document legacy-copy fixture is byte-identical to the new `.fdocument` example.
- Verification: 141 tests pass; repository validator passes 46 XML-family files.

### 2026-12-25 — Spreadsheet formatting diagnostics

- Added three formatting diagnostics for invalid width/alignment/color values, date-pattern type compatibility, and number precision type compatibility.
- Coverage now reports 195 diagnostic codes: 189 covered, 4 pending preservation/security, 2 deprecated. All 132 Schematron assertions remain covered.
- Full suite: 141 tests pass; repository validator passes.

### 2026-12-25 — Reference operation vectors

- Added normative Spreadsheet operation vectors for atomic `restrict`/`clear` deletion, precedence, display-value rename, and display-Field deletion. Runtime behavior remains untested because no Application runtime is present in the current Application repository.


### 2026-12-25 — Current handoff revalidation

- Re-read `SESSION-HANDOFF.md`, this plan, `FORMORA.md`, `RELEASE-READINESS.md`, and `spec-index.json` from the public `formora-spec` repository. The repository is clean at `cbf2047`; the specification index remains `draft` for Core, Document, and Spreadsheet, with legacy Sheet marked `deprecated`.
- Revalidated the current committed baseline using the isolated `/tmp/formora-spec-venv` environment (the managed Python environment does not include `lxml`; direct execution there is not a valid full-suite result).
- Verification on `cbf2047`: **142 unit tests passed**; repository validator passed for index, JSON Schema/registry/coverage, 46 XML-family files, five XSDs, five Schematron sets, validation reports, and positive/negative fixtures; `git diff --check` passed.
- Current registry coverage: **195 codes** — 189 covered, 4 pending (preservation/security), 2 deprecated; no positive-only or implemented-untested codes. The 151 requirement inventory consists of 75 Core, 32 Document, 11 legacy Sheet, 19 Spreadsheet, and 14 Validation Report requirement IDs; there are no duplicate IDs or normative sources missing IDs.
- WP-4.5 remains open: the generated traceability file still has 51 family-based candidate mappings and 100 requirements with no family match; none of those candidates is verified semantic traceability, and no unmapped requirement has a reviewed disposition. This is the next active task. Do not infer that code coverage alone proves requirement traceability.
- No normative XML contract or release status was changed during this revalidation. The next increment must review requirement semantics against exact Schematron assertions, semantic validator functions, registry entries, and tests; requirements that do not belong to validation need explicit reviewed dispositions rather than invented code links.


### 2026-12-25 — Reviewed traceability evidence increment

- Added `validation/rules/requirement-traceability-reviewed.json` as a human-reviewed register separate from family-prefix candidates.
- Reviewed three exact assertion relationships: `REQ-SPREADSHEET-004` → `SHEET-SPREADSHEET-008` (complete), `REQ-DOC-014` → `DOC-TABLE-001` (partial), and `REQ-DOC-025` → `DOC-FOOTNOTE-002` (partial). The two Document mappings explicitly limit their claim to the precise clause enforced by the assertion; neither claims full parent-requirement coverage.
- Extended the traceability generator to reject unknown requirement IDs/codes, assertion-fragment mismatches, rule-path mismatches, test-path mismatches, missing evidence files, and invalid mapping scope. The generated audit now distinguishes `reviewed-complete` and `reviewed-partial` from unreviewed candidates.
- Added regression tests for exact evidence correspondence and partial-vs-complete semantics.
- Verification: **144 unit tests passed**; full repository validator passed; `git diff --check` passed.
- WP-4.5 and G3 remain open. The 3 reviewed links are only the first increment; all remaining candidate links and requirements without family matches still need semantic review or explicit disposition.


### 2026-12-26 — Core Root Envelope traceability review

- Reviewed the four Core Root Envelope requirements against `core/1.0.0/schematron/core.sch` and the assertion inventory.
- Added partial mappings for `CORE-ROOT-001` (id presence), `CORE-ROOT-002` (format-version presence), and `CORE-ROOT-003` (core-version-range presence). The review notes explicitly do not claim UUID v4, full SemVer, or range grammar/satisfiability validation from these presence assertions.
- Added a complete mapping for `CORE-ROOT-004`, which rejects a Core namespace document root and is backed by the negative Core namespace fixture.
- Reviewed mapping total is now 7 (2 complete, 5 partial). `REQ-CORE-ROOT-005` remains unmapped because preserving logical-file identity requires Writer behavior and a preservation-capable harness; do not mark it not-applicable.
- Updated coverage discovery and validation to exclude `test_requirement_traceability.py` from direct diagnostic-test evidence: that file checks audit metadata and must not make diagnostic IDs appear tested merely because their identifiers are named in traceability assertions. Registry coverage remains 195 codes (189 covered, 4 pending, 2 deprecated), and all 132 Schematron assertions remain covered.
- Verification: **145 unit tests passed**; full repository validator passed (46 XML-family files, five XSDs, five Schematron sets, registry/coverage, reports, and positive/negative fixtures); `git diff --check` passed. WP-4.5 and G3 remain open.
