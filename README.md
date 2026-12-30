# Formora XML Specification

Publicly readable, proprietary XML format standards for Formora Document and Spreadsheet files. Copyright (c) 2026 Sarankon Hiranphonkrit. The only supported content-file extensions are `.fdocument` and `.fspreadsheet`. See [LICENSE](LICENSE) for permitted interoperability use and Formora Application bundling rights.

- License and permitted use: [LICENSE](LICENSE) (Proprietary License)
- Session hand-off and ownership boundaries: [SESSION-HANDOFF.md](SESSION-HANDOFF.md)
- Human/AI entry point: [FORMORA.md](FORMORA.md)
- Current file-extension and compatibility policy: [FORMAT-POLICY.md](FORMAT-POLICY.md)
- Maintainer-only Python tooling: [MAINTAINER-TOOLS.md](MAINTAINER-TOOLS.md)
- Machine-readable registry: [spec-index.json](spec-index.json) ([schema](spec-index.schema.json))
- Core XML Standard: [Core 1.0.0](core/1.0.0/specification.md)
- Document Extension: [Document 1.0.0](extensions/document/1.0.0/specification.md)
- Spreadsheet Extension: [Spreadsheet 1.0.0](extensions/spreadsheet/1.0.0/specification.md)
- Retired single-Sheet format: retained as historical archive only; not supported for opening, import, or migration.
- Maintainer-only Python tooling: [MAINTAINER-TOOLS.md](MAINTAINER-TOOLS.md)
- Validation: [Validation artifacts](validation/README.md)
- Conformance: [Conformance suite](conformance/README.md)
- [Release readiness and current blockers](RELEASE-READINESS.md)

## Status

The initial repository content is a **Draft 1.0.0 candidate** until the published release gates are completed. Draft artifacts are not immutable normative releases. The versioned paths identify intended release lines, not a claim that a release tag already exists.

## Scope

This repository defines XML formats only. It does not define a Formora API, SDK, application integration, MCP/plugin contract, or runtime requirement. The XML file is the portable canonical source of truth.

## Repository rules

- Core and each extension are versioned independently using Semantic Versioning.
- Published release content and tags are immutable.
- XSD validates structure; Schematron validates semantic constraints.
- Unknown content must be preserved semantically or a potentially lossy save must be refused.
- External AI consumers do not need Python or the repository-maintainer scripts under `tools/`; see [FORMORA.md](FORMORA.md) and [MAINTAINER-TOOLS.md](MAINTAINER-TOOLS.md).
- XML is untrusted input. Parsing must not execute active content or access external resources.
- See [CONTRIBUTING.md](CONTRIBUTING.md) for authoring and release requirements.
