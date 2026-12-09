from __future__ import annotations

import importlib.util
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "validate_source_intake_review_workflow",
    ROOT / "scripts" / "validate_source_intake_review_workflow.py",
)
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


def copy_repo(tmp_path: Path) -> Path:
    target = tmp_path / "repo"
    shutil.copytree(ROOT, target, ignore=shutil.ignore_patterns(".git", ".pytest_cache", "__pycache__"))
    return target


def test_workflow_passes() -> None:
    assert validator.validate(ROOT) == []


def test_template_must_keep_ingestion_closed(tmp_path: Path) -> None:
    repo = copy_repo(tmp_path)
    path = repo / validator.TEMPLATE
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace("    ingestion_allowed: false", "    ingestion_allowed: true"), encoding="utf-8")
    errors = validator.validate(repo)
    assert any("ingestion_allowed" in error for error in errors)


def test_template_trust_level_must_exist(tmp_path: Path) -> None:
    repo = copy_repo(tmp_path)
    path = repo / validator.TEMPLATE
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace("trust_level: quarantine_unreviewed", "trust_level: invented_tier"), encoding="utf-8")
    errors = validator.validate(repo)
    assert any("trust_level" in error for error in errors)


def test_human_only_stage_cannot_be_delegated_to_ai(tmp_path: Path) -> None:
    repo = copy_repo(tmp_path)
    path = repo / validator.WORKFLOW
    text = path.read_text(encoding="utf-8")
    old = "| SIR-7 Use decision | Which uses are allowed and forbidden for this source? | Human only |"
    assert old in text
    path.write_text(text.replace(old, old.replace("Human only", "AI may decide")), encoding="utf-8")
    errors = validator.validate(repo)
    assert any("SIR-7" in error for error in errors)


def test_authorizing_phrase_fails(tmp_path: Path) -> None:
    repo = copy_repo(tmp_path)
    path = repo / validator.WORKFLOW
    path.write_text(path.read_text(encoding="utf-8") + "\nIngestion is authorized for public-domain works.\n", encoding="utf-8")
    errors = validator.validate(repo)
    assert any("authorizing phrase" in error for error in errors)
