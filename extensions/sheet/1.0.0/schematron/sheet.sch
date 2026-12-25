<?xml version="1.0" encoding="UTF-8"?>
<sch:schema xmlns:sch="http://purl.oclc.org/dsdl/schematron" xmlns:sheet="urn:formora:sheet:1" xmlns:core="urn:formora:core:1" queryBinding="xslt">
  <sch:title>Sheet Extension 1.0.0 semantic rules</sch:title>
  <sch:ns prefix="sheet" uri="urn:formora:sheet:1"/><sch:ns prefix="core" uri="urn:formora:core:1"/>
  <sch:pattern id="sheet-root">
    <sch:rule context="sheet:sheet">
      <sch:assert id="SHEET-ROOT-001" test="@format-version = '1.0.0'">Draft Sheet 1.0.0 profile requires format-version 1.0.0.</sch:assert>
      <sch:assert id="SHEET-ROOT-002" test="count(sheet:schema)=1 and count(sheet:data)=1 and count(sheet:views)=1">Sheet MUST contain exactly one schema, data, and views container.</sch:assert>
      <sch:assert id="SHEET-ROOT-003" test="count(core:metadata)=1 and count(core:extensions) &lt;= 1 and count(core:metadata/core:title)=1 and normalize-space(core:metadata/core:title)!=''">Sheet MUST contain one Core metadata block with one non-empty title.</sch:assert>
      <sch:assert id="SHEET-ROOT-004" test="not(@default-view) or @default-view='grid' or @default-view='kanban' or @default-view='gantt'">default-view MUST be grid, kanban, or gantt.</sch:assert>
      <sch:assert id="SHEET-ROOT-005" test="sheet:schema/following-sibling::sheet:data and sheet:data/following-sibling::sheet:views">schema, data, and views MUST appear in canonical order.</sch:assert>
      <sch:assert id="SHEET-ROOT-006" test="not(@default-view) or @default-view = sheet:views/sheet:view/@type">The root default-view MUST match a declared view.</sch:assert>
      <sch:assert id="SHEET-ROOT-007" test="core:metadata/following-sibling::sheet:schema and (not(core:extensions) or core:metadata/following-sibling::core:extensions)">Core metadata MUST precede extension manifest and Sheet payload.</sch:assert>
      <sch:assert id="SHEET-ROOT-008" test="not(core:extensions) or core:extensions/following-sibling::sheet:schema">Core extensions MUST precede Sheet payload.</sch:assert>
    </sch:rule>
    <sch:rule context="sheet:styles | sheet:rules | sheet:analysis | sheet:references">
      <sch:assert id="SHEET-ROOT-009" test="preceding-sibling::sheet:views">Optional presentation/analysis containers MUST follow views.</sch:assert>
    </sch:rule>
  </sch:pattern>
  <sch:pattern id="rules-order">
    <sch:rule context="sheet:rules">
      <sch:assert id="SHEET-ROOT-010" test="not(preceding-sibling::sheet:analysis or preceding-sibling::sheet:references)">rules MUST precede analysis and references.</sch:assert>
    </sch:rule>
  </sch:pattern>
  <sch:pattern id="analysis-order">
    <sch:rule context="sheet:analysis">
      <sch:assert id="SHEET-ROOT-011" test="not(preceding-sibling::sheet:references)">analysis MUST precede references.</sch:assert>
    </sch:rule>
  </sch:pattern>
  <sch:pattern id="tables">
    <sch:rule context="sheet:schema"><sch:assert id="SHEET-SCHEMA-001" test="count(sheet:table) &gt;= 1">Sheet schema MUST declare at least one table.</sch:assert></sch:rule>
    <sch:rule context="sheet:table">
      <sch:assert id="SHEET-SCHEMA-002" test="not(preceding-sibling::sheet:table[translate(normalize-space(@name), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz') = translate(normalize-space(current()/@name), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz')])">Table names MUST be unique after case-insensitive normalization.</sch:assert>
      <sch:assert id="SHEET-SCHEMA-003" test="count(sheet:field) &gt;= 1">Each table MUST define at least one field.</sch:assert>
    </sch:rule>
    <sch:rule context="sheet:field">
      <sch:assert id="SHEET-SCHEMA-004" test="not(preceding-sibling::sheet:field[translate(normalize-space(@name), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz') = translate(normalize-space(current()/@name), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz')])">Field names MUST be unique within a table after case-insensitive normalization.</sch:assert>
      <sch:assert id="SHEET-SCHEMA-005" test="@type='text' or @type='rich-text' or @type='integer' or @type='decimal' or @type='boolean' or @type='date' or @type='time' or @type='date-time' or @type='duration' or @type='currency' or @type='percent' or @type='url' or @type='email' or @type='enum' or @type='reference' or @type='attachment-ref'">Field type MUST be defined by Sheet 1.0.</sch:assert>
    </sch:rule>
    <sch:rule context="sheet:option"><sch:assert id="SHEET-OPTION-001" test="@id and not(@id = preceding-sibling::sheet:option/@id)">Enum option tokens MUST be present and unique within the field.</sch:assert></sch:rule>
    <sch:rule context="sheet:data"><sch:assert id="SHEET-DATA-001" test="count(sheet:table-data) = count(/sheet:sheet/sheet:schema/sheet:table)">There MUST be exactly one table-data for every declared table.</sch:assert></sch:rule>
    <sch:rule context="sheet:table-data">
      <sch:assert id="SHEET-DATA-002" test="@table-ref and /sheet:sheet/sheet:schema/sheet:table/@id = @table-ref">table-ref MUST resolve to a declared table.</sch:assert>
      <sch:assert id="SHEET-DATA-005" test="not(@table-ref = preceding-sibling::sheet:table-data/@table-ref)">A table MUST NOT have duplicate table-data entries.</sch:assert>
    </sch:rule>
    <sch:rule context="sheet:value">
      <sch:let name="tableId" value="ancestor::sheet:table-data[1]/@table-ref"/>
      <sch:assert id="SHEET-DATA-003" test="@field-ref">Every value MUST identify its field by field-ref.</sch:assert>
      <sch:assert id="SHEET-DATA-004" test="@field-ref = /sheet:sheet/sheet:schema/sheet:table[@id = $tableId]/sheet:field/@id">Value field-ref MUST resolve within its table.</sch:assert>
      <sch:assert id="SHEET-DATA-006" test="not(@field-ref = preceding-sibling::sheet:value/@field-ref)">A record MUST NOT contain duplicate values for one field.</sch:assert>
    </sch:rule>
  </sch:pattern>
  <sch:pattern id="identifiers">
    <sch:rule context="//*[@id and not(self::sheet:option)]"><sch:assert id="SHEET-ID-001" test="not(@id = preceding::*/@id) and not(@id = ancestor::*/@id)">Addressable object IDs MUST be unique within the Sheet.</sch:assert></sch:rule>
  </sch:pattern>
  <sch:pattern id="views">
    <sch:rule context="sheet:views">
      <sch:assert id="SHEET-VIEW-001" test="count(sheet:view[@type='grid']) = 1">Exactly one Grid view is required.</sch:assert>
      <sch:assert id="SHEET-VIEW-002" test="count(sheet:view[@type='grid' or @type='kanban' or @type='gantt']) = count(sheet:view)">Only built-in Grid, Kanban, and Gantt view types are allowed in 1.0.</sch:assert>
    </sch:rule>
    <sch:rule context="sheet:view">
      <sch:assert id="SHEET-VIEW-003" test="not(@type = preceding-sibling::sheet:view/@type)">Each built-in view type may occur at most once.</sch:assert>
      <sch:assert id="SHEET-VIEW-004" test="@table-ref = /sheet:sheet/sheet:schema/sheet:table/@id">Every view table-ref MUST resolve.</sch:assert>
    </sch:rule>
  </sch:pattern>
</sch:schema>
