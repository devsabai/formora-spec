# AI Interoperability — Execution Status

## Current state — 2026-12-26

The Draft 1.0.0 independent-AI test protocol has been prepared in `conformance/ai-interoperability/`.

| Test | Capability | Status |
|---|---|---|
| AI-INT-01 | Create a Document | Prompt ready; independent execution pending |
| AI-INT-02 | Create a multi-Sheet Spreadsheet with formulas | Prompt ready; independent execution pending |
| AI-INT-03 | Edit a Document while preserving unrelated content | Prompt ready; independent execution pending |
| AI-INT-04 | Edit a Spreadsheet while preserving formulas and other Sheets | Prompt ready; independent execution pending |

## Evidence boundary

No independent AI has been run against these prompts as part of this preparation work. Therefore no AI interoperability pass is claimed. A test result requires the complete generated artifact, the exact model/tool identity, validation output, and task-specific semantic review.

The edit prompts test AI adherence to the minimal-edit contract, not a real Reader/Writer parse-modify-serialize-parse round-trip. Real preservation interoperability remains pending a concrete Reader/Writer implementation and reproducible semantic comparison.

## How to execute

Follow `conformance/ai-interoperability/README.md`. Run each prompt separately, preserve the original seed, validate outputs with the repository validation pipeline, and complete `conformance/ai-interoperability/RESULT-REPORT-TEMPLATE.md`.

## Exit criteria

AIR-09 may be closed only after all four cases have evidence-backed results. Overall interoperability passes only if all four pass. Creation-only pass must be reported separately from edit interoperability. Inconclusive or unrun cases cannot be counted as passes.
