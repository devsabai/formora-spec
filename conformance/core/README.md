# Core Conformance Fixtures

| Fixture | Expected | Rule |
|---|---|---|
| valid-envelope.xml | valid | CORE-ROOT-001..004 |
| invalid-missing-core-range.xml | invalid | CORE-ROOT-003 |
| invalid-root-core-namespace.xml | invalid | CORE-ROOT-004 |
| valid-extension-manifest.xml | valid | CORE-EXT-001..005 |
| version-range-vectors.json | SemVer range test vectors | CORE-VERSION-001..005 |

The XML fixtures are checked by Core XSD/Schematron. The version-range vectors are consumed by the semantic unit-test suite in `tools/test_core_compatibility.py`. Dependency graph tests cover explicit Draft selection, required and optional dependencies, and cycle rejection. XML schemas alone cannot prove compatibility-range satisfiability or dependency graph behavior.
