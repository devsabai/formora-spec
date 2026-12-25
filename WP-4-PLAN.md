# WP-4 — Validation and Diagnostics Completion Plan

- Status: **In progress — audit baseline established**
- Started: 2026-12-25
- Release gate: G3
- Scope: Core, Document, Sheet, validation-report contracts, diagnostic registry, Schematron assertions, semantic validators, conformance fixtures, and coverage metadata.

## Goal

Make every active normative validation requirement traceable to its specification text, machine-checkable artifact where applicable, stable diagnostic code, and at least one deterministic negative test (plus positive coverage where meaningful). Ensure the repository's validation report and CI accurately reflect the implemented checks. This work does not claim XML preservation round-trip or adversarial security completion; those remain WP-5 and WP-6.

## Baseline (2026-12-25)

- Python unit/semantic suite: **104 tests passed** (python -m unittest discover -s tools -p 'test_*.py' -v).
- Local repository validator: **passed** in an isolated virtual environment with lxml 6.2.1 and jsonschema 4.26.0; the default managed Python environment remains unchanged.
- Diagnostic registry coverage: **164 codes** — 57 covered, 8 positive-only, 93 implemented-untested, 4 pending, 2 deprecated.
- Coverage areas: 3 covered, 4 partial, 4 pending. Document and Sheet have the largest direct-test gaps.
- Working tree was clean at start; base commit: 1b8f7f50b63821dad25f418f0a0492e925f3a649.

## Work plan and acceptance criteria

### WP-4.1 — Reproducible validation environment and inventory

- [x] Record current test and coverage baseline.
- [x] Run repository validation with the same dependency set as CI (isolated virtual environment with lxml/jsonschema).
- [x] Generate a deterministic assertion inventory for Core, Document, Sheet, and Validation Report Schematron.
- [x] Verify every Schematron assertion ID maps to a registered code; inventory currently reports zero unregistered assertions.
- Acceptance: deterministic inventory; no unregistered assertions, missing source references, or stale coverage claims.

### WP-4.2 — Core and Document diagnostic coverage

- [ ] Add focused negative fixtures for each currently positive-only or implemented-untested Core/Document assertion.
- [ ] Where a semantic validator owns a rule, assert its exact stable diagnostic code in unit tests (not merely that some diagnostic exists).
- [ ] Cover nested structures, cardinality, references, style inheritance, tables/grid spans, assets, layout, and extension boundaries.
- Acceptance: every active Core/Document code is covered by a direct test, semantic vector, or negative conformance fixture; positive-only and implemented-untested counts are zero.

### WP-4.3 — Sheet diagnostic coverage

- [ ] Add focused negative fixtures/tests for Sheet root, schema, typed values, references, views, styles, rules, analysis, charts, pivots, and formula binding.
- [ ] Resolve or explicitly defer unsupported normative areas rather than silently accepting them.
- Acceptance: every active Sheet code is covered and style/rule/chart/pivot behavior has explicit tests.

### WP-4.4 — Validation report and registry contract

- [ ] Verify report XSD, Schematron, semantic contract, and all report vectors run in the local repository validator and CI.
- [ ] Test diagnostic severity, stage, status, summary counts, deprecation, and replacement behavior against the registry.
- [ ] Ensure report examples cover valid, invalid, and indeterminate outcomes.
- Acceptance: report artifacts and executable contract agree; no registry/report mismatch.

### WP-4.5 — Requirement traceability and release gate

- [ ] Build exhaustive requirement-to-rule-to-code-to-test traceability (not only code-to-file coverage).
- [ ] Regenerate and validate validation/rules/coverage.json from current sources and fixtures.
- [ ] Update RELEASE-READINESS.md with measured counts and CI run/commit evidence.
- [ ] Re-run unit tests and full repository validation; review all diffs.
- Acceptance: G3 passes only when active-code gaps are closed, required traceability is complete, and CI passes on the exact commit.

## Execution log

### 2026-12-25

- Created this plan after inspecting the current Spec repository.
- Confirmed 104 unit/semantic tests pass.
- Identified 93 implemented-untested and 8 positive-only active diagnostic codes; this is the principal WP-4 workload.
- Found local full validation blocked by missing lxml; CI workflow already installs lxml and jsonschema.
- Added `tools/generate_assertion_inventory.py` and committed generated `validation/rules/assertion-inventory.json`; 118 Schematron assertions are mapped to registry and coverage data, with zero unregistered IDs.
- Added a regression test proving the published assertion inventory is reproducible and current.
- Full validation now passes locally: 105 unit/semantic tests; repository validator passes index, JSON Schema/registry/coverage, 30 XML-family files, four XSDs, four Schematron sets, validation reports, and positive/negative fixtures.
- Remaining WP-4 work is substantial: among 118 Schematron assertions, 21 are covered, 8 positive-only, and 89 implemented-untested. Prioritize Document and Sheet assertion coverage next.

## Scope boundaries

- WP-5 owns an actual preservation-capable Reader/Writer round-trip harness.
- WP-6 owns hostile XML/resource-limit testing (DTD/entity expansion, XInclude, depth/size/expansion limits, and external access).
- WP-7 owns independent implementation/interoperability review.
- WP-8 owns license, IP, trademark, and release policy.
