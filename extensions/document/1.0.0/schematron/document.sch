<?xml version="1.0" encoding="UTF-8"?>
<sch:schema xmlns:sch="http://purl.oclc.org/dsdl/schematron"
            xmlns:doc="urn:formora:document:1"
            xmlns:core="urn:formora:core:1"
            queryBinding="xslt">
  <sch:title>Document Extension 1.0.0 semantic and cross-reference rules</sch:title>
  <sch:ns prefix="doc" uri="urn:formora:document:1"/>
  <sch:ns prefix="core" uri="urn:formora:core:1"/>

  <sch:pattern id="document-root">
    <sch:rule context="doc:document">
      <sch:assert id="DOC-ROOT-001" test="@format-version = '1.0.0'">Document 1.0.0 profile requires format-version 1.0.0.</sch:assert>
      <sch:assert id="DOC-ROOT-002" test="count(doc:sections) = 1 and count(doc:sections/doc:section) &gt;= 1">Document MUST contain exactly one sections container with at least one section.</sch:assert>
      <sch:assert id="DOC-ROOT-003" test="count(doc:styles) &lt;= 1 and count(doc:numbering) &lt;= 1 and count(doc:properties) &lt;= 1">Document properties, styles, and numbering containers are singletons.</sch:assert>
      <sch:assert id="DOC-ROOT-004" test="count(core:metadata) = 1 and count(core:extensions) &lt;= 1">Document MUST contain exactly one Core metadata container and at most one extension manifest.</sch:assert>
      <sch:assert id="DOC-ORDER-001" test="not(doc:styles) or ((not(doc:numbering) or doc:styles/following-sibling::doc:numbering) and doc:styles/following-sibling::doc:sections)">styles MUST precede numbering and sections.</sch:assert>
      <sch:assert id="DOC-ORDER-002" test="not(doc:numbering) or ((not(doc:citation-sources) or doc:numbering/following-sibling::doc:citation-sources) and doc:numbering/following-sibling::doc:sections)">numbering MUST precede sections.</sch:assert>
      <sch:assert id="DOC-ORDER-003" test="not(doc:properties) or ((not(doc:styles) or doc:properties/following-sibling::doc:styles) and (not(doc:numbering) or doc:properties/following-sibling::doc:numbering) and (not(doc:citation-sources) or doc:properties/following-sibling::doc:citation-sources) and doc:properties/following-sibling::doc:sections)">Document properties MUST precede styles, numbering, and sections.</sch:assert>
      <sch:assert id="DOC-ORDER-004" test="not(doc:citation-sources) or doc:citation-sources/following-sibling::doc:sections">citation-sources MUST precede sections.</sch:assert>
      <sch:assert id="DOC-PAGE-001" test="not(doc:properties/doc:page-rules)">Page-position rules are scoped to a Section, not the Document default.</sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="identifiers">
    <sch:rule context="//*[@id]">
      <sch:assert id="DOC-ID-001" test="not(@id = preceding::*/@id) and not(@id = ancestor::*/@id)">IDs MUST be unique within the Document.</sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="section-structure">
    <sch:rule context="doc:section">
      <sch:assert id="DOC-SEC-001" test="count(doc:body) = 1">A Section MUST contain exactly one body.</sch:assert>
      <sch:assert id="DOC-SEC-002" test="count(doc:properties) &lt;= 1 and count(doc:headers) &lt;= 1 and count(doc:footers) &lt;= 1 and count(doc:footnotes) &lt;= 1">Section properties, headers, footers, and footnotes are singletons.</sch:assert>
      <sch:assert id="DOC-SEC-003" test="not(doc:properties) or ((not(doc:headers) or doc:properties/following-sibling::doc:headers) and (not(doc:footers) or doc:properties/following-sibling::doc:footers) and doc:properties/following-sibling::doc:body)">Section properties MUST precede headers, footers, and body.</sch:assert>
      <sch:assert id="DOC-SEC-004" test="not(doc:headers) or (not(doc:footers) or doc:headers/following-sibling::doc:footers) and doc:headers/following-sibling::doc:body">headers MUST precede footers and body.</sch:assert>
      <sch:assert id="DOC-SEC-005" test="not(doc:footers) or doc:footers/following-sibling::doc:body">footers MUST precede body.</sch:assert>
      <sch:assert id="DOC-SEC-006" test="not(doc:body/doc:section-break) or not(doc:body/doc:section-break/following-sibling::*)">A section-break MUST be the final block in its Section body.</sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="header-footer-variants">
    <sch:rule context="doc:headers/doc:header">
      <sch:assert id="DOC-HEADER-001" test="not(@variant = preceding-sibling::doc:header/@variant)">Header variants MUST be unique within a Section.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:footers/doc:footer">
      <sch:assert id="DOC-HEADER-002" test="not(@variant = preceding-sibling::doc:footer/@variant)">Footer variants MUST be unique within a Section.</sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="page-layout">
    <sch:rule context="doc:page-size">
      <sch:assert id="DOC-PAGE-002" test="(@preset = 'custom' and @width-mm and @height-mm) or (@preset and @preset != 'custom' and ((not(@width-mm) and not(@height-mm)) or (@width-mm and @height-mm)))">page-size MUST declare a standard preset or custom dimensions; custom requires width-mm and height-mm.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:margins">
      <sch:assert id="DOC-PAGE-003" test="@top-mm or @right-mm or @bottom-mm or @left-mm or @gutter-mm">margins MUST override at least one measurement.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:page-numbering">
      <sch:assert id="DOC-PAGE-004" test="not(@mode='restart') or @start-at">Restart numbering MUST specify start-at.</sch:assert>
      <sch:assert id="DOC-PAGE-005" test="not(@start-at) or @mode='restart'">Continuing numbering MUST NOT specify start-at.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:page-setup">
      <sch:assert id="DOC-PAGE-010" test="* or @header-distance-mm or @footer-distance-mm">page-setup MUST override at least one property.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:page-rule">
      <sch:assert id="DOC-PAGE-006" test="(@selector='boundary' and @boundary-ref) or (@selector!='boundary' and not(@boundary-ref))">Only boundary page rules have boundary-ref, and boundary rules require it.</sch:assert>
      <sch:assert id="DOC-PAGE-007" test="not(@selector='boundary') or count(ancestor::doc:section[1]//doc:page-break[@id = current()/@boundary-ref]) = 1">A boundary page rule MUST target exactly one identified page-break.</sch:assert>
      <sch:assert id="DOC-PAGE-008" test="not(@selector = preceding-sibling::doc:page-rule/@selector and @selector != 'boundary') and not(@selector='boundary' and @boundary-ref = preceding-sibling::doc:page-rule[@selector='boundary']/@boundary-ref)">Page rules MUST NOT duplicate a selector or boundary target.</sch:assert>
      <sch:assert id="DOC-PAGE-009" test="doc:page-setup/* or doc:page-setup/@header-distance-mm or doc:page-setup/@footer-distance-mm">A page rule MUST override at least one page property.</sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="styles-and-numbering">
    <sch:rule context="doc:style">
      <sch:assert id="DOC-STYLE-001" test="not(@name = preceding-sibling::doc:style[@kind = current()/@kind]/@name)">Style names MUST be unique within a style kind.</sch:assert>
      <sch:assert id="DOC-STYLE-002" test="not(@based-on) or count(../doc:style[@id = current()/@based-on]) = 1 or @based-on = 'builtin:normal' or @based-on = 'builtin:title' or @based-on = 'builtin:subtitle' or starts-with(@based-on,'builtin:heading-')">based-on MUST identify one custom or supported built-in style.</sch:assert>
      <sch:assert id="DOC-STYLE-003" test="not(@based-on = @id)">A style MUST NOT inherit from itself.</sch:assert>
      <sch:assert id="DOC-STYLE-005" test="not(@based-on) or starts-with(@based-on,'builtin:') or count(../doc:style[@id = current()/@based-on and @kind = current()/@kind]) = 1">A custom style MUST inherit from a style of the same kind.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:paragraph | doc:heading | doc:list | doc:table | doc:cell | doc:table-of-contents | doc:index | doc:bold | doc:italic | doc:underline | doc:code | doc:hyperlink | doc:reference | doc:cross-reference | doc:index-entry">
      <sch:assert id="DOC-STYLE-004" test="not(@style-ref) or @style-ref = 'builtin:normal' or @style-ref = 'builtin:title' or @style-ref = 'builtin:subtitle' or @style-ref = 'builtin:heading-1' or @style-ref = 'builtin:heading-2' or @style-ref = 'builtin:heading-3' or @style-ref = 'builtin:heading-4' or @style-ref = 'builtin:heading-5' or @style-ref = 'builtin:heading-6' or count(//doc:style[@id = current()/@style-ref]) = 1">style-ref MUST resolve to a declared custom style or supported built-in style.</sch:assert>
      <sch:assert id="DOC-STYLE-006" test="not(@style-ref) or starts-with(@style-ref,'builtin:') or (self::doc:table and //doc:style[@id = current()/@style-ref and @kind='table']) or (self::doc:cell and //doc:style[@id = current()/@style-ref and @kind='cell']) or (self::doc:bold or self::doc:italic or self::doc:underline or self::doc:code or self::doc:hyperlink or self::doc:reference or self::doc:cross-reference or self::doc:index-entry) and //doc:style[@id = current()/@style-ref and @kind='character'] or (self::doc:paragraph or self::doc:heading or self::doc:list or self::doc:table-of-contents or self::doc:index) and //doc:style[@id = current()/@style-ref and @kind='paragraph']">style-ref MUST resolve to a style of the kind supported by its element.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:numbering/doc:definition/doc:level">
      <sch:assert id="DOC-NUM-003" test="not(@level = preceding-sibling::doc:level/@level)">Numbering levels MUST be unique within a definition.</sch:assert>
      <sch:assert id="DOC-NUM-004" test="number(@level) = count(preceding-sibling::doc:level) + 1">Numbering levels MUST be contiguous and start at level 1.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:style/doc:format | doc:paragraph/doc:format | doc:heading/doc:format | doc:cell/doc:format">
      <sch:assert id="DOC-STYLE-008" test="not((parent::doc:style[@kind='character'] and (@alignment or @line-height or @spacing-before-mm or @spacing-after-mm or @indent-first-line-mm or @indent-left-mm or @indent-right-mm or @keep-with-next or @keep-lines-together or @background or @border-color or @border-width-mm or @border-style or @padding-mm)) or (parent::doc:style[@kind='paragraph'] and (@background or @border-color or @border-width-mm or @border-style or @padding-mm)) or (parent::doc:style[@kind='table'] and (@font-family or @font-fallback or @font-size-pt or @font-weight or @font-style or @color or @highlight-color or @underline or @letter-spacing-pt or @word-spacing-pt or @alignment or @line-height or @spacing-before-mm or @spacing-after-mm or @indent-first-line-mm or @indent-left-mm or @indent-right-mm or @keep-with-next or @keep-lines-together)) or (parent::doc:style[@kind='cell'] and (@line-height or @spacing-before-mm or @spacing-after-mm or @indent-first-line-mm or @indent-left-mm or @indent-right-mm or @keep-with-next or @keep-lines-together)) or ((parent::doc:paragraph or parent::doc:heading) and (@background or @border-color or @border-width-mm or @border-style or @padding-mm)) or (parent::doc:cell and (@line-height or @spacing-before-mm or @spacing-after-mm or @indent-first-line-mm or @indent-left-mm or @indent-right-mm or @keep-with-next or @keep-lines-together)))">Format properties MUST be permitted by the owning Style or content kind.</sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="references-and-citations">
    <sch:rule context="doc:reference">
      <sch:assert id="DOC-REF-001" test="count(//doc:section[@id = current()/@target-ref] | //doc:paragraph[@id = current()/@target-ref] | //doc:heading[@id = current()/@target-ref] | //doc:list[@id = current()/@target-ref] | //doc:list-item[@id = current()/@target-ref] | //doc:image[@id = current()/@target-ref] | //doc:text-box[@id = current()/@target-ref] | //doc:table[@id = current()/@target-ref] | //doc:bookmark[@id = current()/@target-ref] | //doc:page-break[@id = current()/@target-ref]) = 1">reference target-ref MUST resolve to exactly one addressable Document element.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:cross-reference">
      <sch:assert id="DOC-REF-002" test="count(//doc:section[@id = current()/@target-ref] | //doc:heading[@id = current()/@target-ref] | //doc:table[@id = current()/@target-ref] | //doc:image[@id = current()/@target-ref] | //doc:list-item[@id = current()/@target-ref] | //doc:bookmark[@id = current()/@target-ref]) = 1">cross-reference target MUST be a supported cross-reference target.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:hyperlink">
      <sch:assert id="DOC-REF-003" test="(normalize-space(@href) != '' and not(@target-ref)) or (@target-ref and not(@href))">A hyperlink MUST declare exactly one of href or target-ref.</sch:assert>
      <sch:assert id="DOC-REF-004" test="not(@href) or starts-with(@href,'https://') or starts-with(@href,'http://') or starts-with(@href,'mailto:')">External hyperlink schemes are limited to HTTP, HTTPS, and mailto.</sch:assert>
      <sch:assert id="DOC-REF-005" test="not(@target-ref) or count(//doc:section[@id = current()/@target-ref] | //doc:paragraph[@id = current()/@target-ref] | //doc:heading[@id = current()/@target-ref] | //doc:list[@id = current()/@target-ref] | //doc:list-item[@id = current()/@target-ref] | //doc:image[@id = current()/@target-ref] | //doc:text-box[@id = current()/@target-ref] | //doc:table[@id = current()/@target-ref] | //doc:bookmark[@id = current()/@target-ref] | //doc:page-break[@id = current()/@target-ref]) = 1">Internal hyperlink target-ref MUST resolve to exactly one addressable target.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:footnote-ref">
      <sch:assert id="DOC-FOOTNOTE-001" test="count(ancestor::doc:section[1]/doc:footnotes/doc:footnote[@id = current()/@target-ref]) = 1">footnote-ref MUST target a footnote in the same Section.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:source/doc:author | doc:source/doc:editor">
      <sch:assert id="DOC-CITATION-002" test="(not(*) and string-length(normalize-space(.)) &gt; 0) or (count(*)=1 and not(normalize-space(text())) and ((doc:person-name and not(doc:corporate-name) and string-length(normalize-space(doc:person-name/doc:family)) &gt; 0) or (doc:corporate-name and not(doc:person-name) and string-length(normalize-space(doc:corporate-name)) &gt; 0)))">Author/editor MUST be a non-empty legacy literal or exactly one complete structured personal/corporate name.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:citation">
      <sch:assert id="DOC-CITATION-001" test="count(//doc:citation-sources/doc:source[@id = current()/@source-ref]) = 1">citation source-ref MUST resolve to exactly one citation source.</sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="images-and-text-boxes">
    <sch:rule context="doc:image">
      <sch:assert id="DOC-ASSET-001" test="starts-with(@asset,'images/') and not(contains(concat('/',@asset,'/'),'/../')) and not(contains(@asset,'\')) and not(contains(@asset,':')) and not(contains(@asset,'?')) and not(contains(@asset,'#')) and not(contains(concat('/',@asset,'/'),'//')) and not(contains(concat('/',@asset,'/'),'/./')) and not(starts-with(@asset,'/'))">Image assets MUST use safe Project-relative paths under the shared Project images/ directory.</sch:assert>
      <sch:assert id="DOC-ASSET-002" test="@decorative='true' or string-length(normalize-space(@alt)) &gt; 0">Non-decorative images MUST have non-empty alternative text.</sch:assert>
      <sch:assert id="DOC-IMAGE-001" test="((not(@anchor) or @anchor='inline') and (not(@wrap) or @wrap='inline')) or ((@anchor='paragraph' or @anchor='page') and @wrap and @wrap!='inline')">Inline images use inline wrapping; positioned images use a non-inline wrapping mode.</sch:assert>
      <sch:assert id="DOC-IMAGE-002" test="not(@rotation-deg) or (number(@rotation-deg) &gt;= 0 and number(@rotation-deg) &lt; 360)">rotation-deg MUST be in the range 0 inclusive to 360 exclusive.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:text-box">
      <sch:assert id="DOC-TEXTBOX-001" test="not(.//doc:text-box)">Nested Text Boxes are not supported in Document 1.0.</sch:assert>
      <sch:assert id="DOC-TEXTBOX-002" test="not(@min-width-mm) or not(@max-width-mm) or number(@min-width-mm) &lt;= number(@max-width-mm)">min-width-mm MUST NOT exceed max-width-mm.</sch:assert>
      <sch:assert id="DOC-TEXTBOX-003" test="not(@min-height-mm) or not(@max-height-mm) or number(@min-height-mm) &lt;= number(@max-height-mm)">min-height-mm MUST NOT exceed max-height-mm.</sch:assert>
      <sch:assert id="DOC-TEXTBOX-004" test="(@anchor='inline' and (not(@wrap) or @wrap='inline') and not(@x-mm) and not(@y-mm) and not(@z-index)) or ((not(@anchor) or @anchor='paragraph' or @anchor='page') and (not(@wrap) or @wrap!='inline'))">Inline Text Boxes MUST use inline wrapping and MUST NOT declare positioned offsets or stacking; positioned Text Boxes MUST use a non-inline wrap mode.</sch:assert>
      <sch:assert id="DOC-TEXTBOX-005" test="not(@wrap) or @wrap='inline' or @wrap='square' or @wrap='tight' or @wrap='top-bottom' or @wrap='behind-text' or @wrap='in-front-of-text'">Text Box wrap MUST use a defined Document 1.0 mode.</sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="tables">
    <sch:rule context="doc:table">
      <sch:assert id="DOC-TABLE-001" test="doc:row[@kind='body']">A table MUST contain at least one body row.</sch:assert>
      <sch:assert id="DOC-TABLE-002" test="not(doc:row[@kind='header']/preceding-sibling::doc:row[@kind!='header']) and not(doc:row[@kind='footer']/following-sibling::doc:row)">Header rows precede body rows and footer rows follow all other rows.</sch:assert>
      <sch:assert id="DOC-TABLE-003" test="not(doc:table-properties/@layout='fixed') or doc:columns">Column definitions MUST declare unique indexes.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:row">
      <sch:assert id="DOC-TABLE-004" test="@kind='header' or @kind='body' or @kind='footer'">Rows use a declared header/body/footer kind.</sch:assert>
      <sch:assert id="DOC-TABLE-005" test="not(@repeat-on-pages='true') or @kind='header'">Only header rows may repeat on subsequent pages.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:cell">
      <sch:assert id="DOC-TABLE-006" test="not(@row-span) or number(@row-span) &lt;= count(../following-sibling::doc:row) + 1">row-span MUST NOT extend beyond the final table row.</sch:assert>
      <sch:assert id="DOC-TABLE-007" test="not(../../doc:columns) or not(@column-span) or number(@column-span) &lt;= count(../../doc:columns/doc:column)">column-span MUST NOT exceed the declared table column count.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:columns/doc:column">
      <sch:assert id="DOC-TABLE-008" test="@index = position()">Column indexes MUST be consecutive and start at 1.</sch:assert>
      <sch:assert id="DOC-TABLE-009" test="not(@index = preceding-sibling::doc:column/@index)">Column indexes MUST be unique.</sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="footnotes-and-generated-content">
    <sch:rule context="doc:footnotes/doc:footnote">
      <sch:assert id="DOC-FOOTNOTE-002" test="not(.//doc:footnote-ref)">Footnote content MUST NOT contain another footnote reference.</sch:assert>
      <sch:assert id="DOC-FOOTNOTE-003" test="not(.//doc:text-box)">Footnote content MUST NOT contain Text Boxes.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:table-of-contents">
      <sch:assert id="DOC-GENERATED-001" test="not(@min-level) or not(@max-level) or not(@min-level) or not(@max-level) or number(@min-level) &lt;= number(@max-level)">Table of contents min-level MUST NOT exceed max-level.</sch:assert>
    </sch:rule>
    <sch:rule context="doc:page-number | doc:total-pages">
      <sch:assert id="DOC-GENERATED-002" test="ancestor::doc:header or ancestor::doc:footer">Page-number fields are permitted only in Header/Footer content.</sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="extension-content">
    <sch:rule context="doc:extension-content/* | doc:extension-inline/*">
      <sch:assert id="DOC-EXT-001" test="namespace-uri(.) = ancestor::doc:document[1]/core:extensions/core:extension/@namespace">Extension content MUST use a namespace declared in core:extensions.</sch:assert>
    </sch:rule>
  </sch:pattern>

  <!-- Isolate overlapping contexts so each normative assertion is evaluated. -->
  <sch:pattern id="header-footer-content">
    <sch:rule context="doc:header | doc:footer">
      <sch:assert id="DOC-HEADER-006" test="not(.//doc:footnote-ref)">Header/Footer content MUST NOT contain footnote references.</sch:assert>
    </sch:rule>
  </sch:pattern>
  <sch:pattern id="linked-header-footer">
    <sch:rule context="doc:header[@link-to-previous='true'] | doc:footer[@link-to-previous='true']">
      <sch:assert id="DOC-HEADER-003" test="not(*) and normalize-space(.) = ''">A linked Header/Footer MUST NOT contain local content.</sch:assert>
      <sch:assert id="DOC-HEADER-004" test="ancestor::doc:section[1]/preceding-sibling::doc:section[1]">The first Section cannot link a Header/Footer to a previous Section.</sch:assert>
      <sch:assert id="DOC-HEADER-005" test="(self::doc:header and ancestor::doc:section[1]/preceding-sibling::doc:section[1]/doc:headers/doc:header[@variant = current()/@variant]) or (self::doc:footer and ancestor::doc:section[1]/preceding-sibling::doc:section[1]/doc:footers/doc:footer[@variant = current()/@variant])">A linked Header/Footer MUST have a matching variant in the immediately preceding Section.</sch:assert>
    </sch:rule>
  </sch:pattern>
  <sch:pattern id="list-numbering-references">
    <sch:rule context="doc:list">
      <sch:assert id="DOC-NUM-001" test="count(//doc:numbering/doc:definition[@id = current()/@definition-ref]) = 1">list definition-ref MUST resolve to exactly one numbering definition.</sch:assert>
      <sch:assert id="DOC-NUM-002" test="not(@continue-from) or count(preceding::doc:list[@id = current()/@continue-from]) = 1">continue-from MUST reference an earlier list instance.</sch:assert>
      <sch:assert id="DOC-NUM-007" test="not(@continue-from) or (not(@start-at) and not(@restart='true'))">continue-from is mutually exclusive with restart=true and start-at.</sch:assert>
      <sch:assert id="DOC-NUM-008" test="not(@continue-from) or count(preceding::doc:list[@id = current()/@continue-from and @definition-ref = current()/@definition-ref and count(ancestor::doc:list) = count(current()/ancestor::doc:list)]) = 1">continue-from MUST target an earlier List with the same numbering definition and structural depth.</sch:assert>
      <sch:assert id="DOC-NUM-009" test="count(//doc:numbering/doc:definition[@id = current()/@definition-ref]/doc:level) &gt;= count(ancestor::doc:list) + 1">The numbering definition MUST declare a level for the List's structural depth.</sch:assert>
    </sch:rule>
  </sch:pattern>
  <sch:pattern id="custom-numbering-marker">
    <sch:rule context="doc:numbering/doc:definition/doc:level[@format='custom']">
      <sch:assert id="DOC-NUM-005" test="string-length(normalize-space(@marker-text)) &gt; 0">Custom numbering levels require non-empty marker-text.</sch:assert>
    </sch:rule>
  </sch:pattern>
  <sch:pattern id="noncustom-numbering-marker">
    <sch:rule context="doc:numbering/doc:definition/doc:level[@format!='custom']">
      <sch:assert id="DOC-NUM-006" test="not(@marker-text)">marker-text is reserved for custom numbering levels.</sch:assert>
    </sch:rule>
  </sch:pattern>

</sch:schema>
