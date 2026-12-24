# Core Conformance Fixtures

| Fixture | Expected | Rule |
|---|---|---|
| valid-envelope.xml | valid | CORE-ROOT-001..004 |
| invalid-missing-core-range.xml | invalid | CORE-ROOT-003 |
| invalid-root-core-namespace.xml | invalid | CORE-ROOT-004 |
| valid-extension-manifest.xml | valid | CORE-EXT-001..005 |

The fixtures are intended for Core XSD/Schematron and compatibility parser tests. Version-range satisfiability and dependency-cycle tests require semantic test code in addition to XML schemas.
