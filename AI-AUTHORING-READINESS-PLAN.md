# AI File-Authoring Readiness Plan

- Goal: make the public Formora Specification sufficient for an independent AI implementation to create, inspect, validate, edit, and preserve `.fdocument` and `.fspreadsheet` files without depending on the Formora Application.
- Scope: Specification repository only. Complete the public AI-authoring handoff and its repeatable interoperability protocol before resuming coordinated Application implementation. Actual independent-AI execution and Reader/Writer round-trip evidence remain separate validation gates; they are not prerequisites for another AI to begin authoring Draft 1.0.0 files.
- Compatibility target: current Draft 1.0.0 formats only. The former standalone Sheet format and legacy extensions are out of scope; no backwards-compatibility requirement is introduced.

## Work plan

| ID | Workstream | Status | Exit evidence |
|---|---|---|---|
| AIR-01 | Audit the complete authoring surface and establish a gap register | Complete | Every normative format feature, XML construct, semantic rule, diagnostic, example, and test has an owner/status. |
| AIR-02 | Complete Spreadsheet formatting contracts | Complete — 1.0.0 scope clarified | Normative styles, inheritance, number/date formats, conditional formatting, targets, precedence, and invalid cases are specified and validated. |
| AIR-03 | Decide and specify Charts and Pivot Tables for Draft 1.0.0 | Complete — explicitly deferred | Either complete normative contracts and conformance evidence, or explicit, machine-checkable deferral with preservation/unknown-extension behavior. |
| AIR-04 | Close Core, Document, Spreadsheet and Validation Report traceability | Complete — every requirement reviewed or explicitly dispositioned | Every requirement has exact rule/code/test evidence or an explicit reviewed disposition; no unreviewed candidate links. |
| AIR-05 | Complete authoring and preservation guidance | Complete — conservative create/edit workflow documented | AI authoring guide defines create/read/edit/save workflows, IDs/references, unknown content, deterministic output, formula caches, and safe edit boundaries. |
| AIR-06 | Verify XML security and format-level round-trip expectations | Complete at specification/tooling level — security/resource tests pass; real Reader/Writer round-trip remains a consumer implementation gate | Parser profile, adversarial vectors, preservation requirements, and independent testable round-trip expectations are explicit. |
| AIR-07 | Complete conformance fixtures and validation entry points | Complete — 128 tests and repository validation pass locally | Positive/negative fixtures cover the normative surface; a clean checkout can run documented validation and obtain actionable diagnostics. |
| AIR-08 | Final AI-readiness review and publish | Complete — committed, pushed, and GitHub Actions Run #58 passed | Readiness checklist passes; indexes/manifests/hashes/docs are synchronized; CI passes; changes committed and pushed. |
| AIR-09 | Publish an executable independent-AI interoperability protocol | Complete — public suite, four prompts, seed references, pass/fail criteria, and report template are ready for handoff | Another AI can follow the published entry point and run each create/edit case independently; execution evidence is tracked separately and is not claimed by this completion. |

## Scope decisions

- `.fdocument` and `.fspreadsheet` are the only current file formats in scope.
- A `.fspreadsheet` is a workbook containing one or more Sheets; a Sheet is not a standalone file format.
- Formula syntax follows the specified Google Sheets-style A1 model and the published supported-function catalog. Unsupported functions must be identified, not guessed or silently rewritten.
- Charts and Pivot Tables must not be assumed supported merely because a generic XML extension point exists. AIR-03 must record an explicit product-scope decision and normative behavior for deferred content.
- The target is authoring interoperability, not implementation of the Formora UI. A third-party AI must be able to create a valid file using the published contract and validation tools.

## Definition of ready for independent AI authoring

1. All normative requirements map to authoritative specification text, schema/semantic rule, stable diagnostic where applicable, and positive/negative test evidence or an explicit reviewed disposition.
2. XML structures, namespaces, ordering, cardinality, references, value types, defaults, and edit/preservation behavior are unambiguous.
3. AI-facing instructions explain how to create a new file and safely modify an existing file without losing unsupported content.
4. Formula behavior, cached values, recalculation expectations, and unsupported-function behavior are testable.
5. Security and resource limits for reading untrusted XML are documented and have adversarial tests.
6. Examples and conformance fixtures cover the features claimed as supported; deferred features are clearly and consistently marked.
7. Repository validation and CI pass from the documented commands; release readiness is not claimed solely from documentation review.

## Progress log

### 2026-12-26 — Independent AI interoperability suite drafted

- Added `conformance/ai-interoperability/` with four independent prompts: create Document, create multi-Sheet Spreadsheet with formulas, minimally edit a Document, and minimally edit a Spreadsheet.
- Reused current positive conformance fixtures as immutable seeds; outputs must be saved separately.
- Defined execution protocol, pass/fail/inconclusive rules, semantic comparison expectations, and a result-report template.
- Explicitly separated AI-guided before/after edit behavior from a real parser/Writer preservation round-trip. The latter remains pending until an actual Reader/Writer implementation is exercised.
- Linked the suite from `FORMORA.md` and the conformance index.
- AIR-09 exit criteria are met: the public test protocol is complete and discoverable from the AI entry point. External execution of AI-INT-01 through AI-INT-04 is recorded in `AI-INTEROPERABILITY-STATUS.md` and remains pending; no pass is claimed.

### 2026-12-26 — Scope and authoring baseline

- Completed the format-surface audit and recorded the remaining readiness gaps.
- Clarified Spreadsheet 1.0.0 formatting: direct Field/Value formatting only; named styles, inheritance chains, and conditional formatting are not authorable in this version.
- Confirmed Charts and Pivot Tables are explicitly deferred from Spreadsheet 1.0.0; no guessed XML structures may be generated.
- Added `AI-AUTHORING-GUIDE.md` and linked it from `FORMORA.md` with create/edit/validate/preservation workflow guidance.
- Strengthened the reference XML validator with finite input/depth/node/attribute limits, DTD/entity/network protections, and no implicit XInclude processing; added focused security/resource-limit tests. Local execution remains blocked by missing `lxml`, so CI evidence is still required.
- Completed the requirement audit: 152 requirements now have an exact complete mapping or an explicit reviewed disposition. Current evidence is 45 exact assertion mappings (4 complete, 41 partial) and 148 dispositions; dispositions explicitly do not claim consumer implementation or independent conformance.
- Retired 34 diagnostics from the former standalone Sheet format; current Spreadsheet 1.0.0 diagnostics no longer advertise those identifiers.
- Repository validator passed and all 128 unit tests passed in the temporary dependency environment. A real preservation Reader/Writer round-trip remains intentionally outside this Specification-only milestone and must be proven by consumer implementations.

### 2026-12-26 — Plan established

- Confirmed Formula Language baseline and formula XML contract are present.
- Confirmed open specification gaps: Spreadsheet styles/conditional formatting; chart/pivot scope; incomplete requirement-to-rule-code-test semantic review; preservation round-trip and XML security evidence; no independent implementation evidence.
- Application work was paused until the Specification authoring handoff was ready. AIR-01 through AIR-09 now provide that handoff; independent AI execution and real Reader/Writer preservation remain separate validation gates.

### 2026-12-26 — AI authoring baseline verified

- Committed and pushed as `55273e30bc1c2845364ae5e588c5cba99e9a25fa` (`spec: prepare AI file authoring baseline`).
- GitHub Actions Run #58 completed successfully. Unit/semantic conformance tests and JSON/XML/XSD/Schematron/conformance validation steps all passed.
- AIR-01 through AIR-08 are complete for the Specification-only AI authoring milestone. This does not claim normative release readiness or real Reader/Writer preservation interoperability.

### 2026-12-28 — Collaboration and suggestion contract drafted
- Added a shared, in-file Collaboration Extension 1.0 for Document and Spreadsheet, with View/Edit/Suggest/Review/Cleanup contracts, stable targets, snapshot conflict checks, and Accept/Reject/Archive lifecycle.
- Added safe Cleanup/Purge: resolved-only by default, Pending protected unless explicitly selected with destructive confirmation, atomic replacement, preservation guarantees, reporting, and idempotence.
- Added schemas, semantic assertions, AI authoring guidance, an example payload, and reference cleanup semantics/tests.
- Quality gates: repository validation passed; Python suite passed (134 tests; final cleanup blocked-report assertion also passed in focused tests).
- Remaining work: broaden operation-specific conformance fixtures, review versioning/integration details, and rerun all gates before commit.

### 2026-12-28 — Collaboration cross-format conformance suite expanded
- Added normative operation payload mapping and 31 stable Collaboration requirements.
- Added full Document and Spreadsheet fixtures, 26+ machine-readable conformance vectors, 20 Schematron assertion negative cases, and reference tests for Insert/Delete/Replace/Format, lifecycle, conflicts, cleanup, atomicity, and round-trip preservation.
- Current gates: 159 Python tests pass; repository validator passes; 112/112 Schematron assertions have registered coverage.
- This is repository-level reference evidence only. Independent Reader/Writer and Application round-trip interoperability remains an explicit release-readiness gate.

- Publication: `formora-spec/main` Commit `2692e49` contains the cross-format Collaboration conformance suite. Collaboration remains Draft until independent Reader/Writer and Application interoperability is demonstrated.
