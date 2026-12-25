# Document and Spreadsheet Format Transition Plan

- Status: **WP-1 architecture defined; WP-2 specification work not started**
- Date: 2026-12-25
- Governing decision: Formora Application ADR-024 — Document and Multi-Sheet Spreadsheet File Formats

## Target formats

| Concern | Document | Spreadsheet |
|---|---|---|
| Extension | `.fdocument` | `.fspreadsheet` |
| Root | `document` | `spreadsheet` |
| Namespace | `urn:formora:document:1` | `urn:formora:spreadsheet:1` |
| Content model | One Document | One Spreadsheet containing multiple Sheets |

`Grid` is a view over a Sheet. It is not a file type, XML root, or container.

## Architecture decisions for the transition

1. **Spreadsheet container.** A `.fspreadsheet` file is one XML document with exactly one `spreadsheet` root. The root owns Spreadsheet identity, format version, and file-level metadata.
2. **Sheet collection.** The root contains one ordered `sheets` collection with one or more `sheet` children. Every Sheet has a stable UUID and a user-facing name. Sheet order is presentation order, not identity.
3. **Sheet-owned data.** Each Sheet owns its metadata, schema, data, and views. A Sheet may contain one or more named tables as in the existing structured-data model. Tables and records remain canonical data; Grid is a view mapping.
4. **Identity scope.** Spreadsheet ID is unique as a file identity. Sheet IDs are unique within the Spreadsheet. Table, field, record, and view IDs are unique within their owning Sheet/table scope as specified by the format. Cross-Sheet links must identify both the target Sheet and target Table; they must never depend on tab position, row number, column letter, or display name.
5. **Cross-Sheet references.** A reference field identifies `target-sheet-ref` and `target-table-ref`; its stored value is the target record UUID. A configured display field identifies which target field is shown to the user. Resolution is limited to the containing Spreadsheet. Unresolved references remain detectable and must never silently retarget.
6. **Dropdown sources.** Inline `enum` options remain appropriate for small, fixed lists such as status values. A people/assignee dropdown is a `reference` field backed by records in another Sheet. Its option list is derived from the target table at read/render time; adding or removing source records changes subsequent options without duplicating a stale option list in the consuming Sheet. Deleting a referenced record follows an explicit `restrict` or `clear` policy and never changes another reference's target implicitly.
7. **Initial capability scope.** Prioritize ordinary tables, typed values, basic formatting, inline dropdowns, cross-Sheet reference dropdowns, and date fields/date display. Charts and pivot tables are deferred from the initial Spreadsheet format. Advanced spreadsheet formula and analytics capabilities are not a release prerequisite for this product direction and must not be added by implication.
8. **Legacy formats.** Existing `.fdoc` and `.fsheet` files are legacy inputs. Discovery defaults recognize only the new extensions. Legacy files may be explicitly imported/opened through a compatibility path only when their old root and namespace validate. No automatic rename, in-place rewrite, or lossy conversion is allowed. Migration must be explicit, previewed, backed up, and validated.
9. **Document compatibility.** The Document XML root and namespace remain unchanged; `.fdocument` is the new canonical extension. The old `.fdoc` extension is retained only for explicit legacy compatibility/import.
10. **Spreadsheet compatibility.** The old single-Sheet `.fsheet` format is not a `.fspreadsheet` file and is not made one by renaming. Import into a Spreadsheet creates a Spreadsheet containing one Sheet and preserves source content and IDs where scope permits; the migration contract must define any ID/reference transformation.

## Work packages

### WP-1 — Architecture and compatibility

- [x] Define target extensions, roots, and namespaces.
- [x] Define Spreadsheet/Sheet/Table/Record ownership and identity boundaries.
- [x] Define cross-Sheet reference and source-bound dropdown semantics.
- [x] Defer charts and pivot tables from the initial Spreadsheet scope.
- [ ] Specify the exact legacy import mapping and preservation guarantees with fixtures.

### WP-2 — Public specification

- [ ] Publish the Document extension change and explicit `.fdoc` legacy policy.
- [ ] Define Spreadsheet 1.0 XML vocabulary, schema, semantic rules, and examples.
- [ ] Add cross-Sheet reference resolution and source-bound dropdown conformance vectors.
- [ ] Update index, guide, examples, validators, diagnostics, and traceability.
- [ ] Keep the old single-Sheet Sheet format clearly marked as legacy; do not silently reinterpret it.

### WP-3 — Application

- [ ] Update discovery and file type detection to the new extensions.
- [ ] Implement Document extension compatibility.
- [ ] Implement Spreadsheet open/save and multi-Sheet editing.
- [ ] Implement reference dropdowns backed by another Sheet and source-change refresh.
- [ ] Implement explicit legacy import/migration with round-trip and preservation tests.

### WP-4 — Interoperability and release

- [ ] Verify independent XML readers/writers against published fixtures.
- [ ] Verify extension/root/namespace mismatch rejection.
- [ ] Verify no silent migration or data loss.
- [ ] Complete preservation, security, and independent interoperability gates.

## Execution log

### 2026-12-25

- Recorded the target naming decision and initial architecture.
- First-pass inventory: Application documentation has 38 `.fdoc` and 35 `.fsheet` occurrences across 11 files; public Spec has 65 `.fdoc` occurrences across 10 files and 37 `.fsheet` occurrences across 11 files. The public Spec has 19 old Sheet namespace references across 15 files. Counts include references that intentionally describe legacy formats.
- The Application repository currently contains design/documentation and XML examples; no runtime source was found in its tracked tree during this inventory.
- Defined the Spreadsheet container, Sheet/Table identity scopes, cross-Sheet reference semantics, dynamic reference dropdown behavior, and initial feature boundaries. Charts and pivots are deferred from the initial scope.
- Existing WP-4 changes in the public Spec are pre-existing and are being kept separate from this transition.
- No release claim or format implementation is made by this architecture record.
