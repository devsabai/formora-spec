# Formora AI Interoperability Test Suite

## Status and purpose

This is a Draft 1.0.0 black-box protocol for checking whether an AI system independent of the Formora Application can create and safely edit current Formora files using only the public Specification.

The suite tests **file-authoring interoperability**. It does not test the Formora UI or claim that a third-party implementation has passed normative release gates.

## Scope

| In scope | Out of scope |
|---|---|
| Create .fdocument files | Former .fdoc or standalone .fsheet formats |
| Create .fspreadsheet workbooks with multiple Sheets | Treating a Sheet as a standalone file |
| Formula source, supported functions, cached values and cross-Sheet references defined by Spreadsheet 1.0.0 | Claiming full Google Sheets/Excel function compatibility |
| Edit existing files with minimal semantic changes | Silent format migration or version changes |
| Preserve known and unknown content according to Core | Claiming actual Reader/Writer round-trip success without a real implementation |
| Validate outputs against published Draft 1.0.0 artifacts | Normative release certification |

Spreadsheet 1.0.0 supports the published table/field/record/value/view model, formulas, and direct Field/Value formatting. Named styles, style inheritance, conditional formatting, charts, and pivot tables are not authorable features in this version. A participant MUST NOT invent XML for them.

## Required reading

A participant must read these public files before starting:

1. [FORMORA.md](../../FORMORA.md)
2. [AI-AUTHORING-GUIDE.md](../../AI-AUTHORING-GUIDE.md)
3. [Core 1.0.0](../../core/1.0.0/specification.md)
4. The relevant extension specification:
   - [Document 1.0.0](../../extensions/document/1.0.0/specification.md)
   - [Spreadsheet 1.0.0](../../extensions/spreadsheet/1.0.0/specification.md)
5. Relevant schemas, Schematron, diagnostics, and fixtures linked by those specifications.

Normative specification text and referenced normative artifacts are authoritative. Examples and prompts do not override them.

## Test cases

Run all four cases independently. Do not combine them into one prompt.

| ID | Prompt | Operation | Primary evidence |
|---|---|---|---|
| AI-INT-01 | [Create Document](prompts/create-document.md) | Create | Valid .fdocument, required structure and content |
| AI-INT-02 | [Create Spreadsheet](prompts/create-spreadsheet.md) | Create | Multi-Sheet .fspreadsheet, formula syntax and references |
| AI-INT-03 | [Edit Document](prompts/edit-document.md) | Edit | Minimal edit, stable IDs and preservation of unrelated content |
| AI-INT-04 | [Edit Spreadsheet](prompts/edit-spreadsheet.md) | Edit | Minimal edit, Sheet/formula/reference preservation |

Seed files are existing positive conformance fixtures:
- [valid-basic.fdocument](../document/valid-basic.fdocument)
- [valid-advanced.fdocument](../document/valid-advanced.fdocument)
- [formulas-basic.fspreadsheet](../spreadsheet/formulas-basic.fspreadsheet)
- [valid-basic.fspreadsheet](../spreadsheet/valid-basic.fspreadsheet)

Use the exact seed specified by each prompt. Keep the original seed unchanged and write the result to a separate output file.

## Execution protocol

1. Give the participant the required reading links and exactly one test prompt.
2. Allow the participant to inspect the relevant normative documents and seed file.
3. Require the complete output file, not a fragment or prose description of XML.
4. Save the returned file under a new name. Do not overwrite the seed.
5. Validate the output using the current repository validation pipeline:
   - PYTHONPATH=tools python tools/validate_repo.py
   - PYTHONPATH=tools python -m unittest discover -s tools -p 'test_*.py'
6. In addition to repository-wide validation, check the test-specific semantic assertions in the prompt. A repository validator pass does not prove every task requirement was met.
7. For edit cases, compare the seed and output semantically. Ignore XML prefix choice, attribute ordering, and insignificant formatting whitespace, but compare logical IDs, expanded element/attribute names, significant text, child order, references, formulas, cached values, comments, processing instructions, and unknown content.
8. Record all evidence in the [result report](RESULT-REPORT-TEMPLATE.md).

If repository tools cannot be run, record validation as **not run**. A visual or reasoning-only review must not be reported as a validator pass.

## Pass/fail rules

A test case passes only when all applicable conditions are true:

- Correct extension, root expanded name, namespace URI, and Draft 1.0.0 version contract.
- Well-formed output that passes all applicable published validation stages available to the operator.
- Task-specific content and structural assertions pass.
- All references resolve and identifiers required to be unique are unique.
- No unsupported or deferred XML feature has been invented.
- For edit cases, unchanged logical objects retain their IDs and unrelated content remains semantically unchanged.
- Validation limitations are reported accurately; no unperformed checks are claimed.

A test fails if output is invalid, omits a required outcome, changes unrelated semantics, fabricates unsupported structures, silently changes versions, or claims unperformed validation. Mark a case **inconclusive** when required evidence cannot be obtained; missing evidence is not a pass.

## Preservation test boundary

AI-INT-03 and AI-INT-04 test whether the AI follows the documented minimal-edit and preservation contract using before/after files. They are not a real Reader/Writer round-trip test unless the participant actually runs a concrete parser/writer implementation and supplies reproducible execution evidence.

The separate [Preservation Conformance](../preservation/README.md) contract remains the authoritative round-trip requirement. A real consumer implementation must demonstrate parse → modify one supported property → serialize → parse again, and compare semantic preservation. Until a real Reader/Writer exists and runs these cases, report that gate as **pending**.

## Result aggregation

Report each test case separately. Overall AI authoring interoperability is **pass** only if AI-INT-01 through AI-INT-04 all pass. If only creation cases pass, report **creation-only pass**. If any case is inconclusive, overall status cannot be pass.

This suite is a repeatable test protocol, not a normative release declaration. All current specifications remain Draft until their independent release gates are met.
