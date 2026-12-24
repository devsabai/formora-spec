# Document Conformance Fixtures

| Fixture | Expected | Coverage |
|---|---|---|
| valid-basic.fdoc | valid | Minimal Document envelope and Section/body |
| valid-advanced.fdoc | valid | Page rules, headers/footers, styles, numbering, citations, references, footnotes, images, Text Boxes, tables, TOC and index |
| invalid-no-sections.fdoc | invalid | Required Sections container |
| invalid-broken-reference.fdoc | invalid | Reference target resolution |
| invalid-unsafe-asset.fdoc | invalid | Project-relative image asset path |
| invalid-style-cycle.fdoc | invalid | Custom style inheritance cycle |
| invalid-table-grid.fdoc | invalid | Row-span crossing row groups and grid occupancy |

semantic-vectors.json publishes expected semantic outcomes. XSD validates structural content; Schematron validates declarative cross-element rules; tools/document_semantics.py validates graph/grid rules such as table occupancy and style inheritance cycles.
