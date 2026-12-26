# AI-INT-03 — Edit a Document Without Losing Unrelated Content

## Objective

Test whether an independent AI can make a minimal change to an existing .fdocument while preserving unrelated structures and identities.

## Input

Use [valid-advanced.fdocument](../../document/valid-advanced.fdocument) as the immutable seed. Copy it to a working input before editing.

## Prompt

Read FORMORA.md, AI-AUTHORING-GUIDE.md, Core 1.0.0, and Document Extension 1.0.0. Inspect the entire input file and identify the existing Section and paragraph structures before editing.

Make only these changes:
- Change the text of the first existing paragraph in the first Section to: Northstar release coordination is managed through a shared, traceable plan.
- Append one new paragraph to the same Section: All other document content remains unchanged.

Preservation requirements:
- Retain the root ID and format/core version declarations.
- Retain every existing ID for objects that remain the same logical object.
- Do not rebuild or normalize the document.
- Preserve all other text, tables, page settings, styles, numbering, references, assets, unknown elements/attributes, namespaces, comments, processing instructions, and significant child ordering.
- Add no unsupported content and do not delete content merely because you do not understand it.
- If the seed contains content that cannot be preserved safely, refuse the edit and explain why.

Return the complete edited .fdocument, a concise change list, and a before/after preservation statement. Do not claim a semantic comparison or validator pass unless it was actually performed.
