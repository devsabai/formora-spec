"""Direct negative coverage for Spreadsheet 1.0 Schematron assertions."""
from copy import deepcopy
from pathlib import Path
import unittest

from lxml import etree, isoschematron

ROOT = Path(__file__).resolve().parents[1]
NS = {"sp": "urn:formora:spreadsheet:1", "svrl": "http://purl.oclc.org/dsdl/svrl"}
FIXTURE = ROOT / "conformance/spreadsheet/valid-basic.fspreadsheet"
ASSERTION_CODES = [
    "SHEET-SPREADSHEET-001", "SHEET-SPREADSHEET-002", "SHEET-SPREADSHEET-003",
    "SHEET-SPREADSHEET-004", "SHEET-SPREADSHEET-005", "SHEET-SPREADSHEET-006",
    "SHEET-SPREADSHEET-007", "SHEET-SPREADSHEET-008", "SHEET-SPREADSHEET-009",
    "SHEET-SPREADSHEET-010", "SHEET-SPREADSHEET-011", "SHEET-SPREADSHEET-012",
    "SHEET-SPREADSHEET-013", "SHEET-SPREADSHEET-014", "SHEET-FORMAT-001",
    "SHEET-FORMULA-001", "SHEET-FORMULA-002", "SHEET-FORMULA-003",
    "SHEET-FORMULA-004", "SHEET-FORMULA-005", "SHEET-FORMULA-006",
    "SHEET-FORMULA-007",
]
SCHEMATRON = isoschematron.Schematron(
    etree.parse(str(ROOT / "extensions/spreadsheet/1.0.0/schematron/spreadsheet.sch")),
    store_report=True,
)


def parse_valid():
    return etree.parse(str(FIXTURE))


class SpreadsheetSchematronTests(unittest.TestCase):
    def assert_rule(self, tree, code):
        self.assertFalse(SCHEMATRON.validate(tree), code)
        failed = SCHEMATRON.validation_report.xpath("//svrl:failed-assert/@id", namespaces=NS)
        self.assertIn(code, failed)

    def test_all_spreadsheet_schematron_assertions_have_negative_coverage(self):
        self.assertEqual(len(ASSERTION_CODES), 22)
        cases = {}
        t = parse_valid(); t.getroot().set("format-version", "9.0.0"); cases["001"] = t
        t = parse_valid(); t.getroot().remove(t.getroot().find("{urn:formora:core:1}metadata")); cases["002"] = t
        t = parse_valid(); t.getroot().find("sp:sheets", NS).clear(); cases["003"] = t
        t = parse_valid(); t.find("sp:sheets/sp:sheet", NS).attrib.pop("name"); cases["004"] = t
        t = parse_valid(); t.find("sp:sheets/sp:sheet/sp:data", NS).getparent().remove(t.find("sp:sheets/sp:sheet/sp:data", NS)); cases["005"] = t
        t = parse_valid(); sh=t.find("sp:sheets/sp:sheet", NS); schema=sh.find("sp:schema", NS); data=sh.find("sp:data", NS); sh.remove(schema); sh.insert(1,data); sh.insert(2,schema); cases["006"] = t
        t = parse_valid(); t.find("sp:sheets/sp:sheet/sp:schema", NS).clear(); cases["007"] = t
        t = parse_valid(); t.find("sp:sheets/sp:sheet/sp:views", NS).clear(); cases["008"] = t
        t = parse_valid(); t.find("sp:sheets/sp:sheet", NS).set("default-view", "kanban"); cases["009"] = t
        t = parse_valid(); f=t.find("sp:sheets/sp:sheet/sp:schema/sp:table/sp:field[@type='reference']", NS); f.attrib.pop("target-sheet-ref"); cases["010"] = t
        t = parse_valid(); f=t.find("sp:sheets/sp:sheet/sp:schema/sp:table/sp:field[@type='reference']", NS); f.set("on-delete", "cascade"); cases["011"] = t
        t = parse_valid(); f=t.find("sp:sheets/sp:sheet/sp:schema/sp:table/sp:field[@type='reference']", NS); f.set("target-sheet-ref", "missing"); cases["012"] = t
        t = parse_valid(); f=t.find("sp:sheets/sp:sheet/sp:schema/sp:table/sp:field[@type='enum']", NS); f.remove(f.find("sp:options", NS)); cases["013"] = t
        t = parse_valid(); sheets=t.findall("sp:sheets/sp:sheet", NS); sheets[1].set("id", sheets[0].get("id")); cases["014"] = t
        for suffix, tree in cases.items():
            with self.subTest(assertion=suffix):
                self.assert_rule(tree, f"SHEET-SPREADSHEET-{suffix}")

    def test_reserved_styles_and_rules_containers_are_rejected(self):
        for local_name in ("styles", "rules"):
            with self.subTest(container=local_name):
                tree = parse_valid()
                sheet = tree.xpath("//sp:sheet", namespaces=NS)[0]
                etree.SubElement(sheet, f"{{{NS['sp']}}}{local_name}")
                self.assert_rule(tree, "SHEET-FORMAT-001")

    def test_formula_assertions_have_negative_coverage(self):
        formula_fixture = ROOT / "extensions/spreadsheet/1.0.0/examples/formulas-basic.fspreadsheet"
        formula_value = "sp:sheets/sp:sheet[1]/sp:data/sp:table-data/sp:record/sp:value[@field-ref='550e8400-e29b-41d4-a716-446655440114']"
        t = etree.parse(str(formula_fixture)); t.find("sp:sheets/sp:sheet[@name='People']", NS).set("formula-view-ref", "missing"); self.assert_rule(t, "SHEET-FORMULA-001")
        t = etree.parse(str(formula_fixture)); t.find("sp:sheets/sp:sheet[1]/sp:schema/sp:table/sp:field[@name='Total']", NS).set("computed", "sometimes"); self.assert_rule(t, "SHEET-FORMULA-002")
        t = etree.parse(str(formula_fixture)); t.find("sp:sheets/sp:sheet[1]/sp:schema/sp:table/sp:field[@name='Total']", NS).set("computed", "false"); self.assert_rule(t, "SHEET-FORMULA-003")
        t = etree.parse(str(formula_fixture)); t.find(formula_value, NS).find("sp:formula", NS).text = "1+2"; self.assert_rule(t, "SHEET-FORMULA-004")
        t = etree.parse(str(formula_fixture)); value=t.find(formula_value, NS); value.append(deepcopy(value.find("sp:cached-value", NS))); self.assert_rule(t, "SHEET-FORMULA-005")
        t = etree.parse(str(formula_fixture)); t.find(formula_value, NS).text = "literal"; self.assert_rule(t, "SHEET-FORMULA-006")
        t = etree.parse(str(formula_fixture)); value=t.find(formula_value, NS); value.remove(value.find("sp:formula", NS)); self.assert_rule(t, "SHEET-FORMULA-007")


if __name__ == "__main__":
    unittest.main()
