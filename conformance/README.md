# Formora XML Conformance Suite

## Status

Initial Draft fixtures cover the current Core 1.0.0, Document Extension 1.0.0, and Spreadsheet Extension 1.0.0 formats. The `sheet/` group is retained only as a retired-format maintainer archive and is not part of current Formora file recognition or AI-consumer conformance.

## Levels

- Reader: parse/interpret supported constructs and report unsupported/invalid data.
- Preservation Reader: Reader plus semantic round-trip preservation of unknown content.
- Writer: Preservation Reader plus safe create/modify/validate behavior.

## Fixture groups

- [Core](core/README.md): root envelope, manifest, version-range, preservation, and security cases.
- [Document](document/README.md): one root, section requirements, IDs, and page/document constructs.
- [Spreadsheet](spreadsheet/README.md): multi-Sheet table/record/value/view relationships.
- [Preservation](preservation/README.md): unknown content, comments, processing instructions, CDATA, and safe refusal.
- [Validation](validation/README.md): valid, invalid, and indeterminate Validation Report outcomes.
- [AI Interoperability](ai-interoperability/README.md): independent-AI create/edit prompts, pass/fail criteria, preservation boundaries, and a reproducible result-report template.

Each fixture declares expected validity and the diagnostic or conformance rule code it exercises. A conformance runner must record processor, version, schema set, Schematron set, and execution result.
