# Sheet Formula Language 1.0

- Status: Draft — normative candidate; subject to Sheet 1.0 conformance review
- Applies to: Sheet Extension 1.0.0
- Formula source encoding: UTF-8
- Formula evaluation: explicit calculation operation only

## 1. Safety and execution model

A formula is a deterministic, side-effect-free expression. It is not JavaScript, Python, shell code, a macro, or a general-purpose program. Formula parsing and reference binding MUST NOT evaluate a formula. Opening, displaying, indexing, or structurally validating a Sheet MUST NOT evaluate formulas. Evaluation occurs only after an explicit calculation request.

Formula evaluation MUST NOT perform filesystem, network, process, reflection, dynamic-code-loading, or other external I/O. It MUST NOT mutate canonical Sheet data. Custom functions, external-data functions, iterative calculation, user-defined scripts, and plugin callbacks are outside 1.0.

The serialized formula is the expression only and MUST NOT include a leading `=`. Function names are case-insensitive on input and MUST be serialized in uppercase ASCII.

## 2. Lexical rules

- Whitespace between tokens is insignificant and is not permitted to alter string-literal content.
- Decimal separator is `.`; grouping separators and exponent notation are not part of 1.0 numeric literals.
- A numeric literal is an unsigned base-10 integer or decimal. Leading zeroes are prohibited except for the literal `0`.
- String literals use double quotes and JSON string escapes: `\\`, `\"`, `\b`, `\f`, `\n`, `\r`, `\t`, and `\uXXXX`. Unpaired UTF-16 surrogate escapes are invalid.
- Boolean literals are `TRUE` and `FALSE`.
- UUID references use canonical UUID v4 text. The parser binds them to stable IDs, not positions or labels.
- Identifiers use ASCII letters followed by ASCII letters, digits, or underscore. Identifier comparison is case-insensitive using ASCII folding.
- Formula names, table formula-names, and named-range names MUST be unique in their applicable scope after case-insensitive comparison.
- A table reference uses the table's formula-name and a stable field UUID. A named range resolves to its stable range ID during binding. Renaming an object MUST update the serialized identifier references while preserving the bound IDs.

## 3. EBNF grammar

```ebnf
formula             = expression ;
expression          = comparison ;
comparison          = concatenation, [ comparison-operator, concatenation ] ;
concatenation       = additive, { "&", additive } ;
additive            = multiplicative, { ("+" | "-"), multiplicative } ;
multiplicative      = unary, { ("*" | "/"), unary } ;
unary               = ("+" | "-"), unary | power ;
power               = primary, [ "^", unary ] ;
primary             = number | string | boolean
                    | field-reference | table-reference | named-range
                    | function-call | "(", expression, ")" ;
field-reference     = "[@", uuid-v4, "]" ;
table-reference     = identifier, "[", uuid-v4, "]" ;
named-range         = identifier ;
function-call       = identifier, "(", [ argument-list ], ")" ;
argument-list       = expression, { ",", expression } ;
comparison-operator = "=" | "<>" | "<" | "<=" | ">" | ">=" ;
number              = integer, [ ".", digit, { digit } ] ;
integer             = "0" | nonzero-digit, { digit } ;
string              = '"', { string-character | escape }, '"' ;
escape              = "\\", ('"' | "\\" | "/" | "b" | "f" | "n" | "r" | "t" | "u", 4hex) ;
string-character    = ? any Unicode scalar except quotation mark, reverse solidus, and control characters ? ;
boolean             = "TRUE" | "FALSE" ;
uuid-v4             = 8hex, "-", 4hex, "-", "4", 3hex, "-", variant, 3hex, "-", 12hex ;
variant             = "8" | "9" | "A" | "B" | "a" | "b" ;
identifier          = letter, { letter | digit | "_" } ;
digit               = "0" | nonzero-digit ;
nonzero-digit       = "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9" ;
hex                 = digit | "A"…"F" | "a"…"f" ;
letter              = "A"…"Z" | "a"…"z" ;
```

Comparison is non-associative: `a < b < c` is invalid. Use `AND(a < b, b < c)`. Exponentiation is right-associative and binds more tightly than unary signs: `-2^2` is `-4`; `2^3^2` is `512`; `2^-2` is `0.25`. The remaining precedence from highest to lowest is unary, multiplication/division, addition/subtraction, concatenation, and comparison.

## 4. Values, blanks, and errors

Formula values are Boolean, Decimal, Text, Date, Time, DateTime, Duration, Currency, Reference, Blank, Range, or Formula Error. A Range is an ordered sequence of values and is not itself a scalar.

An absent field value and an explicit XML null both evaluate as Blank. Their source representations remain distinct. Empty Text is not Blank. Blank compares equal only to Blank. A comparison between Blank and a non-Blank value returns `#VALUE!`.

Arithmetic does not implicitly coerce Text, Boolean, Date, Time, Currency, or Blank to numbers. Arithmetic operators require numeric operands. Concatenation `&` requires Text operands. Comparison requires operands of the same logical type, except Integer/Decimal are both numeric. Text comparison uses Unicode code-point order and is locale-independent. Date, Time, and DateTime compare only with the same type.

Ranges and table-column references are accepted only by functions that explicitly accept a range. Using a Range as a scalar operand returns `#VALUE!`.

Formula errors are values, not process exceptions. Stable errors are `#REF!`, `#VALUE!`, `#DIV/0!`, `#NAME?`, `#NUM!`, `#N/A`, and `#CYCLE!`. An implementation MUST NOT silently substitute zero, empty text, or a different reference when an error occurs.

## 5. Decimal arithmetic

All numeric calculations use decimal arithmetic, never binary floating point. The calculation context has 34 significant decimal digits and round-half-even rounding. The supported adjusted exponent range is -6143 through +6144. Results outside the supported range return `#NUM!`. Division by zero returns `#DIV/0!`. Power requires an integer exponent whose absolute value does not exceed 10,000; zero to a negative exponent returns `#DIV/0!`. A non-integer exponent returns `#NUM!`.

Integer and Decimal field values are both represented as Decimal during formula evaluation. An implementation MUST validate that a result can be stored in the destination field type before committing it. Formula evaluation itself never rewrites the field's declared type.

## 6. References and range ordering

- `[@field-uuid]` reads that field from the current record. A missing or null value returns Blank.
- `TableFormulaName[field-uuid]` returns the values of that field from the referenced table, in the table's canonical record order. An unresolved table or field returns `#REF!`.
- `NamedRange` returns the values in the named range's declared order. An unresolved name returns `#NAME?`.
- A bound formula reference MUST retain its stable table, field, record, or named-range IDs when records are sorted, filtered, grouped, or moved.
- Range functions preserve source order. Exact lookup returns the first matching item in source order.

## 7. Operator semantics

| Operator | Meaning | Result |
|---|---|---|
| `+`, `-` (unary) | Numeric sign | Decimal |
| `+`, `-`, `*`, `/`, `^` | Decimal arithmetic | Decimal |
| `&` | Text concatenation | Text |
| `=`, `<>`, `<`, `<=`, `>`, `>=` | Strict typed comparison | Boolean |

Logical conjunction/disjunction are functions `AND` and `OR`, not infix operators. They short-circuit in argument order. A logical argument MUST be Boolean; no truthiness conversion is performed.

## 8. Standard function catalogue

Function names are case-insensitive; the names below are canonical. Arguments shown as `range-or-value...` accept scalar values or ranges. Unless stated otherwise, wrong arity or incompatible types return `#VALUE!`.

| Function | Signature | Result and rules |
|---|---|---|
| SUM | `SUM(range-or-value...)` | Decimal sum; Blank values are ignored; nonnumeric non-Blank values return `#VALUE!`; empty input sum is zero. |
| AVERAGE | `AVERAGE(range-or-value...)` | Decimal mean of numeric values; Blank ignored; no numeric values returns `#DIV/0!`. |
| MIN / MAX | `MIN(range-or-value...)`, `MAX(range-or-value...)` | Lowest/highest numeric value; Blank ignored; empty numeric set returns zero. |
| COUNT | `COUNT(range-or-value...)` | Counts numeric values; ignores Text, Boolean, and Blank. |
| COUNTA | `COUNTA(range-or-value...)` | Counts all non-Blank values; empty Text counts. |
| IF | `IF(condition, value-if-true, value-if-false)` | Evaluates only the selected branch. Condition MUST be Boolean. |
| IFS | `IFS(condition, value, ..., default-value)` | Odd number of arguments; evaluates pairs in order and then the default. |
| AND / OR | `AND(condition...)`, `OR(condition...)` | Boolean short-circuit evaluation; every evaluated argument MUST be Boolean. |
| NOT | `NOT(condition)` | Boolean negation. |
| IFERROR | `IFERROR(value, fallback)` | Evaluates fallback only when value produces a Formula Error. |
| CONCAT | `CONCAT(text...)` | Concatenates Text arguments without separators. |
| LEFT / RIGHT | `LEFT(text[, count])`, `RIGHT(text[, count])` | Returns count Unicode scalar values; count defaults to 1 and MUST be a nonnegative integer. |
| MID | `MID(text, start, count)` | 1-based start and nonnegative integer count. |
| LEN | `LEN(text)` | Number of Unicode scalar values. |
| LOWER / UPPER | `LOWER(text)`, `UPPER(text)` | Unicode case mapping, independent of locale. |
| TRIM | `TRIM(text)` | Removes leading/trailing Unicode whitespace and collapses each internal whitespace run to one U+0020 space. |
| DATE | `DATE(year, month, day)` | Valid Gregorian Date; invalid calendar dates return `#VALUE!`; no overflow normalization. |
| TIME | `TIME(hour, minute, second)` | Time with 0≤hour<24, 0≤minute<60, 0≤second<60; fractional seconds are truncated to microsecond precision. |
| DATEVALUE / TIMEVALUE | `DATEVALUE(text)`, `TIMEVALUE(text)` | Parse ISO 8601 Date or local Time text; invalid text returns `#VALUE!`. |
| YEAR / MONTH / DAY | `YEAR(date)`, `MONTH(date)`, `DAY(date)` | Integer component of Date or DateTime. |
| HOUR / MINUTE / SECOND | `HOUR(time)`, `MINUTE(time)`, `SECOND(time)` | Time component; DateTime is also accepted. |
| TODAY | `TODAY()` | Date in the explicit calculation context's fixed UTC offset. |
| NOW | `NOW()` | DateTime in the explicit calculation context's fixed UTC offset. |
| LOOKUP | `LOOKUP(value, lookup-range, result-range)` | Exact match only; returns corresponding first result; no match returns `#N/A`; range lengths MUST match. |
| MATCH | `MATCH(value, lookup-range)` | Exact first match, 1-based position; no match returns `#N/A`. |
| INDEX | `INDEX(range, position)` | Returns the 1-based item; out-of-range position returns `#REF!`. |
| SUMIF | `SUMIF(criteria-range, criterion[, sum-range])` | Sums matching positions; default sum-range is criteria-range; incompatible values do not match. |
| COUNTIF | `COUNTIF(criteria-range, criterion)` | Counts exact typed matches. |
| AVERAGEIF | `AVERAGEIF(criteria-range, criterion[, average-range])` | Averages matching numeric positions; no numeric matches returns `#DIV/0!`. |

Aggregate functions ignore Blank values. SUM, AVERAGE, MIN, and MAX reject nonnumeric non-Blank values. COUNT ignores nonnumeric values; COUNTA counts every non-Blank value, including empty Text. Conditional criteria use exact typed equality; a Blank or incompatible value does not match a non-Blank criterion.

## 9. Date/time calculation context

Every calculation request supplies an immutable calculation instant with an explicit UTC offset in the range -14:00 through +14:00. The offset is fixed for that calculation; IANA timezone names and daylight-saving transitions are not inferred by the formula engine. This avoids host-local timezone and timezone-database differences. TODAY and NOW MUST use the supplied instant and offset and MUST NOT read the system clock.

DateTime source values MUST carry an explicit UTC offset. Formula evaluation MUST NOT use the machine's locale, current clock, or default timezone.

## 10. Dependency graph and circular references

The implementation binds each formula reference to stable IDs and builds a directed dependency graph at record-field granularity. A formula node depends on every referenced formula node; a table-column or named-range reference depends on all formula nodes represented by that range. A cycle causes every member of the cycle to evaluate as `#CYCLE!`. Formulas that depend on a cycle receive the propagated `#CYCLE!` error. Iterative calculation is not supported.

For deterministic calculation, ready nodes MUST be evaluated in ascending lexical order of their stable table ID, record ID, and field ID. Independent formulas therefore produce the same results regardless of parser traversal order.

## 11. Conformance

The public conformance vectors define parser acceptance, precedence, arithmetic, function results, stable errors, date/time behavior, and cycle detection. An implementation MUST pass all positive and negative vectors for the declared Formula Language version. Formula parsing/evaluation limits and hostile-input resource budgets are specified by the Core security profile and WP-6.
