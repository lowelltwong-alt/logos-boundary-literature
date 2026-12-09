# Task Handoff: T964

- task_id: T964 (mirror freshness: compare mirrored content, not the upstream HEAD commit)
- agent: claude (claude-fable-5-2)
- status: complete_pending_merge
- updated_at: 2026-12-09

## Files changed

- `scripts/validate_mirror_freshness.py`: compares content digests of the three mirrored upstream controls
- `.ai/control/governance_dependency_map_mirror.yaml`: records the digests, the upstream commit verified against (`dda2394`) and the verification date
- `tests/test_mirror_freshness.py`: four new tests (pass on matching content, ignore unrelated map changes, fail closed on a changed or removed mirrored control)

## Decisions made

- The old check compared the sibling governance checkout's HEAD with one pinned commit, so it failed
  after any upstream commit (noted in the T006 handoff). It now fails only when a mirrored control changes.
- For the dependency map only artifact GD-014 is hashed, because that is the rule this repo mirrors and
  the rest of the map changes often. The two standards are hashed whole.
- The three digests are identical at the old pin `ad338b5` and at `dda2394`, so no mirrored content
  changed in between; the mirror did not need a content update.
- The upstream commit is still recorded, as the family freshness standard requires. No policy value,
  budget or authority flag changed. Still fail-closed when the governance repo is present.

## Next agent instruction

When a digest check fails, re-read the changed upstream control, update the mirror if needed, then
update the recorded commit, date and digests in both the mirror file and the validator.
The 14-day staleness budget is recorded but not enforced by any check; that is an open owner question.
