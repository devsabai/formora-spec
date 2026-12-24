# Core 1.0.0 Changelog

## Draft — 2026-12-24

- Initial public Core standard candidate based on accepted ADR-023 and ADR-012.
- Defined root envelope, Core metadata, extension manifest, constrained version-range grammar, shared datatypes, identity/reference rules, preservation, canonicalization, validation, security, and conformance levels.
- Draft only; not a published normative release.

- Expanded Core compatibility with a normative SemVer range grammar, prerelease policy, satisfiability, and evaluation rules.
- Specified transitive dependency resolution, explicit Draft selection, required/optional behavior, cycle rejection, and diagnostic codes.
- Corrected dependency artifact selection to use full SemVer precedence, including prerelease ordering, rather than numeric MAJOR.MINOR.PATCH tuples only.
- Aligned Core validation requirements with the machine-readable Validation Report 1.0 profiles, stage order/status, severity behavior, and the separate Error Code Registry; renamed normative requirement identifiers to the REQ-CORE-* namespace to avoid collisions with diagnostic codes.
