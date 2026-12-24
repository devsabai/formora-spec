# Formora Sheet Extension 1.0.0

- Status: Draft — initial public specification candidate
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

A Sheet's `schema` contains one or more named `table` definitions. Each table has unique ID and name and one or more `field` definitions. Field IDs are stable across rename/reorder. Field names are unique within a table after Unicode normalization and case-insensitive comparison.

Format 1.0 field types: `text`, `rich-text`, `integer`, `decimal`, `boolean`, `date`, `time`, `date-time`, `duration`, `currency`, `percent`, `url`, `email`, `enum`, `reference`, and `attachment-ref`.

Booleans serialize as true/false. Decimal values use base-10 semantics. Date/time values use ISO 8601 with explicit timezone for date-time. Currency stores amount and ISO 4217 code together. Percent stores a decimal ratio (0.15 means 15%). Enum values store stable option IDs, not labels.

Field properties include required, description, default, formula, unique, hidden, and width. Defaults apply only when a new record is created; they do not silently backfill existing records. Reference fields identify a target table by ID and define on-delete behavior. Attachment references are safe relative paths within an authorized Project asset area; traversal, absolute paths, and remote URLs are prohibited.

## 5. Data and value states

`data` contains exactly one `table-data` for every table in `schema`; each `table-data` has a table reference and records. Each record has a unique UUID v4 ID. Each value identifies a field by `field-ref`.

A value may be absent, explicit null (`nil="true"`), an empty string, a non-empty typed value, or a formula error. These states are distinct. A record cannot contain duplicate values for the same field. Every field reference must resolve in the owning table. Formula fields do not store authoritative calculated values; any cache must be explicitly marked disposable and tied to a calculation version.

## 6. Formula language and execution safety

Formulas are deterministic, side-effect-free expressions. They are not JavaScript, Python, shell commands, macros, or arbitrary code. Formula references bind to stable IDs in the parsed representation. Parsing XML, validating a Sheet, or opening a file MUST NOT evaluate formulas.

Reference forms include same-record field `[@field-id]`, table field `TableName[field-id]`, named range `RangeName`, and function calls `FUNCTION(argument, ...)`. String literals use double quotes and the canonical decimal separator is a dot.

Supported function groups include arithmetic/comparison, aggregation (SUM, AVERAGE, MIN, MAX, COUNT, COUNTA), logic (IF, IFS, AND, OR, NOT, IFERROR), text, date/time, lookup, and conditional aggregation. Circular dependencies are errors; iterative calculation is not part of 1.0. Formula errors include `#REF!`, `#VALUE!`, `#DIV/0!`, `#NAME?`, `#NUM!`, `#N/A`, and `#CYCLE!`. TODAY/NOW use an explicit calculation timestamp and timezone context. External-data functions and custom scripts are excluded.

The [Draft Formula Language](formula-language.md) provides an initial EBNF. It remains incomplete: operator precedence, coercion, date/time arithmetic, range/array semantics, and function-by-function signatures/results still require normative definition and test vectors. This is a release-blocking requirement.

## 7. Validation rules

Field validation supports required/non-empty, numeric/date range, text length/pattern, enum membership, uniqueness, reference existence, and safe formula predicates. Reject rules prevent new invalid edits; warning rules may allow explicit confirmation. Existing invalid values remain in source and are flagged, not silently rewritten.

## 8. Formatting, styles, and conditional rules

Formatting is presentation metadata and never changes typed values. Supported properties include font, color/fill, alignment, wrapping, rotation, number/date/time formats, borders, padding, row height, and column width.

Reusable styles have stable IDs and categories table/field/record/cell. A style may inherit from one base style; cycles are invalid. Formatting precedence: built-in default → table style → field style → record style → direct cell style → conditional formatting overlay.

Conditional rules target fields, records, or tables and use typed predicates or safe formula conditions. Rule order is explicit and deterministic; rules never modify source values.

## 9. Sorting, filtering, grouping, and named ranges

Saved view/query configurations include multi-key sorting, AND/OR filter groups, named Filter Views, grouping by one or more fields, aggregate summaries, and named ranges. These are view configurations, not data mutations. Sorting/filtering/grouping does not change IDs or formula bindings. Named ranges resolve by IDs, not current coordinates.

## 10. Views

Built-in view types are Grid, Kanban, and Gantt. At most one instance of each type is permitted. Grid is required. Exactly one view is the default, and root `default-view` must match it; if omitted, Grid is the default.

Each view targets one table by stable table ID. Grid configures field visibility/order/width, frozen rows/fields, density, wrapping, sort/filter/group. Kanban maps an enum/reference field to lanes and uses the same records. Gantt maps compatible fields to task title, start/end/duration, progress, parent, dependency, and milestone roles. No user-defined renderer code or custom view types are part of 1.0.

## 11. Charts and pivot summaries

Charts (bar/column, line, area, pie/doughnut, scatter) and pivot summaries are optional derived analytical definitions inside the Sheet. They reference source fields/ranges by stable IDs. Rendered outputs and computed result cells are derived, not canonical source records. Broken bindings are reported and never silently redirected.

This does not publish a separate Chart extension. A standalone Chart extension remains a future programme item.

## 12. References and excluded capabilities

References target records/fields by stable ID within the same Sheet. Cross-Sheet references are excluded from 1.0. External Drive files, accounts, people/places chips, cloud sharing, comments, collaboration, macros, scripts, add-ons, external database connections, and web fetching are excluded.

## 13. Validation and compatibility

A conforming Sheet validator checks root/version, Core metadata/title, singleton containers and order, unique IDs, table/field/record/value relationships, typed values, formula grammar/bindings/cycles, view/default consistency, style/rule/chart/pivot references, asset paths, and unknown-content preservation.

This extension requires Core `>=1.0.0 <2.0.0`. It MUST NOT silently migrate or change format-version. Unsupported major/Core compatibility prevents editing. Older supported versions may be saved only without introducing unsupported constructs.

## 14. Artifacts

- [Basic Sheet XML](examples/basic.fsheet)
- [Draft Formula Language](formula-language.md)
- [Sheet XSD](schemas/sheet.xsd)
- [Sheet Schematron](schematron/sheet.sch)
- [Changelog](changelog.md)
- [Conformance fixtures](../../../conformance/sheet/README.md)
