# Sheet Extension 1.0.0 Changelog

## Draft — 2026-12-24

- Initial public Sheet Extension candidate reconciled from the application repository's Sheet Format 1.0 design baseline.
- Added Core compatibility and shared Core metadata/extension manifest envelope.
- Draft only; not a published normative release.
- Completed the Sheet Formula Language 1.0 grammar, precedence/associativity, Decimal arithmetic, strict typed operators, Blank/error semantics, reference binding, standard function signatures, deterministic date/time context, and circular dependency rules.
- Added a standard-library reference formula parser/evaluator and conformance vectors for arithmetic, precedence, text/date functions, lookups, conditional aggregation, stable errors, and calculation context.
- Added Sheet semantic validation for Unicode-normalized names, typed values, required/unique fields, table/record/value relationships, reference resolution, formula grammar/bindings/cycles, and default views.
- Added stable Sheet diagnostic codes and positive/negative semantic fixtures, including a circular formula dependency case.
- Draft only; complete XSD content models, wider style/rule/chart/pivot binding checks, security conformance, and preservation-capable Reader/Writer interoperability remain open.


## Deprecation — 2026-12-25

- This single-Sheet format is superseded for new authoring by Spreadsheet 1.0.0.
- `.fsheet` remains a legacy import suffix; it is not interchangeable with `.fspreadsheet`.
