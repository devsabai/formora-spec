# Formora Specification Session — Handoff

- Session: **1 — Specification design and maintenance**
- Repository: `formora-spec` (public)
- Companion application repository: `formora` (private)
- Product: Formora, an editor for AI-readable and AI-editable XML files (`.fdocument` and `.fspreadsheet`).
- Status: Specification is a **Draft 1.0.0 candidate**, not a Stable or released normative format.
- Last handoff update: 2026-12-26

## Mission and ownership

This session owns the XML format contract and this repository. Its responsibilities include:

- Core, Document, and Spreadsheet XML structures, semantics, identifiers, references, and extension rules.
- XSD, Schematron, semantic validation, diagnostic registry, conformance fixtures, and requirement traceability.
- Unknown-content preservation requirements, secure XML processing requirements, migration, compatibility, and versioning.
- Specification documentation, AI/developer guidance, release gates, and public Spec releases.

This session does **not** implement the Formora desktop application, UI, Electron integration, workspace/file-management features, or application packaging. Those belong to Session 2 in the private `formora` repository.

## Cross-session contract

1. This repository is authoritative for persisted XML format decisions.
2. The Application session consumes the contracts defined here and must not invent or unilaterally change XML structures.
3. When Application implementation uncovers a missing, ambiguous, or impractical format requirement, it must submit a proposal here. This session evaluates and records the contract decision before the Application implements the format change.
4. Every material Spec change must identify compatibility/versioning impact and provide conformance or validation evidence appropriate to the change.
5. The Application session tracks the exact Spec versions/capabilities it supports and adds compatibility tests when adopting a changed contract.
6. Keep plans and working changes repository-local. Do not modify the private Application repository from this session.
7. The two sessions may work in parallel only when the Application work is supported by an already defined contract.

## Starting procedure for a new Specification session

1. Read this file first, then `FORMORA.md`, `FORMAT-POLICY.md`, `MAINTAINER-TOOLS.md`, `README.md`, `CONTRIBUTING.md`, `WP-4-PLAN.md`, and `RELEASE-READINESS.md`. Read `FORMAT-TRANSITION-PLAN.md` only as a superseded historical record.
2. Inspect `git status`, current branch, and recent commits. Preserve all pre-existing changes.
3. Review the current Spec index and relevant Core/Document/Sheet specifications before making normative changes.
4. Continue the active work package from its recorded status; do not assume an old execution log is the current baseline. Re-run the documented tests/validator when needed and record exact evidence.
5. Update the relevant plan and status as work progresses. Commit and push coherent, verified increments when appropriate.
6. Keep the Draft status explicit until all release gates pass and an authorized release is prepared.

## Current work and known boundaries

- `WP-4-PLAN.md` is the active validation/diagnostics completion plan. Read its latest status and execution log before selecting the next task.
- FORMAT-POLICY.md is authoritative for file extensions: only .fdocument and .fspreadsheet are supported; .fdoc and .fsheet have no backward-compatibility, import, conversion, or migration path.
- MAINTAINER-TOOLS.md separates Python repository tooling from the normative AI-consumer contract. AI consumers do not need Python or any script under tools/.
- `FORMAT-POLICY.md` is authoritative: only `.fdocument` and `.fspreadsheet` are supported; `.fdoc` and `.fsheet` have no backward-compatibility, import, or migration path. `FORMAT-TRANSITION-PLAN.md` is historical and superseded.
- `RELEASE-READINESS.md` is the current source for release blockers and evidence.
- Preservation-capable Reader/Writer round-trip testing, hostile XML/resource-limit testing, independent interoperability review, and license/IP/release policy are separate release work areas; consult the current plans rather than assuming they are complete.
- The standalone Sheet extension is marked retired and retained only as historical maintainer material; it is not a current AI-consumer format or an import target.
- Charts and pivot tables are not part of the initial Spreadsheet application scope unless separately approved and specified.

## Companion Application plan

The Application session's implementation plan is maintained in the private repository at `documents/roadmaps/application-implementation-plan.md`. Do not edit that plan from this session; communicate contract changes and implementation-impact notes to the Application session instead.
