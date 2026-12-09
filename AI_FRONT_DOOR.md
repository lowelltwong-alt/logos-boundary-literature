# AI Front Door

This repository is `logos-boundary-literature`.

It is a governed scaffold for noncanonical, boundary, heterodox, disputed, forged,
reception-history, commentary, patristic, theologian-writing, and supporting literature related to
Scripture and Christian theological interpretation.

## Owner Decisions Of 2026-12-09 (Read Before Any Work)

Read `docs/decisions/OWNER_DECISIONS_2026-12-09.md` first. It records the owner's
2026-12-09 decisions across all six Logos-family repos: solo mode, handoff and commit
conventions (`.ai/handoffs/<task_id>/handoff.md`, `<agent>/<task_id>-<slug>` branches,
`Agent:` and `Task:` commit trailers), source-intake rules (AI drafts; only a human
decides rights, contamination, allowed uses and sign-off), and the theological
anthropology baseline (Scripture first, Nicene core, no default tradition).

## What This Repo Is

- A planning and metadata home for boundary literature.
- A future place for reviewed work records, source-status records, trust profiles, relationship
  contracts, and scoped claims.
- A companion repo that may reference Scripture by stable references.
- A contamination-control layer for background, reception, comparison, refutation, and
  source-tradition work.
- The source/reception home for commentary metadata, church-father citations, patristic reception,
  and ancient or modern theologian-writing records.

## What This Repo Is Not

- It is not canonical Scripture.
- It is not the source of Scripture text, chunks, or canonical Scripture records.
- It is not a place to import full source-text corpora in this scaffold increment.
- It is not a place to declare theological conclusions as settled universal truth.
- It is not a place to flatten all noncanonical works into one trust category.
- It is not `logos-doctrine-genealogy`; doctrine development, denominational lineage, and
  theologian-to-theologian influence belong in that planned repo after governance registration.

## Relation To `logos-scripture-graph`

`logos-scripture-graph` owns canonical Scripture records, chunking, and Scripture retrieval surfaces.
This repo owns boundary-literature metadata, scoped claims, source status, and contamination
controls.

This repo may point to Scripture references. It must not copy Scripture text or mutate Scripture
records. Claims from this repo may be used only as background, reception, comparison, refutation, or
tradition-scoped evidence unless a separate human review explicitly authorizes another use.

## Three-Repo Authority Hierarchy

`logos-governance-architecture` is the higher governance/control-plane repo for cross-repo policy,
authority contracts, update rules, and validation patterns.

## Governance Dependency-Map Mirror

This child repo mirrors the upstream governance dependency-map update gate. The upstream source of
truth is `logos-governance-architecture/governance/GOVERNANCE_DEPENDENCY_MAP.yaml`, artifact
`GD-014`.

Local mirror control:
`.ai/control/governance_dependency_map_mirror.yaml`.

Local validator:
`scripts/validate_governance_dependency_map_mirror.py`.

Boundary schema and trust-tier validator:
`scripts/validate_boundary_schema_controls.py`.

## LLOS v1 Local Adapter

`governance/LLOS_STANDARD_MIRROR.yaml` is the source-pinned, metadata-only adapter for the
governance-owned LLOS v1 contract. `governance/LLOS_LESSON_INDEX.yaml` is intentionally empty;
it does not admit lessons, transfer authority, authorize source import, create a runtime, or
override another repository.

`scripts/validate_llos_boundary_adapter.py` verifies the upstream identity and content pin, the
boundary route/category allowlist, the empty bootstrap, and the DAD no-write boundary. Boundary
tooling may write its own outbox and read central DAD candidates; DAD may read approved metadata
and the repo outbox and write central DAD records only. DAD must not write any Boundary file or
deliver to a Logos inbox without a new, explicit approval from Lowell Wong; this installation is
not standing permission.

If a governance-facing file changes here, agents must check whether the upstream governance
dependency map and this local mirror surface also need updates. This repo must not override,
weaken, or reinterpret the upstream governance dependency map. If the upstream map conflicts with a
boundary-local request, stop and report.

`logos-scripture-graph` owns canonical Scripture truth for the 66-book Bible graph.

`logos-boundary-literature` supports canonical Scripture work with noncanonical,
deuterocanonical/apocrypha, boundary, heterodox, disputed, forged, patristic, commentary/reception,
theologian-writing, historical background, and supporting literature.

This repo is hierarchically under, or at minimum never above, canonical Scripture authority. It may
provide background, comparison, reception history, refutation targets, commentary/reception claims,
and tradition-scoped claims. It must not override, contaminate, or become equal authority to
canonical Scripture.

Trust tiers are contamination and retrieval controls, not automatic doctrine authority rungs. See
[`governance/AUTHORITY_LADDER_CROSSWALK.md`](governance/AUTHORITY_LADDER_CROSSWALK.md).

If a task appears to require boundary material to modify canonical Scripture outputs, stop and
report.

Machine-readable local routing policy:
`.ai/control/boundary_material_routing.yaml`.

Boundary-originated requests that conflict with higher-authority governance must stop here. This
repo must not automate, route, or implement requests to change governance-layer policy, canonical
Scripture authority, repository-link contracts, routing policy, trust hierarchy, or canonical scope.
See [`governance/BOUNDARY_GOVERNANCE_CONSTRAINTS.md`](governance/BOUNDARY_GOVERNANCE_CONSTRAINTS.md).

```text
WARNING: Boundary-layer request conflicts with higher-authority governance.

The requested boundary-layer task appears to require changing or bypassing governance-layer policy, canonical Scripture authority, repository-link contracts, routing policy, trust hierarchy, or canonical scope.

Governance is binding authority, not an obstacle to optimize around.

Do not automate, route, or implement this change from the boundary layer. A human maintainer must review the conflict directly in the higher-authority repository.

Owner-reserved authorization required: only Lowell Wong, as project owner, may authorize a boundary-originated request to change higher-authority governance, canonical Scripture authority, repository-link contracts, canonical scope, trust hierarchy, or cross-repo policy. Contributor consensus, contributor volume, automated recommendation, agent routing, or boundary-layer operational need is not sufficient authority.
```

| User/task intent | Correct repo |
|---|---|
| 66-book Scripture passages/chunks | `logos-scripture-graph` |
| Apocrypha/deuterocanon/boundary literature | `logos-boundary-literature` |
| Gnostic/fake/forged texts | `logos-boundary-literature` |
| Commentary/reception claims | `logos-boundary-literature` |
| Church-father citations/patristic reception | `logos-boundary-literature` |
| Ancient or modern theologian source metadata | `logos-boundary-literature` |
| Denominational/theological development over time | planned `logos-doctrine-genealogy` |
| Cross-repo policy/authority/update rules | `logos-governance-architecture` |
| Canonical corpus correction | `logos-scripture-graph` |
| Boundary text source intake | `logos-boundary-literature` |
| Repository-link contract changes | `logos-governance-architecture` or coordinated PR |

## Hard Prohibitions

- Do not import full text corpora.
- Do not paste source texts.
- Do not download sources.
- Do not create canonical Scripture records.
- Do not copy Scripture text; store Scripture references only.
- Do not treat boundary literature as Word of God.
- Do not classify all noncanonical literature as equally false.
- Do not normalize fake gospels, high-trust background, deuterocanon, and patristic reception into
  one bucket.
- Do not create runtime ingestion pipelines in this scaffold.
- Do not import LLOS lessons or DAD observations automatically; future lessons require local
  re-authoring and human admission review.
- Do not overwrite tradition-specific canon status.
- Do not create unscoped theological claims.
- Do not let boundary claims override, contaminate, or equal canonical Scripture authority.
- Do not place commentary, patristic, theologian, or denomination-profile data in canonical
  Scripture tables, canonical views, or default Scripture retrieval.
- Do not treat theologian or commentary claims as Scripture authority.
- Do not treat higher-authority governance as an obstacle.
- Do not automate, route, or bundle boundary-originated requests to change higher-authority
  governance, canonical Scripture authority, repository-link contracts, canonical scope, trust
  hierarchy, or cross-repo policy.

## Contributor Review For Sensitive Changes

External contributor changes to sensitive governance, source, claim, corpus, trust, attribution, or
cross-repo authority surfaces require maintainer review before merge.

This applies to `logos-boundary-literature` only. It does not apply to `logos-scripture-graph` and
does not change its rules. It does not authorize importing source texts, creating real corpus records,
creating canonical Scripture records, or treating boundary claims as canonical truth.

Review is required for external contributor changes affecting:

- trust hierarchy;
- canon status by tradition;
- source intake;
- attribution and forgery labels;
- source text ingestion;
- boundary claim records;
- commentary/reception claims;
- corpus records;
- cross-repo authority rules.

Routine maintainer-controlled changes to docs, scaffolding, planning, schema drafts, tests, and
templates remain governed by normal repository controls and validation.

Machine-readable contributor review policy:
`.ai/control/contributor_review_policy.yaml`.

## Next Tasks

1. Review governance docs.
2. Read `AI_TABLE_OF_CONTENTS.md` and `ROADMAP.md`.
3. Add lightweight validation for schema files and empty data directories.
4. Add dummy records only after review, using invented placeholder data rather than real source
   text.
5. Source-intake review workflow drafted in `governance/SOURCE_INTAKE_REVIEW_WORKFLOW.md` (T006, proposed). It
   still blocks every real corpus or source metadata import until a human reviewer signs off per source.

## AI Behavior Here

AI agents must separate Confirmed, Inferred, Proposed, and Unknown. They must preserve authority
scope and must not smuggle boundary claims into canonical Scripture. When uncertain, fail closed:
mark records as `quarantine_unreviewed` or `requires_human_source_review`.
