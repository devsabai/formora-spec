# Formora Document Extension 1.0.0

- Status: Draft — complete content-model candidate; pending conformance and independent review
- Extension version: 1.0.0
- Namespace: urn:formora:document:1
- File extension: `.fdocument`
- Required dependency: Core >=1.0.0 <2.0.0
- Source baseline: application repository Document Format 1.0 design specification and ADR-011/ADR-023

## 1. Purpose and scope

The Document Extension defines a portable, flow-based rich-document data model. A `.fdocument` file is one XML document with exactly one Document root. XML is the canonical source of truth; pagination, line wrapping, generated page numbers, and generated navigation output are derived results.

Document 1.0 includes sections, page setup/layout, headers/footers, paragraphs/headings, inline formatting, lists/numbering, quotes, images, text boxes, tables, bookmarks/references/hyperlinks, footnotes, citations/bibliography, table of contents, index, styles, and explicit page/section breaks. Nested Text Boxes, Endnotes, collaboration annotations, comments, suggestions, macros, arbitrary code, and live external entities are excluded.

## 2. Envelope and root content order

The root expanded name is {urn:formora:document:1}document. Required unqualified attributes:
- id: UUID v4 identifying the logical Document; preserved for the Document lifetime.
- format-version: SemVer; this release is 1.0.0.
- core-version-range: Core Version Range; this release requires >=1.0.0 <2.0.0.

The root declares the Core namespace and contains these children in this exact order:
1. Exactly one core:metadata.
2. Zero or one core:extensions.
3. Zero or one doc:properties (Document default page setup).
4. Zero or one doc:styles.
5. Zero or one doc:numbering.
6. Zero or one doc:citation-sources.
7. Exactly one doc:sections containing one or more doc:section elements.

**REQ-DOC-001** A present styles or numbering container may be empty. A present citation-sources container MUST contain at least one source. The Core metadata vocabulary is defined by Core, not duplicated in this extension.

## 3. Identity and referenceability

**REQ-DOC-002** The root Document id is mandatory. Element IDs are on-demand: an eligible element receives an id when it first becomes a reference target. Existing IDs MUST be preserved when content is edited or moved. Copying a logical object creates new IDs for the copied object and copied addressable descendants; it MUST NOT duplicate source IDs. IDs are opaque UUID v4 values and MUST be unique within the Document.

| Target | ID rule | Supported reference |
|---|---|---|
| Section | Optional; required when referenced | Generic reference, cross-reference |
| Paragraph, heading | Optional; required when referenced | Generic reference; heading also cross-reference |
| List and list-item | Optional; required when referenced | Generic reference; list-item also cross-reference |
| Image, text-box, table | Optional; required when referenced | Generic reference; image/table also cross-reference |
| Bookmark | Required | Generic reference, cross-reference, hyperlink |
| Page-break | Optional; required when used by a page-rule | Generic reference, internal hyperlink, page-rule |
| Footnote | Required | footnote-ref only |
| Custom style, numbering definition, citation source | Required | Their typed style/definition/source reference only |
| Table row and cell | Not addressable in 1.0 | No direct reference |

**REQ-DOC-003** A generic reference and internal hyperlink target an addressable content element. A cross-reference may target only a Section, Heading, List Item, Image, Table, or Bookmark. A footnote-ref targets a Footnote in the same Section. A citation targets a citation source. A style-ref targets a built-in or custom style; definition-ref targets a numbering definition; continue-from targets an earlier List instance. References MUST NOT use page numbers, display positions, or text labels as identity.

**REQ-DOC-004** Deleting a referenced target MUST NOT silently delete or retarget its references. The unresolved reference remains detectable and is a validation error until explicitly repaired.

## 4. Structural content model

| Parent | Child | Cardinality and order | Content |
|---|---|---|---|
| document | core:metadata | 1, first | Core metadata |
| document | core:extensions | 0..1, second | Core extension manifest |
| document | properties | 0..1 | Document default page setup |
| document | styles | 0..1 | Custom style definitions |
| document | numbering | 0..1 | List numbering definitions |
| document | citation-sources | 0..1 | Structured citation sources |
| document | sections | 1, last | One or more Sections |
| sections | section | 1..n | Section content |
| section | properties | 0..1, first | Section page overrides and page rules |
| section | headers | 0..1 | Header variants |
| section | footers | 0..1 | Footer variants |
| section | body | 1 | Ordered block content |
| section | footnotes | 0..1, last | Section footnotes |
| body | block element | 0..n | Supported block vocabulary |
| paragraph/heading | format | 0..1, first | Direct formatting |
| paragraph/heading | inline content | 0..n | Text and inline elements |
| list | list-item | 1..n | List items |
| list-item/quote/cell/text-box/footnote | block element | Per type | Nested supported blocks |
| table | caption, table-properties, columns, row | Optional singletons then 1..n rows | Table structure |
| row | cell | 1..n | Grid cells |
| cell | format, block element | Optional format then 0..n blocks | Cell content |
| text-box | restricted block element | 1..n | No nested Text Box |
| headers | header | 0..4 | At most one per variant |
| footers | footer | 0..4 | At most one per variant |
| footnotes | footnote | 1..n | Footnote records |
| citation-sources | source | 1..n | Citation source records |

**REQ-DOC-005** A Section's children MUST follow properties, headers, footers, body, footnotes order. Body block elements are paragraph, heading, list, quote, image, text-box, table, table-of-contents, index, bibliography, page-break, section-break, and extension-content. page-break and section-break are body-level blocks only. A section-break is an authored boundary marker, MUST be the final block in its Section body, and MUST be followed by another Section; the following Section's start attribute determines the next section's start behavior.

## 5. Paragraphs, headings, and inline content

**REQ-DOC-006** Paragraph and Heading content is mixed XML content: literal character data and zero or more inline elements. An optional format child MUST be first. Heading requires level 1 through 6. Both may carry an on-demand id and a paragraph style-ref. Inline formatting wrappers, hyperlinks, references, cross-references, and index-entry markers may carry a character style-ref.

Inline elements:
- text: explicit text wrapper; literal XML character data is also permitted.
- bold, italic, underline, code: recursively contain inline content.
**REQ-DOC-007** - hyperlink: exactly one of href or target-ref. External href schemes are limited to http, https, and mailto. Opening an external link is an explicit user action; validation MUST NOT fetch it.
- reference and cross-reference: target-ref is required; display is text, label, number, title, page, or label-number-title-page.
- bookmark: empty anchor with required id and optional name.
- footnote-ref: empty marker with required target-ref to a Footnote in the same Section.
- citation: empty marker with required source-ref and optional locator, prefix, suffix, suppress-author.
- index-entry: marker with required main and optional subentry, see, and see-also.
- tab and line-break: empty inline controls.
- page-number, total-pages, date-time: generated fields. page-number and total-pages are permitted only in Header/Footer content.

**REQ-DOC-008** Inline wrappers preserve their child order. A serializer MUST NOT flatten formatting boundaries if doing so changes meaning.

## 6. Lists and numbering

A numbering container holds zero or more definitions. Each definition has a required UUID id, unique name, and one to nine levels. Levels are numbered consecutively from 1 and define format, marker-text, start-at, prefix, suffix, marker-indent-mm, text-indent-mm, font-family, and color.

**REQ-DOC-009** Marker formats are bullet, decimal, lower-alpha, upper-alpha, lower-roman, upper-roman, and custom. custom requires marker-text. Other formats MUST NOT use marker-text. Numbering definitions are independent of List instances so that multiple lists can reuse one definition.

**REQ-DOC-010** A List requires definition-ref and contains one or more List Items. List Items contain one or more supported nested blocks and may contain nested Lists. Nested List/Quote/Cell content excludes page-break, section-break, table-of-contents, index, and bibliography. Optional List attributes are id, style-ref, start-at, restart, and continue-from. A List's numbering level is its structural depth: one plus the number of ancestor List elements, regardless of intervening List Item, Quote, Table, Cell, or other permitted nested blocks. The selected level MUST exist in the referenced numbering definition. Each List instance is an independent numbering sequence; adjacency, shared definition, or matching style MUST NOT imply continuation. Its first ordinal is the List start-at when supplied, otherwise the selected numbering level's start-at (default 1). Each direct List Item advances that List's ordinal by one; nested List Items advance only their own List sequence. restart=true explicitly declares a new sequence and is equivalent to beginning from the selected level's start-at unless List start-at supplies another value. continue-from MUST target an earlier List instance with an id, using the same numbering definition and structural depth; its first ordinal is one greater than the target List's final ordinal. continue-from is mutually exclusive with restart=true and start-at. A List copy is a new instance and MUST NOT inherit the source instance id.

## 7. Styles and direct formatting

**REQ-DOC-011** Styles are stored inside the Document. A custom style has required UUID id, name, kind (paragraph, character, table, cell), one format child, and optional based-on. Paragraph, Heading, List, TOC, and Index use paragraph styles; inline formatting wrappers, hyperlinks, references, cross-references, and index-entry use character styles; Table uses table styles; Cell uses cell styles. Image and Text Box do not use style-ref. Style names are unique within a kind. based-on resolves to exactly one custom style or one built-in style of the same kind and inheritance MUST be acyclic. Built-in styles are paragraph styles only.

**REQ-DOC-012** Built-in style references are builtin:normal, builtin:title, builtin:subtitle, and builtin:heading-1 through builtin:heading-6. Built-ins are implicit and MUST NOT be redefined in styles. Custom styles are referenced by their UUID id.

**REQ-DOC-013** A format element contains only explicitly overridden properties. The complete property-kind matrix is:

| Property group | Properties | Character | Paragraph | Table | Cell |
|---|---|:---:|:---:|:---:|:---:|
| Character | font-family, font-fallback, font-size-pt, font-weight (normal, bold, or 100–900), font-style (normal or italic), color, highlight-color, underline (none, single, double, dotted), letter-spacing-pt, word-spacing-pt | Yes | Yes | No | Yes |
| Paragraph | alignment, line-height, spacing-before-mm, spacing-after-mm, indent-first-line-mm, indent-left-mm, indent-right-mm, keep-with-next, keep-lines-together | No | Yes | No | alignment only |
| Table/cell | background, border-color, border-width-mm, border-style, padding-mm | No | No | Yes | Yes |

A validator MUST reject any property not marked as permitted for that style kind. Paragraph and Heading direct format elements use the Paragraph property set. Cell direct format elements use the Cell property set. Table-specific direct properties remain in table-properties; the Table Style property set applies to the table's shared visual formatting. XSD defines the common property vocabulary; kind-dependent applicability is a semantic constraint and MUST be enforced by Schematron and the Document semantic validator.

Effective property resolution is performed independently for each property. An element's direct format value has highest precedence, followed by the referenced style's own explicit value, then each same-kind based-on ancestor from nearest to farthest, then the applicable built-in or Document default. An omitted property does not erase an inherited value. Resetting an override means removing that property's attribute from the direct format or style format element; null or empty-string values MUST NOT be used as reset sentinels. A derived style inherits only properties not explicitly set by itself. Resolution MUST be deterministic and MUST NOT depend on UI selection history or document rendering order.

Direct formatting on an element overrides only the properties it explicitly supplies; all other values inherit from its style and applicable defaults. Formatting is locale-independent.

## 8. Tables

**REQ-DOC-014** A Table contains optional caption, optional table-properties, optional columns, and one or more rows. A table MUST contain at least one body row. Rows have required kind header, body, or footer; header rows precede body rows and footer rows follow all other rows. Only header rows may set repeat-on-pages=true. Row attributes include height-mm, allow-split, and repeat-on-pages.

A Cell may contain an optional format followed by zero or more supported nested blocks; page/section breaks and generated TOC/index/bibliography blocks are prohibited in Cells. Cell attributes include row-span and column-span (positive integers, default 1), width-mm, height-mm, alignment, vertical-alignment (top, middle, bottom), and style-ref. Rows and cells are not referenceable in 1.0.

Table properties include layout auto or fixed, width-mm, alignment, indent-mm, border-color, border-width-mm, and border-style. Fixed layout requires an explicit columns collection. Column indexes start at 1, are consecutive and unique; each column has a positive width-mm.

**REQ-DOC-015** The table grid is evaluated top-to-bottom. Each cell occupies a rectangle of row-span by column-span beginning at the first unoccupied column in its row. Cell rectangles MUST NOT overlap, MUST remain within the table row/column bounds, and MUST NOT leave unoccupied holes in the rectangular grid. A row-span MUST NOT cross from header to body or body to footer. When columns are omitted, the grid width is the maximum occupied column count and every row MUST fill that grid through cells or active row spans. Nested Tables are permitted inside Cells.

## 9. Images and assets

**REQ-DOC-016** An Image references an external binary asset; image bytes MUST NOT be embedded, Base64-encoded, or otherwise stored as binary payload in Document XML. Asset paths are relative to the Project Folder and MUST begin with images/, resolving beneath the Project Folder's top-level images/ directory. This directory is shared by all Documents and Spreadsheets in the Project; the same image file MAY be referenced by multiple content files. Absolute paths, URI schemes, backslashes, traversal segments, and paths resolving outside the Project Folder's images/ directory are prohibited. The referenced file is stored separately from XML, and the XML asset attribute contains only its Project-relative path (for example, images/architecture-diagram.png). Moving or copying the complete Project Folder preserves these references. Supported formats are PNG, JPEG, GIF, WebP, and SVG. SVG is untrusted data and MUST be sanitized or rendered in a non-executable mode; scripts, external entities, external resources, and event handlers MUST NOT execute or be fetched. A missing referenced file is an asset-resolution/runtime diagnostic and MUST NOT cause the Image element or its reference to be silently removed.

Image attributes include asset (required), alt, decorative, width-mm, height-mm, crop-top/right/bottom/left (0..1 fractions), rotation-deg (0 inclusive to 360 exclusive), flip-horizontal, flip-vertical, opacity (0..1), anchor (inline, paragraph, page), wrap (inline, square, tight, top-bottom, behind-text, in-front-of-text), x-mm, y-mm, z-index, id, and style-ref. Non-decorative images require non-empty alt text. An inline anchor uses inline wrapping. Paragraph/page anchors use a non-inline wrapping mode. Caption is an optional inline-content child.

**REQ-DOC-017** If an asset is missing, the Image element remains in the source and a diagnostic is reported; the element MUST NOT be silently deleted. Renderer geometry and crop rendering algorithms are implementation-defined, but the authored values remain canonical.

## 10. Text Boxes

A Text Box is a block container, not a scalar string. It contains one or more paragraph, heading, list, quote, image, table, or extension-content blocks. Nested Text Boxes, page-break, section-break, footnote, table-of-contents, index, and bibliography are prohibited inside a Text Box.

**REQ-DOC-018** Attributes include id, style-ref, anchor (inline, paragraph, page), wrap (inline, square, tight, top-bottom, behind-text, in-front-of-text), width-mm, height-mm, min-width-mm, max-width-mm, min-height-mm, max-height-mm, auto-fit, overflow (visible, clip, shrink), x-mm, y-mm, and z-index. Minimum dimensions MUST NOT exceed corresponding maximum dimensions. Positioned geometry is measured in millimeters. The normative positioning, wrapping, overlap, stacking, clipping and print projection algorithms are defined below; implementations MUST NOT substitute platform-dependent collision or auto-fit behavior.

### 10.1 Text Box positioning and flow

A Text Box with anchor=inline participates in normal block flow, MUST use wrap=inline, and MUST NOT use x-mm, y-mm or z-index. A Text Box with anchor=paragraph or anchor=page is positioned. For positioned Text Boxes, omitted x-mm and y-mm are zero; omitted z-index is zero. The resolved width is width-mm when present, otherwise the containing column content width. The resolved height is height-mm when present, otherwise the intrinsic content height measured by the Document layout engine. Minimum and maximum dimensions constrain the resolved dimensions; an impossible constraint produces a diagnostic and MUST NOT silently alter authored attributes.

The page content box is the page rectangle after page margins and gutter have been applied. Its top-left corner is the coordinate origin. Positive x extends right and positive y extends down. For anchor=page, x-mm and y-mm are offsets from the page content box top-left. For anchor=paragraph, the anchor is the nearest preceding Paragraph block in the same Section Body, and its origin is the top-left of that Paragraph's first line box; x-mm and y-mm are offsets from that point. The anchor Paragraph remains in normal flow. If no preceding Paragraph exists or its page/line placement cannot be resolved, the Text Box MUST produce a missing-anchor diagnostic and MUST NOT be placed at an arbitrary location. For anchor=page, the default width is the full page content width and the object is associated with all page columns for text exclusion.

### 10.2 Wrapping and text exclusion

wrap=inline is valid only with anchor=inline. Positioned Text Boxes MUST use one of square, tight, top-bottom, behind-text, or in-front-of-text. For 1.0, square and tight both use the rectangular Text Box bounds; tight MUST NOT infer a content contour. top-bottom excludes the full Text Box width from text flow before and after the object. square and tight exclude the rectangle from subsequent text flow on the same page and column. The exclusion boundary is expanded by a fixed 2 mm gap on all sides. The anchor paragraph itself is laid out normally and is not reflowed around its own Text Box. behind-text and in-front-of-text do not exclude text from flow.

The Text Box is not split across columns or pages. It remains associated with the page containing its anchor and is clipped to the page content box. Content outside the clipping rectangle remains in canonical XML and MUST remain editable; clipping is a rendering operation only.

### 10.3 Overlap, stacking and output parity

Text Boxes MAY overlap each other and normal document content. The layout engine MUST NOT move, resize, or reorder an authored Text Box to resolve overlap. It MUST report an overlap diagnostic for intersecting positioned Text Box rectangles on the same page; overlap with normal text is governed by the selected wrap mode and is not itself an error.

Stacking is page-local. Lower z-index values paint first and higher values paint later. For equal z-index, source document order is the tie-breaker and later document order paints later. A positioned Text Box is clipped at the page content box. Its visual stacking order MUST NOT change its canonical reading/accessibility order, which remains source document order.

Editor, Print Preview and PDF MUST consume the same resolved Text Box geometry, clipping rectangle, wrapping exclusion and paint order. A renderer MUST NOT independently recalculate or override these values. Resolved geometry is derived output and MUST NOT be written back to authored x-mm, y-mm or dimension attributes.

## 11. Page setup and layout inheritance

Page setup may be defined at Document default, Section override, or Section page-rule level. Inheritance is property-level: a child overrides only attributes/elements it explicitly supplies; all other properties inherit from the nearest applicable parent. Removing an override restores the inherited value.

**REQ-DOC-019** A page-setup contains zero or one of each: page-size, margins, column-layout, page-color, page-border, page-numbering. It MUST override at least one property. All lengths and positions use millimeters. Font sizes use points. Colors use #RRGGBB or #RRGGBBAA sRGB notation.

page-size declares either a standard preset or preset=custom with width-mm and height-mm. Standard presets are ISO A0–A6, ISO B0–B6, Letter, Legal, and Tabloid. Portrait dimensions are:
- A0 841×1189, A1 594×841, A2 420×594, A3 297×420, A4 210×297, A5 148×210, A6 105×148 mm.
- B0 1000×1414, B1 707×1000, B2 500×707, B3 353×500, B4 250×353, B5 176×250, B6 125×176 mm.
- Letter 215.9×279.4, Legal 215.9×355.6, Tabloid 279.4×431.8 mm.
**REQ-DOC-020** Landscape swaps width and height. If dimensions accompany a standard preset, they MUST equal the preset dimensions after orientation. Custom dimensions MUST be positive.

**REQ-DOC-021** margins may override top-mm, right-mm, bottom-mm, left-mm, and gutter-mm independently. Values are nonnegative; effective content width and height MUST remain positive. column-layout has count 1–12 and spacing-mm. page-color is a color value. page-border has color, width-mm, style, and padding-mm. page-numbering has mode continue or restart, start-at, format decimal/lower-roman/upper-roman/lower-alpha/upper-alpha, visible, prefix, and suffix. restart requires start-at; continue forbids start-at.

**REQ-DOC-022** A Section may contain page-rules. Each page-rule has selector first, odd, even, or boundary and one page-setup child. first/odd/even refer to page position within that Section. boundary requires boundary-ref to an identified page-break in the same Section and applies to the page following that break. Other selectors MUST NOT have boundary-ref. A selector may appear at most once; boundary targets MUST be unique. Matching precedence is boundary, then first, then odd/even. Page rules override the Section setup property-by-property.

Section start is next-page (default), continuous, odd-page, or even-page. page-break creates an authored page boundary; automatic pagination is a renderer result and is not serialized. section-break is the authored boundary before the following Section. Rendered page numbers are not stable identities.

## 12. Headers and Footers

**REQ-DOC-023** Headers and Footers are separate from Body but reuse supported block and inline content. Each optional headers/footers container contains zero to four variants: default, first-page, odd-page, even-page. A variant MUST occur at most once per Section.

**REQ-DOC-024** A header/footer has required variant and optional link-to-previous (default false). When link-to-previous=true, it MUST contain no local content, the Section MUST NOT be the first Section, and the immediately preceding Section MUST have the same variant in the corresponding header/footer container. When false or omitted, the region uses its own content; it does not implicitly inherit.

Header/Footer blocks are paragraph, heading, list, quote, image, text-box, table, and extension-content. Page-number, total-pages, date-time, references, hyperlinks, and tab stops are supported inline. Page/section breaks, footnotes, generated TOC, index, and bibliography are not allowed in Header/Footer. Layout includes height via content, header/footer distance from page edge, columns via paragraph tab stops, alignment, border and background.

## 13. Footnotes, citations, bibliography, TOC, and index

**REQ-DOC-025** Footnotes are stored in a Section-level footnotes container after body. Each footnote has required UUID id and one or more supported non-Text-Box blocks; nested Text Boxes, page/section breaks, and generated TOC/index/bibliography blocks are prohibited. footnote-ref is an inline marker and MUST target a footnote in the same Section. Footnote content MUST NOT contain another footnote reference. Footnote numbering and placement are generated by layout; Endnotes are excluded from 1.0.

citation-sources is a Document-level collection. Each source has required UUID id, required type (book, journal-article, webpage, conference-paper, report, thesis, dataset, other), required title, and optional author, editor, container-title, publisher, publisher-place, issued, accessed, volume, issue, pages, edition, doi, url, isbn, issn, institution, report-number, language, note, and short-title. Author/editor values MAY use legacy literal character data or the structured personal/corporate name model. Issued/accessed dates preserve year, year-month, or full-date precision. A citation source is canonical data; citation output is derived. In-text citation uses source-ref, optional locator, prefix, suffix, and suppress-author. Initial citation styles are apa-7, mla-8, chicago-17-author-date, and custom. The normative data model, source-type support matrix, in-text rules, bibliography templates, sorting and diagnostics are defined in [Citation Model and Style Rules 1.0.0](citation-style-rules.md).

**REQ-DOC-026** bibliography is a generated block with required style and optional title. It MUST NOT serialize generated bibliography entries as authoritative source content. Its entries are regenerated from citation-sources and in-text citations.

**REQ-DOC-027** table-of-contents is a generated block with optional title, min-level (default 1), max-level (default 6), show-page-numbers (default true), hyperlinks (default true), and style-ref. It is generated from eligible headings. index is a generated block with optional title, locale, and style-ref; it is generated from explicit index-entry markers. Generated TOC, index, bibliography, and page numbers are derived output and MUST be refreshed from canonical source rather than treated as fixed authored page data.

## 14. Extension points and unknown content

Document 1.0 defines two explicit extension points:
- extension-content is a block-level wrapper containing one or more elements from namespaces declared in core:extensions.
- extension-inline is an inline wrapper containing one or more elements from namespaces declared in core:extensions.

**REQ-DOC-028** The namespace URI of each extension child MUST be declared in core:extensions. Extension content MUST remain at its original extension point and preserve namespace URI, element/attribute names and values, significant text, child order, comments, processing instructions, and CDATA character content. Prefixes and insignificant whitespace may change only when semantics are unchanged. If a reader/writer cannot guarantee semantic preservation, it MUST refuse a potentially lossy save. Unknown content is never permission to discard data.

**REQ-DOC-029** Foreign attributes from declared extensions may appear on Document elements. An implementation MUST preserve them even when it does not interpret them.

## 15. Validation and error handling

XSD validates the explicit structural content model, required attributes, enumerations, primitive types, and child order. Schematron validates singleton/cardinality rules, IDs, references, styles, numbering, page rules, image paths/accessibility, Text Box restrictions, table ordering/spans, citations, generated content, and extension namespace declarations. The table-grid occupancy algorithm in Section 8 is normative and requires semantic validation beyond XSD.

**REQ-DOC-030** Stable Document diagnostics are registered in the public Error Code Registry. A validation report identifies the stable code, severity, message, and affected element/location. A missing asset or broken reference is retained in source and reported. Validation MUST NOT fetch external hyperlinks or assets.

## 16. Version compatibility and file-name policy

**REQ-DOC-031** Document versioning is independent of Core and Spreadsheet. A reader MUST verify the root core-version-range and the Document format-version before editing. A newer unsupported major, invalid version, or unsatisfied Core range prevents editing. A compatible older Document may be saved without changing format-version or introducing unsupported constructs.

**REQ-DOC-033** A conforming Formora Document file MUST use the `.fdocument` extension. Files with the former `.fdoc` extension are unsupported and MUST NOT be opened, imported, converted, renamed, or migrated as Formora Documents. No backward-compatibility path is defined.

The former migration requirement REQ-DOC-032 was withdrawn before any stable release; no migration or compatibility contract exists for the retired `.fdoc` suffix.

## 17. Conformance artifacts

- Document XSD: schemas/document.xsd
- Document Schematron: schematron/document.sch
- Citation model and style rules: citation-style-rules.md
- Example: examples/basic.fdocument
- Conformance fixtures: ../../../conformance/document/README.md
- Changelog: changelog.md

The schemas and tests are executable artifacts for this Draft. A passing structural/schema suite does not replace the preservation-capable Writer round-trip requirement in WP-5 or the independent implementation review in WP-7.


## File extension policy

`.fdocument` is the only supported filename extension for the Document format. The former `.fdoc` extension is unsupported; no legacy opening, import, conversion, or migration behavior is defined.

## Collaboration Extension attachment

The optional `collab:collaboration` payload MAY be present immediately after `core:extensions` in the Document root when the file uses Formora Collaboration Extension 1.0. Its namespace is `urn:formora:collaboration:1` and it MUST be declared in the Core extension manifest with a compatible version range. The owning schema imports the Collaboration schema. Collaboration proposals do not alter canonical Document content until accepted. See `extensions/collaboration/1.0.0/specification.md` for lifecycle, conflict, preservation, and cleanup requirements.
