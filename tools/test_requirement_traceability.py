import json
import unittest
from pathlib import Path

from generate_requirement_traceability import ROOT, build


class RequirementTraceabilityTests(unittest.TestCase):
    def test_published_audit_matches_current_specifications_and_registry(self):
        published = json.loads((ROOT / "validation/rules/requirement-traceability.json").read_text(encoding="utf-8"))
        generated = build()
        self.assertEqual(published, generated)
        self.assertEqual(published["status"], "audit-reviewed")
        self.assertEqual(len(published["requirements"]), 183)
        self.assertEqual(published["duplicateRequirementIds"], [])

    def test_candidate_links_are_explicitly_unverified_and_paths_exist(self):
        published = json.loads((ROOT / "validation/rules/requirement-traceability.json").read_text(encoding="utf-8"))
        registry = json.loads((ROOT / "validation/error-codes/error-codes.json").read_text(encoding="utf-8"))
        registered = {item["code"] for item in registry["codes"]}
        for requirement in published["requirements"]:
            for link in requirement["candidateDiagnosticLinks"]:
                self.assertIn(link["code"], registered)
                self.assertIn(requirement["mappingStatus"], {"candidate-family-match-needs-review", "reviewed-partial", "reviewed-complete", "reviewed-disposition"})
                for relative in link["ruleSourcePaths"] + link["implementationSourcePaths"] + link["testPaths"]:
                    self.assertTrue((ROOT / relative).is_file(), relative)

    def test_reviewed_mappings_match_exact_assertion_and_test_evidence(self):
        published = json.loads((ROOT / "validation/rules/requirement-traceability.json").read_text(encoding="utf-8"))
        reviewed = json.loads((ROOT / "validation/rules/requirement-traceability-reviewed.json").read_text(encoding="utf-8"))
        assertions = json.loads((ROOT / "validation/rules/assertion-inventory.json").read_text(encoding="utf-8"))["assertions"]
        assertions_by_code = {item["code"]: item for item in assertions}
        requirements_by_id = {item["id"]: item for item in published["requirements"]}
        self.assertEqual(published["reviewedMappingCount"], len(reviewed["mappings"]))
        self.assertEqual(len(reviewed["mappings"]), 45)
        mapping_keys = {(item["requirementId"], item["code"]): item for item in reviewed["mappings"]}
        self.assertEqual(mapping_keys[("REQ-CORE-META-003", "CORE-META-003")]["scope"], "partial")
        self.assertEqual(mapping_keys[("REQ-CORE-EXT-005", "CORE-EXT-005-DUP")]["scope"], "partial")
        self.assertEqual(mapping_keys[("REQ-SPREADSHEET-002", "SHEET-SPREADSHEET-003")]["scope"], "partial")
        self.assertEqual(mapping_keys[("REQ-SPREADSHEET-009", "SHEET-SPREADSHEET-011")]["scope"], "partial")
        self.assertEqual(mapping_keys[("REQ-DOC-002", "DOC-ID-001")]["scope"], "partial")
        self.assertEqual(mapping_keys[("REQ-DOC-011", "DOC-STYLE-003")]["scope"], "partial")
        self.assertEqual(mapping_keys[("REQ-DOC-007", "DOC-REF-003")]["scope"], "partial")
        report_mappings = {(item["requirementId"], item["code"]): item for item in reviewed["mappings"]}
        self.assertEqual(report_mappings[("REQ-REPORT-005", "CORE-REPORT-003")]["scope"], "complete")
        self.assertEqual(report_mappings[("REQ-REPORT-002", "CORE-REPORT-010")]["scope"], "partial")
        self.assertEqual(report_mappings[("REQ-REPORT-007", "CORE-REPORT-011")]["scope"], "partial")
        for mapping in reviewed["mappings"]:
            assertion = assertions_by_code[mapping["code"]]
            requirement = requirements_by_id[mapping["requirementId"]]
            self.assertEqual(assertion["requirement"], mapping["requirementFragment"])
            self.assertEqual(assertion["sourcePath"], mapping["ruleSourcePath"])
            self.assertEqual(sorted(assertion["testPaths"]), sorted(mapping["testPaths"]))
            self.assertIn(mapping, requirement["reviewedMappings"])
            self.assertIn(mapping["scope"], {"partial", "complete"})
            self.assertTrue(mapping["reviewNote"].strip())

    def test_reviewed_dispositions_have_existing_evidence_and_explicit_scope(self):
        published = json.loads((ROOT / "validation/rules/requirement-traceability.json").read_text(encoding="utf-8"))
        reviewed = json.loads((ROOT / "validation/rules/requirement-traceability-reviewed.json").read_text(encoding="utf-8"))
        requirements = {item["id"]: item for item in published["requirements"]}
        dispositions = reviewed["dispositions"]
        self.assertEqual(published["reviewedDispositionCount"], len(dispositions))
        self.assertEqual(len(dispositions), 179)
        for disposition in dispositions:
            requirement = requirements[disposition["requirementId"]]
            self.assertIn(disposition, requirement["reviewedDispositions"])
            self.assertTrue(requirement["reviewedDispositions"])
            self.assertIn(requirement["mappingStatus"], {"reviewed-disposition", "reviewed-partial"})
            self.assertIn(disposition["status"], {
                "verified-conformance-check",
                "partial-conformance-check",
                "implementation-pending",
                "not-applicable",
            })
            self.assertTrue(disposition["reviewNote"].strip())
            for relative in disposition["evidencePaths"] + disposition["testPaths"]:
                self.assertTrue((ROOT / relative).is_file(), relative)

        by_id = {item["requirementId"]: item for item in dispositions}
        self.assertEqual(by_id["REQ-CORE-XML-002"]["status"], "partial-conformance-check")
        self.assertEqual(by_id["REQ-CORE-XML-006"]["status"], "implementation-pending")
        self.assertEqual(by_id["REQ-COLLAB-027"]["status"], "partial-conformance-check")
        self.assertIn("external Reader/Writer", by_id["REQ-COLLAB-027"]["reviewNote"])
        self.assertEqual(by_id["REQ-CORE-ROOT-005"]["status"], "implementation-pending")
        self.assertEqual(by_id["REQ-CORE-VERSION-001"]["status"], "verified-conformance-check")
        self.assertEqual(by_id["REQ-CORE-VERSION-002"]["status"], "partial-conformance-check")
        self.assertEqual(by_id["REQ-CORE-VERSION-003"]["status"], "partial-conformance-check")
        self.assertEqual(by_id["REQ-CORE-VERSION-004"]["status"], "verified-conformance-check")
        self.assertEqual(by_id["REQ-CORE-VERSION-005"]["status"], "verified-conformance-check")

    def test_core_root_envelope_mappings_distinguish_presence_from_semantic_validation(self):
        published = json.loads((ROOT / "validation/rules/requirement-traceability.json").read_text(encoding="utf-8"))
        requirements = {item["id"]: item for item in published["requirements"]}
        self.assertEqual(requirements["REQ-CORE-ROOT-001"]["mappingStatus"], "reviewed-partial")
        self.assertEqual(requirements["REQ-CORE-ROOT-002"]["mappingStatus"], "reviewed-partial")
        self.assertEqual(requirements["REQ-CORE-ROOT-003"]["mappingStatus"], "reviewed-partial")
        self.assertEqual(requirements["REQ-CORE-ROOT-004"]["mappingStatus"], "reviewed-complete")
        mappings = {item["requirementId"]: item for item in json.loads((ROOT / "validation/rules/requirement-traceability-reviewed.json").read_text(encoding="utf-8"))["mappings"]}
        self.assertIn("does not validate UUID version 4", mappings["REQ-CORE-ROOT-001"]["reviewNote"])
        self.assertIn("does not validate the complete SemVer", mappings["REQ-CORE-ROOT-002"]["reviewNote"])
        self.assertIn("satisfiability", mappings["REQ-CORE-ROOT-003"]["reviewNote"])

    def test_partial_review_does_not_claim_complete_requirement_coverage(self):
        published = json.loads((ROOT / "validation/rules/requirement-traceability.json").read_text(encoding="utf-8"))
        requirements = {item["id"]: item for item in published["requirements"]}
        self.assertEqual(requirements["REQ-DOC-014"]["mappingStatus"], "reviewed-partial")
        self.assertEqual(requirements["REQ-DOC-025"]["mappingStatus"], "reviewed-partial")
        self.assertEqual(requirements["REQ-SPREADSHEET-004"]["mappingStatus"], "reviewed-complete")

    def test_normative_sources_without_stable_ids_are_reported(self):
        published = json.loads((ROOT / "validation/rules/requirement-traceability.json").read_text(encoding="utf-8"))
        self.assertEqual(published["unidentifiedNormativeStatementSources"], [])
        self.assertEqual(
            {item["source"]: item["requirementIdCount"] for item in published["normativeInventory"]},
            {
                "core/1.0.0/specification.md": 75,
                "extensions/document/1.0.0/specification.md": 32,
                "extensions/spreadsheet/1.0.0/specification.md": 31,
                "extensions/collaboration/1.0.0/specification.md": 31,
                "validation/reports/validation-report.md": 14,
            },
        )


if __name__ == "__main__":
    unittest.main()
