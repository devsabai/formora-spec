<?xml version="1.0" encoding="UTF-8"?>
<sch:schema xmlns:sch="http://purl.oclc.org/dsdl/schematron" xmlns:doc="urn:formora:document:1" xmlns:core="urn:formora:core:1" queryBinding="xslt">
  <sch:title>Document Extension 1.0.0 semantic rules</sch:title>
  <sch:ns prefix="doc" uri="urn:formora:document:1"/><sch:ns prefix="core" uri="urn:formora:core:1"/>
  <sch:pattern id="document-root">
    <sch:rule context="doc:document">
      <sch:assert id="DOC-ROOT-001" test="@format-version = '1.0.0'">Draft Document 1.0.0 profile requires format-version 1.0.0.</sch:assert>
      <sch:assert id="DOC-ROOT-002" test="count(doc:sections) = 1">Document MUST contain exactly one sections container.</sch:assert>
      <sch:assert id="DOC-ROOT-003" test="count(doc:styles) &lt;= 1 and count(doc:numbering) &lt;= 1">styles and numbering containers are singleton.</sch:assert>
      <sch:assert id="DOC-ROOT-004" test="count(core:metadata) = 1 and count(core:extensions) &lt;= 1">Document MUST contain exactly one Core metadata container and at most one extension manifest.</sch:assert>
      <sch:assert id="DOC-ORDER-001" test="not(doc:styles) or ((not(doc:numbering) or doc:styles/following-sibling::doc:numbering) and doc:styles/following-sibling::doc:sections)">styles MUST precede numbering and sections.</sch:assert>
      <sch:assert id="DOC-ORDER-002" test="not(doc:numbering) or doc:numbering/following-sibling::doc:sections">numbering MUST precede sections.</sch:assert>
    </sch:rule>
  </sch:pattern>
  <sch:pattern id="sections">
    <sch:rule context="doc:sections"><sch:assert id="DOC-SEC-001" test="count(doc:section) &gt;= 1">A Document MUST contain at least one section.</sch:assert></sch:rule>
  </sch:pattern>
  <sch:pattern id="identifiers">
    <sch:rule context="//*[@id]"><sch:assert id="DOC-ID-001" test="not(@id = preceding::*/@id) and not(@id = ancestor::*/@id)">IDs MUST be unique within the Document.</sch:assert></sch:rule>
  </sch:pattern>
</sch:schema>
