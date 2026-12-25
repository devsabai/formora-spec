"""Negative conformance tests for Sheet 1.0 Schematron diagnostic IDs."""
from __future__ import annotations

import copy
import unittest
from pathlib import Path

from lxml import etree, isoschematron

ROOT = Path(__file__).parents[1]
S = "urn:formora:sheet:1"
C = "urn:formora:core:1"
NS = {"s": S, "core": C, "svrl": "http://purl.oclc.org/dsdl/svrl"}
FIXTURE = ROOT / "conformance/sheet/valid-basic.fsheet"
SCHEMATRON = isoschematron.Schematron(
    etree.parse(str(ROOT / "extensions/sheet/1.0.0/schematron/sheet.sch")),
    store_report=True,
)


def node(root, path):
    return root.find(path, namespaces=NS)


def mutate(code):
    root = etree.parse(str(FIXTURE)).getroot()
    if code == "SHEET-ID-001":
        node(root, "s:schema/s:table").set("id", root.get("id"))
    elif code == "SHEET-ROOT-001":
        root.set("format-version", "2.0.0")
    elif code == "SHEET-ROOT-002":
        root.remove(node(root, "s:schema"))
    elif code == "SHEET-ROOT-003":
        root.remove(node(root, "core:metadata"))
    elif code == "SHEET-ROOT-004":
        root.set("default-view", "list")
    elif code == "SHEET-ROOT-005":
        views = node(root, "s:views")
        root.remove(views)
        root.insert(root.index(node(root, "s:data")), views)
    elif code == "SHEET-ROOT-006":
        root.set("default-view", "kanban")
    elif code == "SHEET-ROOT-007":
        metadata = node(root, "core:metadata")
        root.remove(metadata)
        root.append(metadata)
    elif code == "SHEET-ROOT-008":
        extensions = etree.Element(f"{{{C}}}extensions")
        root.insert(root.index(node(root, "s:schema")) + 1, extensions)
    elif code == "SHEET-ROOT-009":
        styles = etree.Element(f"{{{S}}}styles")
        root.insert(root.index(node(root, "s:views")), styles)
    elif code == "SHEET-ROOT-010":
        analysis = etree.Element(f"{{{S}}}analysis")
        root.append(analysis)
        root.append(etree.Element(f"{{{S}}}rules"))
    elif code == "SHEET-ROOT-011":
        root.append(etree.Element(f"{{{S}}}references"))
        root.append(etree.Element(f"{{{S}}}analysis"))
    elif code == "SHEET-SCHEMA-001":
        node(root, "s:schema").remove(node(root, "s:schema/s:table"))
    elif code == "SHEET-SCHEMA-002":
        table = copy.deepcopy(node(root, "s:schema/s:table"))
        table.set("id", "550e8400-e29b-41d4-a716-446655440010")
        node(root, "s:schema").append(table)
    elif code == "SHEET-SCHEMA-003":
        table = node(root, "s:schema/s:table")
        table.remove(node(root, "s:schema/s:table/s:field"))
    elif code == "SHEET-SCHEMA-004":
        field = copy.deepcopy(node(root, "s:schema/s:table/s:field"))
        field.set("id", "550e8400-e29b-41d4-a716-446655440011")
        node(root, "s:schema/s:table").append(field)
    elif code == "SHEET-SCHEMA-005":
        node(root, "s:schema/s:table/s:field").set("type", "unknown")
    elif code == "SHEET-OPTION-001":
        field = node(root, "s:schema/s:table/s:field")
        field.set("type", "enum")
        for _ in range(2):
            etree.SubElement(field, f"{{{S}}}option", id="duplicate", label="Choice")
    elif code == "SHEET-DATA-002":
        node(root, "s:data/s:table-data").set("table-ref", "missing-table")
    elif code == "SHEET-DATA-003":
        node(root, "s:data/s:table-data/s:record/s:value").attrib.pop("field-ref")
    elif code == "SHEET-DATA-004":
        node(root, "s:data/s:table-data/s:record/s:value").set("field-ref", "missing-field")
    elif code == "SHEET-DATA-005":
        data = node(root, "s:data")
        data.append(copy.deepcopy(node(root, "s:data/s:table-data")))
    elif code == "SHEET-DATA-006":
        record = node(root, "s:data/s:table-data/s:record")
        record.append(copy.deepcopy(node(root, "s:data/s:table-data/s:record/s:value")))
    elif code == "SHEET-VIEW-001":
        views = node(root, "s:views")
        views.remove(node(root, "s:views/s:view"))
    elif code == "SHEET-VIEW-002":
        node(root, "s:views/s:view").set("type", "custom")
    elif code == "SHEET-VIEW-003":
        view = copy.deepcopy(node(root, "s:views/s:view"))
        view.set("id", "550e8400-e29b-41d4-a716-446655440012")
        node(root, "s:views").append(view)
    elif code == "SHEET-VIEW-004":
        node(root, "s:views/s:view").set("table-ref", "missing-table")
    else:
        raise AssertionError(f"No mutation defined for {code}")
    return root


class SheetSchematronDiagnosticTests(unittest.TestCase):
    def test_each_sheet_assertion_has_a_negative_diagnostic_case(self):
        cases = (
            "SHEET-ID-001",
            "SHEET-ROOT-001", "SHEET-ROOT-002", "SHEET-ROOT-003", "SHEET-ROOT-004",
            "SHEET-ROOT-005", "SHEET-ROOT-006", "SHEET-ROOT-007", "SHEET-ROOT-008",
            "SHEET-ROOT-009", "SHEET-ROOT-010", "SHEET-ROOT-011",
            "SHEET-SCHEMA-001", "SHEET-SCHEMA-002", "SHEET-SCHEMA-003", "SHEET-SCHEMA-004",
            "SHEET-SCHEMA-005", "SHEET-OPTION-001",
            "SHEET-DATA-002", "SHEET-DATA-003", "SHEET-DATA-004", "SHEET-DATA-005", "SHEET-DATA-006",
            "SHEET-VIEW-001", "SHEET-VIEW-002", "SHEET-VIEW-003", "SHEET-VIEW-004",
        )
        for code in cases:
            with self.subTest(code=code):
                root = mutate(code)
                self.assertFalse(SCHEMATRON.validate(etree.ElementTree(copy.deepcopy(root))))
                report = SCHEMATRON.validation_report
                failed = set(report.xpath("//svrl:failed-assert/@id", namespaces=NS))
                self.assertIn(code, failed)


if __name__ == "__main__":
    unittest.main()
