# Sheet Conformance Fixtures

| Fixture | Expected | Rule |
|---|---|---|
| valid-basic.fsheet | valid | SHEET-ROOT-001, SHEET-SCHEMA-001, SHEET-DATA-001 |
| invalid-missing-table-data.fsheet | invalid | SHEET-DATA-001 |
| invalid-formula-cycle.fsheet | invalid | SHEET-FORMULA-005 |

formula-vectors.json tests the parser, precedence, arithmetic, standard functions, and stable formula errors. semantic-vectors.json tests complete Sheet semantic validation. The semantic validator additionally covers typed values, required/unique fields, Unicode-normalized names, reference resolution, formula bindings/cycles, and default views.

A complete conformance suite must additionally cover richer style/rule/chart/pivot bindings, attachment security, and unknown-content preservation.
