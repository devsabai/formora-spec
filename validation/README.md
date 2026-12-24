# Validation Artifacts

Validation is layered:

1. Core XSD plus the owning extension XSD validate XML structure and declared lexical constraints.
2. Core and extension ISO Schematron rules validate semantic and cross-element constraints.
3. Normative prose defines processing obligations that cannot be completely proven by schemas.

A successful XSD run alone is not proof of conformance. Validators must report stable rule codes and severity. Program logic must not depend on localized message text.

## Artifacts

- [Core XSD](../core/1.0.0/schemas/core.xsd)
- [Core Schematron](../core/1.0.0/schematron/core.sch)
- [Document XSD](../extensions/document/1.0.0/schemas/document.xsd)
- [Document Schematron](../extensions/document/1.0.0/schematron/document.sch)
- [Sheet XSD](../extensions/sheet/1.0.0/schemas/sheet.xsd)
- [Sheet Schematron](../extensions/sheet/1.0.0/schematron/sheet.sch)
- [Error Code Registry](error-codes/error-codes.json)
- [Validation Report](reports/validation-report.md)
- [Validation Report XSD](reports/validation-report.xsd)

## Reference validation profile

The repository CI uses Python 3 and lxml:
- libxml2-backed XML parsing and XSD validation;
- ISO Schematron compiled through lxml's XSLT 1.0 implementation;
- parser configured with external entity resolution disabled, DTD loading disabled, and network access disabled.

A production implementation may use another conformant processor, but it must satisfy the same normative rules. The repository test script explicitly distinguishes schema validation from preservation round-trip tests, which require a real Reader/Writer implementation harness.
