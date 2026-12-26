# Requirement Traceability Audit

- Status: **Incomplete audit baseline** — not a release gate pass.
- Generated artifact: [requirement-traceability.json](requirement-traceability.json)
- Generator: [generate_requirement_traceability.py](../../tools/generate_requirement_traceability.py)
- Validation: [test_requirement_traceability.py](../../tools/test_requirement_traceability.py)

## Current inventory

The inventory contains 151 stable requirement IDs: Core (75), Document (32), retired standalone Sheet (11), Spreadsheet (19), and Validation Report (14), with no duplicates and no normative source missing an ID. The generated inventory still records 51 normative keyword occurrences in Document, 21 in Sheet, and 29 in Validation Report; these are keyword occurrences, not a count of distinct requirements.

The JSON artifact includes each requirement's source line and statement, plus candidate diagnostic-code links grouped by requirement family. A separate reviewed register (`requirement-traceability-reviewed.json`) records exact assertion mappings (requirement fragments, rule paths, test paths, complete/partial scope, and rationale) plus reviewed dispositions for requirements that are not diagnostic assertions (for example, conformance checks or implementation-pending work). The generator validates evidence paths, requirement IDs, disposition statuses, and exact assertion correspondence. For each candidate it records registered status, coverage status, rule/implementation source paths, and test paths.

**Important:** family-prefix matching is only a discovery aid. It is not proof that a diagnostic rule implements a particular requirement. Every candidate link is marked `candidate-family-match-needs-review`; links must be semantically reviewed before they can be treated as verified traceability. Requirements with no family-matched code remain explicitly unmapped rather than receiving an invented association.

## Remaining work before WP-4.5 can pass

1. Continue semantic review of every remaining Core candidate and add exact rule identifiers, diagnostic codes, and test evidence to the reviewed-mapping register; add explicit `not-applicable` or `implementation-pending` rationale where a requirement is not a validator diagnostic.
2. Continue semantic review across Core, Document, retired Sheet, Spreadsheet, and Validation Report requirements, mapping exact Schematron/semantic rules, registry codes, and positive/negative tests.
3. Add a validator that rejects duplicate/missing requirement IDs, dangling rule/code/test references, and any requirement without an explicit reviewed disposition.
4. Keep preservation and security implementation gaps assigned to their respective later work packages; traceability must not imply those capabilities are implemented.

Forty-four assertion relationships have now been reviewed (three complete and forty-one partial), and twenty-three requirements have reviewed dispositions (seven verified conformance checks, three partial checks, two implementation-pending items, and eleven not-applicable dispositions for the retired standalone Sheet format). Partial mappings deliberately do not imply full parent-requirement coverage. The inventory contains 151 stable requirement IDs across Core, Document, retired standalone Sheet, Spreadsheet, and Validation Report. The reviewed register remains an initial evidence slice: remaining requirements need exact semantic mappings or explicit reviewed dispositions. Until that work is complete, `requirement-traceability.json` intentionally remains `audit-incomplete`, and WP-4.5 remains open.

## 2026-12-25 — Stable extension/report requirement IDs

- Assigned stable IDs to 32 Document, 11 Sheet, and 14 Validation Report normative statement lines, preserving their original normative wording and strength.
- The inventory now contains 132 unique IDs (75 Core + 32 Document + 11 Sheet + 14 Validation Report), with no duplicates and no normative source lacking IDs.
- This is an inventory milestone only: no diagnostic/rule/test mappings are marked verified by the ID assignment. Semantic mapping review and explicit dispositions remain open.


## 2026-12-25 — First reviewed assertion mappings

- Added a separate reviewed-mapping register for `REQ-DOC-014` → `DOC-TABLE-001`, `REQ-DOC-025` → `DOC-FOOTNOTE-002`, and `REQ-SPREADSHEET-004` → `SHEET-SPREADSHEET-008`.
- The first two mappings are explicitly **partial** because each parent requirement contains additional clauses not proven by the linked assertion. The Spreadsheet mapping is **complete** because the assertion requirement exactly matches the full normative statement.
- Generator validation now requires exact agreement with the assertion inventory's requirement fragment, Schematron source path, and test paths, and verifies that all evidence paths exist.
- The overall audit remains incomplete; these three mappings are an initial reviewed slice, not a release-gate pass.


## 2026-12-26 — Core Root Envelope review

- Reviewed `REQ-CORE-ROOT-001` through `REQ-CORE-ROOT-004` against the Core root Schematron assertions and their conformance evidence.
- Added three **partial** mappings for root `id`, `format-version`, and `core-version-range` presence checks. These assertions do not prove UUID v4 syntax, full SemVer validity, or complete Core Version Range semantics.
- Added one **complete** mapping for the prohibition on a Core wrapper root, backed by `CORE-ROOT-004` and its negative fixture.
- Total reviewed assertion relationships: 7 (2 complete, 5 partial). The audit remains incomplete; identity preservation (`REQ-CORE-ROOT-005`) and the broader XML profile requirements still need evidence or explicit dispositions.


## 2026-12-26 — Validation Report contract review

- Added six exact mappings from Validation Report requirements to `CORE-REPORT-*` Schematron assertions and `tools/test_validation_report.py`.
- `REQ-REPORT-005` → `CORE-REPORT-003` is complete because the assertion fragment exactly expresses the summary-count requirement. Five other links are partial: stage uniqueness, issue-to-stage reference, UTC offset, skipped-optional-stage issue, and required-stage profile declaration each prove only one clause of a broader requirement.
- Reviewed assertion mappings now total 13 (3 complete, 10 partial). Six reviewed Core XML-profile dispositions remain unchanged. This increment does not close WP-4.5 or G3.


## 2026-12-26 — Document requirement review

- Added 21 partial mappings from Document requirements to exact `DOC-*` Schematron assertions and their direct test evidence. Reviewed areas include Document ID uniqueness, reference target classes, Section ordering/section-break position, hyperlink constraints, custom numbering marker-text, List definition/continuation references, and style inheritance/reference/kind rules.
- These mappings are intentionally partial: they do not establish the complete parent requirements, including Writer identity preservation, all reference kinds, full content models, and serializer formatting-boundary preservation.
- Reviewed assertion mappings now total 34 (3 complete, 31 partial). Six reviewed Core XML-profile dispositions remain. WP-4.5 and G3 remain open.


## 2026-12-26 — Spreadsheet requirement review

- Added eight partial mappings from Spreadsheet requirements to exact `SHEET-SPREADSHEET-*` Schematron assertions and direct tests. Reviewed clauses cover root format-version, minimum Sheet count, addressable-ID uniqueness, required Sheet containers, minimum Table count, reference target declaration/scope, and permitted on-delete policy values.
- These mappings do not claim full root/extension pairing, data-container matching, target resolution, or atomic Writer deletion behavior. Those obligations require additional evidence, including Application runtime tests where applicable.
- Reviewed assertion mappings now total 42 (3 complete, 39 partial); six Core XML-profile dispositions remain. WP-4.5 and G3 remain open.


## 2026-12-26 — Core Version Range semantic checks

- Reviewed `REQ-CORE-VERSION-001` through `REQ-CORE-VERSION-005` against `tools/core_compatibility.py`, direct tests, and published range vectors.
- Added three `verified-conformance-check` dispositions for restricted grammar, unsatisfiable-range rejection, and SemVer precedence/build-metadata behavior.
- Added two `partial-conformance-check` dispositions for pre-edit compatibility and write rejection. The helper is tested, but the Spec repository does not contain a real consumer workflow or Writer transaction proving no mutation.
- Reviewed dispositions total 23; assertion mappings remain 44 (3 complete, 41 partial). WP-4.5 and G3 remain open.

## 2026-12-26 — Retired standalone Sheet dispositions

- Reviewed all 11 `REQ-SHEET-*` records and confirmed they belong to the retired standalone Sheet extension (`urn:formora:sheet:1`), not the current Spreadsheet extension.
- Added explicit `not-applicable` dispositions with evidence in `spec-index.json` and the historical Sheet specification. These records remain in the audit inventory for historical traceability but are excluded from current consumer conformance scope.
- The dispositions do not define any `.fsheet` import, migration, conversion, rename, or backward-compatibility path. Current Spreadsheet files use `.fspreadsheet` and `urn:formora:spreadsheet:1`.
- Reviewed assertion mappings remain 44 (3 complete, 41 partial); reviewed dispositions total 18. WP-4.5 and G3 remain open.

## 2026-12-26 — Core metadata, extension declarations, and root identity

- Added two exact partial assertion mappings: `REQ-CORE-META-003` → `CORE-META-003` for explicit timezone syntax, and `REQ-CORE-EXT-005` → `CORE-EXT-005-DUP` for duplicate extension namespace rejection. Neither mapping claims the broader parent requirement is fully covered.
- Added an `implementation-pending` disposition for `REQ-CORE-ROOT-005` because preserving the root ID for the same logical file is a Writer identity/round-trip obligation. WP-5 must provide the implementation and test harness evidence.
- Reviewed assertion mappings now total 44 (3 complete, 41 partial); reviewed dispositions total 7. WP-4.5 and G3 remain open.
