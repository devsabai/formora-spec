<?xml version="1.0" encoding="UTF-8"?>
<sch:schema xmlns:sch="http://purl.oclc.org/dsdl/schematron"
            xmlns:collab="urn:formora:collaboration:1" xmlns:core="urn:formora:core:1" queryBinding="xslt2">
  <sch:ns prefix="collab" uri="urn:formora:collaboration:1"/>
  <sch:ns prefix="core" uri="urn:formora:core:1"/>
  <sch:pattern id="collaboration-integrity">
    <sch:rule context="collab:collaboration">
      <sch:assert id="COLLAB-ROOT-000" test="../core:extensions/core:extension[@namespace = 'urn:formora:collaboration:1']">Collaboration payload MUST be declared in core:extensions.</sch:assert>
      <sch:assert id="COLLAB-ROOT-001" test="@format-version = '1.0.0'">Collaboration payload MUST declare format-version 1.0.0.</sch:assert>
      <sch:assert id="COLLAB-ROOT-002" test="count(collab:suggestion/@id) = count(distinct-values(collab:suggestion/@id))">Suggestion IDs MUST be unique within the payload.</sch:assert>
    </sch:rule>
    <sch:rule context="collab:suggestion">
      <sch:assert id="COLLAB-SUG-001" test="normalize-space(@author) != ''">Suggestion author MUST be non-empty.</sch:assert>
      <sch:assert id="COLLAB-SUG-002" test="matches(string(@created-at), '(Z|[+-][0-9]{2}:[0-9]{2})$')">created-at MUST include a timezone.</sch:assert>
      <sch:assert id="COLLAB-SUG-003" test="not(@updated-at) or matches(string(@updated-at), '(Z|[+-][0-9]{2}:[0-9]{2})$')">updated-at MUST include a timezone when present.</sch:assert>
      <sch:assert id="COLLAB-SUG-004" test="not(@archived = 'true') or @status != 'pending'">Pending suggestions MUST NOT be archived.</sch:assert>
      <sch:assert id="COLLAB-SUG-005" test="count(collab:operation) = 1">Each suggestion MUST contain exactly one operation.</sch:assert>
      <sch:assert id="COLLAB-SUG-006" test="(@target-kind = 'spreadsheet-cell' and @sheet-id and @record-id and @field-id and not(@target-id)) or (@target-kind != 'spreadsheet-cell' and @target-id)">Spreadsheet cell targets MUST identify Sheet, Record, and Field IDs.</sch:assert>
      <sch:assert id="COLLAB-SUG-007" test="@target-kind != 'document-text-range' or @target-id">Document text-range targets MUST identify their containing stable node through target-id.</sch:assert>
    </sch:rule>
  </sch:pattern>
</sch:schema>
