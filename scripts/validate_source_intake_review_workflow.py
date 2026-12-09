#!/usr/bin/env python3
"""Validate the source-intake review workflow and its fail-closed record template."""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
WORKFLOW = "governance/SOURCE_INTAKE_REVIEW_WORKFLOW.md"
TEMPLATE = "governance/source_intake_review_record.template.yaml"
TRUST_HIERARCHY = "governance/TRUST_HIERARCHY.md"
SOURCE_STATUS_SCHEMA = "schemas/source_status.schema.json"

STAGES = [f"SIR-{n}" for n in range(1, 9)]
HUMAN_ONLY_STAGES = ["SIR-3", "SIR-6", "SIR-7", "SIR-8"]

REQUIRED_WORKFLOW_TOKENS = [
    "object_type: source_intake_review_workflow",
    "ingestion_allowed: false",
    "citation_allowed: false",
    "source_review_required: true",
    "This workflow does not approve any source.",
    "AI agents never complete",
    "SIR-3, SIR-6, SIR-7 or SIR-8",
    "They are not intake approvals",
    "logos-doctrine-genealogy",
    "AUTHORITY_LADDER_CROSSWALK.md",
    "This workflow does not authorize:",
    "logos-governance-architecture",
]

FORBIDDEN_WORKFLOW_PHRASES = [
    "ingestion is authorized",
    "source rows are authorized",
    "import is authorized",
    "ingestion_allowed: true\n```",
]

TEMPLATE_FAIL_CLOSED = {
    ("is_template",): True,
    ("authorizes_ingestion",): False,
    ("authorizes_source_rows",): False,
    ("source_review_required",): True,
    ("canonical_claim",): False,
    ("can_override_scripture",): False,
    ("stages", "SIR-3_rights", "acquisition_status"): "requires_human_source_review",
    ("stages", "SIR-4_trust_and_scope", "trust_level"): "quarantine_unreviewed",
    ("stages", "SIR-7_use_decision", "citation_allowed"): False,
    ("stages", "SIR-7_use_decision", "ingestion_allowed"): False,
}


def _get(data: dict, path: tuple[str, ...]):
    for key in path:
        if not isinstance(data, dict) or key not in data:
            return KeyError
        data = data[key]
    return data


def validate(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    workflow_path = root / WORKFLOW
    template_path = root / TEMPLATE
    if not workflow_path.exists():
        return [f"missing {WORKFLOW}"]
    if not template_path.exists():
        return [f"missing {TEMPLATE}"]

    text = workflow_path.read_text(encoding="utf-8")
    for token in REQUIRED_WORKFLOW_TOKENS:
        if token not in text:
            errors.append(f"workflow missing required token: {token}")
    for stage in STAGES:
        if f"| {stage} " not in text:
            errors.append(f"workflow missing stage row: {stage}")
    for stage in HUMAN_ONLY_STAGES:
        row = next((line for line in text.splitlines() if line.startswith(f"| {stage} ")), "")
        if row and "Human only" not in row:
            errors.append(f"workflow stage {stage} must be 'Human only'")
    lowered = text.lower()
    for phrase in FORBIDDEN_WORKFLOW_PHRASES:
        if phrase.lower() in lowered:
            errors.append(f"workflow contains authorizing phrase: {phrase!r}")

    template = yaml.safe_load(template_path.read_text(encoding="utf-8"))
    for path, expected in TEMPLATE_FAIL_CLOSED.items():
        actual = _get(template, path)
        if actual is KeyError:
            errors.append(f"template missing field: {'.'.join(path)}")
        elif actual != expected:
            errors.append(f"template field {'.'.join(path)} must default to {expected!r}, got {actual!r}")
    stages = template.get("stages", {}) if isinstance(template, dict) else {}
    for stage in STAGES:
        if not any(key.startswith(f"{stage}_") for key in stages):
            errors.append(f"template missing stage: {stage}")

    trust_text = (root / TRUST_HIERARCHY).read_text(encoding="utf-8")
    trust_level = _get(template, ("stages", "SIR-4_trust_and_scope", "trust_level"))
    if isinstance(trust_level, str) and f"`{trust_level}`" not in trust_text:
        errors.append(f"template trust_level {trust_level!r} is not in {TRUST_HIERARCHY}")

    schema_text = (root / SOURCE_STATUS_SCHEMA).read_text(encoding="utf-8")
    status = _get(template, ("stages", "SIR-3_rights", "acquisition_status"))
    if isinstance(status, str) and f'"{status}"' not in schema_text:
        errors.append(f"template acquisition_status {status!r} is not in {SOURCE_STATUS_SCHEMA}")
    for value in ("public_domain", "open_license", "citation_only", "restricted_do_not_ingest", "unknown_license"):
        if f"`{value}`" not in text:
            errors.append(f"workflow rights rules missing acquisition status: {value}")

    return errors


def main() -> int:
    errors = validate()
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("Source-intake review workflow validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
