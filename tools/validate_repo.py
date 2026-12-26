#!/usr/bin/env python3
"""Repository integrity, XSD, and ISO Schematron checks for Formora XML specs."""
from __future__ import annotations

import json
from pathlib import Path

from lxml import etree, isoschematron
from jsonschema import Draft202012Validator

from core_compatibility import CompatibilityError, parse_range, validate_dependency_graph, validate_root_compatibility
from document_semantics import validate_document_semantics as check_document_semantics
from sheet_semantics import validate_sheet_semantics as check_sheet_semantics
from spreadsheet_semantics import validate_spreadsheet_semantics as check_spreadsheet_semantics
from validation_contract import validate_coverage_matrix, validate_error_registry, validate_report
from generate_requirement_traceability import build as build_requirement_traceability

ROOT = Path(__file__).resolve().parents[1]
NS_SCH = {"sch": "http://purl.oclc.org/dsdl/schematron"}
NS_SVRL = {"svrl": "http://purl.oclc.org/dsdl/svrl"}
PARSER = etree.XMLParser(
    resolve_entities=False,
    load_dtd=False,
    no_network=True,
    remove_comments=False,
    strip_cdata=False,
)


def fail(message: str, code: str = "CORE-VAL-001") -> None:
    print(f"ERROR [{code}]: {message}")
    raise SystemExit(1)


def parse(path: Path) -> etree._ElementTree:
    try:
        raw = path.read_bytes()
        raw.decode("utf-8")
        if not raw.startswith(b'<?xml version="1.0" encoding="UTF-8"?>'):
            fail(f"Missing mandatory XML declaration or UTF-8 encoding: {path.relative_to(ROOT)}")
        return etree.parse(str(path), PARSER)
    except (etree.XMLSyntaxError, OSError, UnicodeDecodeError) as exc:
        fail(f"Cannot parse {path.relative_to(ROOT)}: {exc}")


def check_range(value: str) -> bool:
    try:
        parse_range(value)
        return True
    except CompatibilityError:
        return False


EXTENSION_ROOTS = {
    ".fdocument": "{urn:formora:document:1}document",
    ".fspreadsheet": "{urn:formora:spreadsheet:1}spreadsheet",
}


def is_supported_format_extension(path: Path) -> bool:
    return path.suffix in EXTENSION_ROOTS


def extension_root_matches(path: Path, root: etree._Element) -> bool:
    expected = EXTENSION_ROOTS.get(path.suffix)
    return expected is None or root.tag == expected


def validate_xsd(schema: etree.XMLSchema, path: Path, expected: bool) -> None:
    actual = schema.validate(parse(path))
    if actual != expected:
        details = "; ".join(str(item) for item in schema.error_log)
        fail(f"XSD expectation mismatch for {path.relative_to(ROOT)}: expected {expected}; {details}")


def validate_schematron(schematron: isoschematron.Schematron, path: Path, expected: bool) -> None:
    actual = schematron.validate(parse(path))
    if actual != expected:
        report = schematron.validation_report
        failures = report.xpath("//svrl:failed-assert/@id", namespaces=NS_SVRL) if report is not None else []
        code = failures[0] if failures else "CORE-VAL-001"
        fail(f"Schematron expectation mismatch for {path.relative_to(ROOT)}: expected {expected}; failed rules={failures}", code)


def validate_document_semantics_fixture(path: Path, expected: bool) -> None:
    root = parse(path).getroot()
    if root.tag != "{urn:formora:document:1}document":
        return
    diagnostics = check_document_semantics(root)
    actual = not diagnostics
    if actual != expected:
        code = diagnostics[0][0] if diagnostics else "CORE-VAL-001"
        fail(f"Document semantic expectation mismatch for {path.relative_to(ROOT)}: expected valid={expected}; diagnostics={diagnostics}", code)


def validate_sheet_semantics_fixture(path: Path, expected: bool) -> None:
    root = parse(path).getroot()
    if root.tag != "{urn:formora:sheet:1}sheet":
        return
    diagnostics = check_sheet_semantics(root)
    actual = not diagnostics
    if actual != expected:
        code = diagnostics[0][0] if diagnostics else "CORE-VAL-001"
        fail(f"Sheet semantic expectation mismatch for {path.relative_to(ROOT)}: expected valid={expected}; diagnostics={diagnostics}", code)


def validate_spreadsheet_semantics_fixture(path: Path, expected: bool) -> None:
    root = parse(path).getroot()
    if root.tag != "{urn:formora:spreadsheet:1}spreadsheet":
        return
    diagnostics = check_spreadsheet_semantics(root)
    actual = not diagnostics
    if actual != expected:
        code = diagnostics[0][0] if diagnostics else "CORE-VAL-001"
        fail(f"Spreadsheet semantic expectation mismatch for {path.relative_to(ROOT)}: expected valid={expected}; diagnostics={diagnostics}", code)


def main() -> None:
    index = json.loads((ROOT / "spec-index.json").read_text(encoding="utf-8"))
    if index.get("status") != "draft":
        fail("Repository index must remain draft until normative release gates pass.")
    schema_ref = index.get("$schema")
    if not schema_ref or not (ROOT / schema_ref).is_file():
        fail("spec-index.json must reference an existing JSON Schema.")

    core_entries = [entry for entry in index.get("entries", []) if entry.get("kind") == "core"]
    if len(core_entries) != 1:
        fail("The index MUST contain exactly one Core artifact for this conformance run.")
    core_entry = core_entries[0]
    conformance_manifest = json.loads((ROOT / "conformance/manifest.json").read_text(encoding="utf-8"))
    selected_drafts = conformance_manifest.get("selectedDrafts", [])
    if not isinstance(selected_drafts, list) or any(not isinstance(item, str) for item in selected_drafts):
        fail("conformance/manifest.json selectedDrafts MUST be a list of namespace@version strings.")
    core_key = f"{core_entry['namespace']}@{core_entry['version']}"
    if core_entry.get("status") == "draft" and core_key not in selected_drafts:
        fail("The Core Draft used by repository fixtures MUST be explicitly selected.", "CORE-DEP-008")
    try:
        dependency_warnings = validate_dependency_graph(ROOT, set(selected_drafts))
    except CompatibilityError as exc:
        fail(f"Extension dependency validation failed: {exc}", exc.code)
    for warning in dependency_warnings:
        print(f"WARNING [{warning.code}]: {warning.message}")

    for entry in index.get("entries", []):
        if not (ROOT / entry["specification"]).is_file():
            fail(f"Index specification missing: {entry['specification']}")
        for key in ("schemas", "schematron"):
            for relative in entry.get(key, []):
                if not (ROOT / relative).is_file():
                    fail(f"Index artifact missing: {relative}")
        dependency_manifest = entry.get("dependencyManifest")
        if entry.get("kind") == "extension" and not dependency_manifest:
            fail(f"Extension dependency manifest is not indexed: {entry['id']}")
        if dependency_manifest and not (ROOT / dependency_manifest).is_file():
            fail(f"Index dependency manifest missing: {dependency_manifest}")

    registry_schema_path = ROOT / "validation/error-codes/error-codes.schema.json"
    registry_schema = json.loads(registry_schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(registry_schema)
    registry = json.loads((ROOT / "validation/error-codes/error-codes.json").read_text(encoding="utf-8"))
    registry_errors = sorted(Draft202012Validator(registry_schema).iter_errors(registry), key=lambda item: str(list(item.path)))
    if registry_errors:
        fail(f"Error Code Registry schema validation failed: {registry_errors[0].message}")
    registry_contract_errors = validate_error_registry(registry)
    if registry_contract_errors:
        fail(f"Error Code Registry contract validation failed: {registry_contract_errors}")
    coverage_schema_path = ROOT / "validation/rules/coverage.schema.json"
    coverage_schema = json.loads(coverage_schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(coverage_schema)
    coverage_matrix = json.loads((ROOT / "validation/rules/coverage.json").read_text(encoding="utf-8"))
    coverage_schema_errors = sorted(Draft202012Validator(coverage_schema).iter_errors(coverage_matrix), key=lambda item: str(list(item.path)))
    if coverage_schema_errors:
        fail(f"Validation coverage matrix schema validation failed: {coverage_schema_errors[0].message}")
    coverage_contract_errors = validate_coverage_matrix(coverage_matrix, registry, ROOT)
    if coverage_contract_errors:
        fail(f"Validation coverage matrix contract failed: {coverage_contract_errors[:5]}")
    traceability_path = ROOT / "validation/rules/requirement-traceability.json"
    try:
        published_traceability = json.loads(traceability_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"Requirement traceability audit is missing or invalid JSON: {exc}")
    if published_traceability != build_requirement_traceability():
        fail("Requirement traceability audit is stale; regenerate it with tools/generate_requirement_traceability.py.")
    codes = [item["code"] for item in registry.get("codes", [])]
    if len(codes) != len(set(codes)):
        fail("Error Code Registry contains duplicate codes.")
    code_set = set(codes)

    for sch_path in ROOT.rglob("*.sch"):
        sch_tree = parse(sch_path)
        for assertion in sch_tree.xpath("//sch:assert", namespaces=NS_SCH):
            code = assertion.get("id")
            if not code or code not in code_set:
                fail(f"Unregistered Schematron assertion code {code!r} in {sch_path.relative_to(ROOT)}")

    xml_paths = []
    for suffix in (".xml", ".xsd", ".sch", ".fdocument", ".fspreadsheet"):
        xml_paths.extend(ROOT.rglob(f"*{suffix}"))
    parsed_count = 0
    for path in xml_paths:
        if ".git" in path.parts:
            continue
        tree = parse(path)
        if not extension_root_matches(path, tree.getroot()):
            fail(f"File extension/root/namespace mismatch: {path.relative_to(ROOT)} has root {tree.getroot().tag!r}.")
        parsed_count += 1
        if path.name == "unsafe-doctype.xml":
            if not tree.docinfo.doctype:
                fail("Unsafe DTD fixture must contain a DOCTYPE declaration.")
            continue
        if tree.docinfo.doctype:
            fail(f"Unexpected DOCTYPE in {path.relative_to(ROOT)}")
        for value in tree.xpath("//@core-version-range | //@version-range"):
            try:
                parse_range(str(value))
            except CompatibilityError as exc:
                fail(f"Invalid or unsatisfiable Core version range {value!r} in {path.relative_to(ROOT)}", exc.code)
        for value in tree.xpath("//@core-version-range"):
            try:
                validate_root_compatibility(str(value), core_entry["version"])
            except CompatibilityError as exc:
                fail(f"Core compatibility mismatch in {path.relative_to(ROOT)}: {exc}", exc.code)

    schema_paths = [
        ROOT / "core/1.0.0/schemas/core.xsd",
        ROOT / "extensions/document/1.0.0/schemas/document.xsd",
        ROOT / "extensions/sheet/1.0.0/schemas/sheet.xsd",
        ROOT / "extensions/spreadsheet/1.0.0/schemas/spreadsheet.xsd",
        ROOT / "validation/reports/validation-report.xsd",
    ]
    schemas = {}
    for path in schema_paths:
        try:
            schemas[path.name] = etree.XMLSchema(parse(path))
        except etree.XMLSchemaParseError as exc:
            fail(f"XSD compilation failed for {path.relative_to(ROOT)}: {exc}")

    try:
        core_sch = isoschematron.Schematron(parse(ROOT / "core/1.0.0/schematron/core.sch"), store_report=True)
        doc_sch = isoschematron.Schematron(parse(ROOT / "extensions/document/1.0.0/schematron/document.sch"), store_report=True)
        sheet_sch = isoschematron.Schematron(parse(ROOT / "extensions/sheet/1.0.0/schematron/sheet.sch"), store_report=True)
        spreadsheet_sch = isoschematron.Schematron(parse(ROOT / "extensions/spreadsheet/1.0.0/schematron/spreadsheet.sch"), store_report=True)
        report_sch = isoschematron.Schematron(parse(ROOT / "validation/reports/validation-report.sch"), store_report=True)
    except Exception as exc:
        fail(f"Schematron compilation failed: {exc}")

    doc_schema = schemas["document.xsd"]
    sheet_schema = schemas["sheet.xsd"]
    spreadsheet_schema = schemas["spreadsheet.xsd"]
    doc_positive = [
        ROOT / "core/1.0.0/examples/core-envelope.xml",
        ROOT / "extensions/document/1.0.0/examples/basic.fdocument",
        ROOT / "conformance/core/valid-envelope.xml",
        ROOT / "conformance/core/valid-extension-manifest.xml",
        ROOT / "conformance/document/valid-basic.fdocument",
        ROOT / "conformance/document/valid-advanced.fdocument",
        ROOT / "conformance/preservation/unknown-content-roundtrip.xml",
    ]
    sheet_positive = [
        ROOT / "extensions/sheet/1.0.0/examples/basic.fsheet",
        ROOT / "conformance/sheet/valid-basic.fsheet",
    ]
    spreadsheet_positive = [ROOT / "extensions/spreadsheet/1.0.0/examples/basic.fspreadsheet", ROOT / "conformance/spreadsheet/valid-basic.fspreadsheet"]
    for path in spreadsheet_positive:
        validate_xsd(spreadsheet_schema, path, True)
        validate_schematron(core_sch, path, True)
        validate_schematron(spreadsheet_sch, path, True)
        validate_spreadsheet_semantics_fixture(path, True)

    for path in doc_positive:
        validate_xsd(doc_schema, path, True)
        validate_schematron(core_sch, path, True)
        validate_schematron(doc_sch, path, True)
        validate_document_semantics_fixture(path, True)
    # Retired standalone Sheet fixtures are checked only as archived schema artifacts;
    # they are not recognized by the current supported-extension registry.
    for path in sheet_positive:
        validate_xsd(sheet_schema, path, True)
        validate_schematron(core_sch, path, True)
        validate_schematron(sheet_sch, path, True)
        validate_sheet_semantics_fixture(path, True)

    validate_xsd(doc_schema, ROOT / "conformance/core/invalid-missing-core-range.xml", False)
    validate_schematron(core_sch, ROOT / "conformance/core/invalid-root-core-namespace.xml", False)
    no_sections = ROOT / "conformance/document/invalid-no-sections.fdocument"
    validate_xsd(doc_schema, no_sections, False)
    validate_schematron(doc_sch, no_sections, False)
    validate_document_semantics_fixture(no_sections, False)
    document_semantic_negatives = [
        ROOT / "conformance/document/invalid-broken-reference.fdocument",
        ROOT / "conformance/document/invalid-unsafe-asset.fdocument",
        ROOT / "conformance/document/invalid-style-cycle.fdocument",
        ROOT / "conformance/document/invalid-table-grid.fdocument",
    ]
    for path in document_semantic_negatives:
        validate_xsd(doc_schema, path, True)
        validate_document_semantics_fixture(path, False)
    validate_schematron(doc_sch, document_semantic_negatives[0], False)
    validate_schematron(doc_sch, document_semantic_negatives[1], False)
    validate_schematron(spreadsheet_sch, ROOT / "conformance/spreadsheet/invalid-dangling-sheet-reference.fspreadsheet", False)
    validate_spreadsheet_semantics_fixture(ROOT / "conformance/spreadsheet/invalid-dangling-sheet-reference.fspreadsheet", False)
    validate_schematron(sheet_sch, ROOT / "conformance/sheet/invalid-missing-table-data.fsheet", False)
    validate_sheet_semantics_fixture(ROOT / "conformance/sheet/invalid-missing-table-data.fsheet", False)
    report_schema = schemas["validation-report.xsd"]
    report_vectors = json.loads((ROOT / "conformance/validation/report-vectors.json").read_text(encoding="utf-8"))
    for case in report_vectors.get("cases", []):
        report_path = ROOT / "conformance" / case["fixture"]
        if not report_path.is_file():
            fail(f"Validation report vector fixture missing: {case['fixture']}")
        validate_xsd(report_schema, report_path, True)
        validate_schematron(report_sch, report_path, True)
        report_root = parse(report_path).getroot()
        if report_root.get("status") != case.get("expected"):
            fail(f"Validation report vector status mismatch for {case['id']}: expected {case.get('expected')!r}")
        report_diagnostics = validate_report(report_root, registry)
        if report_diagnostics:
            fail(f"Validation report contract failed for {report_path.relative_to(ROOT)}: {report_diagnostics}", report_diagnostics[0][0])

    formula_cycle = ROOT / "conformance/sheet/invalid-formula-cycle.fsheet"
    validate_xsd(sheet_schema, formula_cycle, True)
    validate_schematron(sheet_sch, formula_cycle, True)
    validate_sheet_semantics_fixture(formula_cycle, False)

    manifest = json.loads((ROOT / "conformance/manifest.json").read_text(encoding="utf-8"))
    for fixture in manifest.get("fixtures", []):
        if not (ROOT / "conformance" / fixture["path"]).is_file():
            fail(f"Conformance fixture missing: {fixture['path']}")
    for vector_path in manifest.get("semanticVectors", []):
        if not (ROOT / "conformance" / vector_path).is_file():
            fail(f"Semantic conformance vector file missing: {vector_path}")

    print(f"PASS: index, JSON Schema/registry/coverage, {parsed_count} XML-family files, five XSDs, five Schematron sets, validation reports, and positive/negative fixtures.")
    print("NOTE: Preservation round-trip behavior still requires a real Reader/Writer implementation harness.")


if __name__ == "__main__":
    main()
