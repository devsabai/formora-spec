import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from sheet_semantics import validate_sheet_semantics

S = "urn:formora:sheet:1"
C = "urn:formora:core:1"
T1 = "550e8400-e29b-41d4-a716-446655440001"
F1 = "550e8400-e29b-41d4-a716-446655440002"
F2 = "550e8400-e29b-41d4-a716-446655440003"
R1 = "550e8400-e29b-41d4-a716-446655440004"


def make_sheet(fields: str, values: str = "", extra: str = "", default_view: str = "grid") -> ET.Element:
    xml = (
        f'<s:sheet xmlns:s="{S}" xmlns:c="{C}" id="550e8400-e29b-41d4-a716-446655440000" '
        f'format-version="1.0.0" core-version-range="&gt;=1.0.0 &lt;2.0.0" default-view="{default_view}">'
        '<c:metadata><c:title>Test</c:title></c:metadata>'
        '<s:schema><s:table id="' + T1 + '" name="Tasks">' + fields + '</s:table></s:schema>'
        '<s:data><s:table-data table-ref="' + T1 + '"><s:record id="' + R1 + '">' + values + '</s:record></s:table-data></s:data>'
        '<s:views><s:view id="550e8400-e29b-41d4-a716-446655440005" type="grid" table-ref="' + T1 + '"/></s:views>'
        + extra + '</s:sheet>'
    )
    return ET.fromstring(xml)


class SheetSemanticTests(unittest.TestCase):
    def codes(self, root):
        return {code for code, _ in validate_sheet_semantics(root)}

    def test_published_basic_sheet_is_semantically_valid(self):
        path = Path(__file__).parents[1] / "extensions/sheet/1.0.0/examples/basic.fsheet"
        self.assertEqual(validate_sheet_semantics(ET.parse(path).getroot()), [])

    def test_unicode_casefolded_field_name_collision(self):
        fields = f'<s:field id="{F1}" name="Straße" type="text"/><s:field id="{F2}" name="STRASSE" type="text"/>'
        self.assertIn("SHEET-SCHEMA-006", self.codes(make_sheet(fields)))

    def test_invalid_typed_decimal_is_reported(self):
        fields = f'<s:field id="{F1}" name="Amount" type="decimal"/>'
        values = f'<s:value field-ref="{F1}">01.20</s:value>'
        self.assertIn("SHEET-DATA-007", self.codes(make_sheet(fields, values)))

    def test_required_field_cannot_be_absent(self):
        fields = f'<s:field id="{F1}" name="Name" type="text" required="true"/>'
        self.assertIn("SHEET-DATA-008", self.codes(make_sheet(fields)))

    def test_unique_field_rejects_duplicate_nonblank_values(self):
        fields = f'<s:field id="{F1}" name="Code" type="text" unique="true"/>'
        xml = make_sheet(fields)
        data = xml.find(f".//{{{S}}}table-data")
        record = ET.SubElement(data, f"{{{S}}}record", {"id": "550e8400-e29b-41d4-a716-446655440006"})
        ET.SubElement(record, f"{{{S}}}value", {"field-ref": F1}).text = "A"
        ET.SubElement(xml.find(f".//{{{S}}}record"), f"{{{S}}}value", {"field-ref": F1}).text = "A"
        self.assertIn("SHEET-DATA-009", self.codes(xml))

    def test_formula_syntax_and_reference_validation(self):
        fields = (
            f'<s:field id="{F1}" name="A" type="decimal" formula="1+"/>'
            f'<s:field id="{F2}" name="B" type="decimal" formula="[@550e8400-e29b-41d4-a716-446655440099]"/>'
        )
        codes = self.codes(make_sheet(fields))
        self.assertIn("SHEET-FORMULA-001", codes)
        self.assertIn("SHEET-FORMULA-002", codes)

    def test_formula_cycle_is_detected(self):
        fields = (
            f'<s:field id="{F1}" name="A" type="decimal" formula="[@{F2}]"/>'
            f'<s:field id="{F2}" name="B" type="decimal" formula="[@{F1}]"/>'
        )
        self.assertIn("SHEET-FORMULA-005", self.codes(make_sheet(fields)))

    def test_formula_table_reference_is_resolved_by_formula_name(self):
        fields = f'<s:field id="{F1}" name="A" type="decimal" formula="Tasks[{F2}]"/><s:field id="{F2}" name="B" type="decimal"/>'
        self.assertNotIn("SHEET-FORMULA-003", self.codes(make_sheet(fields)))

    def test_reference_field_must_resolve_target_record(self):
        fields = f'<s:field id="{F1}" name="Related" type="reference" target-table-ref="{T1}"/>'
        values = f'<s:value field-ref="{F1}" target-record-ref="550e8400-e29b-41d4-a716-446655440099"/>'
        self.assertIn("SHEET-DATA-010", self.codes(make_sheet(fields, values)))

    def test_currency_uniqueness_includes_currency_code(self):
        fields = f'<s:field id="{F1}" name="Amount" type="currency" unique="true"/>'
        root = make_sheet(fields, f'<s:value field-ref="{F1}" currency-code="USD">10.00</s:value>')
        data = root.find(f".//{{{S}}}table-data")
        record = ET.SubElement(data, f"{{{S}}}record", {"id": "550e8400-e29b-41d4-a716-446655440006"})
        ET.SubElement(record, f"{{{S}}}value", {"field-ref": F1, "currency-code": "EUR"}).text = "10.00"
        self.assertNotIn("SHEET-DATA-009", self.codes(root))

    def test_datetime_requires_explicit_rfc3339_offset(self):
        fields = f'<s:field id="{F1}" name="When" type="date-time"/>'
        values = f'<s:value field-ref="{F1}">2026-12-24T12:00:00</s:value>'
        self.assertIn("SHEET-DATA-007", self.codes(make_sheet(fields, values)))

    def test_attachment_path_cannot_traverse_project_root(self):
        fields = f'<s:field id="{F1}" name="File" type="attachment-ref"/>'
        values = f'<s:value field-ref="{F1}">assets/../secret.txt</s:value>'
        self.assertIn("SHEET-DATA-007", self.codes(make_sheet(fields, values)))

    def test_named_range_reference_participates_in_cycle_detection(self):
        fields = f'<s:field id="{F1}" name="Total" type="decimal" formula="Totals"/>'
        root = make_sheet(fields)
        references = ET.SubElement(root, f"{{{S}}}references")
        named_range = ET.SubElement(references, f"{{{S}}}named-range", {
            "id": "550e8400-e29b-41d4-a716-446655440007",
            "name": "Totals",
            "formula-name": "Totals",
        })
        ET.SubElement(named_range, f"{{{S}}}member", {"table-ref": T1, "field-ref": F1})
        self.assertIn("SHEET-FORMULA-005", self.codes(root))

    def test_unresolved_named_range_is_reported(self):
        fields = f'<s:field id="{F1}" name="Total" type="decimal" formula="MissingRange"/>'
        self.assertIn("SHEET-FORMULA-004", self.codes(make_sheet(fields)))

    def test_default_view_must_exist(self):
        fields = f'<s:field id="{F1}" name="Name" type="text"/>'
        self.assertIn("SHEET-VIEW-005", self.codes(make_sheet(fields, default_view="kanban")))

    def test_missing_table_data_is_reported(self):
        fields = f'<s:field id="{F1}" name="Name" type="text"/>'
        root = make_sheet(fields)
        root.find(f".//{{{S}}}data").clear()
        self.assertIn("SHEET-DATA-001", self.codes(root))


    def test_published_sheet_semantic_vectors(self):
        repository = Path(__file__).parents[1]
        vectors = __import__("json").loads(
            (repository / "conformance/sheet/semantic-vectors.json").read_text(encoding="utf-8")
        )
        for case in vectors["cases"]:
            with self.subTest(case=case["id"]):
                root = ET.parse(repository / "conformance" / case["fixture"]).getroot()
                diagnostics = validate_sheet_semantics(root)
                self.assertEqual(not diagnostics, case["expected"] == "valid")
                if case.get("diagnostic"):
                    self.assertIn(case["diagnostic"], {code for code, _ in diagnostics})


    def test_calculated_field_rejects_persisted_record_values(self):
        fields = f'<s:field id="{F1}" name="Computed" type="decimal" formula="1+2"/>'
        values = f'<s:value field-ref="{F1}">3</s:value>'
        self.assertIn("SHEET-FORMULA-006", self.codes(make_sheet(fields, values)))

    def test_calculated_field_without_persisted_value_is_valid(self):
        fields = f'<s:field id="{F1}" name="Computed" type="decimal" formula="1+2"/>'
        self.assertNotIn("SHEET-FORMULA-006", self.codes(make_sheet(fields)))


if __name__ == "__main__":
    unittest.main()
