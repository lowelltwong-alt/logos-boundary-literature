# T006 Handoff — Source-Intake Review Workflow

## Task

- task_id: T006
- title: Source-intake review workflow (paired with doctrine-genealogy DR-OPTION-B)
- status: proposed (draft PR, awaiting owner review)

## Agent

- agent_name: Claude
- mode: governance_scaffold
- stage: final

## Authority

The owner chose "Source-intake rules first" on 2026-12-09. The decision is recorded in
logos-doctrine-genealogy issue #4 as `DR-OWNER-20261209-001`.

## Files read

- `AI_FRONT_DOOR.md`, `ROADMAP.md`, `.ai/control/PROJECT_STATUS.md`
- `LICENSE_POLICY.md`
- `governance/SOURCE_INTAKE_POLICY.md`, `TRUST_HIERARCHY.md`, `AUTHORITY_LADDER_CROSSWALK.md`,
  `CONTAMINATION_CONTROLS.md`, `ATTRIBUTION_AND_FORGERY_POLICY.md`
- `schemas/source_status.schema.json`, `schemas/work.schema.json`, `schemas/boundary_claim.schema.json`

## Files changed

See `.ai/tasks/T006_SOURCE_INTAKE_REVIEW_WORKFLOW.task.yaml` allowed paths.

## Decisions made

- Boundary literature owns source identity and intake review. Doctrine genealogy references
  reviewed boundary source IDs and does not run a second intake.
- The template reuses existing vocabulary only (trust levels, acquisition statuses,
  attribution statuses, review statuses). No new values were minted.
- Existing pointer-registry rows are level 1 metadata and are not intake approvals.

## Validation performed

- `python scripts/validate_source_intake_review_workflow.py` passed.
- `python scripts/validate_boundary_schema_controls.py` passed.
- `python -m pytest -q`: all tests pass except the existing `test_mirror_freshness_passes`.
  That test fails only when a sibling governance checkout is present, because upstream
  governance moved past the pinned commit `ad338b5`. This failure was already there before T006.

## Next agent instruction

Do not add records under `data/`. The next step needs the owner to name one candidate
source for a dry-run review.
