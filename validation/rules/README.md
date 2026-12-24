# Validation Rules Catalog

Normative validation rules are defined in the matching Core/extension specification and machine-checked where practical by Schematron. Stable rule identifiers are registered in [error-codes.json](../error-codes/error-codes.json).

This catalog is reserved for consolidated cross-extension rule documentation. Until that catalog is complete, use:
- [Core rules](../../core/1.0.0/specification.md#13-validation-architecture-and-diagnostics)
- [Document rules](../../extensions/document/1.0.0/specification.md#8-validation-and-error-handling)
- [Sheet rules](../../extensions/sheet/1.0.0/specification.md#13-validation-and-compatibility)

A rule code's meaning is immutable after publication. Retired codes are never reused.


The current rule-to-artifact and diagnostic-code audit is maintained in [coverage.json](coverage.json). It records implementation sources, direct tests, positive-only fixtures, negative fixtures, and semantic vectors for every registry code.

Coverage states:
- covered: a direct unit/vector test or negative conformance fixture asserts the diagnostic path.
- positive-only: a valid fixture exercises the rule, but no negative diagnostic test exists yet.
- implemented-untested: a validator/rule emits the code, but no direct test path exists.
- pending: no current implementation emits the code; a Work Package is assigned.
- deprecated: retained for historical reports and not emitted by current validators.

A partial, positive-only, implemented-untested, or pending entry is not a pass. The matrix is not yet exhaustive prose-level requirement traceability; that remains part of WP-4.

The matrix is validated by [coverage.schema.json](coverage.schema.json) and the CI coverage-contract checker.
