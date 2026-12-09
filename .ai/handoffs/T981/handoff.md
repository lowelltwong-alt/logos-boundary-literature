# Task Handoff: T981 (church fathers catalog review packet)

- task_id: T981
- agent: claude (claude-opus-5-5)
- status: draft_pending_owner_decisions

## What changed

Added `docs/review-packets/T981_patristic_catalog/` with 34 candidate works, letters and
council documents (anthropology first) and 13 proposed links, all fail-closed.

Then (same day, after owner decisions): changed the intake policy to allow signed-off
public-domain texts, drafted the Irenaeus ANF vol. 1 review record (SIR-3 owner-confirmed;
SIR-6 to SIR-8 pending), replaced the three "data/ must be empty" tests with a stricter
source-text gate (`scripts/validate_source_text_gate.py`, in CI) that allows only review
records and fully signed-off public-domain texts with provenance, and added 45 post-patristic theologians with anthropology tags.

## Waiting on Ama

1. Sign-off of the Irenaeus record (contamination warnings, allowed uses, final sign-off).

## Next agent

After sign-off, fetch the Wikisource ANF vol. 1 Irenaeus pages slowly (Wikimedia rate-limits
anonymous clients), store them under `data/texts/<source_id>/` as fetched with PROVENANCE.yaml
and checksums, and flip the JSON record's `ingestion_allowed` only to match the signed YAML.
Propose the link vocabulary in `logos-governance-architecture` before any doctrine-genealogy edge.
Plan doc and NAS manifest live in the project files `church-fathers/` folder.
