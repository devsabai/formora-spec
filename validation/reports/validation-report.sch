<?xml version="1.0" encoding="UTF-8"?>
<sch:schema xmlns:sch="http://purl.oclc.org/dsdl/schematron"
            xmlns:core="urn:formora:core:1"
            queryBinding="xslt">
  <sch:title>Formora Validation Report 1.0.0</sch:title>
  <sch:ns prefix="core" uri="urn:formora:core:1"/>

  <sch:pattern id="report-structure">
    <sch:rule context="core:validation-report/core:stage">
      <sch:assert id="CORE-REPORT-001" test="not(@id = preceding-sibling::core:stage/@id)">Stage identifiers MUST be unique within a report.</sch:assert>
    </sch:rule>
    <sch:rule context="core:validation-report/core:issue">
      <sch:assert id="CORE-REPORT-002" test="@stage = ../core:stage/@id">Every issue MUST reference a declared validation stage.</sch:assert>
    </sch:rule>
    <sch:rule context="core:validation-report/core:summary">
      <sch:assert id="CORE-REPORT-003" test="number(@error-count) = count(../core:issue[@severity='error']) and number(@warning-count) = count(../core:issue[@severity='warning']) and number(@info-count) = count(../core:issue[@severity='info'])">Summary counts MUST equal the number of issues at each severity.</sch:assert>
    </sch:rule>
  </sch:pattern>

  <sch:pattern id="report-status">
    <sch:rule context="core:validation-report">
      <sch:assert id="CORE-REPORT-004" test="@status != 'invalid' or count(core:issue[@severity='error']) &gt; 0">An invalid report MUST contain at least one error-severity issue.</sch:assert>
      <sch:assert id="CORE-REPORT-005" test="@status != 'valid' or (count(core:issue[@severity='error']) = 0 and count(core:stage[@required='true' and @status != 'passed']) = 0)">A valid report MUST have no error issues and every required stage MUST pass.</sch:assert>
      <sch:assert id="CORE-REPORT-006" test="@status != 'indeterminate' or (count(core:issue[@severity='error']) = 0 and count(core:stage[@required='true' and @status != 'passed']) &gt; 0)">An indeterminate report MUST have no error issues and at least one incomplete required stage.</sch:assert>
      <sch:assert id="CORE-REPORT-007" test="(@profile = 'custom') or (count(core:stage[@id='secure-parse' and @required='true']) = 1 and count(core:stage[@id='core-envelope' and @required='true']) = 1 and count(core:stage[@id='core-compatibility' and @required='true']) = 1 and count(core:stage[@id='extension-dependencies' and @required='true']) = 1 and count(core:stage[@id='xsd' and @required='true']) = 1 and count(core:stage[@id='schematron' and @required='true']) = 1 and count(core:stage[@id='semantic' and @required='true']) = 1 and (@profile != 'write' or count(core:stage[@id='preservation' and @required='true']) = 1) and (@profile != 'calculation' or count(core:stage[@id='formula-calculation' and @required='true']) = 1))">The declared profile MUST include all of its required validation stages.</sch:assert>
      <sch:assert id="CORE-REPORT-009" test="(not(core:stage[@id='secure-parse'] and core:stage[@id='core-envelope']) or count(core:stage[@id='secure-parse']/following-sibling::core:stage[@id='core-envelope']) = 1) and (not(core:stage[@id='core-envelope'] and core:stage[@id='core-compatibility']) or count(core:stage[@id='core-envelope']/following-sibling::core:stage[@id='core-compatibility']) = 1) and (not(core:stage[@id='core-compatibility'] and core:stage[@id='extension-dependencies']) or count(core:stage[@id='core-compatibility']/following-sibling::core:stage[@id='extension-dependencies']) = 1) and (not(core:stage[@id='extension-dependencies'] and core:stage[@id='xsd']) or count(core:stage[@id='extension-dependencies']/following-sibling::core:stage[@id='xsd']) = 1) and (not(core:stage[@id='xsd'] and core:stage[@id='schematron']) or count(core:stage[@id='xsd']/following-sibling::core:stage[@id='schematron']) = 1) and (not(core:stage[@id='schematron'] and core:stage[@id='semantic']) or count(core:stage[@id='schematron']/following-sibling::core:stage[@id='semantic']) = 1) and (not(core:stage[@id='semantic'] and core:stage[@id='preservation']) or count(core:stage[@id='semantic']/following-sibling::core:stage[@id='preservation']) = 1) and (not(core:stage[@id='semantic'] and core:stage[@id='formula-calculation']) or count(core:stage[@id='semantic']/following-sibling::core:stage[@id='formula-calculation']) = 1) and (not(core:stage[@id='preservation'] and core:stage[@id='formula-calculation']) or count(core:stage[@id='preservation']/following-sibling::core:stage[@id='formula-calculation']) = 1)">Validation stages MUST follow the normative processing order.</sch:assert>
      <sch:assert id="CORE-REPORT-010" test="contains(@generated-at, 'Z') or contains(substring(@generated-at, string-length(@generated-at) - 5), '+') or contains(substring(@generated-at, string-length(@generated-at) - 5), '-')">generated-at MUST include an explicit UTC offset.</sch:assert>
      <sch:assert id="CORE-REPORT-011" test="count(core:issue[@code='CORE-VAL-002' and @severity='info']) &gt;= count(core:stage[@status='skipped' and @required='false'])">Every skipped optional stage MUST have a matching CORE-VAL-002 informational issue.</sch:assert>


    </sch:rule>
  </sch:pattern>
</sch:schema>
