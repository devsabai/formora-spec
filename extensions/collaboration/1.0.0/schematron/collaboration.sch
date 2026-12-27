<?xml version="1.0" encoding="UTF-8"?>
<sch:schema xmlns:sch="http://purl.oclc.org/dsdl/schematron"
            xmlns:collab="urn:formora:collaboration:1" xmlns:core="urn:formora:core:1" queryBinding="xslt">
  <sch:ns prefix="collab" uri="urn:formora:collaboration:1"/>
  <sch:ns prefix="core" uri="urn:formora:core:1"/>
  <sch:pattern id="collaboration-integrity">
    <sch:rule context="collab:collaboration">
      <sch:assert id="COLLAB-ROOT-000" test="../core:extensions/core:extension[@namespace = 'urn:formora:collaboration:1']">Collaboration payload MUST be declared in core:extensions.</sch:assert>
      <sch:assert id="COLLAB-ROOT-001" test="@format-version = '1.0.0'">Collaboration payload MUST declare format-version 1.0.0.</sch:assert>
      <sch:assert id="COLLAB-ROOT-002" test="count(collab:suggestion) = count(collab:suggestion[not(@id = preceding-sibling::collab:suggestion/@id)])">Suggestion IDs MUST be unique within the payload.</sch:assert>
    </sch:rule>
    <sch:rule context="collab:suggestion">
      <sch:assert id="COLLAB-SUG-001" test="normalize-space(@author) != ''">Suggestion author MUST be non-empty.</sch:assert>
      <sch:assert id="COLLAB-SUG-002" test="(substring(string(@created-at), string-length(string(@created-at)), 1) = 'Z' or (string-length(string(@created-at)) >= 6 and (substring(string(@created-at), string-length(string(@created-at)) - 5, 1) = '+' or substring(string(@created-at), string-length(string(@created-at)) - 5, 1) = '-') and substring(string(@created-at), string-length(string(@created-at)) - 2, 1) = ':' and translate(substring(string(@created-at), string-length(string(@created-at)) - 4), '0123456789', '') = ':'))">created-at MUST include a timezone.</sch:assert>
      <sch:assert id="COLLAB-SUG-003" test="not(@updated-at) or (substring(string(@updated-at), string-length(string(@updated-at)), 1) = 'Z' or (string-length(string(@updated-at)) >= 6 and (substring(string(@updated-at), string-length(string(@updated-at)) - 5, 1) = '+' or substring(string(@updated-at), string-length(string(@updated-at)) - 5, 1) = '-') and substring(string(@updated-at), string-length(string(@updated-at)) - 2, 1) = ':' and translate(substring(string(@updated-at), string-length(string(@updated-at)) - 4), '0123456789', '') = ':'))">updated-at MUST include a timezone when present.</sch:assert>
      <sch:assert id="COLLAB-SUG-004" test="not(@archived = 'true') or @status != 'pending'">Pending suggestions MUST NOT be archived.</sch:assert>
      <sch:assert id="COLLAB-SUG-005" test="count(collab:operation) = 1">Each suggestion MUST contain exactly one operation.</sch:assert>
      <sch:assert id="COLLAB-SUG-006" test="(@target-kind = 'spreadsheet-cell' and @sheet-id and @record-id and @field-id and not(@target-id)) or (@target-kind != 'spreadsheet-cell' and @target-id)">Spreadsheet cell targets MUST identify Sheet, Record, and Field IDs.</sch:assert>
      <sch:assert id="COLLAB-SUG-007" test="@target-kind != 'document-text-range' or @target-id">Document text-range targets MUST identify their containing stable node through target-id.</sch:assert>
      <sch:assert id="COLLAB-SUG-008" test="@status = 'pending' or @updated-at">Resolved suggestions MUST include updated-at.</sch:assert>
      <sch:assert id="COLLAB-SUG-009" test="@target-kind != 'spreadsheet-record' or (@field-id and @target-id)">Spreadsheet Record Insert targets MUST identify both the Record and Field IDs.</sch:assert>
    </sch:rule>
    <sch:rule context="collab:operation">
      <sch:assert id="COLLAB-OP-001" test="(@action = 'delete' and count(*) = 0) or (@action != 'delete' and count(*) = 1)">Delete MUST have no payload; Insert, Replace, and Format MUST have exactly one payload.</sch:assert>
      <sch:assert id="COLLAB-OP-002" test="not(../@target-kind = 'document-node' and @action = 'insert') or collab:content">Document Insert MUST use collab:content.</sch:assert>
      <sch:assert id="COLLAB-OP-003" test="not(../@target-kind = 'document-node' or ../@target-kind = 'document-text-range') or @action != 'replace' or collab:text">Document Replace MUST use collab:text.</sch:assert>
      <sch:assert id="COLLAB-OP-004" test="not(../@target-kind = 'spreadsheet-record' and @action = 'insert') or collab:value">Spreadsheet Insert MUST use collab:value.</sch:assert>
      <sch:assert id="COLLAB-OP-005" test="not(../@target-kind = 'spreadsheet-cell' and @action = 'replace') or collab:value">Spreadsheet Replace MUST use collab:value.</sch:assert>
      <sch:assert id="COLLAB-OP-006" test="not(@action = 'format') or collab:format">Format MUST use collab:format.</sch:assert>
      <sch:assert id="COLLAB-OP-007" test="(../@target-kind != 'document-text-range' and not(@start or @end)) or (../@target-kind = 'document-text-range' and @action = 'replace' and @start and @end)">Document text-range Replace MUST provide both start and end offsets; other targets MUST NOT.</sch:assert>
      <sch:assert id="COLLAB-OP-008" test="not(../@target-kind = 'document-node' and @action = 'insert') or (collab:content and not(collab:content/*[1]/@id))">Document Insert MUST carry proposed-id in collab:content, not duplicate it as the proposal block's id.</sch:assert>
    </sch:rule>
  </sch:pattern>
</sch:schema>
