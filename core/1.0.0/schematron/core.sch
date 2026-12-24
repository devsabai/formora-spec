<?xml version="1.0" encoding="UTF-8"?>
<sch:schema xmlns:sch="http://purl.oclc.org/dsdl/schematron" xmlns:core="urn:formora:core:1" queryBinding="xslt">
  <sch:title>Formora Core 1.0.0 semantic rules</sch:title>
  <sch:ns prefix="core" uri="urn:formora:core:1"/>
  <sch:pattern id="root-envelope">
    <sch:rule context="/*">
      <sch:assert id="CORE-ROOT-001" test="@id">Root MUST declare an id.</sch:assert>
      <sch:assert id="CORE-ROOT-002" test="@format-version">Root MUST declare format-version.</sch:assert>
      <sch:assert id="CORE-ROOT-003" test="@core-version-range">Root MUST declare core-version-range.</sch:assert>
      <sch:assert id="CORE-ROOT-004" test="namespace-uri() != 'urn:formora:core:1'">The document root MUST belong to its owning extension namespace, not Core.</sch:assert>
      <sch:assert id="CORE-EXT-001" test="not(core:extensions/core:extension[@namespace = namespace-uri(current())])">The owning root extension MUST NOT be redundantly listed in core:extensions.</sch:assert>
    </sch:rule>
  </sch:pattern>
  <sch:pattern id="manifest">
    <sch:rule context="core:extension">
      <sch:assert id="CORE-EXT-005" test="@namespace">Every extension declaration MUST have a namespace.</sch:assert>
      <sch:assert id="CORE-EXT-005-DUP" test="not(@namespace = preceding-sibling::core:extension/@namespace)">Extension namespaces MUST be unique within a manifest.</sch:assert>
      <sch:assert id="CORE-EXT-006" test="contains(@namespace, ':')">Extension namespace identifiers MUST be absolute URI-like values.</sch:assert>
    </sch:rule>
  </sch:pattern>
  <sch:pattern id="metadata-datetime">
    <sch:rule context="core:metadata/core:created-at | core:metadata/core:modified-at">
      <sch:assert id="CORE-META-003" test="contains(., 'Z') or contains(., '+') or contains(substring(., 11), '-')">Metadata date-time MUST include an explicit timezone offset or Z.</sch:assert>
    </sch:rule>
  </sch:pattern>
</sch:schema>
