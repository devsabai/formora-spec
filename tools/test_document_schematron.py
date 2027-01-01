"""Negative conformance tests for Document 1.0 Schematron diagnostic IDs."""
from __future__ import annotations

import copy
import unittest
from pathlib import Path

from lxml import etree, isoschematron

ROOT = Path(__file__).parents[1]
D = "urn:formora:document:1"
C = "urn:formora:core:1"
NS = {"doc": D, "core": C, "svrl": "http://purl.oclc.org/dsdl/svrl"}
FIXTURE = ROOT / "conformance/document/valid-advanced.fdocument"
SCHEMATRON = isoschematron.Schematron(
    etree.parse(str(ROOT / "extensions/document/1.0.0/schematron/document.sch")),
    store_report=True,
)


def mutate(code: str):
    root = etree.parse(str(FIXTURE)).getroot()
    section = root.find("doc:sections/doc:section", NS)
    second_section = root.findall("doc:sections/doc:section", NS)[1]
    body = section.find("doc:body", NS)
    properties = section.find("doc:properties", NS)
    headers = section.find("doc:headers", NS)
    footers = section.find("doc:footers", NS)
    page_rules = properties.find("doc:page-rules", NS)
    styles = root.find("doc:styles", NS)
    numbering = root.find("doc:numbering", NS)
    definition = numbering.find("doc:definition", NS)
    table = body.find("doc:table", NS)
    page_setup = root.find("doc:properties/doc:page-setup", NS)

    if code == "DOC-ROOT-001":
        root.set("format-version", "2.0.0")
    elif code == "DOC-ROOT-003":
        root.append(copy.deepcopy(styles))
    elif code == "DOC-ROOT-004":
        root.remove(root.find("core:metadata", NS))
    elif code == "DOC-ORDER-001":
        root.remove(styles)
        root.append(styles)
    elif code == "DOC-ORDER-002":
        root.remove(numbering)
        root.append(numbering)
    elif code == "DOC-ORDER-003":
        # Move the existing root properties block after sections.
        props = root.find("doc:properties", NS)
        root.remove(props)
        root.append(props)
    elif code == "DOC-ORDER-004":
        citations = root.find("doc:citation-sources", NS)
        root.remove(citations)
        root.append(citations)
    elif code == "DOC-PAGE-001":
        props = etree.SubElement(root, f"{{{D}}}properties")
        etree.SubElement(props, f"{{{D}}}page-rules")
    elif code == "DOC-ID-001":
        body.find("doc:heading", NS).set("id", root.get("id"))
    elif code == "DOC-SEC-001":
        section.remove(body)
    elif code == "DOC-SEC-002":
        section.append(copy.deepcopy(properties))
    elif code == "DOC-SEC-003":
        section.remove(properties)
        section.append(properties)
    elif code == "DOC-SEC-004":
        section.remove(headers)
        section.append(headers)
    elif code == "DOC-SEC-005":
        section.remove(footers)
        section.append(footers)
    elif code == "DOC-SEC-006":
        body.append(etree.Element(f"{{{D}}}paragraph"))
    elif code == "DOC-HEADER-001":
        container = headers
        header = copy.deepcopy(container.find("doc:header", NS))
        container.append(header)
    elif code == "DOC-HEADER-002":
        container = footers
        footer = copy.deepcopy(container.find("doc:footer", NS))
        container.append(footer)
    elif code == "DOC-HEADER-006":
        etree.SubElement(headers.find("doc:header", NS), f"{{{D}}}footnote-ref", **{"target-ref": "00000000-0000-4000-8000-000000000012"})
    elif code == "DOC-HEADER-003":
        linked = second_section.find("doc:headers/doc:header", NS)
        linked.set("link-to-previous", "true")
        etree.SubElement(linked, f"{{{D}}}paragraph").text = "not empty"
    elif code == "DOC-HEADER-004":
        linked = headers.find("doc:header", NS)
        linked.set("link-to-previous", "true")
    elif code == "DOC-HEADER-005":
        linked = second_section.find("doc:headers/doc:header", NS)
        linked.set("variant", "first")
    elif code == "DOC-PAGE-002":
        page_size = page_setup.find("doc:page-size", NS)
        page_size.set("preset", "custom")
        page_size.attrib.pop("width-mm", None)
        page_size.attrib.pop("height-mm", None)
    elif code == "DOC-PAGE-003":
        margins = page_setup.find("doc:margins", NS)
        margins.attrib.clear()
    elif code == "DOC-PAGE-004":
        page_numbering = page_setup.find("doc:page-numbering", NS)
        page_numbering.attrib.pop("start-at", None)
    elif code == "DOC-PAGE-005":
        page_setup.find("doc:page-numbering", NS).set("mode", "continue")
    elif code == "DOC-PAGE-010":
        page_setup.clear()
    elif code == "DOC-PAGE-006":
        page_rules.findall("doc:page-rule", NS)[1].attrib.pop("boundary-ref", None)
    elif code == "DOC-PAGE-007":
        page_rules.findall("doc:page-rule", NS)[1].set("boundary-ref", "missing-break")
    elif code == "DOC-PAGE-008":
        page_rules.append(copy.deepcopy(page_rules.find("doc:page-rule", NS)))
    elif code == "DOC-PAGE-009":
        rule_setup = page_rules.find("doc:page-rule/doc:page-setup", NS)
        rule_setup.clear()
    elif code == "DOC-STYLE-001":
        duplicate = copy.deepcopy(styles.find("doc:style", NS))
        styles.append(duplicate)
    elif code == "DOC-STYLE-002":
        styles.find("doc:style", NS).set("based-on", "missing-style")
    elif code == "DOC-STYLE-003":
        style = styles.find("doc:style", NS)
        style.set("based-on", style.get("id"))
    elif code == "DOC-STYLE-004":
        body.find("doc:paragraph", NS).set("style-ref", "missing-style")
    elif code == "DOC-STYLE-005":
        styles.find("doc:style", NS).set("based-on", "00000000-0000-4000-8000-000000000021")
    elif code == "DOC-STYLE-006":
        body.find("doc:paragraph", NS).set("style-ref", "00000000-0000-4000-8000-000000000021")
    elif code == "DOC-STYLE-008":
        character = styles.find("doc:style[@kind='character']/doc:format", NS)
        character.set("alignment", "center")
    elif code == "DOC-NUM-001":
        body.find("doc:list", NS).set("definition-ref", "missing-definition")
    elif code == "DOC-NUM-002":
        body.find("doc:list", NS).set("continue-from", "missing-list")
    elif code == "DOC-NUM-003":
        level = definition.find("doc:level", NS)
        definition.append(copy.deepcopy(level))
    elif code == "DOC-NUM-004":
        level = definition.find("doc:level", NS)
        level.set("level", "3")
    elif code == "DOC-NUM-005":
        level = numbering.findall("doc:definition/doc:level", NS)[0]
        level.set("format", "custom")
        level.attrib.pop("marker-text", None)
    elif code == "DOC-NUM-006":
        level = definition.find("doc:level", NS)
        level.set("marker-text", "custom")
    elif code == "DOC-NUM-008":
        current = body.find("doc:list", NS)
        prior = etree.Element(f"{{{D}}}list", id="00000000-0000-4000-8000-000000000090", **{"definition-ref": "00000000-0000-4000-8000-000000000031"})
        etree.SubElement(etree.SubElement(prior, f"{{{D}}}list-item"), f"{{{D}}}paragraph").text = "prior"
        body.insert(body.index(current), prior)
        current.set("continue-from", prior.get("id"))
    elif code == "DOC-NUM-009":
        current = body.find("doc:list", NS)
        outer = etree.Element(f"{{{D}}}list", id="00000000-0000-4000-8000-000000000091", **{"definition-ref": current.get("definition-ref")})
        item = etree.SubElement(outer, f"{{{D}}}list-item")
        body.replace(current, outer)
        item.append(current)
    elif code == "DOC-REF-002":
        body.find(".//doc:cross-reference", NS).set("target-ref", "00000000-0000-4000-8000-000000000011")
    elif code == "DOC-REF-003":
        hyperlink = body.find(".//doc:hyperlink", NS)
        hyperlink.set("target-ref", "00000000-0000-4000-8000-000000000004")
    elif code == "DOC-REF-004":
        body.find(".//doc:hyperlink", NS).set("href", "javascript:alert(1)")
    elif code == "DOC-REF-005":
        hyperlink = body.find(".//doc:hyperlink", NS)
        hyperlink.attrib.pop("href", None)
        hyperlink.set("target-ref", "missing-target")
    elif code == "DOC-FOOTNOTE-001":
        body.find(".//doc:footnote-ref", NS).set("target-ref", "missing-footnote")
    elif code == "DOC-CITATION-001":
        body.find(".//doc:citation", NS).set("source-ref", "missing-source")
    elif code == "DOC-IMAGE-001":
        image = body.find("doc:image", NS)
        image.set("anchor", "paragraph")
        image.set("wrap", "inline")
    elif code == "DOC-IMAGE-002":
        body.find("doc:image", NS).set("rotation-deg", "360")
    elif code == "DOC-TEXTBOX-001":
        textbox = body.find("doc:text-box", NS)
        etree.SubElement(textbox, f"{{{D}}}text-box")
    elif code == "DOC-TEXTBOX-002":
        textbox = body.find("doc:text-box", NS)
        textbox.set("min-width-mm", "100")
        textbox.set("max-width-mm", "50")
    elif code == "DOC-TEXTBOX-003":
        textbox = body.find("doc:text-box", NS)
        textbox.set("min-height-mm", "100")
        textbox.set("max-height-mm", "50")
    elif code == "DOC-TABLE-001":
        table.remove(table.find("doc:row[@kind='body']", NS))
    elif code == "DOC-TABLE-002":
        header = table.find("doc:row[@kind='header']", NS)
        table.remove(header)
        table.append(header)
    elif code == "DOC-TABLE-003":
        table.remove(table.find("doc:columns", NS))
    elif code == "DOC-TABLE-004":
        table.find("doc:row", NS).set("kind", "unknown")
    elif code == "DOC-TABLE-005":
        table.find("doc:row[@kind='body']", NS).set("repeat-on-pages", "true")
    elif code == "DOC-TABLE-006":
        table.find("doc:row[@kind='header']/doc:cell", NS).set("row-span", "99")
    elif code == "DOC-TABLE-007":
        table.find("doc:row[@kind='body']/doc:cell", NS).set("column-span", "99")
    elif code == "DOC-TABLE-009":
        columns = table.find("doc:columns", NS)
        columns.append(copy.deepcopy(columns.find("doc:column", NS)))
    elif code == "DOC-FOOTNOTE-002":
        footnote = section.find("doc:footnotes/doc:footnote", NS)
        etree.SubElement(footnote, f"{{{D}}}footnote-ref", **{"target-ref": "00000000-0000-4000-8000-000000000012"})
    elif code == "DOC-GENERATED-001":
        toc = body.find("doc:table-of-contents", NS)
        toc.set("min-level", "5")
        toc.set("max-level", "2")
    elif code == "DOC-GENERATED-002":
        etree.SubElement(body.find("doc:paragraph", NS), f"{{{D}}}page-number")
    elif code == "DOC-EXT-001":
        extension = etree.SubElement(body, f"{{{D}}}extension-content")
        etree.SubElement(extension, "{urn:vendor:foreign}payload")
    else:
        raise AssertionError(f"No mutation defined for {code}")
    return root


class DocumentSchematronDiagnosticTests(unittest.TestCase):
    def test_document_assertions_have_negative_diagnostic_cases(self):
        cases = (
            "DOC-ROOT-001", "DOC-ROOT-003", "DOC-ROOT-004",
            "DOC-ORDER-001", "DOC-ORDER-002", "DOC-ORDER-003", "DOC-ORDER-004",
            "DOC-PAGE-001", "DOC-ID-001",
            "DOC-SEC-001", "DOC-SEC-002", "DOC-SEC-003", "DOC-SEC-004", "DOC-SEC-005", "DOC-SEC-006",
            "DOC-HEADER-001", "DOC-HEADER-002", "DOC-HEADER-003", "DOC-HEADER-004", "DOC-HEADER-005", "DOC-HEADER-006",
            "DOC-PAGE-002", "DOC-PAGE-003", "DOC-PAGE-004", "DOC-PAGE-005", "DOC-PAGE-006", "DOC-PAGE-007", "DOC-PAGE-008", "DOC-PAGE-009", "DOC-PAGE-010",
            "DOC-STYLE-001", "DOC-STYLE-002", "DOC-STYLE-003", "DOC-STYLE-004", "DOC-STYLE-005", "DOC-STYLE-006", "DOC-STYLE-008",
            "DOC-NUM-001", "DOC-NUM-002", "DOC-NUM-003", "DOC-NUM-004", "DOC-NUM-005", "DOC-NUM-006", "DOC-NUM-008", "DOC-NUM-009",
            "DOC-REF-002", "DOC-REF-003", "DOC-REF-004", "DOC-REF-005",
            "DOC-FOOTNOTE-001", "DOC-CITATION-001",
            "DOC-IMAGE-001", "DOC-IMAGE-002",
            "DOC-TEXTBOX-001", "DOC-TEXTBOX-002", "DOC-TEXTBOX-003",
            "DOC-TABLE-001", "DOC-TABLE-002", "DOC-TABLE-003", "DOC-TABLE-004", "DOC-TABLE-005", "DOC-TABLE-006", "DOC-TABLE-007", "DOC-TABLE-009",
            "DOC-FOOTNOTE-002", "DOC-GENERATED-001", "DOC-GENERATED-002", "DOC-EXT-001",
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
