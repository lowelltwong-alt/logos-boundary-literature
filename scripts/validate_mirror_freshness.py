#!/usr/bin/env python3
"""Validate boundary-local freshness metadata for upstream governance mirrors.

The mirror records the upstream commit it was last verified against, as the
family freshness standard requires. Drift is detected by content: when the
governance repository is checked out beside this one, the controls this repo
mirrors are hashed and compared with the recorded digests. An unrelated
upstream commit therefore does not fail the check; a change to a mirrored
control does.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
MIRROR = ROOT / ".ai" / "control" / "governance_dependency_map_mirror.yaml"

RECORDED_UPSTREAM_COMMIT = "dda23940f159bc0615642a8ed0e8eb2a967e3902"
SOURCE_ROOT_CANDIDATES = [
    "../logos-governance-architecture",
]
DEPENDENCY_MAP_PATH = "governance/GOVERNANCE_DEPENDENCY_MAP.yaml"
MIRRORED_ARTIFACT_ID = "GD-014"
# Mirrored upstream content: digest key -> (upstream path, expected sha256).
# The dependency map changes often, so only the mirrored artifact is hashed.
EXPECTED_CONTENT_SHA256 = {
    "dependency_map_artifact_GD-014": (DEPENDENCY_MAP_PATH, "07e098a37a589d4aa49b992e10da9a54086e635173e9e0754fd27d4e53aec6c5"),
    "mirror_freshness_standard": ("governance/MIRROR_FRESHNESS_STANDARD.yaml", "276aea0d12b9ff1616e2a5ef4b1077a545c1f4cabfbda4879fe512e507cca6ed"),
    "cross_repo_reference_manifest": ("governance/CROSS_REPO_REFERENCE_MANIFEST.yaml", "6982bc7d9390cdb7a945d3210e02b5f577b274e2fb753bb4ad55c57ee9a3f4e7"),
}
REQUIRED_UPSTREAM_PATHS = sorted({path for path, _ in EXPECTED_CONTENT_SHA256.values()})
REQUIRED_TOKENS = {
    "mirror_freshness:",
    "freshness_standard_ref: logos-governance-architecture:governance/MIRROR_FRESHNESS_STANDARD.yaml",
    "cross_repo_reference_manifest_ref: logos-governance-architecture:governance/CROSS_REPO_REFERENCE_MANIFEST.yaml",
    f"upstream_governance_commit: {RECORDED_UPSTREAM_COMMIT}",
    "verified_against_upstream_commit_at: \"2026-12-09T00:00:00Z\"",
    "upstream_content_sha256:",
    *(f"{key}: {digest}" for key, (_, digest) in EXPECTED_CONTENT_SHA256.items()),
    "staleness_budget_days: 14",
    "local_source_repo_unavailable_policy: report_when_unavailable",
    "missing_or_drifted_upstream_control_policy: fail_closed_when_source_repo_available",
    "authorizes_child_repo_override: false",
}


def find_local_source_root(root: Path) -> Path | None:
    for candidate in SOURCE_ROOT_CANDIDATES:
        path = (root / candidate).resolve()
        if path.exists() and path.is_dir():
            return path
    return None


def normalized_text_sha256(path: Path) -> str:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def dependency_map_artifact_sha256(path: Path, artifact_id: str = MIRRORED_ARTIFACT_ID) -> str | None:
    """Digest of one artifact entry, independent of YAML layout and key order."""
    try:
        documents = list(yaml.safe_load_all(path.read_text(encoding="utf-8")))
    except yaml.YAMLError:
        return None
    for document in documents:
        if not isinstance(document, dict) or not isinstance(document.get("artifacts"), list):
            continue
        for artifact in document["artifacts"]:
            if isinstance(artifact, dict) and artifact.get("artifact_id") == artifact_id:
                canonical = json.dumps(
                    artifact, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str
                )
                return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return None


def upstream_content_sha256(source_root: Path, key: str) -> str | None:
    rel, _ = EXPECTED_CONTENT_SHA256[key]
    path = source_root / rel
    if not path.exists():
        return None
    if rel == DEPENDENCY_MAP_PATH:
        return dependency_map_artifact_sha256(path)
    return normalized_text_sha256(path)


def validate(root: Path = ROOT, *, require_local_source: bool = False) -> list[str]:
    errors: list[str] = []
    if not MIRROR.exists() and root == ROOT:
        return [".ai/control/governance_dependency_map_mirror.yaml is missing"]
    mirror = root / ".ai/control/governance_dependency_map_mirror.yaml"
    if not mirror.exists():
        return [".ai/control/governance_dependency_map_mirror.yaml is missing"]

    text = mirror.read_text(encoding="utf-8")
    for token in sorted(REQUIRED_TOKENS):
        if token not in text:
            errors.append(f"mirror freshness metadata missing token: {token}")

    source_root = find_local_source_root(root)
    if source_root is None:
        if require_local_source:
            errors.append("local source repo missing for mirror freshness validation")
        return errors

    for rel in REQUIRED_UPSTREAM_PATHS:
        if not (source_root / rel).exists():
            errors.append(f"missing upstream governance control: logos-governance-architecture:{rel}")

    for key, (rel, expected) in sorted(EXPECTED_CONTENT_SHA256.items()):
        if not (source_root / rel).exists():
            continue
        actual = upstream_content_sha256(source_root, key)
        if actual is None:
            errors.append(
                f"upstream governance content drift: {key} not found in logos-governance-architecture:{rel}"
            )
        elif actual != expected:
            errors.append(
                f"upstream governance content drift: {key} expected {expected} got {actual}; "
                "re-verify the mirror and update the recorded commit and digests"
            )

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--require-local-source", action="store_true")
    args = parser.parse_args(argv)
    errors = validate(require_local_source=args.require_local_source)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("Mirror freshness validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
