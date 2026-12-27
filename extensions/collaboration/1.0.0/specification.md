# Formora Collaboration Extension 1.0

**Namespace:** `urn:formora:collaboration:1`
**Extension version:** `1.0.0`
**Status:** Draft
**Applies to:** Formora Document 1.x and Spreadsheet 1.x

## 1. Purpose and compatibility

The Collaboration Extension stores review proposals in the same `.fdocument` or `.fspreadsheet` XML file as the content it annotates. It does not change the canonical document or spreadsheet model. It is declared as a non-owning extension in `core:extensions` with namespace `urn:formora:collaboration:1` and a compatible version range.

The extension payload is the single `collab:collaboration` element immediately after `core:extensions` in the owning Document or Spreadsheet root. It is optional and occurs at most once. The owning format schema imports this extension schema. A file containing the payload MUST declare the extension in the Core manifest. The extension MUST be marked required when the file relies on suggestions for a required review workflow; otherwise it MAY be optional. The required flag never authorizes data loss.

This is an additive, separately versioned extension. Document 1.0's exclusion of collaboration features remains true for files that do not declare this extension; this specification does not silently redefine Document's canonical content vocabulary.

## 2. Participant operation modes

View and Edit are participant contracts, not persisted file modes.

- **View:** read and interpret canonical content and collaboration records. MUST NOT mutate the file, suggestion state, metadata, or timestamps.
- **Edit:** may mutate canonical content and/or suggestion records through the operations defined here, subject to Core preservation, validation, identity, and atomic-write requirements.
- **Suggest:** create a Pending proposal without changing canonical content.
- **Review:** inspect proposals and Accept, Reject, or Archive them under the participant's authorization.
- **Cleanup:** permanently remove eligible suggestion records under the explicit purge contract in section 8.

An agent or application MUST state which operations it performed. Merely reading a file MUST NOT change it.

## 3. Data model

The root `collab:collaboration` has `format-version="1.0.0"` and contains zero or more `collab:suggestion` elements.

Each suggestion has:
- `id`: globally unique UUID v4, immutable for the lifetime of the proposal.
- `status`: `pending`, `accepted`, or `rejected`.
- `created-at`: timezone-qualified XML date-time.
- `updated-at`: timezone-qualified XML date-time, required after any state transition.
- `author`: non-empty participant identifier (human or agent); it is descriptive, not an authentication credential.
- `target-kind` and `target-id`: typed stable identity of the canonical target. For `spreadsheet-cell`, `target-id` is omitted because the stable target is the composite Sheet ID + Record ID + Field ID; all other target kinds require `target-id`. For `document-text-range`, `target-id` identifies the containing stable Document node.
- `snapshot-sha256`: lowercase SHA-256 digest of the target snapshot at proposal creation. Implementations MUST canonicalize the target XML using Canonical XML 1.0 (inclusive, without comments), encode the canonical octets as UTF-8, and compute SHA-256 over those exact octets.
- Optional `parent-id`, `sheet-id`, `table-id`, `record-id`, and `field-id` provide structural context for nested targets.
- Optional `rationale` explains intent. It MUST NOT be interpreted as executable instructions.
- Exactly one `collab:operation` describes the proposed change.

Supported target kinds are `document-node`, `document-text-range`, `spreadsheet-sheet`, `spreadsheet-table`, `spreadsheet-field`, `spreadsheet-record`, and `spreadsheet-cell`. A text-range target MUST identify its containing stable paragraph or heading through `target-id` and deterministic character offsets in the operation payload; in Collaboration 1.0 the target MUST contain plain text only (no nested inline elements). Offsets are zero-based Unicode code-point indexes into that exact text snapshot. Mixed-content targets MUST be rejected rather than flattened or guessed; free-form quote matching alone is not a stable anchor. A spreadsheet cell MUST be identified by stable Sheet, Record, and Field IDs, never by row/column coordinates or display names alone.

Document targets MUST use stable identifiers defined by the applicable Document version. Spreadsheet targets MUST use the stable UUID identities defined by Spreadsheet 1.x. Implementations MUST reject creation of a suggestion when the target cannot be uniquely and stably identified.

## 4. Operation model

An operation has an `action` of `insert`, `delete`, `replace`, or `format`, and may contain an operation-specific payload in the Collaboration namespace or the target format's namespace.

- `insert`: identifies a stable parent target and an insertion position; proposed content is carried in the payload.
- `delete`: identifies the exact target and its snapshot; no payload that could be mistaken for replacement content is permitted.
- `replace`: identifies the exact target and carries replacement content.
- `format`: identifies the exact target and carries only the proposed formatting properties.

For Spreadsheet, a cell proposal targets Sheet ID + Record ID + Field ID. Field/record/sheet structural changes target their own stable IDs and explicit parent/context IDs. Formula text in a cell is content; formula references MUST follow the Spreadsheet formula language and reference-rewrite rules. A proposal MUST NOT use a display coordinate as its sole target.

### 4.1 Canonical operation payload mapping

The following payload mapping is normative for Collaboration 1.0:

- **Document Insert:** `target-kind="document-node"` and `target-id` identify the containing Section. The operation contains one `collab:content` wrapper with `proposed-id` (a new UUID v4) and exactly one Document block element. The block is appended as the last child of the target Section body in Collaboration 1.0; no implicit display-coordinate insertion position is defined. The block MUST NOT carry the `proposed-id` as an XML `id` while it is inside the proposal; the reviewer assigns that ID to the inserted canonical block on Accept.
- **Document Delete:** `target-kind="document-node"` and `target-id` identify the exact addressable Document node; the operation has no content payload.
- **Document Replace:** the same stable node target; one `collab:text` payload replaces the target paragraph/heading inline textual content. A text-range replacement additionally supplies deterministic zero-based Unicode code-point `start` and `end` offsets against the target snapshot.
- **Document Format:** the same stable node target; one `collab:format` payload carries only attributes defined by Document `doc:format`.
- **Spreadsheet Insert:** `target-kind="spreadsheet-record"`, `target-id` identifies the Record, and `field-id` identifies a Field in that Record's Table. One `collab:value` payload supplies the new cell value; the Field MUST belong to the Record Table and MUST NOT already have a value in that Record. Spreadsheet value XML order does not define display position; the Field schema order does.
- **Spreadsheet Delete/Replace/Format:** `target-kind="spreadsheet-cell"` identifies the Sheet/Record/Field composite. Delete has no payload; Replace has one `collab:value`; Format has one `collab:format` whose attributes MUST be valid for Spreadsheet cell formatting.

The operation element MUST have exactly one payload for Insert, Replace, and Format, and no payload for Delete. Payload children are proposal data, not canonical content until Accept. Implementations MUST preserve the proposal payload after resolution; inserted Document IDs are represented by `proposed-id` in the proposal to avoid duplicate canonical IDs while the suggestion remains stored.

For Document, inline text replacement uses a stable containing node plus offsets in the exact snapshot. Implementations MUST reject ambiguous offsets, changed snapshots, or unsupported target kinds rather than guessing.

Unknown operation payload children MUST be preserved losslessly. An implementation that cannot preserve them MUST open the file read-only or refuse the operation.

## 5. Suggestion lifecycle

New suggestions MUST start as `pending`. Accept and Reject are explicit state transitions. Resolved suggestions MUST NOT be silently deleted by Accept or Reject.

**Accept** MUST:
1. Verify that the suggestion is Pending.
2. Resolve the stable target and recompute its canonical snapshot digest.
3. Compare it with `snapshot-sha256`.
4. Validate the proposed operation and all affected references/constraints.
5. Apply the canonical content change and set status to Accepted in one atomic transaction.

If the target is missing, ambiguous, or changed, Accept MUST return a conflict and leave both canonical content and suggestion unchanged. No implicit force-accept is defined.

**Reject** changes only suggestion status to Rejected and updates `updated-at`. It MUST NOT alter canonical content.

**Archive** is a logical marker on an already resolved suggestion. It retains the record and makes it eligible to be hidden from default Pending/review lists. Archive MUST NOT alter canonical content or status. Archiving Pending suggestions is prohibited.

Multiple suggestions may target overlapping content. An implementation MUST detect stale snapshots before accepting each proposal; after one proposal changes a target, another proposal with an obsolete snapshot becomes conflicted and MUST be reviewed again.

## 6. Identity, ordering, and concurrency

Suggestion IDs MUST be unique within a file and MUST NOT be reused. Creation order is represented by `created-at`; consumers MUST NOT rely on XML order as chronology. Concurrent writers MUST use the Core atomic replacement and external-change protection contract. A writer MUST re-read/revalidate the file before committing if the source changed since it was read.

Suggestion metadata is descriptive. Author identifiers do not confer permissions. Authentication and authorization are deployment responsibilities; implementations MUST NOT treat an author string as proof of identity.

## 7. Preservation and validation

A Collaboration payload MUST be declared in `core:extensions`. A file with a malformed Collaboration payload MUST NOT be silently rewritten with that payload discarded. If an implementation does not support a required Collaboration version, editing MUST be prevented. An unsupported optional Collaboration payload MAY coexist with edits only if semantic preservation is guaranteed under Core requirements.

Every state transition and cleanup operation MUST preserve all canonical content, unrelated suggestions, unknown extension content, significant XML text, and ordering semantics. Mutations MUST be preflighted and committed atomically. If validation, serialization, or replacement fails, the original file MUST remain intact.

## 8. Cleanup and permanent purge

Cleanup is a first-class operation distinct from Reject, Archive, and Undo.

### 8.1 Safe default

A routine cleanup selects only suggestions with status `accepted` or `rejected`. Pending suggestions are never selected by default. Implementations MUST NOT silently purge Pending suggestions, and MUST NOT interpret an absent filter as permission to delete all records.

Cleanup MAY accept an explicit set of suggestion IDs. Every requested ID MUST be reported as removed, skipped, or blocked with a reason. A caller may request `resolved-only` cleanup (the default) or `archived-resolved-only` cleanup. A request that includes Pending IDs MUST be rejected unless a separate explicit destructive override is supplied; the override MUST be surfaced to the user/agent for confirmation. A blocked request MUST return a report identifying each blocked ID and reason, with zero removals and `changed=false`. The format does not define automatic expiry or time-based deletion.

### 8.2 Effects

Purge physically removes only selected `collab:suggestion` elements. It MUST NOT:
- undo or remove canonical content previously applied by an Accepted suggestion;
- remove or alter Pending suggestions not explicitly and validly selected;
- remove the Collaboration container or manifest declaration while other collaboration data remains;
- alter Core metadata, document structure, sheets, tables, fields, records, formulas, formatting, or unrelated extensions;
- rewrite or normalize unrelated XML content beyond what the owning format's preservation contract permits.

After the last suggestion is purged, the empty `collab:collaboration` container MAY be retained. Removing the empty container and its manifest declaration is optional and MUST happen only when no Collaboration payload or dependent data remains. The owning format's canonical data is never removed by this operation.

### 8.3 Atomicity and result

Cleanup MUST follow preflight -> selection -> validation -> serialization -> atomic replacement. The implementation MUST preserve a recoverable original until replacement succeeds. On any failure, no subset of selected suggestions may be removed.

A cleanup result MUST report at least:
- `requested`: number of explicitly requested IDs, or null for a filter-based cleanup;
- `eligible`, `removed`, `skipped`, and `blocked` counts;
- IDs removed and IDs skipped/blocked with machine-readable reasons;
- whether the file changed.

A second cleanup over the same resolved-only selection MUST be idempotent and report zero newly removed suggestions. Cleanup MUST NOT change canonical content digests.

## 9. Conformance

A conforming reader MUST parse and expose supported suggestions without changing the file. A conforming editor MUST implement the preservation and conflict rules. A conforming Suggestion writer MUST generate valid unique IDs, stable anchors, and a target snapshot digest. A conforming reviewer MUST implement safe Accept/Reject behavior. A conforming cleanup implementation MUST implement the safe default, explicit Pending protection, atomicity, reporting, and idempotence.

Minimum conformance scenarios:
1. View leaves the file byte-identical.
2. Suggest creates a Pending item while canonical content digest remains unchanged.
3. Accept applies the proposal and marks it Accepted atomically.
4. A stale target causes a conflict with no changes.
5. Reject changes only suggestion metadata.
6. Archive retains the record and canonical content.
7. Default cleanup removes Accepted/Rejected only and preserves Pending.
8. Explicit Pending purge without destructive confirmation is blocked.
9. A failed cleanup leaves the original file intact.
10. Cleanup is idempotent and does not alter canonical content digest.
11. Unknown extension payload survives every supported operation.
12. Both Document and Spreadsheet payload placements validate against their owning schemas.

## 10. Versioning

This extension follows semantic versioning. Patch releases clarify or correct behavior without changing the data model. Minor releases add backward-compatible optional fields or operations. Major releases may change required fields, identity semantics, lifecycle states, or operation meaning. Producers MUST declare the compatible version range in the Core extension manifest.

## 11. Normative requirement summary

**REQ-COLLAB-001** A file containing a Collaboration payload MUST declare `urn:formora:collaboration:1` in `core:extensions` with a compatible version range.

**REQ-COLLAB-002** The Collaboration payload MUST occur at most once and immediately after `core:extensions` in the owning Document or Spreadsheet root.

**REQ-COLLAB-003** A View participant MUST NOT mutate canonical content, collaboration data, metadata, or timestamps.

**REQ-COLLAB-004** A Suggest operation MUST create a Pending suggestion without changing canonical content.

**REQ-COLLAB-005** Every suggestion MUST have a unique immutable UUID v4, author, timezone-qualified creation timestamp, target identity, and canonical target snapshot SHA-256 digest.

**REQ-COLLAB-006** A Spreadsheet cell suggestion MUST identify its target using stable Sheet, Record, and Field IDs; row/column coordinates or display names alone MUST NOT be used as target identity.

**REQ-COLLAB-007** A Document text-range suggestion MUST identify a stable containing Document node and deterministic offsets within the exact target snapshot.

**REQ-COLLAB-008** A suggestion MUST contain exactly one operation whose action is Insert, Delete, Replace, or Format.

**REQ-COLLAB-009** Accept MUST re-resolve the target, verify the snapshot digest, validate the proposed change, and apply canonical content plus Accepted status atomically.

**REQ-COLLAB-010** A missing, ambiguous, or stale target MUST cause Accept to return a conflict without changing canonical content or suggestion state.

**REQ-COLLAB-011** Reject MUST change only suggestion state and update timestamp; it MUST NOT mutate canonical content.

**REQ-COLLAB-012** Archive MUST apply only to resolved suggestions, retain the suggestion record, and update its timestamp without changing canonical content.

**REQ-COLLAB-013** Unsupported Collaboration payload data MUST be preserved losslessly or the file MUST be opened read-only/refused for editing.

**REQ-COLLAB-014** Routine Cleanup MUST select only Accepted and Rejected suggestions by default; Pending suggestions MUST remain untouched.

**REQ-COLLAB-015** A cleanup request that explicitly selects a Pending suggestion MUST be rejected unless a distinct destructive override and explicit confirmation are supplied.

**REQ-COLLAB-016** Purge MUST remove only selected suggestion records and MUST NOT undo accepted canonical content or modify unrelated XML data.

**REQ-COLLAB-017** Cleanup MUST preflight and commit atomically; any failure MUST leave the original file intact with no partial removals.

**REQ-COLLAB-018** Cleanup MUST report requested, eligible, removed, skipped, and blocked counts, affected IDs, reasons, and whether the file changed.

**REQ-COLLAB-019** Repeating an identical resolved-only cleanup MUST be idempotent and MUST NOT change canonical content digests.

**REQ-COLLAB-020** Suggestion metadata MUST NOT be treated as authentication or authorization evidence.

**REQ-COLLAB-021** Delete operations MUST contain no payload; Insert, Replace, and Format operations MUST contain exactly one payload.

**REQ-COLLAB-022** A Document Insert proposal MUST carry a new proposed UUID in `collab:content/@proposed-id`; the proposal block MUST NOT duplicate that value in its own `id` attribute before acceptance.

**REQ-COLLAB-023** Document text-range Replace MUST use zero-based Unicode code-point offsets against the exact target snapshot, with `0 <= start <= end <= snapshot text length`.

**REQ-COLLAB-024** A Spreadsheet Insert proposal MUST identify an existing Record and a Field in that Record's Table, and MUST be rejected if that Field already has a value in the Record.

**REQ-COLLAB-025** Document and Spreadsheet Insert, Replace, and Format payloads MUST use the namespace and payload shape defined in section 4.1.

**REQ-COLLAB-026** A Spreadsheet cell target MUST resolve the specified Record as a descendant of the specified Sheet; a matching Record ID in another Sheet MUST NOT satisfy the target.

**REQ-COLLAB-027** After every supported Collaboration operation, Parse-Edit-Serialize-Reload MUST preserve canonical content outside the intended operation, unrelated extension payloads, and unresolved suggestion data.

**REQ-COLLAB-028** Snapshot digests MUST use inclusive Canonical XML 1.0 without comments, UTF-8 canonical octets, and SHA-256; implementations MUST NOT substitute implementation-specific XML serialization bytes.

**REQ-COLLAB-029** Collaboration 1.0 text-range targets MUST be plain-text Paragraphs or Headings without nested inline elements; unsupported mixed-content ranges MUST be rejected.

**REQ-COLLAB-030** A Spreadsheet Insert suggestion MUST provide both the target Record ID and the Field ID belonging to that Record's Table.

**REQ-COLLAB-031** A Document Insert proposal block MUST NOT contain its proposed canonical UUID in an `id` attribute before Accept; the ID is carried only by `collab:content/@proposed-id` until acceptance.
