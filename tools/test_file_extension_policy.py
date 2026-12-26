"""Only the current Formora file extensions are recognized."""
from pathlib import Path
import unittest

from validate_repo import EXTENSION_ROOTS, is_supported_format_extension


class FileExtensionPolicyTests(unittest.TestCase):
    def test_only_current_extensions_are_registered(self):
        self.assertEqual(
            set(EXTENSION_ROOTS),
            {".fdocument", ".fspreadsheet"},
        )

    def test_current_extensions_are_supported(self):
        self.assertTrue(is_supported_format_extension(Path("plan.fdocument")))
        self.assertTrue(is_supported_format_extension(Path("budget.fspreadsheet")))

    def test_previous_extensions_are_unsupported(self):
        self.assertFalse(is_supported_format_extension(Path("plan.fdoc")))
        self.assertFalse(is_supported_format_extension(Path("budget.fsheet")))

    def test_generic_xml_is_not_a_formora_content_extension(self):
        self.assertFalse(is_supported_format_extension(Path("payload.xml")))


if __name__ == "__main__":
    unittest.main()
