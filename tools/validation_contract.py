"""Reference validation rules for Formora Validation Report 1.0."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Mapping

CORE = "{urn:formora:core:1}"
STAGE_ORDER = (
    "secure-parse",
    "core-envelope",
    "core-compatibility",
    "extension-dependencies",
    "xsd",
    "schematron",
    "semantic",
    "preservation",
    "formula-calculation",
)
PROFILE_REQUIRED = {
    "read": STAGE_ORDER[:7],
    "write": STAGE_ORDER[:8],
    "calculation": STAGE_ORDER[:7] + ("formula-calculation",),
}


def _children(node: Any, name: str) -> list[Any]:
    return [child for child in list(node) if child.tag == CORE + name]


def validate_error_registry(registry: Mapping[str, Any]) -> list[tuple[str, str]]:
    issues: list[tuple[str, str]] = []
    codes = registry.get("codes", [])
    by_code: dict[str, Mapping[str, Any]] = {}
    for item in codes:
        code = item.get("code", "")
        if code in by_code:
            issues.append(("CORE-VAL-001", f"Duplicate Error Code Registry entry {code!r}."))
        by_code[code] = item
    for code, item in by_code.items():
        if item.get("status") == "deprecated":
            replacement = item.get("replacedBy")
            if not replacement or replacement not in by_code or replacement == code or by_code.get(replacement, {}).get("status") != "active":
                issues.append(("CORE-VAL-001", f"Deprecated code {code!r} has an invalid replacement."))
    return issues


def validate_report(root: Any, registry: Mapping[str, Any]) -> list[tuple[str, str]]:
    issues: list[tuple[str, str]] = []

    def add(code: str, message: str) -> None:
        item = (code, message)
        if item not in issues:
            issues.append(item)

    if root.tag != CORE + "validation-report":
        return [("CORE-VAL-001", "Expected core:validation-report root.")]

    stage_nodes = _children(root, "stage")
    issue_nodes = _children(root, "issue")
    summaries = _children(root, "summary")
    profile = root.get("profile", "")
    status = root.get("status", "")
    registry_by_code = {item.get("code"): item for item in registry.get("codes", [])}

    stage_by_id: dict[str, Any] = {}
    for stage in stage_nodes:
        stage_id = stage.get("id", "")
        if stage_id in stage_by_id:
            add("CORE-REPORT-001", f"Duplicate stage identifier {stage_id!r}.")
        stage_by_id[stage_id] = stage

    ranks = {stage_id: index for index, stage_id in enumerate(STAGE_ORDER)}
    observed_ranks = [ranks[stage.get("id", "")] for stage in stage_nodes if stage.get("id", "") in ranks]
    if observed_ranks != sorted(observed_ranks):
        add("CORE-REPORT-009", "Validation stages are not in normative processing order.")

    required_stage_ids = PROFILE_REQUIRED.get(profile, ())
    incomplete_required = False
    for stage_id in required_stage_ids:
        stage = stage_by_id.get(stage_id)
        if stage is None or stage.get("required") != "true":
            add("CORE-REPORT-007", f"Profile {profile!r} requires stage {stage_id!r}.")
            incomplete_required = True
        elif stage.get("status") != "passed":
            incomplete_required = True

    for stage in stage_nodes:
        if stage.get("required") == "true" and stage.get("status") != "passed":
            incomplete_required = True

    counts = {"error": 0, "warning": 0, "info": 0}
    for stage in stage_nodes:
        if stage.get("status") == "skipped" and stage.get("required") == "false":
            has_skip_info = any(
                issue.get("code") == "CORE-VAL-002" and issue.get("stage") == stage.get("id")
                for issue in issue_nodes
            )
            if not has_skip_info:
                add("CORE-REPORT-011", f"Skipped optional stage {stage.get('id')!r} requires CORE-VAL-002 info.")
    for issue in issue_nodes:
        code = issue.get("code", "")
        severity = issue.get("severity", "")
        stage_id = issue.get("stage", "")
        if stage_id not in stage_by_id:
            add("CORE-REPORT-002", f"Issue {code!r} refers to undeclared stage {stage_id!r}.")
        registry_item = registry_by_code.get(code)
        if (registry_item is None or registry_item.get("status") == "retired"
                or registry_item.get("severity") != severity):
            add("CORE-REPORT-008", f"Issue code {code!r} is unknown, retired, or has a severity mismatch.")
        if severity in counts:
            counts[severity] += 1

    if len(summaries) != 1:
        add("CORE-REPORT-003", "Report must contain exactly one summary.")
    else:
        summary = summaries[0]
        for severity, attribute in (
            ("error", "error-count"),
            ("warning", "warning-count"),
            ("info", "info-count"),
        ):
            try:
                actual = int(summary.get(attribute, "-1"))
            except ValueError:
                actual = -1
            if actual != counts[severity]:
                add("CORE-REPORT-003", f"Summary {attribute} does not match issue count.")

    has_errors = counts["error"] > 0
    expected_status = "invalid" if has_errors else ("indeterminate" if incomplete_required else "valid")
    if status != expected_status:
        code = {
            "invalid": "CORE-REPORT-004",
            "valid": "CORE-REPORT-005",
            "indeterminate": "CORE-REPORT-006",
        }.get(status, "CORE-REPORT-006")
        add(code, f"Report status {status!r} does not match issues and required stage outcomes; expected {expected_status!r}.")

    generated_at = root.get("generated-at", "")
    try:
        parsed = datetime.fromisoformat(generated_at.replace("Z", "+00:00"))
        if parsed.tzinfo is None or parsed.utcoffset() is None:
            raise ValueError("timezone required")
    except ValueError:
        add("CORE-REPORT-010", "generated-at must be a valid ISO 8601 date-time with an explicit UTC offset.")

    return issues

def validate_coverage_matrix(
    matrix: Mapping[str, Any],
    registry: Mapping[str, Any],
    repository_root: Path,
) -> list[tuple[str, str]]:
    issues: list[tuple[str, str]] = []

    def add(message: str) -> None:
        issues.append(("CORE-VAL-001", message))

    registry_by_code = {item.get("code"): item for item in registry.get("codes", [])}
    records = matrix.get("diagnosticCodes", [])
    coverage_by_code = {item.get("code"): item for item in records}
    if len(coverage_by_code) != len(records):
        add("Coverage matrix contains duplicate diagnostic code records.")
    if set(coverage_by_code) != set(registry_by_code):
        missing = sorted(set(registry_by_code) - set(coverage_by_code))
        extra = sorted(set(coverage_by_code) - set(registry_by_code))
        add(f"Coverage matrix/registry code set mismatch; missing={missing}, extra={extra}.")

    source_files = [path for path in (repository_root / "tools").glob("*.py") if not path.name.startswith("test_")]
    source_files += list(repository_root.rglob("*.sch"))
    # The traceability audit validates metadata links; it is not a diagnostic test.
    direct_test_files = [
        path for path in (repository_root / "tools").glob("test_*.py")
        if path.name != "test_requirement_traceability.py"
    ]
    vector_files = [
        path for path in (repository_root / "conformance").rglob("*.json")
        if path.name != "manifest.json"
    ]
    manifest = __import__("json").loads(
        (repository_root / "conformance/manifest.json").read_text(encoding="utf-8")
    )
    positive_by_code: dict[str, set[str]] = {}
    negative_by_code: dict[str, set[str]] = {}
    for fixture in manifest.get("fixtures", []):
        target = positive_by_code if fixture.get("expected") == "valid" else (
            negative_by_code if fixture.get("expected") == "invalid" else None
        )
        if target is not None:
            for code in fixture.get("rules", []):
                target.setdefault(code, set()).add("conformance/" + fixture["path"])

    def matching(paths: list[Path], code: str) -> set[str]:
        return {
            path.relative_to(repository_root).as_posix()
            for path in paths
            if code in path.read_text(encoding="utf-8", errors="ignore")
        }

    for code, item in coverage_by_code.items():
        registry_item = registry_by_code.get(code)
        if registry_item is None:
            continue
        if item.get("owner") != registry_item.get("owner") or item.get("severity") != registry_item.get("severity"):
            add(f"Coverage metadata for {code} does not match the Error Code Registry.")
        if item.get("registryStatus") != registry_item.get("status"):
            add(f"Coverage registryStatus for {code} is stale.")
        source_paths = set(item.get("sourcePaths", []))
        test_paths = set(item.get("testPaths", []))
        direct_paths = set(item.get("directTestPaths", []))
        positive_paths = set(item.get("positivePaths", []))
        negative_paths = set(item.get("negativePaths", []))
        vector_paths = set(item.get("vectorPaths", []))
        all_paths = source_paths | test_paths | direct_paths | positive_paths | negative_paths | vector_paths
        for relative in all_paths:
            if not (repository_root / relative).is_file():
                add(f"Coverage path for {code} does not exist: {relative}")
        actual_sources = matching(source_files, code)
        actual_direct = matching(direct_test_files, code)
        actual_vectors = matching(vector_files, code)
        actual_positive = positive_by_code.get(code, set())
        actual_negative = negative_by_code.get(code, set())
        actual_tests = actual_direct | actual_vectors | actual_positive | actual_negative
        if (source_paths != actual_sources or test_paths != actual_tests or direct_paths != actual_direct
                or positive_paths != actual_positive or negative_paths != actual_negative or vector_paths != actual_vectors):
            add(f"Coverage source/test paths for {code} are stale.")
        status = item.get("coverageStatus")
        if registry_item.get("status") in {"deprecated", "retired"}:
            if status != "deprecated":
                add(f"Non-active registry code {code} MUST be marked deprecated in coverage.")
            continue
        if not actual_sources:
            expected_status = "pending"
        elif actual_direct or actual_negative or actual_vectors:
            expected_status = "covered"
        elif actual_positive:
            expected_status = "positive-only"
        else:
            expected_status = "implemented-untested"
        if status != expected_status:
            add(f"Coverage status for {code} is {status!r}; expected {expected_status!r}.")
        if status in ("pending", "positive-only", "implemented-untested") and not item.get("plannedWorkPackage"):
            add(f"Incomplete diagnostic code {code} must identify its planned Work Package.")

    area_ids: set[str] = set()
    for area in matrix.get("areas", []):
        area_id = area.get("id", "")
        if area_id in area_ids:
            add(f"Coverage matrix contains duplicate area id {area_id!r}.")
        area_ids.add(area_id)
        for relative in area.get("artifacts", []) + area.get("testPaths", []):
            if not (repository_root / relative).is_file():
                add(f"Coverage area {area_id!r} references missing artifact {relative!r}.")
    return issues
