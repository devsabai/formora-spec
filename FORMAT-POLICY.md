# Formora File Format Policy

- Status: **Current decision**
- Effective date: 2026-12-26
- Scope: Public Formora XML file formats and AI-consumer behavior

## Supported extensions

Formora supports exactly two content-file extensions:

| Content type | Extension | XML root | Namespace |
|---|---|---|---|
| Document | `.fdocument` | `document` | `urn:formora:document:1` |
| Spreadsheet | `.fspreadsheet` | `spreadsheet` | `urn:formora:spreadsheet:1` |

A Spreadsheet contains one or more `sheet` child elements. A Sheet exists only within its containing Spreadsheet; it is not a separate file format.

## No backward compatibility

The previous `.fdoc` suffix was never used in a released product or published stable format and is not a supported alias.

Implementations and AI consumers MUST:

- recognize only `.fdocument` and `.fspreadsheet` as Formora content-file extensions;
- reject `.fdoc` as an unsupported file type;
- provide no legacy open, import, conversion, rename, migration, or compatibility path;
- never infer a current format from an old suffix or from a matching XML root alone.

No backwards-compatibility or migration code is required. This is an intentional pre-release format decision, not a deprecation period.

## AI and maintainer tooling boundary

AI consumers work from the normative specification text and the linked XSD, Schematron, registries, contracts, examples, and conformance artifacts. Python scripts under `tools/` are repository-maintainer/CI utilities only; they are not required by AI consumers and do not define the file format. See [FORMORA.md](FORMORA.md) and [MAINTAINER-TOOLS.md](MAINTAINER-TOOLS.md).

## Superseded planning record

[FORMAT-TRANSITION-PLAN.md](FORMAT-TRANSITION-PLAN.md) records the historical transition design, including migration proposals that were later rejected before stable release. This policy supersedes any legacy import or migration instructions in that historical record.
