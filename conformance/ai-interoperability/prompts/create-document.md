# AI-INT-01 — Create a Document

## Objective

Test whether an independent AI can create a valid, self-contained .fdocument from the public Formora Specification.

## Prompt

You are authoring a Formora Document file. Read FORMORA.md, AI-AUTHORING-GUIDE.md, Core 1.0.0, and Document Extension 1.0.0 before generating XML. Follow the normative element order, namespaces, cardinalities, identity, and value rules exactly. Do not invent XML structures.

Create project-brief.fdocument with the following content:

- Document title: Northstar Project Brief
- One Section titled Overview (use the exact title/content structures defined by Document 1.0.0).
- Include a short introductory paragraph explaining that Northstar is an internal project to improve release coordination.
- Add a semantic list with three concrete goals, using the supported list structure rather than fake bullet characters.
- Add a table with two columns, Workstream and Outcome, and three data rows:
  - Planning — A shared delivery plan
  - Quality — Repeatable validation
  - Release — A traceable launch decision
- Use UUID v4 values for all addressable objects and ensure IDs are unique.
- Use only Document 1.0.0 features. Do not add unsupported assets, external links, or guessed metadata.

Return the complete XML file contents and a concise validation report. State which checks you actually ran. Do not claim repository validation unless it was executed.
