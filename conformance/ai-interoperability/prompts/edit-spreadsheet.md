# AI-INT-04 — Edit a Spreadsheet and Preserve Workbook Semantics

## Objective

Test whether an independent AI can modify one supported Spreadsheet value while retaining workbook structure, formulas, cross-Sheet references, and unrelated content.

## Input

Use [formulas-basic.fspreadsheet](../../spreadsheet/formulas-basic.fspreadsheet) as the immutable seed. Copy it to a working input before editing.

## Prompt

Read FORMORA.md, AI-AUTHORING-GUIDE.md, Core 1.0.0, Spreadsheet Extension 1.0.0, and the Formula Language contract. Inspect the entire workbook and resolve the target record/field by stable IDs before editing.

Make exactly one data change:
- In the Tasks Sheet, change the Title value of the existing record Prepare release notes to Prepare final release notes.

Preservation requirements:
- Retain the workbook root ID, both existing Sheet IDs, table/field/record/view IDs, names, ordering, and all references.
- Preserve the People Sheet and all of its data unchanged.
- Preserve all formulas and cached values byte-for-byte as character content unless the normative formula contract requires a change as a direct consequence of the edited value. In this task, no formula depends on the Title field, so no formula or cached value should change.
- Preserve formatting metadata, unknown elements/attributes, namespace bindings, comments, processing instructions, and significant ordering.
- Do not rebuild the workbook, reorder Sheets, change formulas to literals, or introduce unsupported features.
- If any required content cannot be preserved, refuse a destructive save and explain the limitation.

Return the complete edited .fspreadsheet, a concise change list, and a preservation statement. Do not claim a semantic comparison or validator pass unless it was actually performed.
