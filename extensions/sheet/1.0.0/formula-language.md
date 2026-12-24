# Sheet Formula Language 1.0 — Draft

- Status: Draft, incomplete; not normative for released implementations
- Applies to: Sheet Extension 1.0.0
- Purpose: establish a parser-independent expression grammar baseline

## 1. Safety model

A formula is a pure expression over Sheet values and an explicit calculation context. It is never a general-purpose program. Parsing XML, validating a Sheet, or opening a file MUST NOT evaluate formulas. Evaluation occurs only when an implementation explicitly performs a calculation operation.

Formulas MUST NOT perform I/O, network access, filesystem access, process execution, reflection, dynamic code loading, or mutation of canonical source data.

## 2. Lexical conventions

- Canonical function names are uppercase ASCII identifiers.
- Canonical decimal separator is `.`; no grouping separator is allowed.
- String literals use double quotes. Embedded quote and backslash escaping remains to be finalized.
- Whitespace between tokens is insignificant except inside string literals.
- Field references bind to stable field IDs after parsing.
- Locale-specific aliases are input conveniences and are not serialized.

## 3. Draft grammar (EBNF)

```ebnf
formula          = expression ;
expression       = comparison ;
comparison       = concatenation, [ comparison-operator, concatenation ] ;
concatenation    = additive, { "&", additive } ;
additive         = multiplicative, { ("+" | "-"), multiplicative } ;
multiplicative   = power, { ("*" | "/"), power } ;
power            = unary, [ "^", power ] ;
unary            = [ "+" | "-" ], primary ;
primary          = number
                 | string
                 | boolean
                 | field-reference
                 | table-reference
                 | named-range
                 | function-call
                 | "(", expression, ")" ;
field-reference  = "[@", uuid, "]" ;
table-reference  = identifier, "[", uuid, "]" ;
named-range      = identifier ;
function-call    = identifier, "(", [ argument-list ], ")" ;
argument-list    = expression, { ",", expression } ;
comparison-operator = "=" | "<>" | "<" | "<=" | ">" | ">=" ;
number           = integer, [ ".", digit, { digit } ] ;
integer          = "0" | nonzero-digit, { digit } ;
string           = '"', { string-character }, '"' ;
boolean          = "TRUE" | "FALSE" ;
uuid             = 8hex, "-", 4hex, "-", 4hex, "-", 4hex, "-", 12hex ;
identifier       = letter, { letter | digit | "_" } ;
digit            = "0" | nonzero-digit ;
nonzero-digit    = "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9" ;
hex              = digit | "A" | "B" | "C" | "D" | "E" | "F" ;
letter           = "A"…"Z" | "a"…"z" ;
```

This grammar is a starting draft. The table-reference syntax and identifier escaping/quoting rules require additional decisions before normative release.

## 4. Type and calculation semantics still required

Before release, this document must define:
- Operator precedence and associativity with executable test vectors.
- Numeric promotion, decimal precision/scale, overflow, division-by-zero, and rounding.
- Null, empty, absent, Boolean, text, date/time, duration, currency, and error coercion rules.
- Comparison behavior across types and locale-independent collation.
- Range/array semantics and how table references evaluate.
- Function signatures, arity, argument types, return types, error propagation, and edge cases for every supported function.
- Date/time calculation context, timezone database/version, and volatile function reproducibility.
- Lookup match modes, duplicate matches, and missing-target behavior.
- Circular dependency detection and dependency graph rules.
- Formula serialization whitespace/canonicalization.

## 5. Release gate

The formula language is a release-blocking part of Sheet 1.0.0. The Sheet extension MUST remain Draft until this grammar and semantic contract are complete and covered by positive, negative, boundary, and determinism conformance tests.
