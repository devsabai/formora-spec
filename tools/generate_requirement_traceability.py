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
    "extensions/sheet/1.0.0/specification.md",
    "extensions/spreadsheet/1.0.0/specification.md",
    "validation/reports/validation-report.md",
]
FAMILY_ALIASES = {"VER": "VERSION"}


def build() -> dict:
    registry = json.loads((ROOT / "validation/error-codes/error-codes.json").read_text(encoding="utf-8"))
    coverage = json.loads((ROOT / "validation/rules/coverage.json").read_text(encoding="utf-8"))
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
            requirements.append({
                "id": requirement_id,
                "source": relative,
                "line": line_number,
                "statement": statement.strip(),
                "candidateDiagnosticLinks": linked,
                "mappingStatus": "candidate-family-match-needs-review" if linked else "no-family-diagnostic-match",
            })
        normative_inventory.append({
            "source": relative,
            "requirementIdCount": sum(item["source"] == relative for item in requirements),
            "normativeKeywordOccurrences": count,
        })

    ids = [item["id"] for item in requirements]
    return {
        "schemaVersion": "1.0.0",
        "status": "audit-incomplete",
        "mappingPolicy": "Candidate links are grouped by requirement family only. They are not verified traceability until a reviewer confirms the exact rule/code/test relationship.",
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
