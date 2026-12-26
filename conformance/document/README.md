# Document Conformance Fixtures

| Fixture | Expected | Coverage |
|---|---|---|
| valid-basic.fdocument | valid | Minimal Document envelope and Section/body |
| valid-advanced.fdocument | valid | Page rules, headers/footers, styles, numbering, citations, references, footnotes, images, Text Boxes, tables, TOC and index |
| invalid-no-sections.fdocument | invalid | Required Sections container |
| invalid-broken-reference.fdocument | invalid | Reference target resolution |
| invalid-unsafe-asset.fdocument | invalid | Project-relative image asset path |
| invalid-style-cycle.fdocument | invalid | Custom style inheritance cycle |
| invalid-table-grid.fdocument | invalid | Row-span crossing row groups and grid occupancy |

semantic-vectors.json publishes expected semantic outcomes. XSD validates structural content; Schematron validates declarative cross-element rules; tools/document_semantics.py validates graph/grid rules such as table occupancy and style inheritance cycles.
