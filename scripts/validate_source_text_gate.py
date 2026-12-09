#!/usr/bin/env python3
"""Fail on any file under data/ or eval/ that the public-domain text rule does not allow.

Owner decision 2026-12-09 (T981): signed-off public-domain texts may be stored.
Allowed files:
- `.gitkeep` anywhere;
- `data/source_statuses/<source_id>.yaml` and `<source_id>.json` review records (as a pair);
- `data/texts/<source_id>/**` only when that source's YAML record is signed off by a human
  (SIR-8 `reviewed`, a named reviewer and date), its SIR-3 status is `public_domain`, its
  SIR-7 grants `ingestion_allowed: true` with a named reviewer, the JSON record agrees, and
  the folder holds a PROVENANCE.yaml.
Everything else under data/ or eval/ is reported.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def signoff_errors(root: Path, source_id: str) -> list[str]:
    status_dir = root / "data" / "source_statuses"
    y, j = status_dir / f"{source_id}.yaml", status_dir / f"{source_id}.json"
    if not y.exists() or not j.exists():
        return [f"{source_id}: texts stored without a .yaml and .json review record"]
    rec = yaml.safe_load(y.read_text(encoding="utf-8")) or {}
    st = rec.get("stages", {})
    errs = []
    if st.get("SIR-3_rights", {}).get("acquisition_status") != "public_domain":
        errs.append(f"{source_id}: SIR-3 is not public_domain")
    if not st.get("SIR-3_rights", {}).get("human_reviewer"):
        errs.append(f"{source_id}: SIR-3 has no human reviewer")
    if not st.get("SIR-6_contamination", {}).get("human_reviewer"):
        errs.append(f"{source_id}: SIR-6 has no human reviewer")
    use = st.get("SIR-7_use_decision", {})
    if use.get("ingestion_allowed") is not True or not use.get("human_reviewer"):
        errs.append(f"{source_id}: SIR-7 does not grant ingestion with a human reviewer")
    sign = st.get("SIR-8_signoff", {})
    if sign.get("review_status") != "reviewed" or not sign.get("human_reviewer") or not sign.get("reviewed_on"):
        errs.append(f"{source_id}: SIR-8 is not signed off")
    js = json.loads(j.read_text(encoding="utf-8"))
    if js.get("ingestion_allowed") is not True or js.get("acquisition_status") != "public_domain":
        errs.append(f"{source_id}: JSON record does not match a signed public-domain ingestion")
    if not (root / "data" / "texts" / source_id / "PROVENANCE.yaml").exists():
        errs.append(f"{source_id}: data/texts folder has no PROVENANCE.yaml")
    return errs


def validate(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    text_sources: set[str] = set()
    for dirname in ("data", "eval"):
        base = root / dirname
        if not base.exists():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.name == ".gitkeep":
                continue
            rel = path.relative_to(root).parts
            if rel[:2] == ("data", "source_statuses") and len(rel) == 3 and path.suffix in (".yaml", ".json"):
                if not path.with_suffix(".json" if path.suffix == ".yaml" else ".yaml").exists():
                    errors.append(f"{path.relative_to(root).as_posix()}: review record lacks its .yaml/.json pair")
                continue
            if rel[:2] == ("data", "texts") and len(rel) >= 4:
                text_sources.add(rel[2])
                continue
            errors.append(f"{path.relative_to(root).as_posix()}: file not allowed under the source-text rule")
    for source_id in sorted(text_sources):
        errors.extend(signoff_errors(root, source_id))
    return errors


def main() -> int:
    errors = validate()
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    if errors:
        return 1
    print("Source-text gate validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
