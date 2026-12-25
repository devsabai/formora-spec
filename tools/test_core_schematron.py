"""Negative conformance tests for Core 1.0 Schematron diagnostic IDs."""
from __future__ import annotations

import copy
import unittest
from pathlib import Path

from lxml import etree, isoschematron

ROOT = Path(__file__).parents[1]
CORE = "urn:formora:core:1"
DOC = "urn:formora:document:1"
NS = {"core": CORE, "doc": DOC, "svrl": "http://purl.oclc.org/dsdl/svrl"}
FIXTURE = ROOT / "conformance/core/valid-envelope.xml"
SCHEMATRON = isoschematron.Schematron(
    etree.parse(str(ROOT / "core/1.0.0/schematron/core.sch")),
    store_report=True,
)


def mutate(code: str):
    root = etree.parse(str(FIXTURE)).getroot()
    if code == "CORE-ROOT-001":
        root.attrib.pop("id")
    elif code == "CORE-ROOT-002":
        root.attrib.pop("format-version")
    elif code == "CORE-EXT-001":
        extensions = root.find("core:extensions", NS)
        etree.SubElement(extensions, f"{{{CORE}}}extension", namespace=DOC, **{"version-range": ">=1.0.0 <2.0.0"})
    elif code == "CORE-EXT-005":
        extension = etree.SubElement(root.find("core:extensions", NS), f"{{{CORE}}}extension")
        extension.set("version-range", ">=1.0.0 <2.0.0")
    elif code == "CORE-EXT-005-DUP":
        extensions = root.find("core:extensions", NS)
        for _ in range(2):
            etree.SubElement(extensions, f"{{{CORE}}}extension", namespace="urn:vendor:extension", **{"version-range": ">=1.0.0 <2.0.0"})
    elif code == "CORE-EXT-006":
        etree.SubElement(root.find("core:extensions", NS), f"{{{CORE}}}extension", namespace="vendor", **{"version-range": ">=1.0.0 <2.0.0"})
    elif code == "CORE-META-003":
        metadata = root.find("core:metadata", NS)
        etree.SubElement(metadata, f"{{{CORE}}}created-at").text = "2026-12-25T10:00:00"
    else:
        raise AssertionError(f"No mutation defined for {code}")
    return root


class CoreSchematronDiagnosticTests(unittest.TestCase):
    def test_each_core_assertion_has_a_negative_diagnostic_case(self):
        cases = (
            "CORE-ROOT-001",
            "CORE-ROOT-002",
            "CORE-EXT-001",
            "CORE-EXT-005",
            "CORE-EXT-005-DUP",
            "CORE-EXT-006",
            "CORE-META-003",
        )
        for code in cases:
            with self.subTest(code=code):
                root = mutate(code)
                self.assertFalse(SCHEMATRON.validate(etree.ElementTree(copy.deepcopy(root))))
                report = SCHEMATRON.validation_report
                failed = set(report.xpath("//svrl:failed-assert/@id", namespaces=NS))
                self.assertIn(code, failed)


if __name__ == "__main__":
    unittest.main()
