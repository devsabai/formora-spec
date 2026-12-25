import copy
import json
import re
import unittest
import xml.etree.ElementTree as ET

from lxml import etree, isoschematron
from pathlib import Path

from validation_contract import validate_error_registry, validate_report

CORE = "{urn:formora:core:1}"
ROOT = Path(__file__).parents[1]
REGISTRY = json.loads((ROOT / "validation/error-codes/error-codes.json").read_text(encoding="utf-8"))


class ValidationReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report_schema = etree.XMLSchema(etree.parse(str(ROOT / "validation/reports/validation-report.xsd")))
        cls.report_schematron = isoschematron.Schematron(
            etree.parse(str(ROOT / "validation/reports/validation-report.sch")), store_report=True
        )

    def report(self, name):
        return ET.parse(ROOT / "conformance/validation" / name).getroot()

    def codes(self, root):
        return {code for code, _ in validate_report(root, REGISTRY)}

    def test_registry_replacement_must_be_active_and_registered(self):
        registry = copy.deepcopy(REGISTRY)
        deprecated = next(item for item in registry["codes"] if item["status"] == "deprecated")
        deprecated["replacedBy"] = "MISSING-CODE-999"
        self.assertTrue(validate_error_registry(registry))

    def test_core_requirement_identifiers_do_not_collide_with_diagnostic_codes(self):
        specification = (ROOT / "core/1.0.0/specification.md").read_text(encoding="utf-8")
        requirements = set(re.findall(r"\*\*([A-Z][A-Z0-9-]+)\*\*", specification))
        diagnostic_codes = {item["code"] for item in REGISTRY["codes"]}
        self.assertTrue(requirements)
        self.assertTrue(all(code.startswith("REQ-CORE-") for code in requirements))
        self.assertFalse(requirements & diagnostic_codes)

    def test_registry_codes_must_be_unique(self):
        registry = copy.deepcopy(REGISTRY)
        registry["codes"].append(copy.deepcopy(registry["codes"][0]))
        self.assertTrue(validate_error_registry(registry))

    def test_published_report_vectors_pass_all_contract_layers(self):
        vectors = json.loads((ROOT / "conformance/validation/report-vectors.json").read_text(encoding="utf-8"))
        for case in vectors["cases"]:
            with self.subTest(case=case["id"]):
                path = ROOT / "conformance" / case["fixture"]
                tree = etree.parse(str(path))
                self.assertTrue(self.report_schema.validate(tree), str(self.report_schema.error_log))
                self.assertTrue(self.report_schematron.validate(tree))
                root = ET.parse(path).getroot()
                self.assertEqual(root.get("status"), case["expected"])
                self.assertEqual(validate_report(root, REGISTRY), [])

    def test_duplicate_stage_id_is_rejected(self):
        root = self.report("valid-report.xml")
        duplicate = copy.deepcopy(root.find(f"{CORE}stage"))
        root.insert(2, duplicate)
        self.assertIn("CORE-REPORT-001", self.codes(root))

    def test_issue_must_reference_declared_stage(self):
        root = self.report("invalid-report.xml")
        root.find(f"{CORE}issue").set("stage", "preservation")
        self.assertIn("CORE-REPORT-002", self.codes(root))

    def test_summary_counts_must_match(self):
        root = self.report("invalid-report.xml")
        root.find(f"{CORE}summary").set("error-count", "0")
        self.assertIn("CORE-REPORT-003", self.codes(root))

    def test_issue_code_severity_must_match_registry(self):
        root = self.report("invalid-report.xml")
        root.find(f"{CORE}issue").set("severity", "warning")
        self.assertIn("CORE-REPORT-008", self.codes(root))

    def test_historical_report_may_use_deprecated_code(self):
        root = self.report("invalid-report.xml")
        issue = root.find(f"{CORE}issue")
        issue.set("code", "CORE-DEP-003")
        issue.set("stage", "extension-dependencies")
        issue.find(f"{CORE}message").text = "Historical diagnostic code."
        root.find(f"{CORE}summary").set("error-count", "1")
        self.assertEqual(validate_report(root, REGISTRY), [])

    def test_unknown_issue_code_is_rejected(self):
        root = self.report("invalid-report.xml")
        root.find(f"{CORE}issue").set("code", "UNKNOWN-CODE-001")
        self.assertIn("CORE-REPORT-008", self.codes(root))

    def test_profile_requires_all_stages(self):
        root = self.report("valid-report.xml")
        root.remove(root.find(f"{CORE}stage[@id='semantic']"))
        self.assertIn("CORE-REPORT-007", self.codes(root))

    def test_valid_status_cannot_hide_error(self):
        root = self.report("invalid-report.xml")
        root.set("status", "valid")
        self.assertIn("CORE-REPORT-005", self.codes(root))

    def test_invalid_status_requires_error(self):
        root = self.report("valid-report.xml")
        root.set("status", "invalid")
        self.assertIn("CORE-REPORT-004", self.codes(root))

    def test_indeterminate_status_requires_incomplete_stage(self):
        root = self.report("valid-report.xml")
        root.set("status", "indeterminate")
        self.assertIn("CORE-REPORT-006", self.codes(root))

    def test_stage_order_is_normative(self):
        root = self.report("valid-report.xml")
        stages = root.findall(f"{CORE}stage")
        first = stages[0]
        second = stages[1]
        root.remove(first)
        root.remove(second)
        root.insert(1, first)
        root.insert(1, second)
        self.assertIn("CORE-REPORT-009", self.codes(root))

    def test_warning_and_info_issues_do_not_block_valid_status(self):
        root = self.report("valid-report.xml")
        optional = ET.SubElement(root, f"{CORE}stage", {"id": "preservation", "status": "skipped", "required": "false"})
        warning = ET.SubElement(root, f"{CORE}issue", {
            "code": "CORE-DEP-011", "severity": "warning", "stage": "extension-dependencies"
        })
        ET.SubElement(warning, f"{CORE}message").text = "Optional extension is unavailable."
        info = ET.SubElement(root, f"{CORE}issue", {
            "code": "CORE-VAL-002", "severity": "info", "stage": "preservation"
        })
        ET.SubElement(info, f"{CORE}message").text = "Preservation stage is not required by the read profile."
        root.find(f"{CORE}summary").set("warning-count", "1")
        root.find(f"{CORE}summary").set("info-count", "1")
        self.assertEqual(validate_report(root, REGISTRY), [])

    def test_skipped_optional_stage_requires_info_issue(self):
        root = self.report("valid-report.xml")
        ET.SubElement(root, f"{CORE}stage", {"id": "preservation", "status": "skipped", "required": "false"})
        self.assertIn("CORE-REPORT-011", self.codes(root))

    def test_generated_at_requires_explicit_timezone(self):
        root = self.report("valid-report.xml")
        root.set("generated-at", "2026-12-24T10:00:00")
        self.assertIn("CORE-REPORT-010", self.codes(root))

    def test_registry_deprecation_replacements_resolve(self):
        self.assertEqual(validate_error_registry(REGISTRY), [])


    def test_duplicate_registry_code_has_stable_core_validation_diagnostic(self):
        registry = copy.deepcopy(REGISTRY)
        registry["codes"].append(copy.deepcopy(registry["codes"][0]))
        diagnostics = validate_error_registry(registry)
        self.assertIn("CORE-VAL-001", {code for code, _ in diagnostics})


if __name__ == "__main__":
    unittest.main()
