# Collaboration 1.0 Cross-Format Conformance

This directory contains full owning-format fixtures for `.fdocument` and `.fspreadsheet` with the optional Collaboration 1.0 payload declared in `core:extensions`. Each fixture also contains a foreign metadata element used to detect accidental loss of unknown extension content.

- `valid-document.fdocument` — Document 1.0 + Collaboration 1.0.
- `valid-spreadsheet.fspreadsheet` — multi-Sheet Spreadsheet 1.0 + Collaboration 1.0.
- `vectors.json` — machine-readable operation and lifecycle scenario inventory.

The executable maintainer reference adapter is `tools/collaboration_conformance.py`; tests are in `tools/test_collaboration_conformance.py` and `tools/test_collaboration_schematron.py`. The adapter is deliberately not an Application implementation and is not a dependency for external AI consumers.

Run from the repository root:

```bash
.venv/bin/python -m unittest discover -s tools -p 'test_collaboration_*.py' -v
.venv/bin/python tools/validate_repo.py
```

Coverage includes all four operations for both formats, Unicode text-range replacement, composite Spreadsheet cell identity, stale-snapshot conflicts, Reject/Archive, resolved-only cleanup, explicit Pending purge, failure atomicity, unknown extension preservation, and Parse-Edit-Serialize-Reload checks.

Passing these tests validates the published contract and this reference adapter. It does not prove interoperability with independent Reader/Writer implementations or the Formora Application; those remain separate release-readiness gates.
