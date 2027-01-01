# Document Conformance Fixtures

| Fixture | Expected | Coverage |
|---|---|---|
| valid-basic.fdocument | valid | Minimal Document envelope and Section/body |
| valid-advanced.fdocument | valid | Page rules, headers/footers, styles, numbering, citations, references, footnotes, images, Text Boxes, tables, TOC and index |
| invalid-no-sections.fdocument | invalid | Required Sections container |
| invalid-broken-reference.fdocument | invalid | Reference target resolution |
| invalid-unsafe-asset.fdocument | invalid | Project-relative image asset path |
| invalid-style-cycle.fdocument | invalid | Custom style inheritance cycle |
| valid-nested-list.fdocument | valid | Nested List depth maps to the matching numbering level |
| invalid-list-depth.fdocument | invalid | Nested List depth exceeds available numbering levels (`DOC-NUM-009`) |
| invalid-list-continuation-definition.fdocument | invalid | continue-from target uses a different numbering definition (`DOC-NUM-008`) |
| invalid-character-style-property.fdocument | invalid | Character Style rejects paragraph-only alignment (`DOC-STYLE-008`) |
| invalid-table-grid.fdocument | invalid | Row-span crossing row groups and grid occupancy |

semantic-vectors.json publishes expected semantic outcomes. XSD validates structural content; Schematron and tools/document_semantics.py enforce style-kind property applicability, nested-list level availability, continuation target compatibility, references, graph rules and table-grid occupancy. Numbering sequence values are derived from the explicit List sequence rules in REQ-DOC-010.
