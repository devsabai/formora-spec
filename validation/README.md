# Validation Artifacts

Validation is an ordered, profile-aware pipeline:

1. Secure XML parse: UTF-8/XML 1.0, well-formedness, DTD/entity/XInclude policy, and resource limits.
2. Core envelope: root namespace/identity, required metadata, and owning extension version.
3. Core compatibility and extension dependency resolution.
4. Core and owning-extension XSD validation.
5. Core and owning-extension Schematron validation.
6. Format-specific semantic validation: references, typed values, graph constraints, and other cross-element rules.
7. Preservation capability assessment before any write operation.
8. Formula calculation only after an explicit calculation request; it is not part of passive open or ordinary validation.

The read profile requires secure-parse, core-envelope, core-compatibility, extension-dependencies, xsd, schematron, and semantic. The write profile additionally requires preservation. The calculation profile additionally requires formula-calculation. A custom profile MUST identify its required stages and MUST NOT claim a broader conformance level than it performed.

A successful XSD run alone is not proof of conformance. A report records each stage, whether it was required, its outcome, the overall status, and stable diagnostic issues. An error issue makes the report invalid; an incomplete required stage without an error makes it indeterminate; only a completed profile with no errors is valid.

Severity semantics:
- error: the affected operation MUST NOT claim conformance or commit the affected invalid change; safe read-only display may remain possible.
- warning: surfaced to the caller but does not automatically block reading or saving unless a specific rule requires confirmation.
- info: informational and non-blocking.

Program logic MUST use registered code, severity, stage, and status, never localized message text. Code meanings are immutable. Deprecated codes remain recognizable in historical reports but MUST NOT be emitted by current validators; retired codes are never reused.

## Artifacts

- [Core XSD](../core/1.0.0/schemas/core.xsd)
- [Core Schematron](../core/1.0.0/schematron/core.sch)
- [Document XSD](../extensions/document/1.0.0/schemas/document.xsd)
- [Document Schematron](../extensions/document/1.0.0/schematron/document.sch)
- [Sheet XSD](../extensions/sheet/1.0.0/schemas/sheet.xsd)
- [Sheet Schematron](../extensions/sheet/1.0.0/schematron/sheet.sch)
- [Error Code Registry Guide](error-codes/README.md)
- [Error Code Registry](error-codes/error-codes.json)
- [Error Code Registry JSON Schema](error-codes/error-codes.schema.json)
- [Validation Report](reports/validation-report.md)
- [Validation Report XSD](reports/validation-report.xsd)
- [Validation Report Schematron](reports/validation-report.sch)
- [Validation Report Conformance Fixtures](../conformance/validation/README.md)
- Reference report emitter: tools/validation_report.py
- [Rule/Diagnostic Code Coverage Matrix](rules/coverage.json)

## Reference validation profile

The repository CI uses Python 3, lxml, and jsonschema:
- libxml2-backed XML parsing and XSD validation;
- ISO Schematron compiled through lxml's XSLT 1.0 implementation;
- parser configured with external entity resolution disabled, DTD loading disabled, and network access disabled.

A production implementation may use another conformant processor, but it must satisfy the same normative rules. The repository test script explicitly distinguishes schema validation from preservation round-trip tests, which require a real Reader/Writer implementation harness.
