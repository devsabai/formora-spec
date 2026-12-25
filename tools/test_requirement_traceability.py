import json
import unittest
from pathlib import Path

from generate_requirement_traceability import ROOT, build


class RequirementTraceabilityTests(unittest.TestCase):
    def test_published_audit_matches_current_specifications_and_registry(self):
        published = json.loads((ROOT / "validation/rules/requirement-traceability.json").read_text(encoding="utf-8"))
        generated = build()
        self.assertEqual(published, generated)
        self.assertEqual(published["status"], "audit-incomplete")
        self.assertEqual(len(published["requirements"]), 148)
        self.assertEqual(published["duplicateRequirementIds"], [])

    def test_candidate_links_are_explicitly_unverified_and_paths_exist(self):
        published = json.loads((ROOT / "validation/rules/requirement-traceability.json").read_text(encoding="utf-8"))
        registry = json.loads((ROOT / "validation/error-codes/error-codes.json").read_text(encoding="utf-8"))
        registered = {item["code"] for item in registry["codes"]}
        for requirement in published["requirements"]:
            for link in requirement["candidateDiagnosticLinks"]:
                self.assertIn(link["code"], registered)
                self.assertEqual(requirement["mappingStatus"], "candidate-family-match-needs-review")
                for relative in link["ruleSourcePaths"] + link["implementationSourcePaths"] + link["testPaths"]:
                    self.assertTrue((ROOT / relative).is_file(), relative)

    def test_normative_sources_without_stable_ids_are_reported(self):
        published = json.loads((ROOT / "validation/rules/requirement-traceability.json").read_text(encoding="utf-8"))
        self.assertEqual(published["unidentifiedNormativeStatementSources"], [])
        self.assertEqual(
            {item["source"]: item["requirementIdCount"] for item in published["normativeInventory"]},
            {
                "core/1.0.0/specification.md": 75,
                "extensions/document/1.0.0/specification.md": 32,
                "extensions/sheet/1.0.0/specification.md": 11,
                "extensions/spreadsheet/1.0.0/specification.md": 16,
                "validation/reports/validation-report.md": 14,
            },
        )


if __name__ == "__main__":
    unittest.main()
