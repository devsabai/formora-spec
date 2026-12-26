import json
import unittest
import xml.etree.ElementTree as ET

from lxml import etree, isoschematron
from datetime import datetime, timezone
from pathlib import Path

from validation_contract import PROFILE_REQUIRED, validate_report
from validation_report import ValidationReportBuilder

ROOT = Path(__file__).parents[1]
REGISTRY = json.loads((ROOT / "validation/error-codes/error-codes.json").read_text(encoding="utf-8"))
CORE = "{urn:formora:core:1}"


class ValidationReportBuilderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report_schema = etree.XMLSchema(etree.parse(str(ROOT / "validation/reports/validation-report.xsd")))
        cls.report_schematron = isoschematron.Schematron(
            etree.parse(str(ROOT / "validation/reports/validation-report.sch")), store_report=True
        )

    def assert_all_report_contract_layers(self, root):
        tree = etree.fromstring(ET.tostring(root))
        self.assertTrue(self.report_schema.validate(tree), str(self.report_schema.error_log))
        self.assertTrue(self.report_schematron.validate(tree))
        self.assertEqual(validate_report(root, REGISTRY), [])

    def builder(self, profile="read"):
        return ValidationReportBuilder(
            REGISTRY,
            profile=profile,
            document_ref="550e8400-e29b-41d4-a716-446655440000",
            generated_at=datetime(2026, 12, 24, 10, 0, tzinfo=timezone.utc),
        )

    def add_read_stages(self, builder):
        for stage in PROFILE_REQUIRED["read"]:
            builder.add_stage(stage, "passed", duration_ms=1)

    def test_builder_emits_valid_read_report(self):
        builder = self.builder()
        self.add_read_stages(builder)
        root = builder.build()
        self.assertEqual(root.get("status"), "valid")
        self.assert_all_report_contract_layers(root)

    def test_builder_emits_invalid_report_for_error_issue(self):
        builder = self.builder()
        self.add_read_stages(builder)
        builder.add_issue("SHEET-SPREADSHEET-028", "semantic", "Typed value is invalid.")
        root = builder.build()
        self.assertEqual(root.get("status"), "invalid")
        self.assert_all_report_contract_layers(root)

    def test_builder_emits_indeterminate_report_when_required_stage_did_not_run(self):
        builder = self.builder("write")
        builder.add_stage("secure-parse", "passed")
        root = builder.build()
        self.assertEqual(root.get("status"), "indeterminate")
        self.assert_all_report_contract_layers(root)
        self.assertEqual(len(root.findall(f"{CORE}stage")), len(PROFILE_REQUIRED["write"]))

    def test_builder_records_optional_skips_as_info(self):
        builder = self.builder()
        self.add_read_stages(builder)
        builder.add_stage("preservation", "skipped", required=False)
        root = builder.build()
        self.assertEqual(root.get("status"), "valid")
        self.assertEqual(root.find(f"{CORE}summary").get("info-count"), "1")
        self.assert_all_report_contract_layers(root)

    def test_builder_rejects_severity_mismatch_and_deprecated_codes(self):
        builder = self.builder()
        with self.assertRaises(ValueError):
            builder.add_issue("SHEET-SPREADSHEET-028", "semantic", "bad", severity="warning")
        with self.assertRaises(ValueError):
            builder.add_issue("CORE-DEP-003", "extension-dependencies", "old code")

    def test_builder_requires_timezone_aware_timestamp(self):
        with self.assertRaises(ValueError):
            ValidationReportBuilder(REGISTRY, generated_at=datetime(2026, 12, 24, 10, 0))


if __name__ == "__main__":
    unittest.main()
