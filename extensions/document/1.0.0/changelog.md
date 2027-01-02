# Document Extension 1.0.0 Changelog


## Citation formatting clarification

- Defined precision-preserving display formats for APA 7 webpage dates, MLA 8 bibliography dates, and Chicago 17 Author-Date webpage/access dates.
- Clarified that APA 7 reference entries omit a terminal period after a DOI/URL.
- Standardized citation field keys for thesis type, repository, version, and other contributors. The generic `edition` field is not a thesis designation.
- Clarified that same-author/year disambiguation suffixes attach to the year component before date components.

## Unreleased

- Specify the complete style-kind property matrix and deterministic style inheritance/direct-formatting precedence and reset semantics.
- Define structural nested-list level selection, per-List numbering sequences, and same-definition/same-depth continue-from behavior; add semantic diagnostics and conformance fixtures.
- Standardize external image assets in the shared Project-level images/ directory and Project-relative images/... references.
- Prohibit embedded/Base64 image payloads in Document XML and preserve references when an asset is missing.

## Draft — 2026-12-24

- Initial public Document Extension candidate reconciled from the application repository's Document Format 1.0 design baseline.
- Added Core compatibility and shared Core metadata/extension manifest envelope.
- Defined an explicit root/Section/block/inline content model, cardinalities, child ordering, and addressable ID/reference rules.
- Defined Document/Section page setup, paper presets, page-position rules, page numbering, columns, headers/footers, and inheritance behavior.
- Defined paragraph/heading formatting, custom/built-in style kinds, list numbering, tables and grid-span semantics, images/assets, Text Boxes, footnotes, citations, bibliography, TOC, index, and extension points.
- Replaced permissive Document schema wildcards with explicit content models and declared extension wrappers.
- Added Schematron rules and semantic validation for references, style/numbering graphs, page geometry, asset safety, table-grid occupancy, and Text Box restrictions.
- Added advanced positive and targeted negative conformance fixtures, published semantic vectors, and 12 Document semantic unit tests.
- Draft only; not a published normative release. Preservation-capable Writer round-trip and independent interoperability review remain open.
- Scoped Document semantic validation to the Document namespace so unknown extension elements with colliding local names are preserved and not misinterpreted as Document vocabulary.
- Hardened semantic table validation so malformed column indexes are reported as stable diagnostics rather than raising parser-side exceptions.


## Transition note — 2026-12-25

- Canonical filename extension is `.fdocument`; XML root and namespace remain unchanged.
- `.fdoc` is unsupported; no backward-compatibility, import, or migration path is defined.

## Unreleased — Session 11 blocker resolution

- Define deterministic Text Box coordinates, paragraph/page anchor origins, rectangular wrap exclusion with a 2 mm gap, page-local stacking, overlap diagnostics, page clipping, and shared Editor/Print/PDF geometry.
- Add the Citation Model and Style Rules 1.0.0 companion, including structured personal/corporate names, partial dates, an explicit eight-source-type support matrix, style-specific in-text/bibliography behavior, sorting, disambiguation, and unsupported-combination diagnostics.
- Extend the Document XSD to accept structured author/editor records while retaining legacy literal values and year/year-month/full-date precision.
- Clarify that a paragraph-anchored Text Box binds to the nearest preceding Paragraph in its Section Body and that page-anchored objects use the page content origin and width.
