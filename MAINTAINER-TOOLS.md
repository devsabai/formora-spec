# Repository Maintainer Tooling

## Purpose

The `tools/` directory contains Python utilities for maintaining and testing the Formora-Spec repository. These programs are for maintainers and CI—not part of the Formora XML format and not dependencies for external AI consumers.

## AI consumer requirements

An AI system that reads or edits `.fdocument` or `.fspreadsheet` files:

- MUST follow the current normative specifications linked from [FORMORA.md](FORMORA.md) and [spec-index.json](spec-index.json).
- MUST use the published XSD, Schematron, diagnostic registry, Validation Report contract, examples, and conformance artifacts as specified.
- DOES NOT need Python, install the repository's development dependencies, import modules from `tools/`, or execute any maintainer script.
- MUST NOT infer normative behavior solely from an implementation detail in a Python helper. If the normative specification does not describe behavior that a helper happens to implement, record a specification gap instead of treating the helper as the authority.

## Maintainer utilities

| Utility | Maintainer purpose |
|---|---|
| `validate_repo.py` | Validate repository structure, JSON contracts, XML/XSD/Schematron artifacts, and conformance fixtures. |
| `generate_requirement_traceability.py` | Generate the requirement-to-rule/code/test traceability audit from normative requirement IDs and reviewed evidence. |
| `generate_assertion_inventory.py` | Inventory Schematron assertions and their source locations. |
| `generate_coverage_matrix.py` | Generate diagnostic coverage data from registry, rules, tests, and fixtures. |
| `validation_contract.py`, `validation_report.py` | Implement and test maintainer-side Validation Report construction/contract helpers. |
| `core_compatibility.py` | Implement and test Core version-range compatibility helper logic. |
| `document_semantics.py`, `spreadsheet_semantics.py` | Maintainer-side semantic validation/reference implementations. They do not replace normative specification text, XSD, or Schematron. |
| `collaboration_conformance.py`, `collaboration_semantics.py` | Maintainer-side Collaboration operation and cleanup adapters exercised by cross-format conformance tests; not Application runtime code. |
| `test_*.py` | Repository regression tests. They are not runtime conformance dependencies for AI consumers. |

Generated JSON under `validation/rules/` is supporting audit/coverage evidence. It is informative unless a normative specification explicitly assigns it a contract role. The Error Code Registry, by contrast, is a published machine-readable contract and is referenced by the normative Validation Report specification.

## Running the maintainer checks

The repository CI workflow installs the Python dependencies and runs the test suite and repository validator. For local work, use the dependency versions declared by the repository/CI and the documented isolated environment. A passing maintainer test suite is evidence about this repository snapshot; it does not by itself prove independent Reader/Writer interoperability or preservation behavior.

## Source-of-truth hierarchy

1. Current normative specification text and explicit requirement statements.
2. Normative XSD, Schematron, machine-readable registries/contracts, where referenced by the specification.
3. Published examples and conformance fixtures as test vectors.
4. Informative generated inventories, coverage reports, and maintainer notes.
5. Python helper implementation details, which are non-normative unless separately incorporated into the specification.

## Python reference tooling environment

The Python scripts under `tools/` are maintainer-only reference validators and test
utilities. They are not required by Formora users, AI consumers, or the desktop
application runtime.

Use Python 3.10 or newer and create an isolated virtual environment from the
repository root:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r tools/requirements-dev.txt
```

Run the complete Python reference test suite and repository validator from the
repository root:

```bash
python -m unittest discover -s tools -p 'test_*.py' -v
python tools/validate_repo.py
```

On Windows PowerShell, activate the environment with `.venv\Scripts\Activate.ps1`.
The dependency pins in `tools/requirements-dev.txt` make the maintainer test
environment reproducible without adding Python dependencies to the application.
