# Spreadsheet Conformance Fixtures

These fixtures exercise the current Spreadsheet workbook format (Draft 1.0.0). A Spreadsheet file may contain multiple Sheets; no standalone Sheet file is defined or tested here.

| Fixture | Expected | Coverage |
|---|---|---|
| valid-basic.fspreadsheet | valid | Workbook envelope, multi-Sheet structure, schema/data/view relationships, references |
| formulas-basic.fspreadsheet | valid | Formula source and cached values, A1 formula syntax, and same-Spreadsheet cross-Sheet references |
| invalid-dangling-sheet-reference.fspreadsheet | invalid | Reference to a missing Sheet |
| invalid-reserved-styles.fspreadsheet | invalid | Reserved unsupported styles/rules containers are rejected for Spreadsheet 1.0.0 |

Additional machine-readable coverage is published in `semantic-vectors.json`, `formula-language-vectors.json`, and `reference-deletion-vectors.json`. Formula syntax and semantics are defined by the [Formula Language 1.0.0](../../extensions/spreadsheet/1.0.0/formula-language.md) contract.

The former standalone Sheet format is retired and is not a current fixture family. A Sheet is only an element inside a `.fspreadsheet` workbook.
