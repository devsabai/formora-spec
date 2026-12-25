"""Semantic conformance tests for cross-Sheet dropdown references."""
from pathlib import Path
import unittest

from lxml import etree
from spreadsheet_semantics import validate_spreadsheet_semantics

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "conformance/spreadsheet/valid-basic.fspreadsheet"
SP = "{urn:formora:spreadsheet:1}"


class SpreadsheetSemanticTests(unittest.TestCase):
    def parse(self):
        return etree.parse(str(FIXTURE))

    def assert_code(self, tree, expected):
        codes = [code for code, _ in validate_spreadsheet_semantics(tree.getroot())]
        self.assertIn(expected, codes)

    def test_cross_sheet_reference_dropdown_is_valid(self):
        self.assertEqual(validate_spreadsheet_semantics(self.parse().getroot()), [])

    def test_reference_target_table_must_resolve(self):
        tree = self.parse()
        field = tree.find(".//sp:field[@type='reference']", {"sp": "urn:formora:spreadsheet:1"})
        field.set("target-table-ref", "missing-table")
        self.assert_code(tree, "SHEET-SPREADSHEET-015")

    def test_reference_display_field_must_resolve(self):
        tree = self.parse()
        field = tree.find(".//sp:field[@type='reference']", {"sp": "urn:formora:spreadsheet:1"})
        field.set("display-field-ref", "missing-field")
        self.assert_code(tree, "SHEET-SPREADSHEET-016")

    def test_reference_value_must_resolve_to_target_record(self):
        tree = self.parse()
        field = tree.find(".//sp:field[@type='reference']", {"sp": "urn:formora:spreadsheet:1"})
        value = tree.xpath(".//sp:value[@field-ref=$field_id]", namespaces={"sp": "urn:formora:spreadsheet:1"}, field_id=field.get("id"))[0]
        value.text = "missing-record"
        self.assert_code(tree, "SHEET-SPREADSHEET-017")

    def test_reference_dropdown_must_not_duplicate_options(self):
        tree = self.parse()
        field = tree.find(".//sp:field[@type='reference']", {"sp": "urn:formora:spreadsheet:1"})
        etree.SubElement(field, SP + "options")
        self.assert_code(tree, "SHEET-SPREADSHEET-018")


if __name__ == "__main__":
    unittest.main()
