# Formora Validation Report 1.0.0

- Status: Draft — normative candidate
- Namespace: urn:formora:core:1
- Root: core:validation-report
- Schema: validation-report.xsd
- Rules: validation-report.sch

## Purpose

**REQ-REPORT-001** A Validation Report is a machine-readable record of the checks performed on one source document or calculation request. Consumers MUST make decisions using status, stage status, diagnostic code, and severity. Human-readable message text is explanatory and MAY be localized.

**REQ-REPORT-002** A report MUST identify its schema version and validation profile. It SHOULD identify the source root object by document-ref and the processor by name/version. generated-at is the report creation instant and MUST include an explicit UTC offset.

## Structure

The report contains, in order:
1. Optional processor metadata.
2. One or more stage records.
3. Zero or more issue records.
4. Exactly one summary.

Each stage has:
- id: stable stage identifier.
- status: passed, failed, skipped, or indeterminate.
- required: whether the selected profile requires this stage.
- Optional duration-ms, started-at, completed-at, and message.

**REQ-REPORT-003** Stage identifiers are secure-parse, core-envelope, core-compatibility, extension-dependencies, xsd, schematron, semantic, preservation, and formula-calculation. A stage identifier MUST occur at most once in a report.

Each issue has:
- code: stable code from the Error Code Registry.
**REQ-REPORT-004** - severity: error, warning, or info; MUST match the registry entry.
- stage: stage that produced the issue.
- Optional location: implementation-neutral XPath-like location; it is diagnostic text, not stable identity.
- Optional target-ref: stable logical UUID of the affected object.
- One message element.

**REQ-REPORT-005** Summary error-count, warning-count, and info-count MUST exactly match the issue list.

## Validation profiles and stage order

The reference profile runs stages in this order:

1. secure-parse — UTF-8/XML 1.0, well-formedness, DTD/entity/XInclude policy, parser resource limits.
2. core-envelope — root namespace/name, root identity, required Core metadata, extension-owned format version.
3. core-compatibility — root core-version-range grammar and supported Core version.
4. extension-dependencies — extension manifest grammar, eligibility, version ranges, transitive resolution, and cycle detection.
5. xsd — Core and owning-extension XSD validation.
6. schematron — Core and owning-extension Schematron rules.
7. semantic — stable references, graph constraints, typed values, and format-specific semantic validators.
8. preservation — only when a write operation is requested; verify that the selected Reader/Writer can preserve all unknown XML content before permitting a save.
9. formula-calculation — only for an explicit calculation request; formula evaluation is not part of passive open or ordinary validation.

Profiles:
- read requires stages 1–7.
- write requires stages 1–8.
- calculation requires stages 1–7 and 9.
**REQ-REPORT-006** - custom permits an implementation-defined stage set, but MUST accurately mark required and skipped stages.

**REQ-REPORT-007** A required stage MUST NOT be omitted. A stage that is not applicable MAY be present as skipped with required=false; each skipped optional stage MUST have a matching CORE-VAL-002 informational issue. A required stage that cannot run MUST be marked skipped or indeterminate and causes an indeterminate report unless an error issue already establishes invalidity.

## Overall status semantics

Status is determined in this order:
- invalid: at least one error-severity issue exists.
- indeterminate: no error-severity issue exists, but one or more required stages did not pass.
- valid: no error-severity issue exists and every required stage passed.

**REQ-REPORT-008** A report MUST NOT claim valid when it ran only XSD. A read report MUST include the complete read profile stages. A write report MUST include preservation capability assessment. A calculation report MUST include formula-calculation.

## Severity semantics

**REQ-REPORT-009** - error: the affected operation MUST NOT claim conformance or commit the affected invalid change. An error does not necessarily prevent a safe read-only display.
**REQ-REPORT-010** - warning: does not automatically block reading or saving; the condition MUST be surfaced to the caller. A specific normative rule MAY require explicit confirmation.
**REQ-REPORT-011** - info: informational only and MUST NOT block an operation.

**REQ-REPORT-012** A validator MUST use the stable registered code and severity, never parse message strings for control flow. A code's meaning is immutable. Deprecated codes remain recognizable for old reports but MUST NOT be emitted by a current validator; retired codes MUST NOT be emitted or accepted as active diagnostics.

## Failure and preservation behavior

**REQ-REPORT-013** If secure parsing fails, later stages MAY be recorded as skipped. If a required schema, processor capability, or preservation-capable Writer is unavailable, the report MUST identify the unavailable stage and MUST NOT claim valid. A write profile MUST fail safely when semantic preservation of unknown content cannot be guaranteed.

Formula evaluation is separate from parsing/opening. Formula Errors are calculation results; validation issues about formula syntax, references, or dependency cycles are reported in the semantic stage. Calculation result errors are reported in formula-calculation stage only when the calculation profile is explicitly requested.

## Conformance

**REQ-REPORT-014** A conforming report MUST validate against the XSD and Schematron, use registered diagnostic codes with matching severity, satisfy profile-stage requirements, and have consistent status and summary counts. The reference Python emitter is tools/validation_report.py; it builds reports from stage outcomes and registered diagnostics. The public report fixtures and tests cover valid, invalid, and indeterminate outcomes.
