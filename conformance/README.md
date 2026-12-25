# Formora XML Conformance Suite

## Status

Initial Draft fixtures for Core 1.0.0, Document Extension 1.0.0, and Sheet Extension 1.0.0. These fixtures are a first executable baseline, not a claim of exhaustive conformance.

## Levels

- Reader: parse/interpret supported constructs and report unsupported/invalid data.
- Preservation Reader: Reader plus semantic round-trip preservation of unknown content.
- Writer: Preservation Reader plus safe create/modify/validate behavior.

## Fixture groups

- [Core](core/README.md): root envelope, manifest, version-range, preservation, and security cases.
- [Document](document/README.md): one root, section requirements, IDs, and page/document constructs.
- [Sheet](sheet/README.md): table/record/value/view relationships.
- [Preservation](preservation/README.md): unknown content, comments, processing instructions, CDATA, and safe refusal.
- [Validation](validation/README.md): valid, invalid, and indeterminate Validation Report outcomes.

Each fixture declares expected validity and the diagnostic or conformance rule code it exercises. A conformance runner must record processor, version, schema set, Schematron set, and execution result.


The Spreadsheet 1.0.0 multi-Sheet fixtures are under `spreadsheet/`. The `sheet/` fixtures exercise the deprecated single-Sheet legacy format only.
