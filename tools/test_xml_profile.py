import contextlib
import io
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

import validate_repo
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

    def test_external_entities_are_not_resolved(self):
        secret = self.path.parent / "external-secret.txt"
        secret.write_text("FORMORA_EXTERNAL_ENTITY_MUST_NOT_APPEAR", encoding="utf-8")
        content = (
            b'<?xml version="1.0" encoding="UTF-8"?>'
            b'<!DOCTYPE document [<!ENTITY xxe SYSTEM "' + secret.as_uri().encode("ascii") + b'">]>'
            b'<document>&xxe;</document>'
        )
        tree = parse(self.write(content))
        self.assertNotIn("FORMORA_EXTERNAL_ENTITY_MUST_NOT_APPEAR", "".join(tree.getroot().itertext()))

    def test_xinclude_is_not_processed_implicitly(self):
        secret = self.path.parent / "xinclude-secret.txt"
        secret.write_text("FORMORA_XINCLUDE_MUST_NOT_APPEAR", encoding="utf-8")
        content = (
            b'<?xml version="1.0" encoding="UTF-8"?>'
            b'<document xmlns:xi="http://www.w3.org/2001/XInclude">'
            b'<xi:include href="' + secret.as_uri().encode("ascii") + b'" parse="text"/>'
            b'</document>'
        )
        tree = parse(self.write(content))
        self.assertEqual(tree.getroot()[0].tag, "{http://www.w3.org/2001/XInclude}include")
        self.assertNotIn("FORMORA_XINCLUDE_MUST_NOT_APPEAR", "".join(tree.getroot().itertext()))

    def test_reference_validator_enforces_input_size_limit(self):
        content = b'<?xml version="1.0" encoding="UTF-8"?><document />'
        with patch.object(validate_repo, "MAX_XML_BYTES", 8):
            self.assert_parse_fails(content)

    def test_reference_validator_enforces_nesting_depth_limit(self):
        content = b'<?xml version="1.0" encoding="UTF-8"?><a><b><c/></b></a>'
        with patch.object(validate_repo, "MAX_XML_DEPTH", 2):
            self.assert_parse_fails(content)

    def test_reference_validator_enforces_node_count_limit(self):
        content = b'<?xml version="1.0" encoding="UTF-8"?><a><b/><c/></a>'
        with patch.object(validate_repo, "MAX_XML_NODES", 2):
            self.assert_parse_fails(content)

    def test_reference_validator_enforces_attribute_count_limit(self):
        content = b'<?xml version="1.0" encoding="UTF-8"?><a x="1" y="2" z="3"/>'
        with patch.object(validate_repo, "MAX_XML_ATTRIBUTES_PER_ELEMENT", 2):
            self.assert_parse_fails(content)


if __name__ == "__main__":
    unittest.main()
