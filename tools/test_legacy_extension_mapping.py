"""Legacy and canonical Formora file suffixes must match their XML roots."""
from pathlib import Path
import unittest
from lxml import etree
from validate_repo import extension_root_matches

ROOT = Path(__file__).resolve().parents[1]


class LegacyExtensionMappingTests(unittest.TestCase):
    def root(self, relative):
        return etree.parse(str(ROOT / relative)).getroot()

    def test_legacy_and_canonical_document_suffixes_share_document_root(self):
        document = self.root("conformance/legacy/basic.fdoc")
        self.assertTrue(extension_root_matches(Path("example.fdoc"), document))
        self.assertTrue(extension_root_matches(Path("example.fdocument"), document))

    def test_legacy_sheet_root_is_not_a_spreadsheet_root(self):
        legacy_sheet = self.root("conformance/legacy/basic.fsheet")
        spreadsheet = self.root("conformance/spreadsheet/valid-basic.fspreadsheet")
        self.assertTrue(extension_root_matches(Path("legacy.fsheet"), legacy_sheet))
        self.assertFalse(extension_root_matches(Path("renamed.fspreadsheet"), legacy_sheet))
        self.assertTrue(extension_root_matches(Path("new.fspreadsheet"), spreadsheet))
        self.assertFalse(extension_root_matches(Path("renamed.fsheet"), spreadsheet))

    def test_document_root_is_rejected_under_spreadsheet_suffix(self):
        document = self.root("conformance/legacy/basic.fdoc")
        self.assertFalse(extension_root_matches(Path("wrong.fspreadsheet"), document))


if __name__ == "__main__":
    unittest.main()
