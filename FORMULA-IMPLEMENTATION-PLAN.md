# Spreadsheet Formula Implementation Plan

- Status: **In progress — Specification baseline validated; Application integration pending**
- Product scope: formulas in Sheets contained by the current `.fspreadsheet` Spreadsheet format.
- Exclusions: the former standalone Sheet format; legacy extensions/import compatibility.

## Product decision

The formula language will follow the familiar Google Sheets / A1 spreadsheet model. Users write formulas such as `=A1+B1`, `=SUM(A1:A10)`, and cross-Sheet references such as `=Sales!B2` (with quoted Sheet names when required). Function names, operators, separators, ranges, and reference behavior should match Google Sheets conventions wherever the supported Formora contract says they are compatible.

A range is written with a colon: `SUM(A1:A10)`. The expression `SUM(A1+A10)` is a sum of two expressions, not a range.

## Work plan

| ID | Workstream | Status | Deliverable |
|---|---|---|---|
| FML-01 | Inspect current Spreadsheet data model, Grid views, validation pipeline, and app architecture | **Complete** | Confirmed Table/Record/Field/Value model; Grid is a View; app currently recognizes files but does not yet load an editing model. |
| FML-02 | Define A1 cell identity and formula reference semantics over the current data model | **Complete** | Normative mapping of Sheet + Grid/Table + row/column coordinates to stable Record/Field identities; insertion, deletion, reorder, and multiple-table behavior. |
| FML-03 | Define Google Sheets-compatible formula grammar and evaluation semantics | **Complete — initial baseline** | Operators, precedence, literals, ranges, absolute/mixed references, Sheet names, locale-independent parsing, errors, and dependency/cycle behavior. |
| FML-04 | Define supported function catalog and compatibility policy | **Complete — initial function subset; expand compatibly** | Function catalog grouped by category; exact behavior and argument rules; explicit handling of unsupported functions. |
| FML-05 | Update Spreadsheet Spec, XML schema/semantic validation, examples, diagnostics, and conformance vectors | **Complete — GitHub Actions validation run #56 passed** | Formula storage and cached-result contract, normative requirements, tests and generated traceability. |
| FML-06 | Implement parser/evaluator and dependency recalculation in Formora | Pending | Safe deterministic formula engine; no dynamic code execution; dependency graph and circular-reference handling. |
| FML-07 | Implement XML reader/writer and Sheet Editor formula UX | Pending | Formula bar/input, displayed calculated values, error display, editing and persistence. |
| FML-08 | Cross-repository conformance, tests, docs, CI, commit and push | In progress — Spec CI passed; Application integration and validation pending | Application and Spec agree; all required checks pass; scoped commits pushed. |

## Progress update

- Added the normative Formula Language companion and linked it from the Spreadsheet 1.0.0 contract and spec index.
- Added XML representation for formula source and cached values, computed Field semantics, formula-view-ref for cross-Sheet A1 context, formula errors, and structural-reference adjustment rules.
- Added a formula example and conformance vectors, semantic validation, 9 focused semantic tests, Schematron assertions, error-code registry entries, and regenerated requirement/coverage inventories.
- Local XML/JSON parsing, Python compilation, semantic fixture checks, and the focused semantic/audit tests pass. The full Spec repository suite passed in GitHub Actions run #56; the local workspace itself lacks `lxml`.

## Design constraints

1. Formula source and calculated result are distinct. A writer preserves formula text; the application evaluates it and may persist a clearly identified cached result.
2. Formula references must be stable under normal edits. The implementation must define how A1 coordinates bind to stable Record and Field IDs and how references update when rows/columns are inserted, deleted, or reordered.
3. Formula semantics must not depend on machine locale. Decimal separators, argument separators, date handling, and function names follow a documented invariant convention.
4. Cross-Sheet references remain inside the same Spreadsheet. External workbook references and external-service data are out of scope for the initial implementation.
5. Calculation must be deterministic and safe. Never evaluate formulas using JavaScript `eval`, dynamic code generation, or arbitrary host access.
6. Circular references, invalid references, type errors, division by zero, and unsupported functions must produce defined spreadsheet errors; they must not crash or silently return misleading values.
7. Google Sheets compatibility is a language-compatibility target, not a claim of complete Google Sheets feature parity. The supported function catalog and unsupported-feature behavior must be explicit and testable.
8. Existing Table/Record/Field identity and multiple-Sheet architecture remain authoritative. Do not reintroduce the retired standalone Sheet format.

## Current discovery findings

- Spreadsheet 1.0.0 defines a Spreadsheet containing one or more Sheets.
- A Sheet contains one or more Tables; data is stored as Records with Field-keyed Values.
- Grid is a View over one Table. Visual coordinates are currently not canonical identities.
- Cross-Sheet reference Fields already use stable Sheet/Table/Field IDs.
- The current desktop app has an editor shell/placeholder only. Its EditorHost explicitly says XML reading, preservation checks, and editing models are not enabled; formula execution cannot be added in isolation from the missing reader/model/editor foundations.
- No current formula engine is part of the active Spreadsheet contract. Old standalone Sheet formula tooling is not to be restored as-is.

## Acceptance criteria

- A user can enter and edit A1-style formulas in a Sheet.
- Basic arithmetic and Google Sheets-style range functions work, including `=A1+B1` and `=SUM(A1:A10)`.
- References across Sheets in the same Spreadsheet work.
- Formula results recalculate when any dependency changes, with correct dependency ordering.
- Formula text survives save/reopen and remains distinct from the calculated result.
- Row/column structural edits preserve intended references according to the specified reference-adjustment rules.
- Cycles and formula errors are visible and deterministic.
- Spec schemas, semantic validators, examples, conformance vectors, and the application implementation agree.
- Unsupported Google Sheets functions/features are identified explicitly rather than evaluated incorrectly.
