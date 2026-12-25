"""Semantic conformance tests for cross-Sheet dropdown references."""
from pathlib import Path
import unittest

from lxml import etree
from spreadsheet_semantics import validate_spreadsheet_semantics

ROOT = Path(__file__).resolve().parents[1]
SEMANTIC_CODES = [
    "SHEET-SPREADSHEET-012", "SHEET-SPREADSHEET-015", "SHEET-SPREADSHEET-016", "SHEET-SPREADSHEET-017", "SHEET-SPREADSHEET-018",
    "SHEET-SPREADSHEET-019", "SHEET-SPREADSHEET-020", "SHEET-SPREADSHEET-021", "SHEET-SPREADSHEET-022", "SHEET-SPREADSHEET-023",
    "SHEET-SPREADSHEET-024", "SHEET-SPREADSHEET-025", "SHEET-SPREADSHEET-026", "SHEET-SPREADSHEET-027", "SHEET-SPREADSHEET-028",
    "SHEET-SPREADSHEET-029", "SHEET-SPREADSHEET-030", "SHEET-SPREADSHEET-031",
]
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

    def test_sheet_names_must_be_unique(self):
        tree = self.parse()
        sheets = tree.findall(".//sp:sheet", {"sp": "urn:formora:spreadsheet:1"})
        sheets[1].set("name", sheets[0].get("name"))
        self.assert_code(tree, "SHEET-SPREADSHEET-019")

    def test_table_names_must_be_unique_within_sheet(self):
        tree = self.parse()
        sheet = tree.find(".//sp:sheet", {"sp": "urn:formora:spreadsheet:1"})
        table = sheet.find("sp:schema/sp:table", {"sp": "urn:formora:spreadsheet:1"})
        duplicate = etree.fromstring(etree.tostring(table))
        duplicate.set("id", "550e8400-e29b-41d4-a716-446655440199")
        sheet.find("sp:schema", {"sp": "urn:formora:spreadsheet:1"}).append(duplicate)
        self.assert_code(tree, "SHEET-SPREADSHEET-020")

    def test_field_names_must_be_unique_within_table(self):
        tree = self.parse()
        fields = tree.findall(".//sp:field", {"sp": "urn:formora:spreadsheet:1"})
        fields[1].set("name", fields[0].get("name"))
        self.assert_code(tree, "SHEET-SPREADSHEET-021")

    def test_record_ids_must_be_unique_within_table(self):
        tree = self.parse()
        table_data = tree.find(".//sp:table-data", {"sp": "urn:formora:spreadsheet:1"})
        record = table_data.find("sp:record", {"sp": "urn:formora:spreadsheet:1"})
        table_data.append(etree.fromstring(etree.tostring(record)))
        self.assert_code(tree, "SHEET-SPREADSHEET-022")

    def test_table_data_must_match_schema(self):
        tree = self.parse()
        table_data = tree.find(".//sp:table-data", {"sp": "urn:formora:spreadsheet:1"})
        table_data.getparent().remove(table_data)
        self.assert_code(tree, "SHEET-SPREADSHEET-023")

    def test_values_must_resolve_to_fields(self):
        tree = self.parse()
        value = tree.find(".//sp:value", {"sp": "urn:formora:spreadsheet:1"})
        value.set("field-ref", "missing-field")
        self.assert_code(tree, "SHEET-SPREADSHEET-024")

    def test_view_table_ref_must_resolve(self):
        tree = self.parse()
        view = tree.find(".//sp:view", {"sp": "urn:formora:spreadsheet:1"})
        view.set("table-ref", "missing-table")
        self.assert_code(tree, "SHEET-SPREADSHEET-025")

    def test_addressable_ids_must_be_uuid_v4(self):
        tree = self.parse()
        tree.getroot().set("id", "not-a-uuid")
        self.assert_code(tree, "SHEET-SPREADSHEET-026")

    def test_enum_option_ids_must_be_unique(self):
        tree = self.parse()
        options = tree.find(".//sp:field[@type='enum']/sp:options", {"sp": "urn:formora:spreadsheet:1"})
        items = options.findall("sp:option", {"sp": "urn:formora:spreadsheet:1"})
        items[1].set("id", items[0].get("id"))
        self.assert_code(tree, "SHEET-SPREADSHEET-027")

    def test_values_must_match_declared_field_type(self):
        tree = self.parse()
        value = tree.find(".//sp:value[@field-ref='550e8400-e29b-41d4-a716-446655440112']", {"sp": "urn:formora:spreadsheet:1"})
        value.text = "unknown-status"
        self.assert_code(tree, "SHEET-SPREADSHEET-028")

    def test_basic_field_and_cell_formatting_is_valid(self):
        tree = self.parse()
        ns = {"sp": "urn:formora:spreadsheet:1"}
        field = tree.find(".//sp:field[@type='enum']/sp:format", ns)
        value = tree.find(".//sp:value[@field-ref='550e8400-e29b-41d4-a716-446655440112']/sp:format", ns)
        self.assertIsNotNone(field)
        self.assertIsNotNone(value)
        self.assertEqual(validate_spreadsheet_semantics(tree.getroot()), [])

    def test_invalid_format_dimensions_and_colors_are_rejected(self):
        tree = self.parse()
        field = tree.find(".//sp:field[@type='text']", {"sp": "urn:formora:spreadsheet:1"})
        etree.SubElement(field, "{urn:formora:spreadsheet:1}format", width="wide", **{"text-color": "red"})
        self.assert_code(tree, "SHEET-SPREADSHEET-029")

    def test_date_pattern_is_restricted_to_date_fields(self):
        tree = self.parse()
        field = tree.find(".//sp:field[@type='text']", {"sp": "urn:formora:spreadsheet:1"})
        etree.SubElement(field, "{urn:formora:spreadsheet:1}format", **{"date-pattern": "dmy-slash"})
        self.assert_code(tree, "SHEET-SPREADSHEET-030")

    def test_number_decimals_is_restricted_to_numeric_fields(self):
        tree = self.parse()
        field = tree.find(".//sp:field[@type='text']", {"sp": "urn:formora:spreadsheet:1"})
        etree.SubElement(field, "{urn:formora:spreadsheet:1}format", **{"number-decimals": "2"})
        self.assert_code(tree, "SHEET-SPREADSHEET-031")


if __name__ == "__main__":
    unittest.main()
