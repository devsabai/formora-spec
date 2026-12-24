"""Reference Validation Report 1.0 emitter."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping
import xml.etree.ElementTree as ET

from validation_contract import PROFILE_REQUIRED, STAGE_ORDER

CORE = "urn:formora:core:1"
ET.register_namespace("core", CORE)


class ValidationReportBuilder:
    def __init__(
        self,
        registry: Mapping[str, Any],
        profile: str = "read",
        document_ref: str | None = None,
        processor_name: str = "Formora Validator",
        processor_version: str = "1.0.0",
        generated_at: datetime | None = None,
    ):
        if profile not in ("read", "write", "calculation", "custom"):
            raise ValueError(f"Unsupported validation profile: {profile}")
        self.registry = {item["code"]: item for item in registry.get("codes", [])}
        self.profile = profile
        self.document_ref = document_ref
        self.processor_name = processor_name
        self.processor_version = processor_version
        self.generated_at = generated_at or datetime.now(timezone.utc)
        if self.generated_at.tzinfo is None or self.generated_at.utcoffset() is None:
            raise ValueError("generated_at MUST include an explicit UTC offset")
        self.stages: dict[str, dict[str, Any]] = {}
        self.issues: list[dict[str, str]] = []

    def add_stage(
        self,
        stage_id: str,
        status: str,
        required: bool | None = None,
        message: str | None = None,
        duration_ms: int | None = None,
    ) -> None:
        if stage_id not in STAGE_ORDER:
            raise ValueError(f"Unknown validation stage: {stage_id}")
        if stage_id in self.stages:
            raise ValueError(f"Duplicate validation stage: {stage_id}")
        if status not in ("passed", "failed", "skipped", "indeterminate"):
            raise ValueError(f"Unknown stage status: {status}")
        profile_required = stage_id in PROFILE_REQUIRED.get(self.profile, ())
        is_required = profile_required if required is None else required
        if profile_required and not is_required:
            raise ValueError(f"Stage {stage_id} is required by profile {self.profile}")
        if duration_ms is not None and duration_ms < 0:
            raise ValueError("duration_ms MUST be non-negative")
        self.stages[stage_id] = {
            "status": status,
            "required": is_required,
            "message": message,
            "duration_ms": duration_ms,
        }

    def add_issue(
        self,
        code: str,
        stage: str,
        message: str,
        severity: str | None = None,
        location: str | None = None,
        target_ref: str | None = None,
    ) -> None:
        entry = self.registry.get(code)
        if entry is None or entry.get("status") != "active":
            raise ValueError(f"Diagnostic code is unknown, deprecated, or retired: {code}")
        actual_severity = severity or entry["severity"]
        if actual_severity != entry["severity"]:
            raise ValueError(f"Severity for {code} MUST be {entry['severity']}")
        if stage not in STAGE_ORDER:
            raise ValueError(f"Unknown validation stage: {stage}")
        item = {"code": code, "severity": actual_severity, "stage": stage, "message": message}
        if location is not None:
            item["location"] = location
        if target_ref is not None:
            item["target-ref"] = target_ref
        self.issues.append(item)

    def build(self) -> ET.Element:
        required_ids = PROFILE_REQUIRED.get(self.profile, ())
        error_stages = {issue["stage"] for issue in self.issues if issue["severity"] == "error"}
        for issue in self.issues:
            if issue["stage"] not in self.stages:
                self.add_stage(
                    issue["stage"],
                    "failed" if issue["stage"] in error_stages else "passed",
                    required=issue["stage"] in required_ids,
                    message="Stage produced one or more diagnostic issues.",
                )
        for stage_id in required_ids:
            if stage_id not in self.stages:
                self.add_stage(stage_id, "skipped", required=True, message="Required stage was not run.")

        for stage_id, stage in list(self.stages.items()):
            if stage["status"] == "skipped" and not stage["required"]:
                exists = any(
                    issue["code"] == "CORE-VAL-002" and issue["stage"] == stage_id
                    for issue in self.issues
                )
                if not exists:
                    self.add_issue(
                        "CORE-VAL-002",
                        stage_id,
                        "Optional validation stage was skipped because it is outside the selected profile.",
                    )

        if not self.stages:
            raise ValueError("A Validation Report MUST contain at least one stage.")
        for stage_id in error_stages:
            if self.stages[stage_id]["status"] == "passed":
                self.stages[stage_id]["status"] = "failed"
        ordered_stages = sorted(self.stages.items(), key=lambda item: STAGE_ORDER.index(item[0]))
        error_count = sum(issue["severity"] == "error" for issue in self.issues)
        warning_count = sum(issue["severity"] == "warning" for issue in self.issues)
        info_count = sum(issue["severity"] == "info" for issue in self.issues)
        incomplete = any(stage["required"] and stage["status"] != "passed" for stage in self.stages.values())
        status = "invalid" if error_count else ("indeterminate" if incomplete else "valid")

        attributes = {
            "schema-version": "1.0.0",
            "status": status,
            "profile": self.profile,
            "generated-at": self.generated_at.isoformat().replace("+00:00", "Z"),
        }
        if self.document_ref:
            attributes["document-ref"] = self.document_ref
        root = ET.Element(f"{{{CORE}}}validation-report", attributes)
        ET.SubElement(root, f"{{{CORE}}}processor", {
            "name": self.processor_name,
            "version": self.processor_version,
        })
        for stage_id, stage in ordered_stages:
            stage_attrs = {
                "id": stage_id,
                "status": stage["status"],
                "required": "true" if stage["required"] else "false",
            }
            if stage["duration_ms"] is not None:
                stage_attrs["duration-ms"] = str(stage["duration_ms"])
            node = ET.SubElement(root, f"{{{CORE}}}stage", stage_attrs)
            if stage["message"]:
                ET.SubElement(node, f"{{{CORE}}}message").text = stage["message"]
        for issue in self.issues:
            attrs = {key: issue[key] for key in ("code", "severity", "stage")}
            if "location" in issue:
                attrs["location"] = issue["location"]
            if "target-ref" in issue:
                attrs["target-ref"] = issue["target-ref"]
            node = ET.SubElement(root, f"{{{CORE}}}issue", attrs)
            ET.SubElement(node, f"{{{CORE}}}message").text = issue["message"]
        ET.SubElement(root, f"{{{CORE}}}summary", {
            "error-count": str(error_count),
            "warning-count": str(warning_count),
            "info-count": str(info_count),
        })
        return root

    def to_bytes(self) -> bytes:
        return ET.tostring(self.build(), encoding="utf-8", xml_declaration=True)
