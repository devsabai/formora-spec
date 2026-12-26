<?xml version="1.0" encoding="UTF-8"?>
<sch:schema xmlns:sch="http://purl.oclc.org/dsdl/schematron" xmlns:sp="urn:formora:spreadsheet:1" xmlns:core="urn:formora:core:1" queryBinding="xslt">
  <sch:title>Spreadsheet Extension 1.0.0 semantic rules</sch:title>
  <sch:ns prefix="sp" uri="urn:formora:spreadsheet:1"/><sch:ns prefix="core" uri="urn:formora:core:1"/>
  <sch:pattern id="spreadsheet-envelope">
    <sch:rule context="sp:spreadsheet">
      <sch:assert id="SHEET-SPREADSHEET-001" test="@format-version='1.0.0'">Spreadsheet 1.0.0 requires format-version 1.0.0.</sch:assert>
      <sch:assert id="SHEET-SPREADSHEET-002" test="count(core:metadata)=1 and count(sp:sheets)=1">Spreadsheet MUST contain one metadata block and one sheets collection.</sch:assert>
      <sch:assert id="SHEET-SPREADSHEET-003" test="count(sp:sheets/sp:sheet) &gt;= 1">Spreadsheet MUST contain at least one Sheet.</sch:assert>
    </sch:rule>
  </sch:pattern>
  <sch:pattern id="sheet-contract">
    <sch:rule context="sp:sheet">
      <sch:assert id="SHEET-SPREADSHEET-004" test="@id and normalize-space(@name)!=''">Every Sheet MUST have an ID and non-empty name.</sch:assert>
      <sch:assert id="SHEET-SPREADSHEET-005" test="count(core:metadata)=1 and count(sp:schema)=1 and count(sp:data)=1 and count(sp:views)=1">Every Sheet MUST contain one metadata, schema, data, and views container.</sch:assert>
      <sch:assert id="SHEET-SPREADSHEET-006" test="sp:schema/following-sibling::sp:data and sp:data/following-sibling::sp:views">Sheet containers MUST appear in schema, data, views order.</sch:assert>
      <sch:assert id="SHEET-FORMAT-001" test="not(sp:styles or sp:rules)">Spreadsheet 1.0.0 MUST omit reserved styles and rules containers; named styles and conditional formatting are not supported.</sch:assert>
      <sch:assert id="SHEET-SPREADSHEET-007" test="count(sp:schema/sp:table) &gt;= 1">Every Sheet MUST declare at least one Table.</sch:assert>
      <sch:assert id="SHEET-SPREADSHEET-008" test="count(sp:views/sp:view[@type='grid']) &gt;= 1">Every Sheet MUST declare at least one Grid View.</sch:assert>
      <sch:assert id="SHEET-SPREADSHEET-009" test="not(@default-view) or @default-view = sp:views/sp:view/@type">default-view MUST identify a declared View.</sch:assert>
      <sch:assert id="SHEET-FORMULA-001" test="not(@formula-view-ref) or @formula-view-ref = sp:views/sp:view[@type='grid']/@id">formula-view-ref MUST identify a Grid View declared by the same Sheet.</sch:assert>
    </sch:rule>
    <sch:rule context="sp:field[@computed]">
      <sch:assert id="SHEET-FORMULA-002" test="@computed='true' or @computed='false'">computed MUST be true or false.</sch:assert>
    </sch:rule>
    <sch:rule context="sp:value[sp:formula]">
      <sch:assert id="SHEET-FORMULA-003" test="ancestor::sp:sheet/sp:schema/sp:table/sp:field[@id = current()/@field-ref and @computed='true']">A formula Value MUST belong to a computed Field.</sch:assert>
      <sch:assert id="SHEET-FORMULA-004" test="count(sp:formula)=1 and starts-with(normalize-space(sp:formula),'=')">A formula Value MUST contain exactly one formula beginning with '='.</sch:assert>
      <sch:assert id="SHEET-FORMULA-005" test="count(sp:cached-value) &lt;= 1">A formula Value MUST contain no more than one cached-value.</sch:assert>
      <sch:assert id="SHEET-FORMULA-006" test="not(text()[normalize-space(.)!=''])">A formula Value MUST NOT also contain a literal text value.</sch:assert>
    </sch:rule>
    <sch:rule context="sp:value[sp:cached-value and not(sp:formula)]">
      <sch:assert id="SHEET-FORMULA-007" test="false()">cached-value is valid only alongside a formula.</sch:assert>
    </sch:rule>
    <sch:rule context="sp:field[@type='reference']">
      <sch:assert id="SHEET-SPREADSHEET-010" test="@target-sheet-ref and @target-table-ref and @display-field-ref">A reference Field MUST identify target Sheet, Table, and display Field.</sch:assert>
      <sch:assert id="SHEET-SPREADSHEET-011" test="@on-delete='restrict' or @on-delete='clear' or not(@on-delete)">Reference on-delete MUST be restrict or clear.</sch:assert>
      <sch:assert id="SHEET-SPREADSHEET-012" test="/sp:spreadsheet/sp:sheets/sp:sheet/@id = current()/@target-sheet-ref">Reference target Sheet MUST resolve within this Spreadsheet.</sch:assert>
    </sch:rule>
    <sch:rule context="sp:field[@type='enum']">
      <sch:assert id="SHEET-SPREADSHEET-013" test="count(sp:options/sp:option) &gt;= 1">An inline enum dropdown MUST declare at least one option.</sch:assert>
    </sch:rule>
  </sch:pattern>
  <sch:pattern id="spreadsheet-identifiers">
    <sch:rule context="sp:spreadsheet | sp:spreadsheet//*[@id and not(self::sp:option)]">
      <sch:assert id="SHEET-SPREADSHEET-014" test="not(@id = preceding::*/@id) and not(@id = ancestor::*/@id)">Addressable IDs MUST be unique within their Spreadsheet scope.</sch:assert>
    </sch:rule>
  </sch:pattern>
</sch:schema>
