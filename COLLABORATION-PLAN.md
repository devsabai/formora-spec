# Collaboration, View/Edit and Suggestion Specification Plan

## Objective
Define a versioned, shared collaboration contract that lets independent AI agents and Formora-compatible applications view, edit, propose, review, resolve, archive, and clean up suggestions in `.fdocument` and `.fspreadsheet` files without losing unrelated content.

## Scope and design decisions
- View and Edit are participant operation modes, not persisted document modes. View MUST NOT mutate the canonical document or collaboration data. Edit may mutate canonical content subject to the Core preservation and validation contracts.
- Suggestions are persisted in the same file through a declared, versioned Collaboration extension. They are proposals and do not alter canonical content until accepted.
- Suggestions use stable IDs, explicit targets, a canonical-content snapshot/digest, author metadata, timestamps, rationale, operation payload, and Pending/Accepted/Rejected status.
- Accept is atomic and MUST revalidate the target and its snapshot. Stale or ambiguous targets produce a conflict; they MUST NOT be force-applied implicitly.
- Reject changes only suggestion state and never mutates canonical content.
- Archive is a logical lifecycle action; it preserves suggestion data while excluding resolved items from default pending views.
- Cleanup/Purge physically removes eligible suggestion records from the Collaboration extension only. By default, only Accepted/Rejected items are eligible. Pending items require explicit IDs and an explicit destructive override; implementations MUST NOT purge Pending items through a routine cleanup operation.
- Cleanup MUST preserve canonical document/spreadsheet content, other suggestions, unknown extension payloads, and all unrelated XML semantics. It MUST preflight and commit atomically; on failure, the original file remains intact.
- Cleanup reports selected, removed, skipped, and blocked IDs/counts. Purge is irreversible and requires explicit confirmation at the application/agent boundary.

## Work packages
| WP | Work | Status |
|---|---|---|
| WP-1 | Inspect Core extension attachment, format identity and preservation contracts | Complete |
| WP-2 | Define View/Edit participant contract and shared Collaboration lifecycle | Complete |
| WP-3 | Define Suggestion model, target anchors, operations and conflict rules | Complete (draft) |
| WP-4 | Define Accept/Reject/Archive/Cleanup operations and atomicity | Complete (draft) |
| WP-5 | Add versioned schemas, semantic assertions and examples | Complete (draft) |
| WP-6 | Add AI authoring/interoperability guidance and index metadata | Complete (draft) |
| WP-7 | Add conformance vectors and executable tests | Complete — cross-format reference suite |
| WP-8 | Run quality gates, review, commit and push | Complete — published |

## Acceptance criteria
- Both file formats can declare and carry the shared Collaboration extension without changing canonical content semantics.
- Schema and semantic validation distinguish malformed, unsupported-required, and safely preservable optional collaboration data.
- Every operation has deterministic preconditions, effects, failure behavior, and preservation guarantees.
- Cleanup has safe defaults, explicit Pending protection, atomic failure behavior, and machine-readable reporting.
- Examples and conformance tests cover both formats, stale targets, unknown content preservation, and cleanup safety.

## Progress log
### 2026-12-28 — Work initiated
- Confirmed Core declares non-owning extensions through `core:extensions`; extension data must be declared and unsupported optional data may coexist with edits only when semantic preservation is guaranteed.
- Confirmed Document 1.0 explicitly excludes collaboration annotations/suggestions; collaboration will therefore be a separately versioned extension rather than silently changing Document 1.0 semantics.
- Added the shared Collaboration 1.0 extension, root payload placement for Document/Spreadsheet, schema and Schematron assertions, dependency manifest, spec-index entry, and a pending-suggestion XML example.
- Defined View/Edit/Suggest/Review/Cleanup participant contracts; stable target identities and SHA-256 snapshots; Insert/Delete/Replace/Format operations; conflict-safe Accept; Reject; Archive; and safe Cleanup/Purge.
- Added a Python reference cleanup operation and five tests covering resolved-only defaults, Pending protection, explicit destructive confirmation, archived-only selection, unknown IDs, and idempotence.
- Validation: repository validator PASS; full Python suite PASS (133 tests). Reader/Writer preservation round-trip still requires a runtime harness.
- Remaining: broaden operation-specific Document/Spreadsheet conformance vectors and real Reader/Writer preservation round-trip tests; review release versioning; run final quality gates and commit/push.

### 2026-12-28 — Initial conformance and cleanup reference behavior
- Added schema-valid Collaboration payload fixture and reference cleanup implementation. Blocked Pending purge now returns a structured blocked report and leaves the source unchanged.
- Cleanup tests: 6 passed. Repository validator: PASS. Full suite: 134 passed (before the final blocked-report assertion; rerun pending).

### 2026-12-28 — Initial draft published
- Quality gates passed: 134 Python tests; `tools/validate_repo.py`; `git diff --check`.
- Published to `formora-spec` `main`: `a2ad4a9 feat(spec): define collaboration and suggestion lifecycle`.
- Scope is an initial draft. Before calling the extension release-ready, broaden operation-specific Document/Spreadsheet fixtures and run preservation round-trip tests against real Reader/Writer implementations.

### 2026-12-28 — Cross-format Collaboration conformance completed
- Specified normative operation payload shapes for Document Insert/Replace/Format and Spreadsheet Insert/Replace/Format, plus Delete payload cardinality and snapshot-bound Unicode code-point offsets for Document text ranges.
- Expanded the Collaboration XSD and Schematron. Schematron now uses the repository-supported XSLT 1.0 query binding and has negative coverage for all 20 assertions.
- Added full Document and multi-Sheet Spreadsheet fixtures with a foreign metadata preservation sentinel, machine-readable `vectors.json`, and a conformance README.
- Added reference operation semantics and tests for all four operations in both formats; Accept/Reject/Archive; stale and cross-Sheet targets; duplicate IDs; invalid payload shapes; Pending protection; resolved-only/explicit purge; Accept/Purge atomic failure; and Parse-Edit-Serialize-Reload preservation.
- Added 31 Collaboration requirement IDs and partial-conformance dispositions. The audit now records 183 requirements with no duplicate IDs and no normative sources lacking stable IDs.
- Quality gates: repository validator PASS; full Python suite PASS (159 tests); Schematron assertion inventory 112/112 covered; `git diff --check` PASS.
- Limitation: round-trip checks exercise the specification reference adapter, not an independent Reader/Writer or the Formora Application. Collaboration remains Draft and must not be described as runtime interoperability certified.

### 2026-12-28 — Cross-format conformance published
- Commit `2692e49 test(spec): add cross-format collaboration conformance` pushed to `formora-spec/main`.
- Published 35 machine-readable vectors, Document/Spreadsheet fixtures, reference operation adapter, and positive/negative Schematron tests.
- Quality gates at publication: 159 Python tests PASS; repository validator PASS; 112/112 repository Schematron assertions inventoried and covered; no duplicate requirement IDs; `git diff --check` PASS.
- Collaboration 1.0 remains Draft pending independent Reader/Writer and Formora Application interoperability evidence.
