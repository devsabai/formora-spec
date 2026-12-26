import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from validate_repo import ROOT, extension_root_matches, parse


class XmlProfileTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory(dir=ROOT / "tools")
        self.path = Path(self.temp_dir.name) / "profile.xml"

    def tearDown(self):
        self.temp_dir.cleanup()

    def write(self, content: bytes):
        self.path.write_bytes(content)
        return self.path

    def assert_parse_fails(self, content: bytes):
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit):
            parse(self.write(content))

    def test_accepts_xml_10_utf8_declaration(self):
        tree = parse(self.write(
            b'<?xml version="1.0" encoding="UTF-8"?>'
            b'<document xmlns="urn:formora:document:1"/>'
        ))
        self.assertEqual(tree.getroot().tag, "{urn:formora:document:1}document")

    def test_rejects_missing_or_noncanonical_xml_declaration(self):
        for content in (
            b'<document xmlns="urn:formora:document:1"/>',
            b'<?xml version="1.1" encoding="UTF-8"?><document/>',
            b'<?xml version="1.0" encoding="ISO-8859-1"?><document/>',
        ):
            with self.subTest(content=content):
                self.assert_parse_fails(content)

    def test_rejects_non_utf8_bytes(self):
        content = b'<?xml version="1.0" encoding="UTF-8"?><document>\xff</document>'
        self.assert_parse_fails(content)

    def test_xml_parser_rejects_multiple_document_elements(self):
        content = (
            b'<?xml version="1.0" encoding="UTF-8"?>'
            b'<document xmlns="urn:formora:document:1"/>'
            b'<document xmlns="urn:formora:document:1"/>'
        )
        self.assert_parse_fails(content)

    def test_extension_root_uses_expanded_name_not_prefix_spelling(self):
        tree = parse(self.write(
            b'<?xml version="1.0" encoding="UTF-8"?>'
            b'<d:document xmlns:d="urn:formora:document:1"/>'
        ))
        self.assertTrue(extension_root_matches(Path("sample.fdocument"), tree.getroot()))
        self.assertFalse(extension_root_matches(Path("sample.fspreadsheet"), tree.getroot()))


if __name__ == "__main__":
    unittest.main()
