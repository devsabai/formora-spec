"""Formula-value and cross-Sheet formula binding semantic tests."""
from copy import deepcopy
from pathlib import Path
import unittest
from xml.etree import ElementTree as ET

from tools.spreadsheet_semantics import validate_spreadsheet_semantics

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "conformance/spreadsheet/formulas-basic.fspreadsheet"
SP = "{urn:formora:spreadsheet:1}"


class SpreadsheetFormulaSemanticTests(unittest.TestCase):
    def setUp(self):
        self.root = ET.parse(FIXTURE).getroot()
        self.formula_value = self.root.find(f"{SP}sheets/{SP}sheet/{SP}data/{SP}table-data/{SP}record/{SP}value[@field-ref='550e8400-e29b-41d4-a716-446655440114']")
        self.assertIsNotNone(self.formula_value)

    def codes(self):
        return {code for code, _message in validate_spreadsheet_semantics(self.root)}

    def test_formula_fixture_is_valid(self):
        self.assertEqual(validate_spreadsheet_semantics(self.root), [])

    def test_formula_requires_computed_field(self):
        field = self.root.find(f"{SP}sheets/{SP}sheet/{SP}schema/{SP}table/{SP}field[@name='Total']")
        field.set("computed", "false")
        self.assertIn("SHEET-FORMULA-009", self.codes())

    def test_formula_requires_equals_prefix(self):
        self.formula_value.find(f"{SP}formula").text = "1+2"
        self.assertIn("SHEET-FORMULA-010", self.codes())

    def test_formula_cannot_also_have_literal_text(self):
        self.formula_value.text = "literal"
        self.assertIn("SHEET-FORMULA-011", self.codes())

    def test_cached_value_requires_formula(self):
        self.formula_value.remove(self.formula_value.find(f"{SP}formula"))
        self.assertIn("SHEET-FORMULA-013", self.codes())

    def test_formula_view_reference_must_resolve(self):
        target = self.root.find(f"{SP}sheets/{SP}sheet[@name='People']")
        target.set("formula-view-ref", "missing")
        self.assertIn("SHEET-FORMULA-014", self.codes())

    def test_cross_sheet_formula_requires_target_formula_view(self):
        target = self.root.find(f"{SP}sheets/{SP}sheet[@name='People']")
        target.attrib.pop("formula-view-ref")
        self.assertIn("SHEET-FORMULA-015", self.codes())

    def test_computed_attribute_is_boolean(self):
        field = self.root.find(f"{SP}sheets/{SP}sheet/{SP}schema/{SP}table/{SP}field[@name='Total']")
        field.set("computed", "sometimes")
        self.assertIn("SHEET-FORMULA-008", self.codes())

    def test_formula_value_has_single_formula(self):
        self.formula_value.append(deepcopy(self.formula_value.find(f"{SP}formula")))
        self.assertIn("SHEET-FORMULA-012", self.codes())


if __name__ == "__main__":
    unittest.main()
