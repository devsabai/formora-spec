> **RETIRED — HISTORICAL ARCHIVE ONLY:** This standalone Sheet format is not supported. No `.fsheet` file opening, import, conversion, migration, or backward compatibility is defined. Current Formora files use [Spreadsheet 1.0.0](../../spreadsheet/1.0.0/specification.md) with the `.fspreadsheet` extension; a Sheet exists only as a child of a Spreadsheet.

This document and its associated schema/rules are retained solely to preserve design history and maintainer traceability. They are not current normative input for AI consumers or Formora implementations.

# Formora Sheet Extension 1.0.0

- Status: Retired historical archive — not supported by current Formora implementations
- Extension version: 1.0.0
- Namespace: `urn:formora:sheet:1`
- File extension: `.fsheet`
- Required dependency: Core `>=1.0.0 <2.0.0`
- Source baseline: application repository Sheet Format 1.0 design specification

## 1. Purpose and model

A Sheet is one structured-data document in one XML file. It has exactly one `sheet` root. It is not a workbook or Spreadsheet container. One Sheet may contain multiple named tables. Grid, Kanban, and Gantt are views over the same canonical records.

The format is record-oriented: tables contain fields, records, and field values. Grid row/column positions are presentation, never identity.

## 2. Envelope and root

Root expanded name: `{urn:formora:sheet:1}sheet`. Required unqualified attributes:
- `id`: UUID v4 stable for the logical Sheet.
- `format-version`: SemVer; this release is `1.0.0`.
- `core-version-range`: `>=1.0.0 <2.0.0`.

Optional `default-view`: `grid`, `kanban`, or `gantt`.

Root content order:
1. exactly one required `core:metadata`, with exactly one non-empty `core:title`;
2. optional `core:extensions`;
3. `schema`;
4. `data`;
5. `views`;
6. optional `styles`;
7. optional `rules`;
8. optional `analysis`;
9. optional `references`.

The old extension-local `metadata` container is replaced by Core's `core:metadata`. Sheet-specific descriptive metadata uses Core metadata fields.

## 3. Identity and references

Sheet root, tables, fields, records, views, styles, rules, charts, pivots, and named ranges have stable UUID v4 IDs when independently addressable. IDs are unique within one Sheet. Renaming, sorting, filtering, grouping, or moving an existing object preserves its ID. Copying a logical object creates new IDs for it and copied addressable descendants. References bind to IDs, never visible labels, row indexes, column letters, or positions. Deleting referenced fields/records requires explicit confirmation; references remain detectably unresolved and are never silently retargeted. A copied Sheet gets a new root ID and new IDs for contained addressable objects.

Enum option `option/@id` values are stable field-local tokens (for example `todo`), not addressable object UUIDs; they are unique only within their owning field and are excluded from the Sheet-wide logical object ID namespace.

## 4. Schema and field types

A Sheet's schema contains one or more named Table definitions. Each Table has a required UUID v4 id, a display name, and one or more Field definitions. Table IDs and Field IDs are stable across rename and reorder. Table display names are unique after Unicode NFC normalization and Unicode default case-folding. Field names are unique within a Table under the same comparison.

**REQ-SHEET-001** A Table MAY declare formula-name, an immutable formula-language identifier matching the Formula Language identifier grammar. If omitted, the display name MUST itself match that grammar and is used as the formula-name. Formula-names are unique case-insensitively within the Sheet and do not change when the display name changes.

Format 1.0 Field types are text, rich-text, integer, decimal, boolean, date, time, date-time, duration, currency, percent, url, email, enum, reference, and attachment-ref.

- text stores Unicode text; rich-text stores the constrained rich-text XML content defined by the Sheet content model.
- integer stores a signed base-10 integer; decimal stores a base-10 decimal.
- boolean stores true or false.
- date stores an ISO 8601 calendar date; time stores an ISO 8601 local time; date-time stores an ISO 8601 timestamp with an explicit UTC offset.
- duration stores an ISO 8601 duration.
- currency stores a decimal amount with a required ISO 4217 currency-code attribute.
- percent stores a decimal ratio (0.15 means 15%).
**REQ-SHEET-002** - url and email store text values; validation MUST NOT fetch a URL or send email.
- enum stores a stable option id, not its display label. Option IDs are unique within their owning Field and are not Sheet-wide object IDs.
- reference stores a target record ID and requires target-table-ref on the Field. Its on-delete policy is restrict (default) or set-null.
- attachment-ref stores a safe Project-relative asset path. Absolute paths, URI schemes, traversal, backslashes, and paths outside the authorized Project asset area are prohibited.

**REQ-SHEET-003** Field properties include required, description, default, formula, unique, hidden, width, and applicable validation constraints. A default is validated against the Field type and applies only when a new Record is created; it MUST NOT silently backfill existing Records. Formula is permitted only for a calculated Field. A calculated Field MUST NOT contain authoritative stored values in data.

## 5. Data and value states

**REQ-SHEET-004** The data container MUST contain exactly one table-data for every Table in schema, and no undeclared table-data. Each table-data has a table-ref to exactly one declared Table and contains zero or more Records. Each Record has a unique UUID v4 id. Each value identifies a Field by field-ref; the Field MUST belong to the owning Table. A Record MUST NOT contain duplicate values for the same Field.

**REQ-SHEET-005** A value may be absent, explicit null (nil="true"), empty Text, a non-empty typed value, or a Formula Error result. These states are distinct. A nil value MUST have no text content and MUST NOT carry type-specific value attributes. An absent value and an explicit null both evaluate as Blank in formulas, while their XML representations remain distinct. Empty Text is not Blank.

Typed value lexical rules:
- integer: optional leading minus followed by 0 or a nonzero digit and digits; no leading plus, grouping separator, or leading zeroes.
- decimal, currency amount, and percent: canonical base-10 decimal with dot separator and no grouping or exponent notation.
- boolean: exactly true or false.
- date: YYYY-MM-DD and a valid Gregorian date.
- time: HH:MM:SS with optional fractional seconds; no implicit timezone.
- date-time: RFC 3339 timestamp with an explicit UTC offset.
- duration: ISO 8601 duration.
- enum: exactly one declared option id.
- reference: target-record-ref identifies a Record in the Field's target Table.
- attachment-ref: safe relative path under the authorized Project asset directory.

**REQ-SHEET-006** A required Field MUST have a non-Blank value; required Text and rich-text values MUST also be non-empty. A unique Field MUST have no duplicate non-Blank typed values within its Table. Null/absent values are excluded from uniqueness comparison. Existing invalid values remain in source and are diagnosed; they MUST NOT be silently rewritten.

**REQ-SHEET-007** Formula Fields do not store authoritative calculated values. An implementation MAY store a disposable formula cache only when it is explicitly marked as cache data and identifies the exact Formula Language version and calculation-context fingerprint. A cache MUST be ignored when either value does not match.

## 6. Formula language and execution safety

The normative candidate grammar, operator precedence, Decimal arithmetic, typed coercion rules, standard function signatures, date/time context, stable formula errors, reference binding, and circular dependency behavior are defined in [Sheet Formula Language 1.0](formula-language.md).

Formula values are deterministic, side-effect-free expressions. They are not JavaScript, Python, shell commands, macros, or arbitrary code. The serialized formula omits a leading equals sign. Same-record Field references use [@field-uuid]; Table-column references use TableFormulaName[field-uuid]; named ranges use their formula identifier. References are bound to stable IDs, never visible row/column positions.

**REQ-SHEET-008** A Formula Field's declared Field type MUST be compatible with every non-error result produced by its formula. Formula Errors remain explicit values and are reported by validation/calculation diagnostics. A formula dependency cycle produces #CYCLE! for every cycle member; dependent formulas receive the propagated error. Iterative calculation is not supported.

**REQ-SHEET-009** Parsing XML, opening, displaying, indexing, or structurally validating a Sheet MUST NOT evaluate formulas. Evaluation occurs only after an explicit calculation operation with an immutable calculation instant and explicit fixed UTC offset. The evaluator MUST NOT perform I/O, network access, filesystem access, process execution, dynamic code loading, or mutation of canonical Sheet data.

## 7. Validation rules

Field validation supports required/non-empty, numeric/date range, text length/pattern, enum membership, uniqueness, reference existence, and safe formula predicates. Reject rules prevent new invalid edits; warning rules may allow explicit confirmation. Existing invalid values remain in source and are flagged, not silently rewritten.

## 8. Formatting, styles, and conditional rules

Formatting is presentation metadata and never changes typed values. Supported properties include font, color/fill, alignment, wrapping, rotation, number/date/time formats, borders, padding, row height, and column width.

Reusable styles have stable IDs and categories table/field/record/cell. A style may inherit from one base style; cycles are invalid. Formatting precedence: built-in default → table style → field style → record style → direct cell style → conditional formatting overlay.

Conditional rules target fields, records, or tables and use typed predicates or safe formula conditions. Rule order is explicit and deterministic; rules never modify source values.

## 9. Sorting, filtering, grouping, and named ranges

Saved view/query configurations include multi-key sorting, AND/OR filter groups, named Filter Views, grouping by one or more fields, aggregate summaries, and named ranges. These are view configurations, not data mutations. Sorting/filtering/grouping does not change IDs or formula bindings.

**REQ-SHEET-010** A named range is declared in the optional references container and has a UUID v4 id, display name, unique formula-name, and one or more ordered member elements. Each member identifies a Table by table-ref and a Field by field-ref; an optional record-ref narrows the member to one Record. Member order is canonical range order. All identifiers resolve by stable IDs, not current coordinates or labels. Renaming a display name MUST NOT change the formula-name or bound ID.

## 10. Views

Built-in view types are Grid, Kanban, and Gantt. At most one instance of each type is permitted. Grid is required. Exactly one view is the default, and root `default-view` must match it; if omitted, Grid is the default.

Each view targets one table by stable table ID. Grid configures field visibility/order/width, frozen rows/fields, density, wrapping, sort/filter/group. Kanban maps an enum/reference field to lanes and uses the same records. Gantt maps compatible fields to task title, start/end/duration, progress, parent, dependency, and milestone roles. No user-defined renderer code or custom view types are part of 1.0.

## 11. Charts and pivot summaries

Charts (bar/column, line, area, pie/doughnut, scatter) and pivot summaries are optional derived analytical definitions inside the Sheet. They reference source fields/ranges by stable IDs. Rendered outputs and computed result cells are derived, not canonical source records. Broken bindings are reported and never silently redirected.

This does not publish a separate Chart extension. A standalone Chart extension remains a future programme item.

## 12. References and excluded capabilities

References target records/fields by stable ID within the same Sheet. Cross-Sheet references are excluded from 1.0. External Drive files, accounts, people/places chips, cloud sharing, comments, collaboration, macros, scripts, add-ons, external database connections, and web fetching are excluded.

## 13. Validation and compatibility

A conforming Sheet validator checks root/version, Core metadata/title, singleton containers and order, unique IDs, table/field/record/value relationships, typed values, formula grammar/bindings/cycles and typed result compatibility, view/default consistency, style/rule/chart/pivot references, asset paths, and unknown-content preservation.

**REQ-SHEET-011** This extension requires Core `>=1.0.0 <2.0.0`. It MUST NOT silently migrate or change format-version. Unsupported major/Core compatibility prevents editing. Older supported versions may be saved only without introducing unsupported constructs.

## 14. Artifacts

- [Basic Sheet XML](examples/basic.fsheet)
- [Draft Formula Language](formula-language.md)
- [Sheet XSD](schemas/sheet.xsd)
- [Sheet Schematron](schematron/sheet.sch)
- [Changelog](changelog.md)
- [Conformance fixtures](../../../conformance/sheet/README.md)
