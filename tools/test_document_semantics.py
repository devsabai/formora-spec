import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from document_semantics import validate_document_semantics

D = "urn:formora:document:1"


def document(body: str) -> ET.Element:
    return ET.fromstring(
        f'<doc:document xmlns:doc="{D}" id="00000000-0000-4000-8000-000000000001" format-version="1.0.0" core-version-range=">=1.0.0 &lt;2.0.0">'
        f'<doc:sections><doc:section><doc:body>{body}</doc:body></doc:section></doc:sections></doc:document>'
    )


class DocumentSemanticTests(unittest.TestCase):
    def codes(self, root):
        return {code for code, _ in validate_document_semantics(root)}

    def test_legacy_assets_prefix_is_rejected(self):
        root = document('<doc:image asset="assets/legacy.png"/>')
        self.assertIn("DOC-ASSET-001", self.codes(root))

    def test_rectangular_table_grid_is_valid(self):
        root = document(
            '<doc:table><doc:columns><doc:column index="1" width-mm="20"/>'
            '<doc:column index="2" width-mm="20"/></doc:columns>'
            '<doc:row kind="header"><doc:cell/><doc:cell/></doc:row>'
            '<doc:row kind="body"><doc:cell/><doc:cell/></doc:row></doc:table>'
        )
        self.assertNotIn("DOC-TABLE-010", self.codes(root))

    def test_invalid_column_index_is_reported_without_raising(self):
        root = document("<doc:table><doc:columns><doc:column index='x' width-mm='20'/></doc:columns><doc:row kind='body'><doc:cell/></doc:row></doc:table>")
        self.assertIn("DOC-TABLE-008", self.codes(root))

    def test_row_span_reserves_grid_slot(self):
        root = document(
            '<doc:table><doc:columns><doc:column index="1" width-mm="20"/>'
            '<doc:column index="2" width-mm="20"/></doc:columns>'
            '<doc:row kind="header"><doc:cell row-span="2"/><doc:cell/></doc:row>'
            '<doc:row kind="body"><doc:cell/></doc:row></doc:table>'
        )
        self.assertIn("DOC-TABLE-011", self.codes(root))

    def test_overlapping_cell_spans_are_rejected(self):
        root = document(
            '<doc:table><doc:columns><doc:column index="1" width-mm="20"/>'
            '<doc:column index="2" width-mm="20"/></doc:columns>'
            '<doc:row kind="body"><doc:cell row-span="2"/></doc:row>'
            '<doc:row kind="body"><doc:cell/><doc:cell/></doc:row></doc:table>'
        )
        self.assertIn("DOC-TABLE-010", self.codes(root))

    def test_style_inheritance_cycle_is_rejected(self):
        root = document(
            '<doc:paragraph style-ref="00000000-0000-4000-8000-000000000010">x</doc:paragraph>'
        )
        styles = ET.fromstring(
            '<doc:styles xmlns:doc="urn:formora:document:1">'
            '<doc:style id="00000000-0000-4000-8000-000000000010" name="A" kind="paragraph" based-on="00000000-0000-4000-8000-000000000011"><doc:format alignment="left"/></doc:style>'
            '<doc:style id="00000000-0000-4000-8000-000000000011" name="B" kind="paragraph" based-on="00000000-0000-4000-8000-000000000010"><doc:format alignment="right"/></doc:style>'
            '</doc:styles>'
        )
        root.insert(0, styles)
        self.assertIn("DOC-STYLE-007", self.codes(root))

    def test_project_images_asset_path_is_valid(self):
        root = document('<doc:image asset="images/diagram.png" alt="Diagram"/>')
        self.assertNotIn("DOC-ASSET-001", self.codes(root))

    def test_unsafe_project_asset_path_variants_are_rejected(self):
        for asset in (
            "images//diagram.png", "images/./diagram.png", "images/../outside.png",
            "/images/diagram.png", "images/C:/diagram.png", "images/diagram.png?download=1",
            "images/diagram.png#fragment", "images\\diagram.png",
        ):
            with self.subTest(asset=asset):
                root = document(f'<doc:image asset="{asset}" alt="Diagram"/>')
                self.assertIn("DOC-ASSET-001", self.codes(root))

    def test_unsafe_asset_path_and_missing_alt_are_rejected(self):
        root = document('<doc:image asset="images/../outside.png"/>')
        codes = self.codes(root)
        self.assertIn("DOC-ASSET-001", codes)
        self.assertIn("DOC-ASSET-002", codes)

    def test_standard_paper_dimensions_are_checked(self):
        root = document('<doc:properties><doc:page-setup><doc:page-size preset="A4" width-mm="300" height-mm="400"/></doc:page-setup></doc:properties>')
        self.assertIn("DOC-PAGE-011", self.codes(root))

    def test_section_break_must_be_last(self):
        root = document('<doc:section-break/><doc:paragraph>after</doc:paragraph>')
        self.assertIn("DOC-SEC-006", self.codes(root))

    def test_section_break_requires_a_following_section(self):
        root = document('<doc:section-break/>')
        self.assertIn("DOC-SEC-007", self.codes(root))

    def test_effective_page_area_must_remain_positive(self):
        root = document('<doc:paragraph>body</doc:paragraph>')
        properties = ET.fromstring(
            '<doc:properties xmlns:doc="urn:formora:document:1"><doc:page-setup>'
            '<doc:page-size preset="A4"/><doc:margins top-mm="200" bottom-mm="100"/>'
            '</doc:page-setup></doc:properties>'
        )
        root.insert(0, properties)
        self.assertIn("DOC-PAGE-012", self.codes(root))

    def test_column_layout_must_fit_effective_page_width(self):
        root = document('<doc:paragraph>body</doc:paragraph>')
        properties = ET.fromstring(
            '<doc:properties xmlns:doc="urn:formora:document:1"><doc:page-setup>'
            '<doc:page-size preset="A4"/><doc:margins left-mm="20" right-mm="20"/>'
            '<doc:column-layout count="12" spacing-mm="30"/>'
            '</doc:page-setup></doc:properties>'
        )
        root.insert(0, properties)
        self.assertIn("DOC-PAGE-013", self.codes(root))

    def test_footnote_cannot_contain_text_box(self):
        root = document('<doc:paragraph>body</doc:paragraph>')
        section = root.find(f".//{{{D}}}section")
        footnotes = ET.SubElement(section, f"{{{D}}}footnotes")
        footnote = ET.SubElement(footnotes, f"{{{D}}}footnote", {"id": "00000000-0000-4000-8000-000000000090"})
        ET.SubElement(footnote, f"{{{D}}}text-box")
        self.assertIn("DOC-FOOTNOTE-003", self.codes(root))

    def test_foreign_extension_elements_are_not_validated_as_document_vocabulary(self):
        root = document('<doc:extension-content><ext:table xmlns:ext="urn:vendor:extension"/></doc:extension-content>')
        self.assertNotIn("DOC-TABLE-001", self.codes(root))

    def test_published_document_semantic_vectors(self):
        repository = Path(__file__).parents[1]
        vectors = json.loads((repository / "conformance/document/semantic-vectors.json").read_text(encoding="utf-8"))
        for case in vectors["cases"]:
            with self.subTest(case=case["id"]):
                root = ET.parse(repository / "conformance" / case["fixture"]).getroot()
                diagnostics = validate_document_semantics(root)
                self.assertEqual(not diagnostics, case["expected"] == "valid")
                if case.get("diagnostic"):
                    self.assertIn(case["diagnostic"], {code for code, _ in diagnostics})


    def test_list_continuation_cannot_restart_or_set_start_value(self):
        root = document('<doc:list continue-from="00000000-0000-4000-8000-000000000090" start-at="1"/>')
        self.assertIn("DOC-NUM-007", self.codes(root))

    def test_nested_list_depth_uses_the_matching_numbering_level(self):
        root = document('<doc:paragraph>outside</doc:paragraph>')
        numbering = ET.SubElement(root, f"{{{D}}}numbering")
        definition = ET.SubElement(numbering, f"{{{D}}}definition", {"id": "00000000-0000-4000-8000-000000000030", "name": "Two levels"})
        ET.SubElement(definition, f"{{{D}}}level", {"level": "1", "format": "decimal"})
        ET.SubElement(definition, f"{{{D}}}level", {"level": "2", "format": "lower-alpha"})
        body = root.find(f".//{{{D}}}body")
        outer = ET.SubElement(body, f"{{{D}}}list", {"id": "00000000-0000-4000-8000-000000000031", "definition-ref": "00000000-0000-4000-8000-000000000030"})
        item = ET.SubElement(outer, f"{{{D}}}list-item")
        ET.SubElement(item, f"{{{D}}}paragraph").text = "parent"
        nested = ET.SubElement(item, f"{{{D}}}list", {"id": "00000000-0000-4000-8000-000000000032", "definition-ref": "00000000-0000-4000-8000-000000000030"})
        nested_item = ET.SubElement(nested, f"{{{D}}}list-item")
        ET.SubElement(nested_item, f"{{{D}}}paragraph").text = "child"
        self.assertNotIn("DOC-NUM-009", self.codes(root))

    def test_nested_list_depth_beyond_definition_is_rejected(self):
        root = document('<doc:paragraph>outside</doc:paragraph>')
        numbering = ET.SubElement(root, f"{{{D}}}numbering")
        definition = ET.SubElement(numbering, f"{{{D}}}definition", {"id": "00000000-0000-4000-8000-000000000040", "name": "One level"})
        ET.SubElement(definition, f"{{{D}}}level", {"level": "1", "format": "decimal"})
        body = root.find(f".//{{{D}}}body")
        outer = ET.SubElement(body, f"{{{D}}}list", {"definition-ref": "00000000-0000-4000-8000-000000000040"})
        item = ET.SubElement(outer, f"{{{D}}}list-item")
        nested = ET.SubElement(item, f"{{{D}}}list", {"definition-ref": "00000000-0000-4000-8000-000000000040"})
        ET.SubElement(nested, f"{{{D}}}list-item")
        self.assertIn("DOC-NUM-009", self.codes(root))

    def test_continue_from_requires_same_definition_and_depth(self):
        root = document('<doc:paragraph>outside</doc:paragraph>')
        numbering = ET.SubElement(root, f"{{{D}}}numbering")
        for ident in ("00000000-0000-4000-8000-000000000050", "00000000-0000-4000-8000-000000000051"):
            definition = ET.SubElement(numbering, f"{{{D}}}definition", {"id": ident, "name": ident[-2:]})
            ET.SubElement(definition, f"{{{D}}}level", {"level": "1", "format": "decimal"})
        body = root.find(f".//{{{D}}}body")
        prior = ET.SubElement(body, f"{{{D}}}list", {"id": "00000000-0000-4000-8000-000000000052", "definition-ref": "00000000-0000-4000-8000-000000000050"})
        ET.SubElement(prior, f"{{{D}}}list-item")
        current = ET.SubElement(body, f"{{{D}}}list", {"definition-ref": "00000000-0000-4000-8000-000000000051", "continue-from": "00000000-0000-4000-8000-000000000052"})
        ET.SubElement(current, f"{{{D}}}list-item")
        self.assertIn("DOC-NUM-008", self.codes(root))

    def test_continue_from_same_definition_and_depth_is_valid(self):
        root = document('<doc:paragraph>outside</doc:paragraph>')
        numbering = ET.SubElement(root, f"{{{D}}}numbering")
        definition = ET.SubElement(numbering, f"{{{D}}}definition", {"id": "00000000-0000-4000-8000-000000000053", "name": "Shared"})
        ET.SubElement(definition, f"{{{D}}}level", {"level": "1", "format": "decimal"})
        body = root.find(f".//{{{D}}}body")
        prior = ET.SubElement(body, f"{{{D}}}list", {"id": "00000000-0000-4000-8000-000000000054", "definition-ref": definition.get("id")})
        ET.SubElement(prior, f"{{{D}}}list-item")
        current = ET.SubElement(body, f"{{{D}}}list", {"definition-ref": definition.get("id"), "continue-from": prior.get("id")})
        ET.SubElement(current, f"{{{D}}}list-item")
        self.assertNotIn("DOC-NUM-008", self.codes(root))

    def test_continue_from_depth_mismatch_is_rejected(self):
        root = document('<doc:paragraph>outside</doc:paragraph>')
        numbering = ET.SubElement(root, f"{{{D}}}numbering")
        definition = ET.SubElement(numbering, f"{{{D}}}definition", {"id": "00000000-0000-4000-8000-000000000055", "name": "Shared"})
        ET.SubElement(definition, f"{{{D}}}level", {"level": "1", "format": "decimal"})
        ET.SubElement(definition, f"{{{D}}}level", {"level": "2", "format": "lower-alpha"})
        body = root.find(f".//{{{D}}}body")
        prior = ET.SubElement(body, f"{{{D}}}list", {"id": "00000000-0000-4000-8000-000000000056", "definition-ref": definition.get("id")})
        ET.SubElement(prior, f"{{{D}}}list-item")
        outer = ET.SubElement(body, f"{{{D}}}list", {"definition-ref": definition.get("id")})
        item = ET.SubElement(outer, f"{{{D}}}list-item")
        current = ET.SubElement(item, f"{{{D}}}list", {"definition-ref": definition.get("id"), "continue-from": prior.get("id")})
        ET.SubElement(current, f"{{{D}}}list-item")
        self.assertIn("DOC-NUM-008", self.codes(root))

    def test_style_property_matrix_is_enforced_for_each_kind(self):
        root = document('<doc:paragraph>body</doc:paragraph>')
        styles = ET.SubElement(root, f"{{{D}}}styles")
        cases = (
            ("character", {"alignment": "center"}),
            ("paragraph", {"background": "#ffffff"}),
            ("table", {"font-size-pt": "12"}),
            ("cell", {"line-height": "1.2"}),
        )
        for index, (kind, properties) in enumerate(cases, 60):
            style = ET.SubElement(styles, f"{{{D}}}style", {"id": f"00000000-0000-4000-8000-0000000000{index}", "name": f"Invalid {kind}", "kind": kind})
            ET.SubElement(style, f"{{{D}}}format", properties)
        self.assertIn("DOC-STYLE-008", self.codes(root))

    def test_table_and_cell_style_property_sets_are_supported(self):
        root = document('<doc:paragraph>body</doc:paragraph>')
        styles = ET.SubElement(root, f"{{{D}}}styles")
        table = ET.SubElement(styles, f"{{{D}}}style", {"id": "00000000-0000-4000-8000-000000000070", "name": "Table", "kind": "table"})
        ET.SubElement(table, f"{{{D}}}format", {"background": "#eeeeee", "border-width-mm": "0.2"})
        cell = ET.SubElement(styles, f"{{{D}}}style", {"id": "00000000-0000-4000-8000-000000000071", "name": "Cell", "kind": "cell"})
        ET.SubElement(cell, f"{{{D}}}format", {"font-size-pt": "10", "alignment": "center", "padding-mm": "1"})
        self.assertNotIn("DOC-STYLE-008", self.codes(root))

    def test_unsupported_style_format_property_has_stable_diagnostic(self):
        root = document('<doc:paragraph>body</doc:paragraph>')
        styles = ET.SubElement(root, f"{{{D}}}styles")
        style = ET.SubElement(styles, f"{{{D}}}style", {
            "id": "00000000-0000-4000-8000-000000000099", "name": "Unsupported", "kind": "paragraph"
        })
        ET.SubElement(style, f"{{{D}}}format", {"mystery-property": "value"})
        self.assertIn("DOC-STYLE-008", self.codes(root))


    def test_structured_personal_and_corporate_citation_names_are_valid(self):
        root = document("<doc:p>Text</doc:p>")
        sources = ET.Element(f"{{{D}}}citation-sources")
        source = ET.SubElement(sources, f"{{{D}}}source", {
            "id": "00000000-0000-4000-8000-000000000002", "type": "book"
        })
        author = ET.SubElement(source, f"{{{D}}}author")
        person = ET.SubElement(author, f"{{{D}}}person-name")
        ET.SubElement(person, f"{{{D}}}given").text = "Ada"
        ET.SubElement(person, f"{{{D}}}family").text = "Lovelace"
        editor = ET.SubElement(source, f"{{{D}}}editor")
        ET.SubElement(editor, f"{{{D}}}corporate-name").text = "Analytical Society"
        ET.SubElement(source, f"{{{D}}}title").text = "Notes"
        ET.SubElement(source, f"{{{D}}}issued").text = "1843"
        root.insert(0, sources)
        self.assertNotIn("DOC-CITATION-002", self.codes(root))
        self.assertNotIn("DOC-CITATION-003", self.codes(root))

    def test_empty_and_mixed_structured_citation_names_are_rejected(self):
        root = document("<doc:p>Text</doc:p>")
        sources = ET.Element(f"{{{D}}}citation-sources")
        source = ET.SubElement(sources, f"{{{D}}}source", {
            "id": "00000000-0000-4000-8000-000000000002", "type": "book"
        })
        ET.SubElement(source, f"{{{D}}}author")
        author = ET.SubElement(source, f"{{{D}}}author")
        author.text = "ambiguous literal"
        ET.SubElement(author, f"{{{D}}}corporate-name").text = "Acme"
        ET.SubElement(source, f"{{{D}}}title").text = "Notes"
        root.insert(0, sources)
        self.assertIn("DOC-CITATION-002", self.codes(root))

    def test_partial_citation_dates_are_validated_without_inventing_precision(self):
        root = document("<doc:p>Text</doc:p>")
        sources = ET.Element(f"{{{D}}}citation-sources")
        source = ET.SubElement(sources, f"{{{D}}}source", {
            "id": "00000000-0000-4000-8000-000000000002", "type": "book"
        })
        ET.SubElement(source, f"{{{D}}}title").text = "Notes"
        ET.SubElement(source, f"{{{D}}}issued").text = "1843-02"
        ET.SubElement(source, f"{{{D}}}accessed").text = "1843-02-29"
        root.insert(0, sources)
        self.assertIn("DOC-CITATION-003", self.codes(root))

if __name__ == "__main__":
    unittest.main()
