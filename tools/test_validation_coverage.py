import copy
import json
import unittest
from pathlib import Path

from validation_contract import validate_coverage_matrix
from generate_assertion_inventory import build_inventory

ROOT = Path(__file__).parents[1]
MATRIX = json.loads((ROOT / "validation/rules/coverage.json").read_text(encoding="utf-8"))
REGISTRY = json.loads((ROOT / "validation/error-codes/error-codes.json").read_text(encoding="utf-8"))


class ValidationCoverageTests(unittest.TestCase):
    def test_published_coverage_matrix_is_complete_and_current(self):
        self.assertEqual(validate_coverage_matrix(MATRIX, REGISTRY, ROOT), [])

    def test_schematron_assertion_inventory_is_current(self):
        published = json.loads((ROOT / "validation/rules/assertion-inventory.json").read_text(encoding="utf-8"))
        self.assertEqual(published, build_inventory())
        self.assertEqual(published["coverageSummary"]["unregistered"], 0)

    def test_matrix_must_include_every_registered_code(self):
        matrix = copy.deepcopy(MATRIX)
        matrix["diagnosticCodes"].pop()
        self.assertTrue(validate_coverage_matrix(matrix, REGISTRY, ROOT))

    def test_coverage_paths_must_exist(self):
        matrix = copy.deepcopy(MATRIX)
        matrix["diagnosticCodes"][0]["sourcePaths"] = ["missing/not-real.py"]
        self.assertTrue(validate_coverage_matrix(matrix, REGISTRY, ROOT))

    def test_coverage_status_must_match_actual_implementation_and_tests(self):
        matrix = copy.deepcopy(MATRIX)
        covered = next(item for item in matrix["diagnosticCodes"] if item["coverageStatus"] == "covered")
        covered["coverageStatus"] = "pending"
        self.assertTrue(validate_coverage_matrix(matrix, REGISTRY, ROOT))


if __name__ == "__main__":
    unittest.main()
