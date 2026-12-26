"""Regenerate validation/rules/coverage.json from the live registry, validators, and tests."""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).parents[1]
registry = json.loads((ROOT / "validation/error-codes/error-codes.json").read_text(encoding="utf-8"))
source_files = [path for path in (ROOT / "tools").glob("*.py") if not path.name.startswith("test_")]
source_files += list(ROOT.rglob("*.sch"))
# The traceability audit validates metadata links; it is not a diagnostic test.
direct_test_files = [
    path for path in (ROOT / "tools").glob("test_*.py")
    if path.name != "test_requirement_traceability.py"
]
vector_files = [
    path for path in (ROOT / "conformance").rglob("*.json")
    if path.name != "manifest.json"
]
manifest = json.loads((ROOT / "conformance/manifest.json").read_text(encoding="utf-8"))
positive_by_code: dict[str, list[str]] = {}
negative_by_code: dict[str, list[str]] = {}
for fixture in manifest.get("fixtures", []):
    expected = fixture.get("expected")
    target = positive_by_code if expected == "valid" else (negative_by_code if expected == "invalid" else None)
    if target is not None:
        for code in fixture.get("rules", []):
            target.setdefault(code, []).append("conformance/" + fixture["path"])


def paths_with_code(paths: list[Path], code: str) -> list[str]:
    return sorted(
        path.relative_to(ROOT).as_posix()
        for path in paths
        if code in path.read_text(encoding="utf-8", errors="ignore")
    )


diagnostics = []
for item in registry["codes"]:
    code = item["code"]
    sources = paths_with_code(source_files, code)
    direct_tests = paths_with_code(direct_test_files, code)
    vector_tests = paths_with_code(vector_files, code)
    positive_tests = sorted(positive_by_code.get(code, []))
    negative_tests = sorted(negative_by_code.get(code, []))
    tests = sorted(set(direct_tests + vector_tests + positive_tests + negative_tests))
    if item["status"] == "deprecated":
        status, planned = "deprecated", None
    elif not sources:
        status = "pending"
        planned = "WP-5" if code.startswith("CORE-PRES-") else ("WP-6" if code.startswith("CORE-SEC-") else "WP-4")
    elif direct_tests or negative_tests or vector_tests:
        status, planned = "covered", None
    elif positive_tests:
        status, planned = "positive-only", "WP-4"
    else:
        status, planned = "implemented-untested", "WP-4"
    record = {
        "code": code,
        "owner": item["owner"],
        "severity": item["severity"],
        "registryStatus": item["status"],
        "coverageStatus": status,
        "sourcePaths": sources,
        "testPaths": tests,
        "directTestPaths": direct_tests,
        "positivePaths": positive_tests,
        "negativePaths": negative_tests,
        "vectorPaths": vector_tests,
    }
    if planned:
        record["plannedWorkPackage"] = planned
    if item["status"] == "deprecated":
        record["notes"] = "Recognized for historical reports; current validators MUST NOT emit this code."
    elif status == "implemented-untested":
        record["notes"] = "A validator/rule emits this code, but no direct conformance vector currently asserts it."
    elif status == "positive-only":
        record["notes"] = "A positive fixture exercises the rule, but no negative fixture or direct test asserts its diagnostic path."
    elif status == "pending":
        record["notes"] = "Implementation is assigned to the stated Work Package; this code is not yet emitted by a current validator."
    diagnostics.append(record)

areas = [
    {
        "id": "core-version-compatibility",
        "title": "Core version range and compatibility",
        "status": "covered",
        "artifacts": ["core/1.0.0/specification.md", "tools/core_compatibility.py", "conformance/core/version-range-vectors.json"],
        "testPaths": ["tools/test_core_compatibility.py"],
        "notes": "SemVer, range grammar/satisfiability, read/write compatibility, and stable diagnostic codes have direct tests."
    },
    {
        "id": "extension-dependency-resolution",
        "title": "Extension dependency resolution",
        "status": "covered",
        "artifacts": ["core/1.0.0/specification.md", "tools/core_compatibility.py", "spec-index.json"],
        "testPaths": ["tools/test_core_compatibility.py"],
        "notes": "Required/optional dependencies, Draft selection, transitive graph, cycles, duplicate namespaces, and index/manifest consistency have direct tests."
    },
    {
        "id": "document-format-semantics",
        "title": "Document content and semantic constraints",
        "status": "partial",
        "artifacts": ["extensions/document/1.0.0/specification.md", "extensions/document/1.0.0/schemas/document.xsd", "extensions/document/1.0.0/schematron/document.sch", "tools/document_semantics.py"],
        "testPaths": ["tools/test_document_semantics.py", "conformance/manifest.json"],
        "notes": "Core Document semantics are tested; many individual Schematron assertions still need direct negative vectors."
    },
    {
        "id": "sheet-formula-language",
        "title": "Sheet Formula Language",
        "status": "covered",
        "artifacts": ["extensions/sheet/1.0.0/formula-language.md", "tools/formula_language.py", "conformance/sheet/formula-vectors.json"],
        "testPaths": ["tools/test_formula_language.py"],
        "notes": "Grammar, precedence, Decimal arithmetic, standard functions, date/time context, references, errors, and cycle detection are executable."
    },
    {
        "id": "sheet-data-and-views",
        "title": "Sheet typed data, references, and views",
        "status": "partial",
        "artifacts": ["extensions/sheet/1.0.0/specification.md", "extensions/sheet/1.0.0/schematron/sheet.sch", "tools/sheet_semantics.py"],
        "testPaths": ["tools/test_sheet_semantics.py", "conformance/sheet/semantic-vectors.json"],
        "notes": "Typed values, required/unique fields, formula binding/cycles, and default views are tested; style/rule/chart/pivot and several structural assertions remain."
    },
    {
        "id": "validation-report-contract",
        "title": "Validation report, status, stages, and severity",
        "status": "partial",
        "artifacts": ["validation/reports/validation-report.md", "validation/reports/validation-report.xsd", "validation/reports/validation-report.sch", "tools/validation_contract.py", "tools/validation_report.py"],
        "testPaths": ["tools/test_validation_report.py", "tools/test_validation_report_builder.py", "conformance/validation/report-vectors.json"],
        "notes": "Reference report semantics and fixtures are implemented; full XSD/Schematron integration awaits CI."
    },
    {
        "id": "error-code-registry",
        "title": "Diagnostic code lifecycle and coverage",
        "status": "partial",
        "artifacts": ["validation/error-codes/error-codes.json", "validation/error-codes/error-codes.schema.json", "validation/rules/coverage.json"],
        "testPaths": ["tools/test_core_compatibility.py", "tools/test_validation_report.py", "tools/test_validation_coverage.py"],
        "notes": "Unique codes, severity agreement, deprecation replacements, and path coverage are checked; some Schematron assertions still lack direct vectors."
    },
    {
        "id": "xml-security",
        "title": "XML security and resource limits",
        "status": "pending",
        "artifacts": ["core/1.0.0/specification.md", "tools/validate_repo.py"],
        "testPaths": ["conformance/preservation/unsafe-doctype.xml"],
        "notes": "Adversarial entity, XInclude, depth, size, expansion, and resource-limit suite is assigned to WP-6."
    },
    {
        "id": "unknown-content-preservation",
        "title": "Unknown XML content preservation",
        "status": "pending",
        "artifacts": ["core/1.0.0/specification.md", "conformance/preservation/README.md"],
        "testPaths": ["conformance/preservation/unknown-content-roundtrip.xml"],
        "notes": "A preservation-capable Reader/Writer round-trip harness is assigned to WP-5."
    },
    {
        "id": "independent-interoperability",
        "title": "Independent implementation review",
        "status": "pending",
        "artifacts": ["FORMORA.md", "conformance/README.md"],
        "testPaths": [],
        "notes": "Independent implementer review is assigned to WP-7."
    },
    {
        "id": "license-and-release-policy",
        "title": "License, IP, trademark, and release policy",
        "status": "pending",
        "artifacts": ["RELEASE-READINESS.md"],
        "testPaths": [],
        "notes": "Policy and provenance review are assigned to WP-8; final release is WP-9."
    }
]

matrix = {
    "schemaVersion": "1.0.0",
    "status": "draft",
    "updated": "2026-12-24",
    "areas": areas,
    "diagnosticCodes": diagnostics,
}
(ROOT / "validation/rules/coverage.json").write_text(
    json.dumps(matrix, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8",
)
print(f"Updated {len(diagnostics)} diagnostic codes: {dict(Counter(item['coverageStatus'] for item in diagnostics))}")
