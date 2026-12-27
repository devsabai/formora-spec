# Formora Spreadsheet Extension 1.0.0

- Status: Draft; initial multi-Sheet contract
- Format Version: 1.0.0
- File extension: `.fspreadsheet`
- XML root: `<spreadsheet>`
- Namespace: `urn:formora:spreadsheet:1`
- Core dependency: `urn:formora:core:1` (`>=1.0.0 <2.0.0`)
- Related transition plan: [FORMAT-TRANSITION-PLAN.md](../../../FORMAT-TRANSITION-PLAN.md)

## 1. Purpose and terminology

A Spreadsheet is one portable XML file containing one or more Sheets. Each Sheet owns structured tabular data and one or more views. The model is designed for ordinary task lists, project datasets, reference lists, and other structured information. External AI systems can read and edit the XML using this specification without launching Formora.

- **Spreadsheet**: the file-level container and cross-Sheet reference boundary.
- **Sheet**: a named, independently addressable dataset/view container inside a Spreadsheet.
- **Table**: a named set of fields and records inside one Sheet.
- **Grid**: a view that displays records and fields as rows and columns; it is not a file or data container.
- **Cell value**: a value belonging to a record and field, not an identity based on row/column coordinates.

A Spreadsheet contains at least one Sheet. A Sheet contains one or more named Tables. Sheets may represent separate projects, task lists, people, statuses, or other related datasets.

## 2. XML envelope

The file is XML 1.0 encoded as UTF-8. It has exactly one `spreadsheet` root in `urn:formora:spreadsheet:1`, with required `id` (UUID v4), `format-version` (SemVer), and `core-version-range` attributes. The root contains Core metadata, an optional Core extension manifest, and exactly one `sheets` collection, in that order.

The `sheets` collection contains one or more `sheet` elements. Each Sheet has a required UUID `id`, a required non-empty `name`, and optional `default-view` (`grid` in 1.0). Sheet order is presentation order only. A Sheet contains one Core metadata block followed by exactly one each of `schema`, `data`, and `views`, in that order. Optional `styles` and `rules` containers may follow `views`. Unknown namespaced extension content must be preserved losslessly or the file must be opened read-only.

The Spreadsheet namespace identifies this format family. `format-version` identifies the exact capability contract. A filename extension/root/namespace mismatch is invalid.

## 3. Identity and scope

- Spreadsheet ID identifies the file-level logical object.
- Sheet IDs are unique within a Spreadsheet and remain stable when a Sheet is renamed or reordered.
- Table and Field IDs are unique within their owning Sheet. Record IDs are unique within their owning Table. View IDs are unique within their owning Sheet.
- All addressable IDs are opaque UUID v4 values, globally unique within the containing Spreadsheet, and must not be derived from names, row numbers, column letters, positions, or display labels.
- Moving a Sheet within the same Spreadsheet preserves its IDs. Copying a Sheet creates new IDs for the Sheet and its contained addressable objects; internal references are rewritten to the copied objects, while external-to-that-Sheet references require explicit user resolution.
- Cross-Sheet references identify the target Sheet and Table by stable IDs. Tab order and Sheet names are never reference identities.

## 4. Tables, fields, and records

Each Sheet's `schema` declares one or more `table` elements. A Table has an ID and unique name, and declares one or more `field` elements. A Field has an ID, name, and type. Names are unique within their immediate owner after Unicode normalization and case-insensitive comparison.

The initial 1.0 field types are `text`, `integer`, `decimal`, `boolean`, `date`, `date-time`, `enum`, and `reference`. Additional types may be added compatibly in later minor versions. Canonical numeric values are locale-independent; dates use ISO 8601 calendar dates (`YYYY-MM-DD`). Display formatting does not alter stored values.

The Sheet's `data` contains exactly one `table-data` for each declared Table. Each `record` has a stable ID and contains zero or more `value` elements identified by `field-ref`. Values are typed according to their Field. Missing, explicit null, and empty string are distinct states.

## 5. Dropdowns and references

A dropdown is a user-interface affordance over a typed field; it is not a separate data type.

### 5.1 Inline enum dropdown

An `enum` Field declares a finite `options` list. Each option has a stable token ID and a user-facing label. The stored value is the option ID, not the label. This is appropriate for compact, field-local values such as `open`, `in-progress`, `closed`, or `reopened`.

### 5.2 Cross-Sheet reference dropdown

A `reference` Field is a relationship to a Record in another Table, including a Table in another Sheet of the same Spreadsheet. It declares:

- `target-sheet-ref`: the target Sheet ID;
- `target-table-ref`: the target Table ID within that Sheet;
- `display-field-ref`: the target Field ID whose value is shown in the dropdown;
- optional `on-delete`: `restrict` or `clear`; default is `restrict`.

The stored value is the target Record ID. A renderer derives the dropdown choices from the current records in the target Table and displays each record's `display-field-ref` value. It must not copy a snapshot of labels/options into the referencing Field. Consequently, adding or editing a person in a People Sheet is reflected by subsequent reads/renders of task assignee dropdowns without editing the task Sheet's schema.

A target Sheet, Table, and display Field must resolve within the same Spreadsheet. A reference value must resolve to a Record in the declared target Table. If the target is deleted or unavailable, the reference is unresolved and must be surfaced; it must never silently bind to a different Record.

### 5.3 Reference updates and deletion

- The dropdown's default option order is the current XML Record order in the target Table. A later explicit sort configuration may change presentation order but not stored Record identity.
- Renaming a target Record's display value updates the rendered dropdown label because the renderer resolves `display-field-ref` and the current Record value at read/render time. It does not rewrite the referencing value.
- Renaming the display Field preserves the relationship because `display-field-ref` is a stable Field ID. Deleting that Field is rejected while it is used as a display Field; the relationship must first be changed to another Field.
- Before deleting a target Record, the writer identifies every reference value in the Spreadsheet that targets that Record. If any referencing Field uses `restrict`, the entire deletion is rejected and no reference value is changed. A `clear` policy permits deletion only after all matching reference values are cleared as part of the same atomic operation.
- If a deletion is referenced by both `restrict` and `clear` Fields, `restrict` wins: reject the deletion and leave every reference value unchanged. The writer must not partially clear values before discovering a restricting reference.
- Deleting a target Sheet or Table follows the same incoming-reference policy across all of its Records. The operation is atomic; unresolved incoming references block deletion unless every affected Field uses `clear` and all values are cleared in the same operation.

Cross-Sheet formulas, arbitrary external references, and live external-service entities are outside this initial contract.

## 6. Views and formatting

Every Sheet declares at least one `grid` View. The Sheet's `default-view`, when present, must name a declared View. Grid rows and columns are presentation mappings over Table records and Fields; visual coordinates are not canonical identities.

### 6.1 Basic field and cell formatting

A Field or Value may contain at most one optional `format` element. Field formatting supplies defaults for the column; Value formatting overrides only the properties it explicitly sets. Formatting is presentation metadata and MUST NOT change canonical stored values.

The initial format attributes are:

- `width`: positive logical pixel width (presentation hint; renderers may clamp it).
- `horizontal-align`: `start`, `center`, or `end`.
- `vertical-align`: `top`, `middle`, or `bottom`.
- `wrap`, `bold`, `italic`, and `number-grouping`: `true` or `false`.
- `text-color` and `background-color`: six-digit hexadecimal colors (`#RRGGBB`).
- `number-decimals`: integer from 0 through 10; valid only for `integer` and `decimal` Fields.
- `date-pattern`: `iso`, `dmy-slash`, `mdy-slash`, `d-mmm-yyyy`, or `mmm-d-yyyy`; valid only for `date` and `date-time` Fields.

For Value-level formatting, the referenced Field determines which type-specific properties are permitted. Unspecified Value properties inherit the Field's format. The precedence is therefore: renderer defaults, Field `format`, then Value `format` properties explicitly present. A Value-level property replaces the same Field-level property; omitted properties continue to inherit. There is no named-style reference, parent-style chain, theme, or executable formatting expression in this contract.

`date` values are stored as ISO 8601 calendar dates regardless of display pattern. A Formora UI may provide a date picker for `date` Fields; the picker interaction is not serialized as a separate object. Time-zone and locale presentation must not rewrite the stored date.

#### 6.1.1 Spreadsheet 1.0.0 formatting scope

The supported formatting model in Spreadsheet 1.0.0 is limited to the `format` attributes listed above, attached directly to a Field or Value. Producers MUST NOT emit named style definitions, style references, style inheritance chains, themes, or conditional-formatting rules. Consumers MUST NOT infer formatting semantics from undocumented children of the optional `styles` or `rules` containers; those containers are reserved and MUST be omitted in conforming 1.0.0 files. An implementation encountering such content must treat it as unsupported content and follow the Core extension/preservation rules; it must not silently discard or reinterpret it.

The following features are explicitly outside the Spreadsheet 1.0.0 authoring contract and MUST NOT be generated as native Spreadsheet structures:

- Conditional formatting, including formula-driven rules and rule-priority evaluation.
- Charts and chart data-series/source bindings.
- Pivot tables, pivot dimensions, aggregations, and calculated measures.
- Macros, scripts, external data connections, and spreadsheet automation.

These exclusions are deliberate scope boundaries, not implied support through the XSD's permissive extension points. A producer that needs one of these features must report that the current format version does not define it. A consumer may preserve opaque optional extension content only when the Core preservation contract can be met; unsupported required extensions make the file non-editable.

The initial scope focuses on ordinary tabular editing, basic field/cell formatting, dropdowns, formulas, and practical date display. Advanced spreadsheet presentation, analytics, and automation are deferred to a future format decision.

## 6.2 Formulas

Spreadsheet 1.0.0 supports Google Sheets-style A1 formulas in computed Fields. The normative formula syntax, XML representation, supported function catalog, reference rules, recalculation behavior, and error semantics are defined in [Formula Language 1.0.0](formula-language.md).

A formula is stored as source text in a `formula` child of a `value`; an optional `cached-value` stores the last calculated result separately. Formula source is authoritative and cached values are never authoritative. A formula Field is marked `computed="true"`. Formula expressions begin with `=`, for example `=A1+B1` or `=SUM(A1:A10)`.

The formula language uses familiar Google Sheets A1 references, including ranges, absolute/mixed references, and same-Spreadsheet cross-Sheet references. A range uses a colon (for example `SUM(A1:A10)`); `SUM(A1+A10)` is an expression adding two cells, not a range.

A1 coordinates map to the containing Table's Field declaration order and Record order. Because a Sheet may contain multiple Tables, a Sheet targeted by a cross-Sheet formula MUST identify one Grid View through `formula-view-ref`; that View's Table supplies the target Sheet's cross-Sheet A1 address space. Formula structural edits MUST adjust references to preserve logical cell identity or fail atomically.

Formula evaluation is deterministic, safe, locale-independent, and performed without executing formula text as host-language code. The initial supported function catalog is explicit; unknown functions produce a defined formula error rather than an approximation. External workbooks, network functions, macros, Apps Script, add-ons, and custom functions are outside this contract.

### 6.3 Formatting and advanced-feature scope requirements

**REQ-SPREADSHEET-033** A conforming Spreadsheet 1.0.0 producer MUST omit the reserved `styles` and `rules` containers. Named styles, style references/inheritance, conditional formatting, charts, and pivot tables are not defined as native Spreadsheet 1.0.0 structures and MUST NOT be generated.

## 7. Validation and safety

A conforming reader/writer must validate the XML envelope, UUIDs, unique Sheet/Table/Field names, Record identity, one-to-one Table/data bindings, value-to-Field references, field types, enum option IDs, reference targets, and view bindings. It must reject duplicate IDs, dangling required references, duplicate names within their owner, invalid values, and invalid extension/root/namespace combinations.

XML parsers must disable DTD and external entity processing, external network access, and XInclude unless a separately specified safe local mechanism is used. Unknown extension content must not be silently discarded. A file that cannot be safely preserved must be opened read-only or rejected.

## 8. File extension policy

`.fspreadsheet` is the only supported filename extension for the Spreadsheet format. A Sheet is represented only as a child of a `.fspreadsheet` Spreadsheet root; there is no separate Sheet file format.

The former legacy-import requirement REQ-SPREADSHEET-012 was withdrawn before any stable release. The current no-backward-compatibility rule is REQ-SPREADSHEET-020.

## 9. Normative requirements

- **REQ-SPREADSHEET-001**: A `.fspreadsheet` file MUST contain exactly one `spreadsheet` root in `urn:formora:spreadsheet:1`.
- **REQ-SPREADSHEET-002**: A Spreadsheet MUST contain one or more Sheets with unique stable IDs.
- **REQ-SPREADSHEET-003**: Every Sheet MUST declare at least one Table and exactly one matching data container.
- **REQ-SPREADSHEET-004**: Every Sheet MUST declare at least one Grid View.
- **REQ-SPREADSHEET-005**: A reference Field MUST identify its target Sheet, Table, and display Field by stable IDs.
- **REQ-SPREADSHEET-006**: A reference value MUST identify a Record in its declared target Table.
- **REQ-SPREADSHEET-007**: Reference dropdown choices MUST be derived from current target records and MUST NOT be stored as a copied option snapshot.
- **REQ-SPREADSHEET-008**: Cross-Sheet references MUST resolve only within the containing Spreadsheet.
- **REQ-SPREADSHEET-009**: Deletion of a referenced Record MUST follow the declared `restrict` or `clear` policy and MUST NOT silently retarget references.
- **REQ-SPREADSHEET-010**: Charts and pivot tables MUST NOT be required or implied by Spreadsheet 1.0.0 conformance.

- **REQ-SPREADSHEET-013**: A Field or Value MUST contain no more than one `format` element.
- **REQ-SPREADSHEET-014**: Value-level formatting MUST override only explicitly specified properties and MUST inherit unspecified properties from the Field format.
- **REQ-SPREADSHEET-015**: Formatting metadata MUST NOT alter canonical stored values.
- **REQ-SPREADSHEET-016**: Type-specific formatting properties MUST be valid for the referenced Field type and MUST use the defined 1.0 value ranges/enumerations.
- **REQ-SPREADSHEET-017**: A writer MUST reject deletion atomically when any incoming reference uses `restrict`, leaving all references unchanged.
- **REQ-SPREADSHEET-018**: A writer MUST clear all affected values atomically before completing a deletion when all incoming references use `clear`.
- **REQ-SPREADSHEET-019**: A writer MUST reject deletion of a display Field while any reference Field uses its stable ID as `display-field-ref`.
- **REQ-SPREADSHEET-020**: A conforming Formora Spreadsheet file MUST use the `.fspreadsheet` extension.
- **REQ-SPREADSHEET-021**: A formula value MUST store its formula source separately from any cached calculated result.
- **REQ-SPREADSHEET-022**: A formula MUST be stored only in a Value whose owning Field is marked `computed="true"`.
- **REQ-SPREADSHEET-023**: Formula source MUST use the leading `=` and Google Sheets-style A1 syntax defined by Formula Language 1.0.0.
- **REQ-SPREADSHEET-024**: Same-Sheet A1 references MUST resolve against the formula cell's containing Table using Field declaration order and Record order.
- **REQ-SPREADSHEET-025**: A Sheet targeted by a cross-Sheet A1 formula MUST identify its target Grid View using `formula-view-ref`.
- **REQ-SPREADSHEET-026**: Cross-Sheet formulas MUST resolve only within the containing Spreadsheet.
- **REQ-SPREADSHEET-027**: Formula structural edits MUST adjust affected references to preserve logical cell identity or reject the edit atomically.
- **REQ-SPREADSHEET-028**: Formula evaluation MUST be deterministic and MUST NOT execute formula source as host-language code.
- **REQ-SPREADSHEET-029**: Formula dependencies MUST be recalculated when an input changes, and circular dependencies MUST produce a defined formula error.
- **REQ-SPREADSHEET-030**: Formula functions MUST be limited to the explicitly supported catalog; unsupported functions MUST NOT be approximated.
- **REQ-SPREADSHEET-031**: Formula parsing and evaluation MUST be locale-independent.
- **REQ-SPREADSHEET-032**: A cached formula result MUST be treated as non-authoritative and recalculated when stale or invalid.

## Collaboration Extension attachment

The optional `collab:collaboration` payload MAY be present immediately after `core:extensions` in the Spreadsheet root when the file uses Formora Collaboration Extension 1.0. Its namespace is `urn:formora:collaboration:1` and it MUST be declared in the Core extension manifest with a compatible version range. The owning schema imports the Collaboration schema. Collaboration proposals do not alter canonical Spreadsheet content until accepted. See `extensions/collaboration/1.0.0/specification.md` for lifecycle, conflict, preservation, and cleanup requirements.
