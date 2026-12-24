# Validation Report Conformance

The fixtures exercise the three report outcomes:

- valid: all required read stages pass and no error issue exists.
- invalid: at least one error-severity issue exists.
- indeterminate: no error issue exists, but a required stage did not complete.

The report schema and Schematron are defined under validation/reports. The Python reference contract additionally checks registered code/severity agreement, profile stage requirements, stage order, and summary consistency.
