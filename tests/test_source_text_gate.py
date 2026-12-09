from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("gate", ROOT / "scripts" / "validate_source_text_gate.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

SID = "boundary.test.source"


def _record(root: Path, signed: bool) -> None:
    d = root / "data" / "source_statuses"
    d.mkdir(parents=True)
    who = "Owner" if signed else ""
    rec = {"stages": {
        "SIR-3_rights": {"acquisition_status": "public_domain", "human_reviewer": "Owner"},
        "SIR-6_contamination": {"human_reviewer": who},
        "SIR-7_use_decision": {"ingestion_allowed": signed, "human_reviewer": who},
        "SIR-8_signoff": {"review_status": "reviewed" if signed else "requires_human_review",
                          "human_reviewer": who, "reviewed_on": "2026-12-09" if signed else None}}}
    (d / f"{SID}.yaml").write_text(yaml.safe_dump(rec), encoding="utf-8")
    (d / f"{SID}.json").write_text(json.dumps({"source_id": SID, "acquisition_status": "public_domain",
        "ingestion_allowed": signed, "citation_allowed": signed, "source_review_required": True}), encoding="utf-8")


def _text(root: Path, provenance: bool = True) -> None:
    t = root / "data" / "texts" / SID
    t.mkdir(parents=True)
    (t / "part1.txt").write_text("text", encoding="utf-8")
    if provenance:
        (t / "PROVENANCE.yaml").write_text("source_id: x\n", encoding="utf-8")


def test_repo_passes() -> None:
    assert gate.validate(ROOT) == []


def test_unsigned_record_without_text_passes(tmp_path: Path) -> None:
    _record(tmp_path, signed=False)
    assert gate.validate(tmp_path) == []


def test_text_without_signoff_fails(tmp_path: Path) -> None:
    _record(tmp_path, signed=False)
    _text(tmp_path)
    assert any("SIR-8" in e for e in gate.validate(tmp_path))


def test_text_with_signoff_passes(tmp_path: Path) -> None:
    _record(tmp_path, signed=True)
    _text(tmp_path)
    assert gate.validate(tmp_path) == []


def test_text_without_provenance_fails(tmp_path: Path) -> None:
    _record(tmp_path, signed=True)
    _text(tmp_path, provenance=False)
    assert any("PROVENANCE" in e for e in gate.validate(tmp_path))


def test_stray_data_file_fails(tmp_path: Path) -> None:
    (tmp_path / "data" / "works").mkdir(parents=True)
    (tmp_path / "data" / "works" / "x.json").write_text("{}", encoding="utf-8")
    assert gate.validate(tmp_path)
