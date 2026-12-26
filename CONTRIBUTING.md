# Contributing to Formora XML Specification

## Normative language

The key words MUST, MUST NOT, REQUIRED, SHOULD, SHOULD NOT, and MAY are to be interpreted as normative requirements when written in uppercase.

## Authoring requirements

1. Every normative requirement must have a stable identifier (for example, CORE-ROOT-001, DOC-SEC-001, SHEET-SPREADSHEET-001).
2. Keep prose, XSD, Schematron, examples, registry entries, and conformance fixtures consistent.
3. XSD is for structure and datatype constraints. Schematron is for semantic and cross-element constraints.
4. Never weaken preservation or security requirements to make a fixture pass.
5. Do not silently redefine an existing element, attribute, error code, or requirement.
6. A Draft is not normative for released consumers. Mark draft status prominently.
7. Do not edit a published release directory or move an existing release tag. Publish a new version instead.

## Versioning

Core and each extension use independent Semantic Versioning. MAJOR is breaking; MINOR adds backward-compatible capabilities; PATCH corrects defects without changing the published contract meaning or compatibility. A change to Core may require compatible updates to dependent extension declarations, but unrelated extensions need not release.

## Pull request checklist

- [ ] Requirement identifiers and normative language are clear.
- [ ] Core/extension compatibility declarations are correct.
- [ ] XSD and Schematron agree with prose.
- [ ] Positive and negative fixtures cover changed rules.
- [ ] Unknown content, comments, PIs and CDATA preservation are considered.
- [ ] Security implications and resource limits are considered.
- [ ] Registry/index/changelog are updated where needed.
- [ ] No unrelated application code or private data is included.

## Release process

A release requires passing schemas, Schematron, conformance fixtures, cross-artifact consistency review, and explicit project release approval. Tags are immutable. Draft branches and directories must not be described as published releases.
