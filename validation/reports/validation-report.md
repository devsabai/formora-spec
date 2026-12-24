# Formora Validation Report 1.0.0

- Status: Draft
- Namespace: `urn:formora:core:1`
- Root: `core:validation-report`

## Structure

A report contains:
- `schema-version`: report format SemVer.
- `status`: `valid`, `invalid`, or `indeterminate`.
- Zero or more `core:issue` elements.

Each issue requires:
- `code`: stable registered rule code.
- `severity`: `error`, `warning`, or `info`.
- One `core:message` child.

Optional issue attributes:
- `location`: implementation-neutral XPath-like location string; it is diagnostic text, not a stable object identity.
- `target-ref`: stable logical ID of the affected object when available.

Status semantics:
- `valid`: validation completed under the declared profile and no error-level issue exists.
- `invalid`: validation completed and at least one error-level issue exists.
- `indeterminate`: validation could not be completed, such as missing required schema, unsupported required extension, or unavailable processor capability.

A report MUST NOT claim full format conformance if it ran only XSD. The validator should identify the validation profile in the message or implementation report metadata. Programmatic consumers use status, code, and severity, never message text.
