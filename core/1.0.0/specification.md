# Formora Core XML Standard 1.0.0

- Status: Draft — initial public specification candidate
- Core version: 1.0.0
- Namespace: `urn:formora:core:1`
- Related architecture: ADR-012 and ADR-023
- Dependencies: none

## 1. Scope and conformance language

This standard defines shared XML rules used by Formora XML formats. It does not define application APIs, SDKs, editor UI, runtime integration, or application behavior.

MUST, MUST NOT, REQUIRED, SHOULD, SHOULD NOT, and MAY are normative terms.

Core is not a wrapper document. Each file type retains its own root in its extension namespace. Core vocabulary is embedded using the Core namespace.

Conformance levels:
- **Reader**: parses the declared supported Core/extension versions, interprets supported constructs, and reports unsupported/invalid content.
- **Preservation Reader**: meets Reader requirements and preserves unknown/unsupported XML information semantically through its processing workflow.
- **Writer**: meets applicable Reader and Preservation Reader requirements and creates/modifies files while preserving IDs, references and unknown content and satisfying validation/compatibility rules.

An implementation MUST declare its Core/extension versions and conformance level. A Writer MUST NOT claim preservation conformance based only on successful parsing.

## 2. XML document profile

**REQ-CORE-XML-001** Every Formora file MUST be an XML 1.0 document.

**REQ-CORE-XML-002** Every Formora file MUST be encoded as UTF-8. A UTF-8 BOM MAY be accepted by a reader, but writers MUST emit UTF-8 without a BOM.

**REQ-CORE-XML-003** Every Formora file MUST begin with the XML declaration `<?xml version="1.0" encoding="UTF-8"?>`. No whitespace, comment, or processing instruction may precede it.

**REQ-CORE-XML-004** A file MUST contain exactly one document element. Its expanded name MUST match a registered Formora root.

**REQ-CORE-XML-005** Namespace prefixes are aliases. Implementations MUST identify vocabulary by namespace URI and local name, never by prefix spelling.

**REQ-CORE-XML-006** A writer MUST NOT change the namespace URI or local name of unknown content.

The Core namespace is `urn:formora:core:1`. Document and Spreadsheet namespaces are `urn:formora:document:1` and `urn:formora:spreadsheet:1`. A Sheet is an element within a Spreadsheet and does not have a standalone namespace or file format in the current product model.

## 3. Root envelope

Each extension-owned root MUST declare:
- `id`: required UUID v4 identifying the logical file.
- `format-version`: required extension Semantic Version.
- `core-version-range`: required Core compatibility range.

The root remains in its owning extension namespace. Core-owned children use the Core namespace.

The following is the canonical envelope shape (extension payload omitted):

```xml
<?xml version="1.0" encoding="UTF-8"?>
<document xmlns="urn:formora:document:1"
          xmlns:core="urn:formora:core:1"
          id="550e8400-e29b-41d4-a716-446655440000"
          format-version="1.0.0"
          core-version-range="&gt;=1.0.0 &lt;2.0.0">
  <core:metadata/>
  <core:extensions/>
  <!-- extension-owned payload follows its content model -->
</document>
```

**REQ-CORE-ROOT-001** Root `id` MUST be a UUID version 4.

**REQ-CORE-ROOT-002** Root `format-version` MUST be a valid three-component Semantic Version, with optional prerelease/build metadata per SemVer 2.0.0.

**REQ-CORE-ROOT-003** Root `core-version-range` MUST use the Core Version Range grammar defined below.

**REQ-CORE-ROOT-004** The extension-owned root MUST NOT be replaced by a Core wrapper root.

**REQ-CORE-ROOT-005** A file MUST preserve its root ID when editing the same logical file.

## 4. Semantic Version and compatibility range

Format versions follow Semantic Versioning 2.0.0 (SemVer). A version MUST contain exactly three numeric core components: `MAJOR.MINOR.PATCH`. Core components MUST NOT contain leading zeroes. Optional prerelease and build identifiers are dot-separated non-empty ASCII alphanumeric/hyphen identifiers. Numeric prerelease identifiers MUST NOT contain leading zeroes; build identifiers may. Comparison follows SemVer precedence; build metadata does not affect precedence.

### 4.1 Core Version Range 1.0 grammar

Core Version Range 1.0 is an intersection (logical AND) of one or more comparators:

```ebnf
range       = comparator, { " ", { " " }, comparator } ;
comparator  = [ operator ], semver ;
operator    = "=" | ">" | ">=" | "<" | "<=" ;
semver      = core, [ "-", prerelease ], [ "+", build ] ;
core        = numeric, ".", numeric, ".", numeric ;
prerelease  = identifier, { ".", identifier } ;
build       = identifier, { ".", identifier } ;
identifier  = ( letter | digit | "-" ), { letter | digit | "-" } ;
numeric     = "0" | nonzero-digit, { digit } ;
```

The separator is one or more ASCII space characters (U+0020). Tabs, line breaks, commas, OR operators, wildcards, hyphen ranges, tilde, caret, partial versions, and empty comparators are invalid. If the operator is omitted, it means exact equality. All comparators MUST be satisfied.

A candidate prerelease version is eligible only if at least one comparator explicitly contains a prerelease version with the same MAJOR.MINOR.PATCH tuple. Once eligible, it MUST satisfy every comparator by normal SemVer precedence. Stable candidates are not subject to this prerelease admission rule.

A range is valid only if at least one SemVer version can satisfy it. Syntactic validity alone is insufficient.

Examples:
- Valid: `>=1.0.0 <2.0.0`, `=1.0.0`, `>=1.2.0 <=1.9.4`
- Valid: `>=1.1.0-beta <2.0.0`
- Invalid: `^1.0.0`, `1.0`, `>=1.0.0 || <2.0.0`, `>=1.0.0, <2.0.0`
- Unsatisfiable: `>1.0.0 <1.0.1`, `>1.0.0 <=1.0.0`

### 4.2 Compatibility evaluation

A consumer MUST parse the complete range and compare versions using SemVer precedence, not lexical string ordering. Build metadata MUST be ignored for precedence.

**REQ-CORE-VERSION-001** A consumer MUST use this grammar, not a package-manager-specific range dialect.

**REQ-CORE-VERSION-002** Before editing, a consumer MUST verify that the selected runtime Core version satisfies the root `core-version-range`.

**REQ-CORE-VERSION-003** An invalid or unsatisfied Core range MUST prevent modification of the file.

**REQ-CORE-VERSION-004** A syntactically valid but unsatisfiable range MUST be rejected.

**REQ-CORE-VERSION-005** SemVer comparison MUST implement numeric and non-numeric prerelease precedence and ignore build metadata.

## 5. Core metadata vocabulary

The optional `core:metadata` element contains portable descriptive/provenance metadata. All children are in the Core namespace.

| Element | Cardinality | Type/meaning |
|---|---:|---|
| `creator` | 0..1 | Human-readable creator/agent label |
| `created-at` | 0..1 | ISO 8601 date-time with explicit offset or Z |
| `modified-at` | 0..1 | ISO 8601 date-time with explicit offset or Z |
| `last-modified-by` | 0..1 | Human-readable actor label |
| `application` | 0..1 | Originating application name |
| `application-version` | 0..1 | Originating application version |
| `title` | 0..1 | Human-readable title |
| `description` | 0..1 | Human-readable description |

**REQ-CORE-META-001** Metadata is optional unless an owning extension makes a field mandatory.

**REQ-CORE-META-002** Metadata values are descriptive. They MUST NOT be treated as proof of identity, authentication, authorization, ownership, or provenance integrity.

**REQ-CORE-META-003** Date-time metadata MUST include an explicit timezone offset or Z. Local timezone inference is prohibited.

**REQ-CORE-META-004** A writer updating `modified-at` SHOULD use the actual modification instant and SHOULD update `last-modified-by` only when a meaningful actor identity is available.

Unknown Core metadata children and attributes MUST be preserved under the unknown-content contract.

## 6. Extension manifest

The optional `core:extensions` container declares additional extensions used by a file. It contains zero or more `core:extension` entries.

Each entry has:
- `namespace`: absolute namespace URI identifying the extension.
- `version-range`: Core Version Range grammar applied to the extension version.
- `required`: boolean, serialized as `true` or `false`.

The extension owning the root is implicit and MUST NOT be redundantly declared as an additional extension. An entry MUST be unique by namespace URI within one manifest.

**REQ-CORE-EXT-001** Every non-owning extension vocabulary used by a file MUST be declared in `core:extensions`.

**REQ-CORE-EXT-002** A required unsupported extension or a required extension outside its declared range MUST prevent editing of the file.

**REQ-CORE-EXT-003** An optional unsupported extension MAY coexist with edits to supported content only if the writer can guarantee semantic preservation of all unsupported content.

**REQ-CORE-EXT-004** The `required` flag controls whether the file can be meaningfully edited without the extension; it never authorizes deletion of that extension's data.

**REQ-CORE-EXT-005** Duplicate namespace declarations or invalid ranges are validation errors.

## 7. Extension dependency declarations

Each extension MUST publish a machine-readable `dependency.yaml` manifest alongside its specification. Its identity MUST exactly match the extension's registry entry:

```yaml
extension: document
version: 1.0.0
namespace: urn:formora:document:1
dependencies:
  - namespace: urn:formora:core:1
    version-range: ">=1.0.0 <2.0.0"
    required: true
```

The manifest uses a restricted UTF-8 YAML 1.2 profile: block mappings/sequences only, no aliases, anchors, tags, flow collections, or multiline scalars. The dependency range MUST be double-quoted and required MUST be an unquoted boolean. Its top-level mapping contains exactly `extension`, `version`, `namespace`, and `dependencies`. Each dependency mapping contains exactly `namespace`, `version-range`, and `required`. The latter MUST be a YAML boolean. Duplicate keys and unsupported YAML features MUST be rejected; implementations MUST use a safe, non-executing YAML parser.

### 7.1 Artifact selection and resolution

A dependency resolves to an artifact with the declared namespace and a version satisfying its range. Released artifacts are eligible automatically. A Draft artifact is eligible only when the consumer explicitly selects that exact namespace and version for the current operation. Presence in a repository or index MUST NOT implicitly select a Draft.

If multiple eligible artifacts match, select the highest SemVer-precedence version. Build metadata does not affect precedence. If multiple artifacts have equal precedence (for example, differing only by build metadata), reject the ambiguous selection.

Resolution is transitive: each selected dependency's own manifest MUST also be resolved. The resulting graph MUST be acyclic. Cycle detection MUST occur before dependent semantics are used. Traversal and selection MUST be deterministic and MUST NOT depend on filesystem enumeration order.

### 7.2 Required and optional dependencies

A missing or out-of-range required dependency makes the dependent extension unavailable for conforming editing. The implementation MUST stop editing content whose interpretation depends on it and report a stable diagnostic.

A missing or out-of-range optional dependency does not by itself prevent editing supported content. Content belonging to that unavailable dependency MUST nevertheless be preserved semantically. If preservation cannot be guaranteed, the implementation MUST refuse a destructive save. The `required` flag never authorizes deleting dependency data.

An unresolved optional dependency MUST be reported as a warning or stronger when preservation is at risk. An unresolved required dependency MUST be an error.

### 7.3 Dependency graph algorithm

1. Validate manifest identity, field types, namespace uniqueness, and range satisfiability.
2. Resolve dependencies against eligible released artifacts and explicitly selected Draft artifacts.
3. Recursively load and validate each resolved artifact's dependency manifest.
4. Add a directed edge from each dependent artifact to its dependency.
5. Reject self-dependencies, duplicates, unresolved required dependencies, ambiguous selections, and cycles.
6. Process the acyclic graph in deterministic topological order, with dependencies available before dependents.

**REQ-CORE-DEP-001** Every extension release MUST publish its dependency manifest.

**REQ-CORE-DEP-002** An extension MUST NOT depend on itself.

**REQ-CORE-DEP-003** The dependency graph MUST be acyclic.

**REQ-CORE-DEP-004** An unsatisfied required dependency prevents conforming editing of dependent content.

**REQ-CORE-DEP-005** A dependency manifest identity MUST match the extension ID, version, and namespace in the registry.

**REQ-CORE-DEP-006** Dependency namespaces MUST be unique within a manifest and resolve to an eligible artifact.

**REQ-CORE-DEP-007** Dependency ranges MUST be valid, satisfiable, and evaluated using Core Version Range rules.

**REQ-CORE-DEP-008** A Draft dependency MUST be explicitly selected for the current operation.

**REQ-CORE-DEP-009** The highest matching SemVer-precedence version MUST be selected; equal-precedence ambiguity MUST be rejected.

**REQ-CORE-DEP-010** Resolution MUST be transitive and MUST reject cycles before dependent semantics are used.

**REQ-CORE-DEP-011** An unavailable optional dependency MAY be bypassed only for supported content when semantic preservation is guaranteed.

**REQ-CORE-DEP-012** If the machine-readable registry duplicates dependency information, that summary MUST exactly match the authoritative dependency manifest.

## 8. Core data types

The owning extension declares the permitted type and constraints for each field/attribute. Core defines shared lexical conventions:

| Type | Core lexical contract |
|---|---|
| String | XML character data; Unicode scalar values permitted by XML 1.0 |
| Boolean | Exactly `true` or `false` in canonical serialization |
| Integer | Base-10 signed integer; no grouping separators |
| Decimal | Base-10 decimal semantics; no binary floating-point substitution where precision matters |
| Date | ISO 8601 calendar date `YYYY-MM-DD` |
| DateTime | ISO 8601 date-time with explicit offset or Z |
| UUID | Canonical hyphenated UUID text; UUID v4 is default generation profile |
| Reference | Explicit typed reference to a stable identifier |
| Null | Explicitly declared null state; never inferred from absence or empty string |

**REQ-CORE-TYPE-001** A reader MUST distinguish absent, explicit null, empty string, and invalid/error values where the extension defines those states.

**REQ-CORE-TYPE-002** Decimal values MUST preserve base-10 value semantics. Implementations MUST NOT silently round through binary floating-point.

**REQ-CORE-TYPE-003** Date-time values MUST NOT be interpreted using the reader's local timezone implicitly.

**REQ-CORE-TYPE-004** Nullability MUST be declared by the owning element/attribute. Null MUST NOT be inferred from an empty string or omitted node.

**REQ-CORE-TYPE-005** UUID v4 MUST be used by default when a new addressable logical object ID is generated.

## 9. Identity and references

Addressable logical objects have stable IDs. The owning extension declares which constructs are addressable and the scope of uniqueness. At minimum, IDs MUST be unique within one file.

**REQ-CORE-ID-001** Editing or moving an existing logical object MUST preserve its ID.

**REQ-CORE-ID-002** Duplicating an object as a new logical object MUST create a new ID for it and for copied addressable descendants.

**REQ-CORE-ID-003** IDs MUST NOT be derived from labels, display names, row/column positions, page numbers, or ordering.

**REQ-CORE-REF-001** Internal references MUST use the reference syntax defined by the owning extension and resolve to exactly one target of the declared target type.

**REQ-CORE-REF-002** A dangling or ambiguous required internal reference is a validation error.

**REQ-CORE-REF-003** Cross-file references MUST use an explicitly specified external-reference form. Arbitrary paths and implicit filesystem resolution are prohibited.

**REQ-CORE-REF-004** Deleting a referenced target MUST NOT silently retarget its references.

## 10. Extension placement and namespace rules

**REQ-CORE-PLACE-001** Extension vocabulary MAY appear only at extension points defined by Core or the owning extension.

**REQ-CORE-PLACE-002** Each extension MUST document contributed elements, permitted parents, content models, ordering, and cardinality.

**REQ-CORE-PLACE-003** An extension MUST NOT redefine Core or another extension's semantics.

**REQ-CORE-PLACE-004** A writer MUST NOT move unknown content to an arbitrary location to satisfy validation.

Namespace prefix spelling is not semantically significant. Namespace URI and local name are significant. Namespace bindings required by unknown QName-valued content must be retained.

## 11. XML preservation contract

Core requires semantic preservation, not byte-for-byte preservation.

A Preservation Reader/Writer MUST preserve:
- Namespace URIs and expanded names.
- Element and attribute names and values.
- Significant text and mixed-content ordering.
- Child element order wherever order is present in the source or defined as meaningful by the owning content model.
- Unknown elements, attributes, namespace declarations needed to interpret names/QName values, and their nested structure.
- XML comments and processing instructions.
- CDATA character content (the serializer may emit escaped text instead of a CDATA section if the character content is identical).

Prefix spelling and insignificant formatting whitespace MAY change only when meaning is unchanged. Attribute ordering and quote style are not semantic requirements. A writer MUST NOT remove or rewrite unknown content merely because it does not understand it.

**REQ-CORE-PRES-001** Unknown XML information MUST be preserved semantically through a conforming preservation workflow.

**REQ-CORE-PRES-002** Comments and processing instructions MUST be retained.

**REQ-CORE-PRES-003** CDATA character content MUST be retained exactly as character data.

**REQ-CORE-PRES-004** If preservation cannot be guaranteed, the implementation MUST NOT save a destructive whole-document rewrite. It MUST provide read-only analysis or another non-destructive path.

**REQ-CORE-PRES-005** A preservation implementation MUST retain the namespace context required to interpret unknown QName-valued content.

## 12. Canonicalization

W3C Canonical XML 1.1 is the canonicalization algorithm. Formora does not define a competing algorithm.

Canonicalization is used for deterministic comparison, hashing, and integrity-related operations; it does not require source files to be rewritten into canonical form.

**REQ-CORE-C14N-001** Implementations MUST identify the canonicalization algorithm and options used for a digest/comparison.

**REQ-CORE-C14N-002** If comments are in scope, implementations MUST use Canonical XML 1.1 with comments. A no-comments digest MUST NOT be represented as covering comments.

Canonicalization does not replace the preservation contract and does not guarantee semantic interpretation of extension content.

## 13. Validation architecture and diagnostics

Validation has three severities:
- error: a mandatory rule is violated or the requested operation cannot safely proceed. The affected operation MUST NOT claim conformance or commit the affected invalid change. A safe read-only display MAY remain possible.
- warning: a concern that does not automatically block reading or saving; it MUST be surfaced to the caller. A specific normative rule MAY require explicit confirmation.
- info: an informational result that MUST NOT block an operation.

XSD validates structure, namespace, cardinality, lexical datatypes, and structural constraints. Schematron validates semantic and cross-element rules. Format-specific semantic validators validate references, graph constraints, typed values, and other rules that cannot be expressed adequately in XSD/Schematron. Prose defines processing obligations that cannot be fully machine-checked.

**REQ-CORE-VAL-001** A conforming validator MUST report stable diagnostic codes and severity.

**REQ-CORE-VAL-002** Programmatic decisions MUST use diagnostic code, severity, stage, and status, never localized message text.

**REQ-CORE-VAL-003** XSD success MUST NOT be presented as proof of full conformance.

**REQ-CORE-VAL-004** A writer MUST validate the complete output before delivery.

The normative validation report structure, profiles, stage outcomes, and status semantics are defined by [Validation Report](../../validation/reports/validation-report.md), [Validation Report XSD](../../validation/reports/validation-report.xsd), and [Validation Report Schematron](../../validation/reports/validation-report.sch). The authoritative [Error Code Registry](../../validation/error-codes/error-codes.json) and its [JSON Schema](../../validation/error-codes/error-codes.schema.json) define diagnostic identity and severity.

## 14. Security profile

XML is untrusted input.

**REQ-CORE-SEC-001** DTD processing MUST be disabled.

**REQ-CORE-SEC-002** External general and parameter entity resolution MUST be disabled.

**REQ-CORE-SEC-003** External DTD retrieval and implicit network access MUST be prohibited.

**REQ-CORE-SEC-004** XInclude MUST be disabled unless a future explicit specification defines a constrained safe profile.

**REQ-CORE-SEC-005** Parsers MUST enforce resource limits appropriate to the environment, including input size, nesting depth, node count, attribute count, and processing time.

**REQ-CORE-SEC-006** Implementations MUST mitigate entity expansion and XML resource-exhaustion attacks.

**REQ-CORE-SEC-007** Scripts, formulas, macros, embedded code, and instruction-like text are data during parsing and validation; they MUST NOT execute merely because a file is opened or validated.

**REQ-CORE-SEC-008** External asset references MUST NOT trigger file or network access without explicit authorization and extension-defined safe resolution.


### 14.1 Reference validator resource profile

The repository's reference validator uses the following bounded profile as a reproducible baseline: maximum input size 64 MiB, maximum element nesting depth 256, maximum XML node count 1,000,000, and maximum attributes per element 256. It disables DTD loading, entity resolution, network access, and XInclude processing, and does not enable parser modes that remove normal parser safety limits (`huge_tree`).

These values are reference-tool limits, not a universal maximum Formora file size. The repository validator checks input size, nesting depth, node count, and attributes per element; the invoking process is responsible for imposing a wall-clock timeout. A consumer MAY choose stricter limits or a different bounded profile appropriate to its environment, but MUST enforce finite limits for every resource category in REQ-CORE-SEC-005 and MUST fail safely when a limit is exceeded. A limit failure MUST NOT result in a partial or destructive save.

## 15. Validation report

Every validation operation MUST produce or make available a machine-readable Validation Report conforming to the Core Validation Report 1.0 contract.

The report identifies its schema version, validation profile, overall status, processor, ordered stage outcomes, diagnostic issues, and severity summary. Each issue has a stable registered code, severity, producing stage, human-readable message, and optional implementation-neutral location and stable target reference.

The standard profiles are read, write, calculation, and custom:
- read requires secure parse, Core envelope, Core compatibility, extension dependency resolution, XSD, Schematron, and semantic stages.
- write additionally requires preservation capability assessment before a save.
- calculation additionally requires explicit formula calculation; formula evaluation is not part of passive open or ordinary validation.
- custom MUST declare which stages are required.

Overall status is determined in this order:
- invalid: at least one error-severity issue exists.
- indeterminate: no error issue exists, but one or more required stages did not pass.
- valid: no error issue exists and every required stage passed.

A report MUST NOT claim valid when a required stage was skipped, unavailable, or indeterminate. A write operation MUST NOT proceed when preservation of unknown content cannot be guaranteed.

## 16. Versioning and extensibility

Core and each extension use independent SemVer sequences. Published artifacts are immutable.

- MAJOR: incompatible contract changes.
- MINOR: backward-compatible additions.
- PATCH: corrections that do not change published meaning or compatibility.

**REQ-CORE-VER-001** Existing meanings MUST NOT be silently redefined within a compatible release line.

**REQ-CORE-VER-002** A published release MUST NOT be modified in place.

**REQ-CORE-VER-003** A correction to published content MUST be issued as a new release.

Additions are permitted only at declared extension points or in a compatible new version. Extensions never override Core semantics.

## 17. Specification status and release identity

Draft artifacts are not normative published releases. A published release has a stable directory, changelog, schemas/Schematron as applicable, examples, conformance artifacts, and immutable Git tag. The machine-readable index MUST distinguish Draft from Released content.

## 18. Core conformance checklist

A Core conformance suite MUST test:
1. XML declaration, XML 1.0, UTF-8, and single-root requirements.
2. Namespace URI and root identity/version declarations.
3. SemVer and compatibility range parsing, including invalid forms and boundary comparisons.
4. Metadata and extension-manifest structure and duplicate handling.
5. Dependency graph resolution and cycle rejection.
6. Shared datatype lexical forms and null/absence distinction.
7. ID uniqueness and reference resolution.
8. Unknown content, comments, PIs, CDATA character-content round trips.
9. Canonical XML 1.1 mode selection.
10. DTD/XXE/XInclude and resource-limit security behavior.
11. Safe refusal when required compatibility or preservation guarantees are not met.
12. Machine-readable validation report and stable error codes.

## 19. Core artifacts

- [Core XSD](schemas/core.xsd)
- [Core Schematron](schematron/core.sch)
- [Core changelog](changelog.md)
- [Core example](examples/core-envelope.xml)
- [Validation Report specification](../../validation/reports/validation-report.md)
- [Validation Report XSD](../../validation/reports/validation-report.xsd)
- [Validation Report Schematron](../../validation/reports/validation-report.sch)
- [Error Code Registry](../../validation/error-codes/error-codes.json)
- [Error Code Registry JSON Schema](../../validation/error-codes/error-codes.schema.json)
- [Error Code Registry](../../validation/error-codes/error-codes.json)
- [Error Code Registry JSON Schema](../../validation/error-codes/error-codes.schema.json)
