# Formora Specification — Project Handoff

- Product: **Formora** — an editor and file format designed for AI-readable and AI-editable XML documents.
- Supported content files: `.fdocument` and `.fspreadsheet`.
- Current specification status: **Draft 1.0.0 candidate**; not a Stable or released normative format.
- Last verified code/test baseline: `3a53e8a` (2026-12-26); later commits may update documentation only.
- Last handoff update: 2026-12-26.

## Product ownership and coordinated development

Formora is one product with two coupled deliverables. Development is coordinated through one ongoing project conversation; do not treat Specification and Application as isolated sessions or assume changes in one repository are automatically reflected in the other.

1. **Formora Specification** — public contracts defining file structure, semantics, validation, conformance, and AI-consumer behavior.
2. **Formora Application** — private user-facing editor, file/project workflows, rendering, and implementation of the specified formats.
3. **Integration and consistency** — continuous verification that documented capabilities match Application behavior and that Application behavior follows the published contract.

The user owns product direction and product decisions. The assistant owns technical impact analysis, planning, implementation coordination, cross-repository consistency, validation, status reporting, and Git workflow.

## Repositories and workspace

- Public Specification: https://github.com/devsabai/formora-spec.git
- Private Application: https://github.com/devsabai/formora.git
- Workspace root: `/home/sarankon/serena/project/home-formora`
- Specification repository: `formora-spec/`
- Application repository: `formora/`
- Use the authorized Serena Remote Formora project tools for this workspace.

Both repositories may be inspected and updated as required by an approved task. Do not preserve the former artificial boundary that prohibited the Specification workstream from inspecting or coordinating Application changes.

## Current file-format decisions

- Document extension: `.fdocument`, root `document`, namespace `urn:formora:document:1`.
- Spreadsheet extension: `.fspreadsheet`, root `spreadsheet`, namespace `urn:formora:spreadsheet:1`.
- A Spreadsheet contains one or more `sheet` child elements; this is the only tabular file format.
- The former `.fdoc` and `.fsheet` suffixes are unsupported. They have no backward-compatibility, open, import, conversion, rename, or migration path.
- Do not add compatibility with retired formats unless the user explicitly changes this decision.

## Impact-analysis rules

For every meaningful product request:

1. Determine intended user-visible and file-level behavior; ask one focused question only when a product decision is genuinely ambiguous.
2. Inspect both repositories and relevant plans before deciding scope.
3. Classify work as Specification-only, Application-only, or both:
   - XML structure, file semantics, serialization/parsing contract, validation rules, identifiers/references, compatibility, or AI read/write behavior normally require **Specification + Application**.
   - UI/UX, editor interactions, navigation, rendering implementation, project/file management, and packaging normally require **Application**; update Specification if persisted or AI-consumer semantics change.
   - Normative wording, AI guidance, examples, or conformance clarification with no implementation behavior change may be **Specification-only**.
4. Never document a capability as implemented unless the Application supports it; distinguish planned behavior from current behavior.
5. Identify compatibility/versioning impact and required conformance evidence for every material format change.
6. Keep both repositories and the integration contract consistent.

## Development workflow

- Maintain a concrete plan for substantial work, including scope, dependencies, acceptance criteria, and status.
- Update the plan as work progresses; record completed, pending, blocked, and deferred items.
- Work in coherent increments and validate each increment at the appropriate level.
- For Specification changes, run the repository unit tests and full validator using the documented isolated environment; add deterministic tests/evidence for normative changes.
- For Application changes, run the relevant tests/builds and verify behavior against the Specification.
- Perform cross-repository consistency checks whenever a change affects both sides.
- Commit and push coherent, verified increments regularly. Do not commit unrelated user changes or claim a push succeeded unless the remote operation confirms it.
- The user has authorized commit/push for work that is within the approved scope and has passed validation; do not ask for repetitive per-commit approval. Ask before making unresolved product decisions or materially expanding scope.

## Specification status and active work

- `RELEASE-READINESS.md` is the current release-gate and evidence summary.
- `WP-4-PLAN.md` is the active detailed plan for Validation and Diagnostics completion.
- `validation/rules/requirement-traceability-audit.md` explains the current traceability evidence and remaining review work.
- At code/test baseline `3a53e8a`, local verification reports 150 unit tests passing and the full repository validator passing in `/tmp/formora-spec-venv`; GitHub Actions Run #45 passed for the exact commit SHA `3a53e8af3bd12fac650f67e571790499af64ff84`. Later documentation-only commits have not been rerun in CI.
- Exactly 39 of 151 requirements have an explicit reviewed mapping or disposition; 112 remain under semantic review. The audit remains incomplete and family-prefix candidate links remain unverified.
- Diagnostic coverage contains 204 registered codes: 164 covered, 38 pending, and 2 deprecated. No positive-only or implemented-untested codes remain.
- WP-4.5 and G3 are still open. WP-5 Preservation, WP-6 Security, and WP-7 Independent Interoperability remain release work areas.
- All current Core, Document, and Spreadsheet candidates remain Draft. Do not create normative release tags until every applicable release gate is passed and the user authorizes release.

## Next execution sequence

1. Reconcile this handoff and `RELEASE-READINESS.md` with the current repository evidence.
2. Complete WP-4.5 semantic requirement traceability: review exact requirement-to-rule/code/test relationships and give every requirement an evidence-backed mapping or explicit reviewed disposition. Do not infer semantic coverage from family-prefix candidates.
3. Resolve the deferred Spreadsheet style inheritance/reference and conditional-rule contracts. Treat chart and pivot behavior as deferred/out of initial scope unless the user approves those capabilities; do not invent structures or diagnostics.
4. Close WP-5 with a real preservation-capable Reader/Writer round-trip harness and deterministic fixtures.
5. Close WP-6 with adversarial XML security tests and resource limits.
6. Close WP-7 with an independent implementation/reviewer that does not rely on the Formora runtime.
7. Resolve public license and IP/trademark policy, then repeat the full release assessment.
8. Keep release status Draft until all gates pass; then prepare a separate release proposal.

## Scope and evidence cautions

- Python scripts under `tools/` are maintainer/CI utilities, not requirements for external AI consumers. See `MAINTAINER-TOOLS.md`.
- Normative authority comes from current specification text and explicitly referenced machine-readable contracts, not incidental Python helper behavior.
- Generated inventories and coverage reports are evidence aids; they do not prove semantic traceability by themselves.
- A passing repository test suite does not prove preservation through an independent Writer, hostile-input safety, or third-party interoperability.
- Charts and pivot tables are not approved initial Spreadsheet capabilities unless separately decided and specified.


## Spreadsheet formulas (2026-12-26)

- User selected Google Sheets-style A1 formulas (for example `=A1+B1`, `=SUM(A1:A10)`, and cross-Sheet `='Sales Data'!B2`). A colon defines a range; `SUM(A1+A10)` is an expression, not a range.
- Formula Language 1.0.0 and Spreadsheet XML semantics are being added. Formula source and cached result are separate; formula values belong to computed Fields. Cross-Sheet references use a designated Grid View via `formula-view-ref`.
- The Spec includes formula examples, conformance vectors, semantic tests, and diagnostics. Application has a parser/evaluator foundation, but the XML reader/model, dependency graph, persistence, and actual Sheet Editor integration are still pending.
- Local semantic/traceability/coverage tests pass (21 tests). Spec GitHub Actions run #56 passed the full validation suite. The local Serena workspace lacks `lxml`; Application tests/typecheck remain unverified because Node.js/pnpm are unavailable on PATH and the private repo workflow endpoint returned 404.

## 2026-12-26 — AI file-authoring readiness work

- Application implementation is intentionally paused. Continue the Specification-only plan in `AI-AUTHORING-READINESS-PLAN.md` until AIR-08 is verified.
- AI entry point: `FORMORA.md`; detailed authoring workflow: `AI-AUTHORING-GUIDE.md`.
- Current formats remain `.fdocument` and `.fspreadsheet`; standalone Sheet is not a format. Spreadsheet 1.0.0 defines formula and basic direct Field/Value formatting; named styles, conditional formatting, charts, and pivot tables are explicitly excluded from authoring.
- Retired 34 diagnostics from the former standalone Sheet format. Current registry has 205 codes: 165 covered, 4 pending consumer implementation evidence, and 36 retired/deprecated (34 retired legacy Sheet + 2 deprecated historical codes).
- Requirement inventory has 152 unique requirements. All have an exact complete assertion mapping or an explicit reviewed disposition; current reviewed evidence is 45 mappings (4 complete, 41 partial) and 148 dispositions. Dispositions do not claim Reader/Writer implementation conformance.
- Local validation: `PYTHONPATH=tools /tmp/formora-spec-venv/bin/python tools/validate_repo.py` passed; full suite: `PYTHONPATH=tools /tmp/formora-spec-venv/bin/python -m unittest discover -s tools -p 'test_*.py'` passed (128 tests).
- AI-authoring milestone complete: commit `55273e30bc1c2845364ae5e588c5cba99e9a25fa` was pushed and GitHub Actions Run #58 passed. Preservation round-trip still requires a real Reader/Writer harness and remains a normative-release/consumer-implementation gate.

## Current authoritative status — 2026-12-26

- The AI file-authoring readiness baseline is complete and pushed. The public entry point is `FORMORA.md`; the operational guide is `AI-AUTHORING-GUIDE.md`.
- The current formats are `.fdocument` and `.fspreadsheet`. A Spreadsheet is a workbook containing one or more Sheets. No standalone Sheet format or legacy compatibility is supported.
- The independent-AI interoperability protocol is at `conformance/ai-interoperability/README.md`, with four prompts and a result template. Current status is **prepared, not yet externally executed**; do not claim independent AI interoperability has passed.
- `AI-AUTHORING-READINESS-PLAN.md` tracks AIR-09 for execution of the four cases. `AI-INTEROPERABILITY-STATUS.md` is the current evidence/status record.
- AI-guided edit prompts are not evidence of a real Reader/Writer preservation round-trip. That gate remains pending until a concrete parser/writer implementation performs parse → modify → serialize → parse with semantic preservation evidence.
- Normative release status remains Draft. Passing repository validation does not establish third-party interoperability or application conformance.
- Next: execute AI-INT-01 through AI-INT-04 with an independent AI, save outputs separately from seed fixtures, validate and semantically review them, complete the report, then reassess whether Spec work is sufficiently complete to resume Application implementation.
