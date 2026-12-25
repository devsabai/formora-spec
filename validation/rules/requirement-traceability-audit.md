# Requirement Traceability Audit

- Status: **Incomplete audit baseline** — not a release gate pass.
- Generated artifact: [requirement-traceability.json](requirement-traceability.json)
- Generator: [generate_requirement_traceability.py](../../tools/generate_requirement_traceability.py)
- Validation: [test_requirement_traceability.py](../../tools/test_requirement_traceability.py)

## Current inventory

The current Core specification contains 75 stable `REQ-CORE-*` identifiers with no duplicates. The Document specification, Sheet specification, and Validation Report specification contain normative `MUST`/`SHOULD`/`MAY` statements but no stable requirement identifiers. The generated inventory counts 51 normative keyword occurrences in Document, 21 in Sheet, and 29 in Validation Report; these are keyword occurrences, not a claim that each occurrence is a distinct requirement.

The JSON artifact includes each Core requirement's source line and statement, plus candidate diagnostic-code links grouped by requirement family. For each candidate it records registered status, coverage status, rule/implementation source paths, and test paths.

**Important:** family-prefix matching is only a discovery aid. It is not proof that a diagnostic rule implements a particular requirement. Every candidate link is marked `candidate-family-match-needs-review`; links must be semantically reviewed before they can be treated as verified traceability. Requirements with no family-matched code remain explicitly unmapped rather than receiving an invented association.

## Remaining work before WP-4.5 can pass

1. Assign stable requirement IDs to normative requirements in Document, Sheet, and Validation Report specifications, preserving the existing wording and normative strength.
2. Review every Core candidate mapping and replace family-level candidates with exact rule identifiers, diagnostic codes, and test evidence; add explicit `not-applicable` or `implementation-pending` rationale where a requirement is not a validator diagnostic.
3. Map all extension and report requirements to their exact Schematron/semantic rules, registry codes, and positive/negative tests.
4. Add a validator that rejects duplicate/missing requirement IDs, dangling rule/code/test references, and any requirement without an explicit reviewed disposition.
5. Keep preservation and security implementation gaps assigned to their respective later work packages; traceability must not imply those capabilities are implemented.

Until these steps are complete, `requirement-traceability.json` intentionally remains `audit-incomplete`, and WP-4.5 remains open.
