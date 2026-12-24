"""Deterministic SemVer range and extension dependency evaluation for Formora Core."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from functools import cmp_to_key
from typing import Any

SEMVER_RE = re.compile(
    r"^(0|[1-9][0-9]*)[.](0|[1-9][0-9]*)[.](0|[1-9][0-9]*)"
    r"(?:-([0-9A-Za-z-]+(?:[.][0-9A-Za-z-]+)*))?"
    r"(?:[+]([0-9A-Za-z-]+(?:[.][0-9A-Za-z-]+)*))?$"
)
COMPARATOR_RE = re.compile(r"^(>=|<=|>|<|=)?(.+)$")


@dataclass(frozen=True)
class Version:
    major: int
    minor: int
    patch: int
    prerelease: tuple[str, ...] = ()
    build: tuple[str, ...] = ()

    @property
    def core(self) -> tuple[int, int, int]:
        return self.major, self.minor, self.patch


@dataclass(frozen=True)
class Comparator:
    operator: str
    version: Version


class CompatibilityError(ValueError):
    """A version, range, or dependency graph violates the Core contract."""


def parse_version(value: str) -> Version:
    match = SEMVER_RE.fullmatch(value)
    if not match:
        raise CompatibilityError(f"Invalid SemVer: {value!r}")
    major, minor, patch = (int(match.group(i)) for i in (1, 2, 3))
    prerelease_text, build_text = match.group(4), match.group(5)
    prerelease = tuple(prerelease_text.split(".")) if prerelease_text else ()
    build = tuple(build_text.split(".")) if build_text else ()
    if any(part.isdigit() and len(part) > 1 and part.startswith("0") for part in prerelease):
        raise CompatibilityError(f"Numeric prerelease identifiers MUST NOT contain leading zeroes: {value!r}")
    return Version(major, minor, patch, prerelease, build)


def compare_versions(left: Version, right: Version) -> int:
    if left.core != right.core:
        return (left.core > right.core) - (left.core < right.core)
    if not left.prerelease and not right.prerelease:
        return 0
    if not left.prerelease:
        return 1
    if not right.prerelease:
        return -1
    for a, b in zip(left.prerelease, right.prerelease):
        if a == b:
            continue
        a_num, b_num = a.isdigit(), b.isdigit()
        if a_num and b_num:
            return (int(a) > int(b)) - (int(a) < int(b))
        if a_num != b_num:
            return -1 if a_num else 1
        return (a > b) - (a < b)
    return (len(left.prerelease) > len(right.prerelease)) - (len(left.prerelease) < len(right.prerelease))


def parse_range(value: str) -> tuple[Comparator, ...]:
    if not value or value != value.strip(" ") or any(ord(ch) < 32 for ch in value) or "," in value or "|" in value:
        raise CompatibilityError(f"Invalid Core Version Range whitespace or separator: {value!r}")
    tokens = re.split(r" +", value)
    comparators: list[Comparator] = []
    for token in tokens:
        match = COMPARATOR_RE.fullmatch(token)
        if not match:
            raise CompatibilityError(f"Invalid comparator: {token!r}")
        comparators.append(Comparator(match.group(1) or "=", parse_version(match.group(2))))
    result = tuple(comparators)
    if not range_is_satisfiable(result):
        raise CompatibilityError(f"Unsatisfiable Core Version Range: {value!r}")
    return result


def _matches_comparator(candidate: Version, comparator: Comparator) -> bool:
    result = compare_versions(candidate, comparator.version)
    return {
        "=": result == 0, ">": result > 0, ">=": result >= 0,
        "<": result < 0, "<=": result <= 0,
    }[comparator.operator]


def version_satisfies(version: str | Version, comparators: tuple[Comparator, ...]) -> bool:
    candidate = parse_version(version) if isinstance(version, str) else version
    if not all(_matches_comparator(candidate, item) for item in comparators):
        return False
    if candidate.prerelease:
        return any(
            item.version.prerelease and item.version.core == candidate.core
            for item in comparators
        )
    return True


def range_satisfies(range_text: str, version: str) -> bool:
    return version_satisfies(version, parse_range(range_text))


def range_is_satisfiable(comparators: tuple[Comparator, ...]) -> bool:
    candidates: list[Version] = []
    for item in comparators:
        candidates.append(item.version)
        if item.version.prerelease:
            candidates.append(Version(*item.version.core, prerelease=item.version.prerelease + ("0",)))
            if item.operator in ("<", "<="):
                identifiers = item.version.prerelease
                if len(identifiers) > 1:
                    predecessor = identifiers[:-1]
                elif identifiers[0].isdigit():
                    number = int(identifiers[0])
                    predecessor = (str(number - 1),) if number > 0 else ()
                else:
                    predecessor = ("0",)
                if predecessor:
                    candidates.append(Version(*item.version.core, prerelease=predecessor))
    lowers = [item for item in comparators if item.operator in (">", ">=")]
    if lowers:
        lower = lowers[0]
        for candidate_lower in lowers[1:]:
            precedence = compare_versions(candidate_lower.version, lower.version)
            if precedence > 0 or (precedence == 0 and candidate_lower.operator == ">"):
                lower = candidate_lower
        base = lower.version
        if lower.operator == ">=" and not base.prerelease:
            stable = base
        elif base.prerelease:
            stable = Version(*base.core)
        else:
            stable = Version(base.major, base.minor, base.patch + 1)
    else:
        stable = Version(0, 0, 0)
    candidates.append(stable)
    return any(version_satisfies(candidate, comparators) for candidate in candidates)


def validate_root_compatibility(range_text: str, supported_core_version: str) -> None:
    if not range_satisfies(range_text, supported_core_version):
        raise CompatibilityError(
            f"Supported Core {supported_core_version} does not satisfy {range_text!r}"
        )


def _artifact_key(namespace: str, version: str) -> str:
    return f"{namespace}@{version}"


def _parse_dependency_yaml(source: str, path: Path) -> dict[str, Any]:
    """Parse the restricted dependency.yaml profile without executing YAML tags."""
    lines = [line.rstrip() for line in source.splitlines()
             if line.strip() and not line.lstrip().startswith("#")]
    top: dict[str, Any] = {}
    dependencies: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    for line in lines:
        if not line.startswith(" ") and not line.startswith("-"):
            match = re.fullmatch(r"([a-z][a-z-]*):[ ]*(.*)", line)
            if not match:
                raise CompatibilityError(f"Unsupported dependency YAML syntax in {path}: {line!r}")
            key, value = match.groups()
            if key in top:
                raise CompatibilityError(f"Duplicate dependency manifest key {key!r}: {path}")
            if key == "dependencies":
                if value:
                    raise CompatibilityError(f"dependencies must be a block sequence: {path}")
                top[key] = dependencies
            else:
                top[key] = value
        elif line.startswith("  - "):
            if current is not None:
                dependencies.append(current)
            match = re.fullmatch(r"  - ([a-z][a-z-]*):[ ]*(.*)", line)
            if not match:
                raise CompatibilityError(f"Unsupported dependency sequence syntax in {path}: {line!r}")
            key, value = match.groups()
            if key == "version-range" and not (value.startswith('"') and value.endswith('"')):
                raise CompatibilityError(f"version-range MUST be double-quoted: {path}")
            current = {key: value[1:-1] if key == "version-range" else value}
        elif line.startswith("    ") and current is not None:
            match = re.fullmatch(r"    ([a-z][a-z-]*):[ ]*(.*)", line)
            if not match:
                raise CompatibilityError(f"Unsupported dependency mapping syntax in {path}: {line!r}")
            key, value = match.groups()
            if key in current:
                raise CompatibilityError(f"Duplicate dependency field {key!r}: {path}")
            if key == "version-range" and not (value.startswith('"') and value.endswith('"')):
                raise CompatibilityError(f"version-range MUST be double-quoted: {path}")
            if key == "required" and value not in ("true", "false"):
                raise CompatibilityError(f"required MUST be an unquoted YAML boolean: {path}")
            current[key] = value[1:-1] if key == "version-range" else value
        else:
            raise CompatibilityError(f"Unsupported dependency YAML indentation in {path}: {line!r}")
    if current is not None:
        dependencies.append(current)
    if set(top) != {"extension", "version", "namespace", "dependencies"}:
        raise CompatibilityError(f"Dependency manifest fields are incomplete or unknown: {path}")
    for item in dependencies:
        if set(item) != {"namespace", "version-range", "required"}:
            raise CompatibilityError(f"Dependency entry fields are incomplete or unknown: {path}")
        if item["required"] not in ("true", "false"):
            raise CompatibilityError(f"Dependency required MUST be true or false: {path}")
        item["required"] = item["required"] == "true"
    return top


def validate_dependency_graph(
    repository_root: Path,
    selected_drafts: set[str] | None = None,
) -> list[str]:
    """Validate indexed extension manifests; Drafts require explicit selection."""
    import json

    selected_drafts = selected_drafts or set()
    index = json.loads((repository_root / "spec-index.json").read_text(encoding="utf-8"))
    entries = index.get("entries", [])
    by_namespace: dict[str, list[dict[str, Any]]] = {}
    for entry in entries:
        by_namespace.setdefault(entry["namespace"], []).append(entry)

    graph: dict[str, list[str]] = {}
    warnings: list[str] = []
    for entry in entries:
        if entry.get("kind") != "extension":
            continue
        manifest_path = repository_root / entry.get("dependencyManifest", str(Path(entry["path"]) / "dependency.yaml"))
        if not manifest_path.is_file():
            raise CompatibilityError(f"Missing dependency manifest: {manifest_path}")
        manifest = _parse_dependency_yaml(manifest_path.read_text(encoding="utf-8"), manifest_path)
        if (manifest.get("extension"), manifest.get("version"), manifest.get("namespace")) != (
            entry["id"], entry["version"], entry["namespace"]
        ):
            raise CompatibilityError(f"Dependency manifest identity does not match index: {manifest_path}")
        indexed_dependencies = entry.get("dependencies")
        if indexed_dependencies is not None:
            manifest_summary = [
                {"namespace": item["namespace"], "versionRange": item["version-range"], "required": item["required"]}
                for item in manifest["dependencies"]
            ]
            if indexed_dependencies != manifest_summary:
                raise CompatibilityError(f"Indexed dependency summary does not match dependency manifest: {manifest_path}")
        source = _artifact_key(entry["namespace"], entry["version"])
        graph[source] = []
        seen: set[str] = set()
        for dependency in manifest["dependencies"]:
            namespace = dependency["namespace"]
            version_range = dependency["version-range"]
            required = dependency["required"]
            if namespace in seen:
                raise CompatibilityError(f"Duplicate dependency namespace {namespace!r} in {manifest_path}")
            seen.add(namespace)
            if namespace == entry["namespace"]:
                raise CompatibilityError(f"Extension MUST NOT depend on itself: {source}")
            comparators = parse_range(version_range)
            candidates = by_namespace.get(namespace, [])
            usable = [
                candidate for candidate in candidates
                if candidate.get("status") == "released"
                or _artifact_key(namespace, candidate["version"]) in selected_drafts
            ]
            matching = [
                candidate for candidate in usable
                if version_satisfies(candidate["version"], comparators)
            ]
            if not matching:
                message = f"{source} dependency {namespace} {version_range} is unresolved or unsatisfied"
                if required:
                    raise CompatibilityError(message)
                warnings.append(message)
                continue
            matching.sort(key=cmp_to_key(
                lambda left, right: compare_versions(
                    parse_version(left["version"]), parse_version(right["version"])
                )
            ))
            chosen = matching[-1]
            tied = [
                candidate for candidate in matching
                if compare_versions(parse_version(candidate["version"]), parse_version(chosen["version"])) == 0
            ]
            if len(tied) > 1:
                raise CompatibilityError(f"Ambiguous equal-precedence dependency selection for {namespace}: {tied}")
            graph[source].append(_artifact_key(namespace, chosen["version"]))

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str, chain: list[str]) -> None:
        if node in visiting:
            raise CompatibilityError(f"Extension dependency cycle detected: {' -> '.join(chain + [node])}")
        if node in visited:
            return
        visiting.add(node)
        for dependency in sorted(graph.get(node, [])):
            visit(dependency, chain + [node])
        visiting.remove(node)
        visited.add(node)

    for node in sorted(graph):
        visit(node, [])
    return warnings
