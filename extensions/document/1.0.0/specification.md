# Formora Document Extension 1.0.0

- Status: Draft — initial public specification candidate
- Extension version: 1.0.0
- Namespace: `urn:formora:document:1`
- File extension: `.fdoc`
- Required dependency: Core `>=1.0.0 <2.0.0`
- Source baseline: application repository Document Format 1.0 design specification

## 1. Purpose

The Document Extension defines a portable, flow-based rich document model. A Document is one XML file with exactly one `document` root. It is not an application document object requiring a Formora runtime.

The extension retains the agreed Document 1.0 capability baseline: sections, page setup/layout, headers/footers, text and block content, tables, images, text boxes, references, bookmarks, citations, generated navigation, styles, numbering, and explicit page/section breaks. Rendering algorithms that do not affect canonical data meaning remain implementation-defined.

## 2. Envelope and root

The root expanded name is `{urn:formora:document:1}document`. Required unqualified attributes:
- `id`: Core UUID v4, stable for the logical Document.
- `format-version`: SemVer; this release is `1.0.0`.
- `core-version-range`: Core Version Range; this release requires `>=1.0.0 <2.0.0`.

The root declares `xmlns:core="urn:formora:core:1"` and contains:
1. exactly one required `core:metadata`;
2. optional `core:extensions`;
3. extension payload in this order: `styles?`, `numbering?`, `sections`.

The Core metadata container is required to preserve the former required Document metadata region. No particular metadata field is mandatory in Document 1.0. The former extension-local `metadata` container in pre-publication examples is replaced by `core:metadata`.

## 3. Identity and references

- Root Document ID is UUID v4 and stable for the Document lifetime.
- Addressable Document elements carry stable UUID v4 IDs. The 1.0 model identifies sections, bookmarks, and referenceable content targets as addressable; the extension's referenceability table is authoritative.
- Existing IDs are preserved when content is edited or moved.
- A copied logical object receives a new ID for itself and copied addressable descendants.
- IDs are unique within one Document.
- References target stable IDs, never page number, display position, or text label.
- Deleting a referenced target must leave references detectably broken; never silently retarget.

## 4. Document content model

The root's extension payload is:

| Element | Cardinality | Meaning |
|---|---:|---|
| `styles` | 0..1 | Reusable paragraph, character, table, and cell styles |
| `numbering` | 0..1 | Reusable list/numbering definitions |
| `sections` | 1 | Ordered sections; at least one |

Each `section` may define section start behavior, page properties, headers, footers, and a body. Header/footer content reuses supported document block and inline constructs. Header/footer variants include default, first-page, odd-page, and even-page; link-to-previous inheritance is supported.

### 4.1 Block and inline vocabulary

Block categories:
- `heading`, `paragraph`, `list`, `list-item`, `quote`;
- `image`, `text-box`, `table`;
- `bookmark`, `page-break`, `section-break`;
- `table-of-contents`, `index`, `index-entry`, `footnote`.

Inline categories:
- `text`, `bold`, `italic`, `underline`, `code`;
- `hyperlink`, `reference`, `citation`, `footnote-reference`.

The current XSD validates the shared envelope and root content sequence. It intentionally does not claim exhaustive validation of every nested block/inline content model. Those detailed content models and semantic constraints remain Draft requirements and must be completed before a normative release.

### 4.2 Tables

A table contains ordered rows; each row contains ordered cells. Supported features include header/footer rows, caption, nested tables, row/column spans, cell dimensions, alignment, padding, backgrounds, borders, fixed/auto layout, repeat-header behavior, and row-splitting controls. Span ranges and row/column occupancy must be semantically valid.

### 4.3 Images and assets

Image elements reference binary assets; image bytes are not embedded in the Document XML. Supported media include PNG, JPEG, GIF, WebP, and SVG. Properties include dimensions, aspect ratio, crop, rotation, flip, opacity, alt text, caption, border, and placement/wrapping settings.

Asset references are relative to an authorized Project asset area. Absolute paths, traversal outside that area, and implicit network retrieval are prohibited. Missing assets do not authorize deleting the image element.

### 4.4 Text boxes

A text box is a container, not a scalar string. It may contain supported paragraphs, headings, lists, images, and tables. Nested text boxes are excluded from 1.0. Layout may be inline, floating, or positioned where supported.

## 5. Page setup and layout

Page setup may be specified at Document default, Section override, or explicit Page override. Child values override only explicitly set properties; other properties inherit. Reset removes the override.

Supported properties include paper presets (ISO A0–A6, ISO B series, Letter, Legal, Tabloid, and custom dimensions), orientation, margins, gutter, page color/border, columns and spacing, header/footer distance and dimensions, and page numbering.

Canonical physical units for page geometry are millimeters. UI display units do not alter stored physical values. Flow layout is default; positioned layout is available for supported objects. Page-position rules and explicit page boundaries are distinct. Visual pagination and renderer geometry are not canonical identities.

## 6. Styles and numbering

Character and paragraph formatting are separate. Properties include font family/fallback, size, weight, style, color/highlight, alignment, line height, letter/word spacing, paragraph spacing, indentation, and tab stops.

Built-in styles include Normal, Title, Subtitle, and Heading 1–6. Document-defined styles may inherit from one base style; cycles are invalid. Direct formatting overrides only explicitly specified properties.

List definitions are separate from list instances. Supported markers include bullets, Arabic, alphabetic, Roman, and custom text. Numbering supports nested levels, start/restart/continue behavior, prefixes/suffixes, and per-level formatting.

## 7. References and generated navigation

References are stable-ID links to supported targets. Cross references may display target label/number, title, and computed current page. Page values are derived by layout and must not be persisted as authoritative identity.

Bookmarks are explicit stable-ID anchors. Hyperlinks may target internal bookmarks or external HTTP(S)/mailto destinations. External destinations are untrusted data and open only through explicit user action; validation does not fetch them.

Citation sources, in-text citations, bibliography, table of contents, and index structures are represented as document data. Generated display values may be derived, but source definitions and references remain canonical.

## 8. Validation and error handling

In addition to Core validation, a conforming Document validator checks:
- Exactly one Core metadata container and one sections container; at least one section.
- Correct ordering and singleton cardinality of styles and numbering.
- Unique IDs and valid ID syntax.
- Valid section/page/header/footer/body structure and permitted nesting.
- Valid table row/cell structure and non-overlapping spans.
- Valid references/bookmark targets and explicit broken-reference handling.
- Valid style inheritance without cycles.
- Valid numbering definitions and references.
- Safe asset reference syntax and allowed Project-relative paths.
- Valid page measurement values and enumerations.
- Preservation of unknown extension content.

A structural XSD pass is not sufficient to prove all semantic rules. See the Document Schematron and conformance fixtures. The nested Document content model and comprehensive semantic checks remain release-blocking work.

## 9. Compatibility and migration

Document versioning is independent from Core and Sheet. This release requires Core `>=1.0.0 <2.0.0`. A reader MUST NOT silently migrate or change `format-version`. A newer unsupported major or unsatisfied Core range prevents editing. Older supported versions may be saved without introducing unsupported constructs. Migration, when separately supported, is explicit, previewed, validated, and must not be lossy.

## 10. Example and artifacts

See [basic.fdoc](examples/basic.fdoc). It demonstrates the Core envelope, one section, page setup, and basic text content. It is illustrative and does not cover every supported construct.

- [Document XSD](schemas/document.xsd)
- [Document Schematron](schematron/document.sch)
- [Document changelog](changelog.md)
- [Conformance fixtures](../../../conformance/document/README.md)
