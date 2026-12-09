from __future__ import annotations

import shutil
from pathlib import Path

from scripts import validate_mirror_freshness as validator


ROOT = Path(__file__).resolve().parents[1]


def copy_repo(tmp_path: Path) -> Path:
    target = tmp_path / "repo"
    shutil.copytree(
        ROOT,
        target,
        ignore=shutil.ignore_patterns(".git", ".pytest_cache", "__pycache__"),
    )
    return target


def seed_source_repo(child_repo: Path) -> Path:
    source_root = child_repo.parent / "logos-governance-architecture"
    for rel in validator.REQUIRED_UPSTREAM_PATHS:
        target = source_root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("fixture\n", encoding="utf-8")
    return source_root


def test_mirror_freshness_passes() -> None:
    assert validator.validate(ROOT) == []


def test_mirror_freshness_can_require_local_source(tmp_path: Path) -> None:
    repo = copy_repo(tmp_path)

    errors = validator.validate(repo, require_local_source=True)

    assert any("local source repo missing" in error for error in errors)


def test_mirror_freshness_fails_when_upstream_control_missing(tmp_path: Path) -> None:
    repo = copy_repo(tmp_path)
    source_root = seed_source_repo(repo)
    (source_root / "governance/CROSS_REPO_REFERENCE_MANIFEST.yaml").unlink()

    errors = validator.validate(repo)

    assert any("missing upstream governance control" in error for error in errors)


def test_mirror_freshness_fails_when_token_missing(tmp_path: Path) -> None:
    repo = copy_repo(tmp_path)
    mirror = repo / ".ai/control/governance_dependency_map_mirror.yaml"
    mirror.write_text(
        mirror.read_text(encoding="utf-8").replace("  staleness_budget_days: 14\n", ""),
        encoding="utf-8",
    )

    errors = validator.validate(repo)

    assert any("staleness_budget_days" in error for error in errors)


def seed_matching_source_repo(child_repo: Path) -> Path:
    source_root = child_repo.parent / "logos-governance-architecture"
    (source_root / "governance").mkdir(parents=True)
    (source_root / validator.DEPENDENCY_MAP_PATH).write_text(
        "object_type: fixture\n---\nartifacts:\n"
        "  - artifact_id: GD-001\n    title: other\n"
        "  - artifact_id: GD-014\n    title: gate\n",
        encoding="utf-8",
    )
    for rel in validator.REQUIRED_UPSTREAM_PATHS:
        if rel != validator.DEPENDENCY_MAP_PATH:
            (source_root / rel).write_text("fixture\n", encoding="utf-8")
    return source_root


def use_fixture_digests(monkeypatch, source_root: Path) -> None:
    digests = {
        key: (rel, validator.upstream_content_sha256(source_root, key))
        for key, (rel, _) in validator.EXPECTED_CONTENT_SHA256.items()
    }
    assert all(digest for _, digest in digests.values())
    monkeypatch.setattr(validator, "EXPECTED_CONTENT_SHA256", digests)


def test_matching_upstream_content_passes_whatever_the_upstream_commit(tmp_path: Path, monkeypatch) -> None:
    repo = copy_repo(tmp_path)
    source_root = seed_matching_source_repo(repo)
    use_fixture_digests(monkeypatch, source_root)

    assert validator.validate(repo) == []


def test_unrelated_dependency_map_change_is_not_drift(tmp_path: Path, monkeypatch) -> None:
    repo = copy_repo(tmp_path)
    source_root = seed_matching_source_repo(repo)
    use_fixture_digests(monkeypatch, source_root)
    path = source_root / validator.DEPENDENCY_MAP_PATH
    path.write_text(
        path.read_text(encoding="utf-8").replace("title: other", "title: changed elsewhere"),
        encoding="utf-8",
    )

    assert validator.validate(repo) == []


def test_changed_mirrored_artifact_fails_closed(tmp_path: Path, monkeypatch) -> None:
    repo = copy_repo(tmp_path)
    source_root = seed_matching_source_repo(repo)
    use_fixture_digests(monkeypatch, source_root)
    path = source_root / validator.DEPENDENCY_MAP_PATH
    path.write_text(
        path.read_text(encoding="utf-8").replace("title: gate", "title: weakened gate"),
        encoding="utf-8",
    )

    errors = validator.validate(repo)

    assert any("content drift: dependency_map_artifact_GD-014" in error for error in errors)


def test_changed_mirrored_standard_or_removed_artifact_fails_closed(tmp_path: Path, monkeypatch) -> None:
    repo = copy_repo(tmp_path)
    source_root = seed_matching_source_repo(repo)
    use_fixture_digests(monkeypatch, source_root)
    (source_root / "governance/MIRROR_FRESHNESS_STANDARD.yaml").write_text("changed\n", encoding="utf-8")
    (source_root / validator.DEPENDENCY_MAP_PATH).write_text("artifacts: []\n", encoding="utf-8")

    errors = validator.validate(repo)

    assert any("content drift: mirror_freshness_standard" in error for error in errors)
    assert any("dependency_map_artifact_GD-014 not found" in error for error in errors)
