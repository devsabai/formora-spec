#!/usr/bin/env python3
"""Generate a conservative requirement-to-artifact traceability audit.

Diagnostic links are candidates based on the stable requirement family prefix.
They are deliberately not marked verified: a human must confirm semantic scope.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIREMENT_RE = re.compile(r"\*\*(REQ-[A-Z0-9-]+)\*\*\s*(.*)")
NORMATIVE_RE = re.compile(r"\b(?:MUST(?: NOT)?|SHOULD(?: NOT)?|MAY)\b")
SPECIFICATIONS = [
    "core/1.0.0/specification.md",
    "extensions/document/1.0.0/specification.md",
    "extensions/spreadsheet/1.0.0/specification.md",
    "extensions/collaboration/1.0.0/specification.md",
    "validation/reports/validation-report.md",
]
FAMILY_ALIASES = {"VER": "VERSION"}


def build() -> dict:
    registry = json.loads((ROOT / "validation/error-codes/error-codes.json").read_text(encoding="utf-8"))
    coverage = json.loads((ROOT / "validation/rules/coverage.json").read_text(encoding="utf-8"))
    assertion_inventory = json.loads((ROOT / "validation/rules/assertion-inventory.json").read_text(encoding="utf-8"))
    reviewed = json.loads((ROOT / "validation/rules/requirement-traceability-reviewed.json").read_text(encoding="utf-8"))
    reviewed_by_id: dict[str, list[dict]] = {}
    for mapping in reviewed["mappings"]:
        reviewed_by_id.setdefault(mapping["requirementId"], []).append(mapping)
    dispositions_by_id: dict[str, list[dict]] = {}
    for disposition in reviewed.get("dispositions", []):
        dispositions_by_id.setdefault(disposition["requirementId"], []).append(disposition)
    coverage_by_code = {item["code"]: item for item in coverage["diagnosticCodes"]}
    codes_by_family: dict[str, list[str]] = {}
    for item in registry["codes"]:
        parts = item["code"].split("-")
        if len(parts) >= 3 and parts[0] == "CORE":
            codes_by_family.setdefault(parts[1], []).append(item["code"])

    requirements = []
    normative_inventory = []
    for relative in SPECIFICATIONS:
        path = ROOT / relative
        lines = path.read_text(encoding="utf-8").splitlines()
        count = 0
        for line_number, line in enumerate(lines, 1):
            if NORMATIVE_RE.search(line):
                count += len(NORMATIVE_RE.findall(line))
            match = REQUIREMENT_RE.search(line)
            if not match:
                continue
            requirement_id, statement = match.groups()
            family = requirement_id.removeprefix("REQ-CORE-").split("-")[0]
            family = FAMILY_ALIASES.get(family, family)
            candidate_codes = sorted(codes_by_family.get(family, []))
            linked = []
            for code in candidate_codes:
                record = coverage_by_code.get(code, {})
                linked.append({
                    "code": code,
                    "registryStatus": next((item["status"] for item in registry["codes"] if item["code"] == code), "unknown"),
                    "coverageStatus": record.get("coverageStatus", "untracked"),
                    "ruleSourcePaths": [item for item in record.get("sourcePaths", []) if item.endswith(".sch")],
                    "implementationSourcePaths": [item for item in record.get("sourcePaths", []) if not item.endswith(".sch")],
                    "testPaths": sorted(set(record.get("directTestPaths", [])) | set(record.get("positivePaths", [])) | set(record.get("negativePaths", [])) | set(record.get("vectorPaths", []))),
                })
            reviewed_mappings = reviewed_by_id.get(requirement_id, [])
            requirements.append({
                "id": requirement_id,
                "source": relative,
                "line": line_number,
                "statement": statement.strip(),
                "candidateDiagnosticLinks": linked,
                "reviewedMappings": reviewed_mappings,
                "reviewedDispositions": dispositions_by_id.get(requirement_id, []),
                "mappingStatus": ("reviewed-complete" if any(item["scope"] == "complete" for item in reviewed_mappings) else "reviewed-partial") if reviewed_mappings else ("reviewed-disposition" if dispositions_by_id.get(requirement_id) else ("candidate-family-match-needs-review" if linked else "no-family-diagnostic-match")),
            })
        normative_inventory.append({
            "source": relative,
            "requirementIdCount": sum(item["source"] == relative for item in requirements),
            "normativeKeywordOccurrences": count,
        })

    # Reviewed links must point to an exact assertion record and its existing evidence.
    assertions_by_code = {item["code"]: item for item in assertion_inventory["assertions"]}
    requirement_by_id = {item["id"]: item for item in requirements}
    for mapping in reviewed["mappings"]:
        if mapping["requirementId"] not in requirement_by_id:
            raise ValueError(f"Unknown reviewed requirement: {mapping['requirementId']}")
        assertion = assertions_by_code.get(mapping["code"])
        if assertion is None:
            raise ValueError(f"Reviewed mapping references unknown assertion code: {mapping['code']}")
        if assertion.get("requirement") != mapping["requirementFragment"]:
            raise ValueError(f"Reviewed fragment does not exactly match assertion inventory: {mapping['code']}")
        if assertion.get("sourcePath") != mapping["ruleSourcePath"]:
            raise ValueError(f"Reviewed rule path does not match assertion inventory: {mapping['code']}")
        if sorted(mapping["testPaths"]) != sorted(assertion.get("testPaths", [])):
            raise ValueError(f"Reviewed test paths do not match assertion inventory: {mapping['code']}")
        if mapping["scope"] not in {"partial", "complete"}:
            raise ValueError(f"Invalid reviewed mapping scope: {mapping['scope']}")
        for relative in [mapping["ruleSourcePath"], *mapping["testPaths"]]:
            if not (ROOT / relative).is_file():
                raise ValueError(f"Reviewed evidence path does not exist: {relative}")

    disposition_ids = [item["requirementId"] for item in reviewed.get("dispositions", [])]
    if len(disposition_ids) != len(set(disposition_ids)):
        raise ValueError("A requirement may have only one reviewed disposition")
    for disposition in reviewed.get("dispositions", []):
        if disposition["requirementId"] not in requirement_by_id:
            raise ValueError(f"Unknown reviewed disposition requirement: {disposition['requirementId']}")
        if disposition["status"] not in {"verified-conformance-check", "partial-conformance-check", "implementation-pending", "not-applicable"}:
            raise ValueError(f"Invalid reviewed disposition status: {disposition['status']}")
        if not disposition.get("reviewNote", "").strip():
            raise ValueError(f"Reviewed disposition requires a rationale: {disposition['requirementId']}")
        for relative in [*disposition.get("evidencePaths", []), *disposition.get("testPaths", [])]:
            if not (ROOT / relative).is_file():
                raise ValueError(f"Reviewed disposition evidence path does not exist: {relative}")

    ids = [item["id"] for item in requirements]
    complete_mapping_ids = {item["requirementId"] for item in reviewed["mappings"] if item["scope"] == "complete"}
    disposition_ids = {item["requirementId"] for item in reviewed["dispositions"]}
    audit_status = "audit-reviewed" if all(item["id"] in complete_mapping_ids or item["id"] in disposition_ids for item in requirements) else "audit-incomplete"
    return {
        "schemaVersion": "1.0.0",
        "status": audit_status,
        "mappingPolicy": "Candidate links are grouped by requirement family only and remain unverified. Reviewed assertion mappings require exact assertion fragments, rule paths, and test paths. Reviewed dispositions record non-diagnostic conformance evidence, implementation-pending work, or justified non-applicability. Partial mappings do not imply whole-requirement coverage.",
        "reviewedMappingCount": len(reviewed["mappings"]),
        "reviewedDispositionCount": len(reviewed.get("dispositions", [])),
        "requirements": requirements,
        "normativeInventory": normative_inventory,
        "duplicateRequirementIds": sorted({item for item in ids if ids.count(item) > 1}),
        "unidentifiedNormativeStatementSources": [item["source"] for item in normative_inventory if item["requirementIdCount"] == 0 and item["normativeKeywordOccurrences"] > 0],
    }


def main() -> None:
    output = ROOT / "validation/rules/requirement-traceability.json"
    output.write_text(json.dumps(build(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    data = json.loads(output.read_text(encoding="utf-8"))
    print(f"Generated {len(data['requirements'])} requirement records; {len(data['duplicateRequirementIds'])} duplicate IDs; {len(data['unidentifiedNormativeStatementSources'])} normative sources have no stable requirement IDs.")


if __name__ == "__main__":
    main()
