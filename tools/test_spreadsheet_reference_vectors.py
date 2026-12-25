"""Check the normative operation vectors for cross-Sheet reference behavior."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SpreadsheetReferenceVectorTests(unittest.TestCase):
    def test_deletion_and_display_field_vectors_are_complete(self):
        path = ROOT / "conformance/spreadsheet/reference-deletion-vectors.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        cases = {case["id"]: case for case in data["cases"]}
        self.assertEqual(data["status"], "normative-operation-vectors-runtime-tests-pending")
        self.assertEqual(set(cases), {
            "restrict-reference-blocks-delete",
            "clear-reference-clears-and-deletes",
            "restrict-wins-over-clear",
            "display-value-rename-keeps-reference",
            "display-field-delete-is-blocked",
        })
        self.assertTrue(cases["restrict-reference-blocks-delete"]["atomic"])
        self.assertTrue(cases["clear-reference-clears-and-deletes"]["atomic"])
        self.assertTrue(cases["restrict-wins-over-clear"]["partialClearForbidden"])


if __name__ == "__main__":
    unittest.main()
