"""Generate a deterministic inventory of normative Schematron assertions."""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NS = {"sch": "http://purl.oclc.org/dsdl/schematron"}
SCHEMATRON_PATHS = (
    "core/1.0.0/schematron/core.sch",
    "extensions/document/1.0.0/schematron/document.sch",
    "extensions/sheet/1.0.0/schematron/sheet.sch",
    "extensions/spreadsheet/1.0.0/schematron/spreadsheet.sch",
    "validation/reports/validation-report.sch",
)


def text_content(element: ET.Element) -> str:
    return " ".join("".join(element.itertext()).split())


def build_inventory() -> dict:
    coverage = json.loads((ROOT / "validation/rules/coverage.json").read_text(encoding="utf-8"))
    coverage_by_code = {item["code"]: item for item in coverage["diagnosticCodes"]}
    assertions = []
    for relative in SCHEMATRON_PATHS:
        tree = ET.parse(ROOT / relative)
        root = tree.getroot()
        for pattern in root.findall(".//sch:pattern", NS):
            for rule in pattern.findall("sch:rule", NS):
                context = rule.get("context", "")
                for kind in ("assert", "report"):
                    for assertion in rule.findall(f"sch:{kind}", NS):
                        code = assertion.get("id", "")
                        coverage_item = coverage_by_code.get(code, {})
                        assertions.append({
                            "code": code,
                            "kind": kind,
                            "sourcePath": relative,
                            "pattern": pattern.get("id", ""),
                            "context": context,
                            "test": assertion.get("test", ""),
                            "requirement": text_content(assertion),
                            "coverageStatus": coverage_item.get("coverageStatus", "unregistered"),
                            "testPaths": coverage_item.get("testPaths", []),
                            "negativePaths": coverage_item.get("negativePaths", []),
                            "plannedWorkPackage": coverage_item.get("plannedWorkPackage"),
                        })
    assertions.sort(key=lambda item: (item["sourcePath"], item["pattern"], item["context"], item["code"]))
    result = {
        "schemaVersion": "1.0.0",
        "generatedFrom": list(SCHEMATRON_PATHS),
        "assertionCount": len(assertions),
        "coverageSummary": {
            status: sum(item["coverageStatus"] == status for item in assertions)
            for status in ("covered", "positive-only", "implemented-untested", "pending", "deprecated", "unregistered")
        },
        "assertions": assertions,
    }
    return result


def main() -> None:
    result = build_inventory()
    output = ROOT / "validation/rules/assertion-inventory.json"
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {result['assertionCount']} Schematron assertions to {output.relative_to(ROOT)}")
    print(json.dumps(result["coverageSummary"], sort_keys=True))


if __name__ == "__main__":
    main()
