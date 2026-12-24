"""Conformance tests for Formora Core compatibility and dependency semantics."""
from functools import cmp_to_key
from pathlib import Path
import json
import tempfile
import unittest

from core_compatibility import (
    CompatibilityError, compare_versions, parse_range, parse_version,
    range_is_satisfiable, range_satisfies, validate_dependency_graph, validate_root_compatibility,
)


class SemVerTests(unittest.TestCase):
    def test_semver_precedence(self):
        ordered = [
            "1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta",
            "1.0.0-beta", "1.0.0-beta.2", "1.0.0-beta.11",
            "1.0.0-rc.1", "1.0.0",
        ]
        parsed = [parse_version(value) for value in ordered]
        self.assertEqual(parsed, sorted(parsed, key=cmp_to_key(compare_versions)))

    def test_build_metadata_does_not_affect_precedence(self):
        self.assertEqual(compare_versions(parse_version("1.2.3+one"), parse_version("1.2.3+two")), 0)

    def test_dependency_artifact_order_uses_full_semver_precedence(self):
        versions = [parse_version(value) for value in ("1.0.1", "1.0.1-beta.2", "1.0.1-beta.11", "1.0.0")]
        ordered = sorted(versions, key=cmp_to_key(compare_versions))
        self.assertEqual([item.core + item.prerelease for item in ordered], [(1, 0, 0), (1, 0, 1, "beta", "2"), (1, 0, 1, "beta", "11"), (1, 0, 1)])

    def test_rejects_invalid_semver(self):
        for value in ("01.0.0", "1.0", "1.0.0-01", "1.0.0-", "1.0.0+"):
            with self.subTest(value=value), self.assertRaises(CompatibilityError) as caught:
                parse_version(value)
            self.assertEqual(caught.exception.code, "CORE-VERSION-001")


class RangeTests(unittest.TestCase):
    def test_valid_and_invalid_grammar(self):
        for value in (">=1.0.0 <2.0.0", "=1.0.0", "1.0.0", ">=1.0.0   <2.0.0"):
            parse_range(value)
        for value in ("^1.0.0", ">=1.0.0 || <2.0.0", ">=1.0.0, <2.0.0", ">=1.0.0" + chr(9) + "<2.0.0"):
            with self.subTest(value=value), self.assertRaises(CompatibilityError) as caught:
                parse_range(value)
            self.assertEqual(caught.exception.code, "CORE-VERSION-001")

    def test_range_satisfiability(self):
        self.assertTrue(range_is_satisfiable(parse_range(">=1.0.0 <2.0.0")))
        for value in (">1.0.0 <1.0.1", ">1.0.0 <=1.0.0", ">1.0.0-alpha <1.0.0-alpha.0"):
            with self.subTest(value=value), self.assertRaises(CompatibilityError) as caught:
                parse_range(value)
            self.assertEqual(caught.exception.code, "CORE-VERSION-004")

    def test_satisfiability_uses_semver_order_for_mixed_lower_bounds(self):
        parse_range(">1.0.0-alpha >=1.0.0 <1.0.2")

    def test_prerelease_upper_bound_can_have_a_valid_lower_witness(self):
        self.assertTrue(range_satisfies("<1.0.0-alpha", "1.0.0-0"))
        self.assertTrue(range_satisfies(">=1.0.0-0 <1.0.0-alpha", "1.0.0-0"))

    def test_core_compatibility(self):
        self.assertTrue(range_satisfies(">=1.0.0 <2.0.0", "1.0.0"))
        self.assertFalse(range_satisfies(">=2.0.0 <3.0.0", "1.0.0"))

    def test_root_compatibility_uses_operation_specific_diagnostic_codes(self):
        with self.assertRaises(CompatibilityError) as read_error:
            validate_root_compatibility(">=2.0.0 <3.0.0", "1.0.0")
        self.assertEqual(read_error.exception.code, "CORE-VERSION-005")
        with self.assertRaises(CompatibilityError) as write_error:
            validate_root_compatibility(">=2.0.0 <3.0.0", "1.0.0", operation="write")
        self.assertEqual(write_error.exception.code, "CORE-VERSION-003")

    def test_prerelease_requires_explicit_comparator_tuple(self):
        self.assertFalse(range_satisfies(">=1.0.0 <2.0.0", "1.1.0-beta"))
        self.assertTrue(range_satisfies(">=1.1.0-beta <2.0.0", "1.1.0-beta.2"))
        self.assertTrue(range_satisfies(">=1.1.0-beta <2.0.0", "1.1.0"))
        self.assertTrue(range_satisfies(">1.0.0-alpha <1.0.0", "1.0.0-alpha.0"))

    def test_published_version_range_vectors(self):
        vectors = json.loads((Path(__file__).parents[1] / "conformance/core/version-range-vectors.json").read_text(encoding="utf-8"))
        for case in vectors["cases"]:
            with self.subTest(case=case["id"]):
                self.assertEqual(range_satisfies(case["range"], case["version"]), case["expected"])
        for value in vectors["invalidRanges"]:
            with self.subTest(value=value), self.assertRaises(CompatibilityError) as caught:
                parse_range(value)
            self.assertIn(caught.exception.code, ("CORE-VERSION-001", "CORE-VERSION-004"))


class DependencyGraphTests(unittest.TestCase):
    def _repo(self, root: Path, alpha_deps, beta_deps):
        (root / "spec-index.json").write_text(json.dumps({
            "status": "draft",
            "entries": [
                {"id": "alpha", "kind": "extension", "version": "1.0.0", "status": "draft",
                 "namespace": "urn:test:alpha:1", "path": "extensions/alpha/1.0.0"},
                {"id": "beta", "kind": "extension", "version": "1.0.0", "status": "draft",
                 "namespace": "urn:test:beta:1", "path": "extensions/beta/1.0.0"},
            ],
        }), encoding="utf-8")
        for name, namespace, deps in (
            ("alpha", "urn:test:alpha:1", alpha_deps),
            ("beta", "urn:test:beta:1", beta_deps),
        ):
            folder = root / "extensions" / name / "1.0.0"
            folder.mkdir(parents=True)
            lines = [f"extension: {name}", "version: 1.0.0", f"namespace: {namespace}", "dependencies:"]
            for dep in deps:
                lines += [
                    f"  - namespace: {dep['namespace']}",
                    f"    version-range: \"{dep['version-range']}\"",
                    f"    required: {'true' if dep['required'] else 'false'}",
                ]
            (folder / "dependency.yaml").write_text(chr(10).join(lines) + chr(10), encoding="utf-8")

    def test_required_dependency_resolves_when_draft_explicitly_selected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._repo(root, [{"namespace": "urn:test:beta:1", "version-range": ">=1.0.0 <2.0.0", "required": True}], [])
            selected = {"urn:test:alpha:1@1.0.0", "urn:test:beta:1@1.0.0"}
            self.assertEqual(validate_dependency_graph(root, selected), [])

    def test_unselected_draft_is_unresolved(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._repo(root, [{"namespace": "urn:test:beta:1", "version-range": ">=1.0.0 <2.0.0", "required": True}], [])
            with self.assertRaises(CompatibilityError) as caught:
                validate_dependency_graph(root, {"urn:test:alpha:1@1.0.0"})
            self.assertEqual(caught.exception.code, "CORE-DEP-008")

    def test_dependency_cycle_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._repo(root,
                [{"namespace": "urn:test:beta:1", "version-range": ">=1.0.0 <2.0.0", "required": True}],
                [{"namespace": "urn:test:alpha:1", "version-range": ">=1.0.0 <2.0.0", "required": True}],
            )
            selected = {"urn:test:alpha:1@1.0.0", "urn:test:beta:1@1.0.0"}
            with self.assertRaisesRegex(CompatibilityError, "cycle") as caught:
                validate_dependency_graph(root, selected)
            self.assertEqual(caught.exception.code, "CORE-DEP-010")

    def test_optional_unavailable_dependency_warns(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._repo(root, [{"namespace": "urn:test:missing:1", "version-range": ">=1.0.0 <2.0.0", "required": False}], [])
            selected = {"urn:test:alpha:1@1.0.0", "urn:test:beta:1@1.0.0"}
            warnings = validate_dependency_graph(root, selected)
            self.assertEqual(len(warnings), 1)
            self.assertEqual(warnings[0].code, "CORE-DEP-011")
            self.assertEqual(warnings[0].severity, "warning")

    def test_duplicate_dependency_namespace_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            duplicate = {"namespace": "urn:test:beta:1", "version-range": ">=1.0.0 <2.0.0", "required": True}
            self._repo(root, [duplicate, duplicate], [])
            selected = {"urn:test:alpha:1@1.0.0", "urn:test:beta:1@1.0.0"}
            with self.assertRaisesRegex(CompatibilityError, "Duplicate dependency") as caught:
                validate_dependency_graph(root, selected)
            self.assertEqual(caught.exception.code, "CORE-DEP-006")

    def test_missing_dependency_manifest_has_stable_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._repo(root, [], [])
            (root / "extensions/alpha/1.0.0/dependency.yaml").unlink()
            with self.assertRaises(CompatibilityError) as caught:
                validate_dependency_graph(root, {"urn:test:alpha:1@1.0.0", "urn:test:beta:1@1.0.0"})
            self.assertEqual(caught.exception.code, "CORE-DEP-001")

    def test_dependency_manifest_identity_mismatch_has_stable_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._repo(root, [], [])
            path = root / "extensions/alpha/1.0.0/dependency.yaml"
            path.write_text(path.read_text(encoding="utf-8").replace("extension: alpha", "extension: other"), encoding="utf-8")
            with self.assertRaises(CompatibilityError) as caught:
                validate_dependency_graph(root, {"urn:test:alpha:1@1.0.0", "urn:test:beta:1@1.0.0"})
            self.assertEqual(caught.exception.code, "CORE-DEP-005")

    def test_invalid_dependency_range_has_stable_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._repo(root, [{"namespace": "urn:test:beta:1", "version-range": "^1.0.0", "required": True}], [])
            with self.assertRaises(CompatibilityError) as caught:
                validate_dependency_graph(root, {"urn:test:alpha:1@1.0.0", "urn:test:beta:1@1.0.0"})
            self.assertEqual(caught.exception.code, "CORE-DEP-007")

    def test_required_missing_dependency_has_stable_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._repo(root, [{"namespace": "urn:test:missing:1", "version-range": ">=1.0.0 <2.0.0", "required": True}], [])
            with self.assertRaises(CompatibilityError) as caught:
                validate_dependency_graph(root, {"urn:test:alpha:1@1.0.0", "urn:test:beta:1@1.0.0"})
            self.assertEqual(caught.exception.code, "CORE-DEP-004")

    def test_self_dependency_has_stable_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._repo(root, [{"namespace": "urn:test:alpha:1", "version-range": ">=1.0.0 <2.0.0", "required": True}], [])
            with self.assertRaises(CompatibilityError) as caught:
                validate_dependency_graph(root, {"urn:test:alpha:1@1.0.0", "urn:test:beta:1@1.0.0"})
            self.assertEqual(caught.exception.code, "CORE-DEP-002")

    def test_malformed_dependency_manifest_has_stable_code(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._repo(root, [], [])
            path = root / "extensions/alpha/1.0.0/dependency.yaml"
            path.write_text("extension: alpha\nextension: duplicate\nversion: 1.0.0\nnamespace: urn:test:alpha:1\ndependencies:\n", encoding="utf-8")
            with self.assertRaises(CompatibilityError) as caught:
                validate_dependency_graph(root, {"urn:test:alpha:1@1.0.0", "urn:test:beta:1@1.0.0"})
            self.assertEqual(caught.exception.code, "CORE-DEP-013")

    def test_equal_precedence_dependency_artifacts_are_ambiguous(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._repo(root, [{"namespace": "urn:test:beta:1", "version-range": ">=1.0.0 <2.0.0", "required": True}], [])
            index_path = root / "spec-index.json"
            index = json.loads(index_path.read_text(encoding="utf-8"))
            index["entries"].append({
                "id": "beta-build-two", "kind": "extension", "version": "1.0.0+two",
                "status": "draft", "namespace": "urn:test:beta:1",
                "path": "extensions/beta-build-two/1.0.0+two"
            })
            index_path.write_text(json.dumps(index), encoding="utf-8")
            folder = root / "extensions/beta-build-two" / "1.0.0+two"
            folder.mkdir(parents=True)
            (folder / "dependency.yaml").write_text(
                "extension: beta-build-two\nversion: 1.0.0+two\nnamespace: urn:test:beta:1\ndependencies:\n",
                encoding="utf-8"
            )
            selected = {"urn:test:alpha:1@1.0.0", "urn:test:beta:1@1.0.0", "urn:test:beta:1@1.0.0+two"}
            with self.assertRaises(CompatibilityError) as caught:
                validate_dependency_graph(root, selected)
            self.assertEqual(caught.exception.code, "CORE-DEP-009")

    def test_index_dependency_summary_must_match_manifest(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._repo(root, [{"namespace": "urn:test:beta:1", "version-range": ">=1.0.0 <2.0.0", "required": True}], [])
            index_path = root / "spec-index.json"
            index = json.loads(index_path.read_text(encoding="utf-8"))
            index["entries"][0]["dependencies"] = []
            index_path.write_text(json.dumps(index), encoding="utf-8")
            with self.assertRaisesRegex(CompatibilityError, "summary does not match") as caught:
                validate_dependency_graph(root, {"urn:test:alpha:1@1.0.0", "urn:test:beta:1@1.0.0"})
            self.assertEqual(caught.exception.code, "CORE-DEP-012")


if __name__ == "__main__":
    unittest.main()
