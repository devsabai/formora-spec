# Formora Error Code Registry

The Error Code Registry is the authoritative source for diagnostic code identity, severity, lifecycle, owner, and immutable meaning.

## Code format and ownership

Codes use stable uppercase namespace segments, for example CORE-DEP-004, DOC-TABLE-001, and SHEET-FORMULA-005. Owners are core, document, sheet, or validation.

A diagnostic code identifies one failure or information condition. Implementations MUST branch on the code and severity, never on localized message text.

## Severity

- error: blocks the affected operation from claiming conformance or committing the affected invalid change.
- warning: must be surfaced but does not automatically block reading or saving.
- info: informational and non-blocking.

## Lifecycle

- active: current validators may emit the code.
- deprecated: historical reports remain readable; current validators MUST NOT emit the code. A deprecated entry MUST name an active replacement.
- retired: validators MUST NOT emit the code. The identifier and meaning remain reserved and MUST NOT be reused.

The meaning of a published code MUST NOT change. A new failure mode requires a new code. Codes are never recycled, even after deprecation or retirement.

## Registry validation

error-codes.json MUST validate against error-codes.schema.json. CI additionally checks unique identifiers and that deprecated replacements resolve to active entries.

The registry is Draft while the Formora XML standards are Draft. Diagnostic codes are stable within a published registry release; registry changes follow the Core/validation versioning policy.

The retired `SHEET-DATA-*`, `SHEET-ID-*`, `SHEET-OPTION-*`, `SHEET-ROOT-*`, `SHEET-SCHEMA-*`, and `SHEET-VIEW-*` diagnostics belong to the former standalone Sheet format. They are retained only as retired historical identifiers and MUST NOT be emitted for current `.fspreadsheet` workbooks. Current Spreadsheet diagnostics use the active `SHEET-SPREADSHEET-*`, `SHEET-FORMULA-*`, and other explicitly registered current-format identifiers.
