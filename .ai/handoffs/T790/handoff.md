# Task Handoff: T790 (legacy notes from governance)

- task_id: T790 (unify the Logos repos into one cohesive project)
- agent: claude (claude-opus-5-5)
- owner decision: 2026-12-09 "Yes, in small PRs" (move legacy governance content to its inventoried homes)
- status: complete_pending_merge

## What changed

`docs/legacy-from-governance/` holds the governance notes inventoried for this repo
(LCOI-007): `noncanonical/` and `augustine/`, copied verbatim (no relative links needed
rewriting), plus a README stating they are legacy reference notes, not source rows.

## Not changed

No source rows, imports, schemas, registries or validators. The primary-sources note
listed in LCOI-007 went to `logos-scripture-graph` instead, because the family registry
assigns manuscript witness evidence to scripture-graph.

## Next

Governance replaces each old file with a redirect stub and records the move in a migration log.
