#!/usr/bin/env python3
"""Repository integrity, XSD, and ISO Schematron checks for Formora XML specs."""
from __future__ import annotations

import json
import re
from pathlib import Path

from lxml import etree, isoschematron

ROOT = Path(__file__).resolve().parents[1]
NS_SCH = {"sch": "http://purl.oclc.org/dsdl/schematron"}
NS_SVRL = {"svrl": "http://purl.oclc.org/dsdl/svrl"}
RANGE_TOKEN = re.compile(
    r"^(?:=|>=|>|<=|<)?(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
    r"(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$"
)
PARSER = etree.XMLParser(
    resolve_entities=False,
    load_dtd=False,
    no_network=True,
    remove_comments=False,
    strip_cdata=False,
)


def fail(message: str) -> None:
    print(f"ERROR: {message}")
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
    tokens = value.split(" ")
    return bool(tokens) and all(token and RANGE_TOKEN.fullmatch(token) for token in tokens)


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
        fail(f"Schematron expectation mismatch for {path.relative_to(ROOT)}: expected {expected}; failed rules={failures}")


def main() -> None:
    index = json.loads((ROOT / "spec-index.json").read_text(encoding="utf-8"))
    if index.get("status") != "draft":
        fail("Repository index must remain draft until normative release gates pass.")
    schema_ref = index.get("$schema")
    if not schema_ref or not (ROOT / schema_ref).is_file():
        fail("spec-index.json must reference an existing JSON Schema.")

    for entry in index.get("entries", []):
        if not (ROOT / entry["specification"]).is_file():
            fail(f"Index specification missing: {entry['specification']}")
        for key in ("schemas", "schematron"):
            for relative in entry.get(key, []):
                if not (ROOT / relative).is_file():
                    fail(f"Index artifact missing: {relative}")

    registry = json.loads((ROOT / "validation/error-codes/error-codes.json").read_text(encoding="utf-8"))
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
    for suffix in (".xml", ".xsd", ".sch", ".fdoc", ".fsheet"):
        xml_paths.extend(ROOT.rglob(f"*{suffix}"))
    parsed_count = 0
    for path in xml_paths:
        if ".git" in path.parts:
            continue
        tree = parse(path)
        parsed_count += 1
        if path.name == "unsafe-doctype.xml":
            if not tree.docinfo.doctype:
                fail("Unsafe DTD fixture must contain a DOCTYPE declaration.")
            continue
        if tree.docinfo.doctype:
            fail(f"Unexpected DOCTYPE in {path.relative_to(ROOT)}")
        for value in tree.xpath("//@core-version-range | //@version-range"):
            if not check_range(str(value)):
                fail(f"Invalid Core version range {value!r} in {path.relative_to(ROOT)}")

    schema_paths = [
        ROOT / "core/1.0.0/schemas/core.xsd",
        ROOT / "extensions/document/1.0.0/schemas/document.xsd",
        ROOT / "extensions/sheet/1.0.0/schemas/sheet.xsd",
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
    except Exception as exc:
        fail(f"Schematron compilation failed: {exc}")

    doc_schema = schemas["document.xsd"]
    sheet_schema = schemas["sheet.xsd"]
    doc_positive = [
        ROOT / "core/1.0.0/examples/core-envelope.xml",
        ROOT / "extensions/document/1.0.0/examples/basic.fdoc",
        ROOT / "conformance/core/valid-envelope.xml",
        ROOT / "conformance/core/valid-extension-manifest.xml",
        ROOT / "conformance/document/valid-basic.fdoc",
        ROOT / "conformance/preservation/unknown-content-roundtrip.xml",
    ]
    sheet_positive = [
        ROOT / "extensions/sheet/1.0.0/examples/basic.fsheet",
        ROOT / "conformance/sheet/valid-basic.fsheet",
    ]
    for path in doc_positive:
        validate_xsd(doc_schema, path, True)
        validate_schematron(core_sch, path, True)
        validate_schematron(doc_sch, path, True)
    for path in sheet_positive:
        validate_xsd(sheet_schema, path, True)
        validate_schematron(core_sch, path, True)
        validate_schematron(sheet_sch, path, True)

    validate_xsd(doc_schema, ROOT / "conformance/core/invalid-missing-core-range.xml", False)
    validate_schematron(core_sch, ROOT / "conformance/core/invalid-root-core-namespace.xml", False)
    validate_schematron(doc_sch, ROOT / "conformance/document/invalid-no-sections.fdoc", False)
    validate_schematron(sheet_sch, ROOT / "conformance/sheet/invalid-missing-table-data.fsheet", False)

    manifest = json.loads((ROOT / "conformance/manifest.json").read_text(encoding="utf-8"))
    for fixture in manifest.get("fixtures", []):
        if not (ROOT / "conformance" / fixture["path"]).is_file():
            fail(f"Conformance fixture missing: {fixture['path']}")

    print(f"PASS: index, registry, {parsed_count} XML-family files, four XSDs, three Schematron sets, and positive/negative fixtures.")
    print("NOTE: Preservation round-trip behavior still requires a real Reader/Writer implementation harness.")


if __name__ == "__main__":
    main()
