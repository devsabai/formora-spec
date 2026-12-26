# AI-INT-02 — Create a Multi-Sheet Spreadsheet

## Objective

Test whether an independent AI can create a valid .fspreadsheet workbook with multiple Sheets, typed fields, records, and supported formulas.

## Prompt

You are authoring a Formora Spreadsheet workbook. Read FORMORA.md, AI-AUTHORING-GUIDE.md, Core 1.0.0, Spreadsheet Extension 1.0.0, and the published Formula Language contract before generating XML. Follow the normative XML structure, element order, namespaces, cardinalities, reference rules, and formula-view mapping exactly. Do not invent XML structures.

Create quarterly-tracking.fspreadsheet with two Sheets:

1. Sales
   - A table named Orders.
   - Fields: Product (text), Units (integer), Unit Price (decimal), and Revenue (decimal computed field).
   - Three records:
     - Atlas, 2, 125.50
     - Beacon, 3, 80.00
     - Comet, 1, 240.00
   - Each Revenue value must retain formula source using the published A1 formula syntax and a correct cached decimal result. Use the published Grid View mapping to determine cell coordinates.

2. Summary
   - A table named Totals.
   - Fields: Metric (text) and Value (decimal computed field).
   - Include a Total Revenue record whose Value formula references the Revenue range on the Sales Sheet using the exact cross-Sheet syntax and view mapping defined by the Formula Language contract.
   - Include a Total Units record with a supported formula that totals the Units range on Sales.

Additional requirements:
- Use unique UUID v4 identifiers for all addressable objects.
- Use stable IDs for all references. Do not use Sheet names or tab positions as object identity.
- Provide a Grid View for each Sheet and define formula-view references as required by the spec.
- Keep formula source separate from cached values.
- Use only functions in the published supported-function catalog. Do not claim full Google Sheets compatibility.
- Do not add named styles, conditional formatting, charts, pivot tables, or any standalone Sheet file.

Return the complete XML file and a report listing each formula, its expected cached value, the view/cell mapping used, and the validation checks actually run. If any requested detail conflicts with the normative spec, stop and explain the conflict instead of guessing.
