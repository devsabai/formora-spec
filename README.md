# Formora XML Specification

Public, versioned XML format standards for Formora Document and Sheet files.

- Session hand-off and ownership boundaries: [SESSION-HANDOFF.md](SESSION-HANDOFF.md)
- Human/AI entry point: [FORMORA.md](FORMORA.md)
- Machine-readable registry: [spec-index.json](spec-index.json) ([schema](spec-index.schema.json))
- Core XML Standard: [Core 1.0.0](core/1.0.0/specification.md)
- Document Extension: [Document 1.0.0](extensions/document/1.0.0/specification.md)
- Sheet Extension: [Sheet 1.0.0](extensions/sheet/1.0.0/specification.md)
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
- XML is untrusted input. Parsing must not execute active content or access external resources.
- See [CONTRIBUTING.md](CONTRIBUTING.md) for authoring and release requirements.
