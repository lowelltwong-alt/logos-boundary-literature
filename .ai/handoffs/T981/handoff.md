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

Then the owner signed off the Irenaeus record "as drafted" (2026-12-09). The Wikisource
wikitext of ANF vol. 1 Irenaeus (introductory note and books I-V) is stored as fetched under
`data/texts/boundary.patristic.irenaeus.adversus_haereses.anf01/` with PROVENANCE.yaml and
sha256 checksums.

## Next agent

- Next source: ask the owner (suggested next: Athanasius, On the Incarnation, NPNF2 4;
  Gregory of Nyssa, On the Making of Man, NPNF2 5). One signed record per source.
- Wikimedia rate-limits this cloud egress on the API; `index.php?action=raw` with a few
  seconds between requests worked.
- Propose the link vocabulary (writes_to, replies_to, refutes, ...) in
  `logos-governance-architecture` before any doctrine-genealogy edge.
- Plan doc and NAS manifest live in the project files `church-fathers/` folder.
