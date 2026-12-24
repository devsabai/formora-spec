# Sheet Conformance Fixtures

| Fixture | Expected | Rule |
|---|---|---|
| valid-basic.fsheet | valid | SHEET-ROOT-001, SHEET-SCHEMA-001, SHEET-DATA-001 |
| invalid-missing-table-data.fsheet | invalid | SHEET-DATA-001 |

A complete suite must additionally cover field/value typing, uniqueness, formulas and cycles, views/defaults, styles/rules, chart/pivot references, attachment paths, and unknown-content preservation.
