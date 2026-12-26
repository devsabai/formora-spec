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

A Spreadsheet contains one or more `sheet` child elements. There is no standalone Sheet file format in the current product model.

## No backward compatibility

The previous suffixes `.fdoc` and `.fsheet` were never used in a released product or published stable format. They are not supported aliases.

Implementations and AI consumers MUST:

- recognize only `.fdocument` and `.fspreadsheet` as Formora content-file extensions;
- reject `.fdoc` and `.fsheet` as unsupported file types;
- provide no legacy open, import, conversion, rename, migration, or compatibility path;
- never infer a current format from an old suffix or from a matching XML root alone.

No backwards-compatibility or migration code is required. This is an intentional pre-release format decision, not a deprecation period.

## Retired standalone Sheet vocabulary

The former standalone Sheet extension (`urn:formora:sheet:1`, root `sheet`, suffix `.fsheet`) is retired. Its specification and test artifacts may remain in this repository as historical maintainer material, but the entry is marked `retired` in [spec-index.json](spec-index.json). AI consumers and current Formora implementations MUST NOT use that entry to recognize, open, create, or migrate files.

In the current Spreadsheet format, a Sheet is an element within the Spreadsheet document and uses the Spreadsheet namespace.

## AI and maintainer tooling boundary

AI consumers work from the normative specification text and the linked XSD, Schematron, registries, contracts, examples, and conformance artifacts. Python scripts under `tools/` are repository-maintainer/CI utilities only; they are not required by AI consumers and do not define the file format. See [FORMORA.md](FORMORA.md) and [MAINTAINER-TOOLS.md](MAINTAINER-TOOLS.md).

## Superseded planning record

[FORMAT-TRANSITION-PLAN.md](FORMAT-TRANSITION-PLAN.md) records the historical transition design, including migration proposals that were later rejected before stable release. This policy supersedes any legacy import or migration instructions in that historical record.