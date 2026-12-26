# Formora Spreadsheet Formula Language 1.0.0

- Status: Draft normative companion to Spreadsheet Extension 1.0.0.
- Compatibility target: Google Sheets A1 formula syntax and behavior for the explicitly supported functions below.
- Locale: invariant formula syntax; function names are case-insensitive and argument separators are commas.

## 1. Formula cells and XML representation

A formula belongs to a value in the current Spreadsheet data model. The containing Table supplies the local A1 address space: columns follow the Table's Field declaration order and rows follow its Record order in the corresponding table-data. A1 addresses are presentation coordinates, not persistent identities.

A formula value uses child elements rather than overloading the cached text value:

```xml
<sp:value field-ref="FIELD-UUID">
  <sp:formula>=A1+B1</sp:formula>
  <sp:cached-value type="decimal">42</sp:cached-value>
</sp:value>
```

- `formula` contains the complete formula including the leading `=`.
- `cached-value` is optional and contains the last calculated result in canonical lexical form. Its `type` is the computed Field's value type, or `error` when its text is one of the formula error tokens defined below.
- Formula source is authoritative. A cached value is only a rendering/performance hint and MUST be recalculated when missing, invalid, stale, or when any dependency changes.
- A formula value MUST NOT also contain a literal text value.
- Formula and cached result are distinct from Value formatting metadata.
- A formula may be stored in a value only when its owning Field is marked `computed="true"`. A computed Field may contain formulas for records and blank formula cells for records not yet populated.

A Sheet may contain multiple Tables. Same-Sheet A1 references resolve in the formula cell's containing Table. To make cross-Sheet A1 references unambiguous, a Sheet that is targeted by a cross-Sheet formula MUST declare `formula-view-ref`, identifying exactly one Grid View whose Table defines that Sheet's cross-Sheet A1 address space. A cross-Sheet reference such as `='Sales Data'!B2` resolves through that target Sheet's `formula-view-ref`. The referenced Sheet, View, and Table must exist in the same Spreadsheet.

## 2. A1 references and structural edits

- Columns are labelled A..Z, AA..AZ, and so on; rows are one-based positive integers.
- A cell reference may be relative (`A1`), absolute (`$A$1`), or mixed (`$A1`, `A$1`).
- Ranges use a colon (`A1:A10`, `A1:C10`). A range is a rectangular set of cells and may be passed to range-aware functions.
- Cross-Sheet references use `SheetName!A1`; names containing spaces or special characters are single-quoted, with embedded apostrophes doubled: `'Sales Data'!A1`, `'Bob''s Data'!A1`.
- Sheet names are resolved case-insensitively after Unicode normalization. The XML Sheet ID remains the stable identity; the name is formula-language syntax only.
- A1 coordinates map to the current Table's Field and Record order. A reference outside the used row/column extent resolves to a blank cell.
- A structural edit that inserts, deletes, or moves a referenced row/column MUST rewrite affected formulas using Google Sheets-style reference adjustment so references continue to point to the same logical cells where such cells survive. Deleted referenced cells become `#REF!`. A pure display sort/filter does not rewrite underlying Table order and does not change formula addresses.
- A writer that cannot safely adjust affected formulas MUST reject the structural edit atomically rather than silently changing formula meaning.

## 3. Grammar and operators

Formula source begins with `=`. The expression grammar follows conventional Google Sheets precedence:

1. Parentheses and function calls.
2. Range and reference operators.
3. Unary `+` and `-`.
4. Exponentiation `^`.
5. Multiplication and division `*`, `/`.
6. Addition and subtraction `+`, `-`.
7. Postfix percentage `%`.
8. Text concatenation `&`.
9. Comparisons `=`, `<>`, `<`, `<=`, `>`, `>=`.

Function arguments are separated by commas. String literals use double quotes; an embedded quote is doubled. Numeric literals use a dot as decimal separator and no grouping separator. Formula syntax and evaluation MUST NOT depend on the host machine's locale.

The core expression grammar (EBNF-style) is:

```text
formula       = "=" , expression ;
expression    = comparison ;
comparison   = concatenation , { ("=" | "<>" | "<" | "<=" | ">" | ">=") , concatenation } ;
concatenation = addition , { "&" , addition } ;
addition      = multiplication , { ("+" | "-") , multiplication } ;
multiplication= unary , { ("*" | "/") , unary } ;
unary         = ["+" | "-"] , power ;
power         = primary , {"%"} , ["^" , unary] ;
primary       = number | string | reference | range | function-call | "(" , expression , ")" ;
range         = reference , ":" , reference ;
function-call = identifier , "(" , [expression , {"," , expression}] , ")" ;
reference     = [sheet-name , "!"] , cell ;
cell          = ["$"] , column , ["$"] , row ;
```

## 4. Initial supported function catalog

Function names are case-insensitive. The first Application calculation baseline includes the functions below. Argument coercion, blank handling, error propagation, and return types MUST be deterministic and covered by conformance vectors.

| Category | Functions |
|---|---|
| Aggregation | `SUM`, `AVERAGE`, `MIN`, `MAX`, `COUNT`, `COUNTA`, `COUNTBLANK` |
| Logical | `IF`, `AND`, `OR`, `NOT`, `IFERROR` |
| Text | `CONCATENATE`, `CONCAT`, `LEFT`, `RIGHT`, `LEN`, `LOWER`, `UPPER`, `TRIM` |
| Numeric | `ABS`, `ROUND`, `ROUNDUP`, `ROUNDDOWN`, `INT`, `MOD`, `POWER`, `SQRT` |
| Information | `ISBLANK`, `ISNUMBER`, `ISTEXT`, `ISERROR`, `ISERR`, `ISNA`, `VALUE` |

This is an initial compatibility baseline, not a claim that every Google Sheets function or add-on is implemented. Functions outside the catalog MUST return the defined `#NAME?` error and MUST NOT be approximated. Additional Google Sheets-compatible functions may be added in later compatible revisions with explicit tests and a documented compatibility level.

## 5. Evaluation, dependencies, and errors

- Formula evaluation MUST use a parser and deterministic evaluator. Implementations MUST NOT execute formula text as JavaScript, Python, shell, or another host language and MUST NOT use dynamic code evaluation.
- Formula references form a dependency graph. A change to a cell MUST invalidate and recalculate all transitive dependents in dependency order.
- A circular dependency MUST produce `#REF!` for each formula in the cycle; it MUST NOT hang or recurse without bound.
- Errors propagate through expressions unless a function explicitly handles them (for example `IFERROR`).
- The initial error values are `#REF!`, `#DIV/0!`, `#VALUE!`, `#NAME?`, `#N/A`, `#NUM!`, and `#ERROR!`.
- Division by zero returns `#DIV/0!`; invalid references return `#REF!`; invalid argument/value coercion returns `#VALUE!`; unknown functions or names return `#NAME?`; unavailable lookup results return `#N/A`; invalid numeric domain/overflow returns `#NUM!`.
- If volatile functions are added in a later compatible revision, their evaluation instant MUST be supplied by the calculation context and MUST be consistent within one recalculation pass.
- Formula calculation is internal to one Spreadsheet. External workbook references, network functions, Apps Script, add-ons, custom functions, and macros are out of scope.
- Implementations MUST preserve unsupported formula source when possible and report that it cannot be calculated; they MUST NOT overwrite it with an invented result.

## 6. Compatibility and conformance

Formora's target is familiar Google Sheets A1 syntax and the supported catalog above. It is not a claim of full Google Sheets parity. The Spec repository MUST maintain parser/evaluation reference vectors for syntax, reference resolution, ranges, coercion, function behavior, errors, recalculation, and structural reference adjustment. The desktop Application MUST pass those vectors before claiming support for the corresponding compatibility level.
