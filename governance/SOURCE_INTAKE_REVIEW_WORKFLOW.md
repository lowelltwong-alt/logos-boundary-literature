---
object_type: source_intake_review_workflow
trust_zone: active_scaffold
lifecycle_status: proposed
provenance_note: "Drafted 2026-12-09 by Claude after the owner chose 'source-intake rules first' (doctrine-genealogy DR-OPTION-B) for both logos-boundary-literature and logos-doctrine-genealogy."
reason_for_inclusion: "Turn SOURCE_INTAKE_POLICY.md requirements into an ordered, human-gated review workflow so future source records have one deterministic path, without authorizing any import."
---

# Source Intake Review Workflow

This workflow says how a candidate source moves from "someone mentioned it" to
"a human reviewer has decided what this repo may do with it". It puts the nine
intake requirements in `governance/SOURCE_INTAKE_POLICY.md` in order and adds
who decides at each step.

This workflow does not approve any source. It does not authorize source text
import, source rows, corpus records, or downloads. The policy defaults stay in
force until a human reviewer completes every stage for one named source:

```text
ingestion_allowed: false
citation_allowed: false
source_review_required: true
```

`logos-boundary-literature` owns boundary source identity and intake review.
`logos-doctrine-genealogy` references reviewed boundary source IDs. It does not
run a second intake for the same source.

## Stages

Every candidate passes the stages in order. A stage that cannot be completed
stops the review. The source then stays at `quarantine_unreviewed` and
`requires_human_source_review`.

| Stage | Question | Who may complete it | Output |
|---|---|---|---|
| SIR-1 Triage | Is this a single identifiable work, and is it in this repo's scope (boundary, noncanonical, reception, commentary, theologian)? | AI may draft; human confirms | Candidate entry, trust level `quarantine_unreviewed` |
| SIR-2 Identification | Which work, author or attribution, edition, translation, and date? | AI may draft from cited catalogs; human confirms | Work identity with catalog locator |
| SIR-3 Rights | What is the `acquisition_status` of this exact edition and translation? | Human only | `acquisition_status` plus `license_notes` |
| SIR-4 Trust and scope | Which trust level from `TRUST_HIERARCHY.md`, and which canon or tradition scope? | AI may propose; human decides | Trust level, tradition/profile scope, crosswalk note |
| SIR-5 Attribution | Is attribution settled, disputed, or false (`ATTRIBUTION_AND_FORGERY_POLICY.md`)? | AI may propose; human decides | Attribution status |
| SIR-6 Contamination | Could this source be mistaken for, or used to change, canonical Scripture (`CONTAMINATION_CONTROLS.md`)? | Human only | Contamination findings and required warnings |
| SIR-7 Use decision | Which uses are allowed and forbidden for this source? | Human only | `allowed_uses`, `forbidden_uses`, `citation_allowed`, `ingestion_allowed` |
| SIR-8 Sign-off | Did a named human reviewer approve the whole record? | Human only | Reviewer, date, and re-review triggers |

AI agents may prepare drafts for SIR-1, SIR-2, SIR-4 and SIR-5. They must label
each field Confirmed, Inferred, Proposed, or Unknown. AI agents never complete
SIR-3, SIR-6, SIR-7 or SIR-8. An AI-drafted value is not a review result.

## Rights Rules (SIR-3)

Rights belong to an exact edition and translation, not to the ancient work.

- `public_domain`: confirm that the specific edition **and** translation are
  public domain. A modern translation or critical edition of an ancient work is
  often still under copyright.
- `open_license`: record the license name, version, attribution text, and any
  share-alike or non-commercial terms in `license_notes`.
- `citation_only`: metadata and locators only. Never store text.
- `restricted_do_not_ingest`: metadata and locators only, permanently, unless
  the rights holder grants written permission.
- `unknown_license`: treat as `requires_human_source_review`. Do not cite yet.
- `requires_human_source_review`: the default. Nothing is allowed.

## Use Levels (SIR-7)

A reviewer grants each use on its own. Granting one never implies the next.

1. Metadata and catalog pointers (as in `registries/biblical_codex_pointers/`).
2. Citation by locator (`citation_allowed: true`).
3. Short scoped quotation. This stays blocked repo-wide until
   `SOURCE_INTAKE_POLICY.md` is changed by a further explicit owner decision.
4. Text ingestion (`ingestion_allowed: true`). Since the owner decision of
   2026-12-09, a human may grant this only for a `public_domain` edition and
   translation, under the conditions in `SOURCE_INTAKE_POLICY.md` ("Public-Domain
   Text Storage"). It never applies to any other acquisition status.

Pointer rows already in `registries/biblical_codex_pointers/` are level 1
metadata. They are not intake approvals and do not count as completed reviews.

## Review Record

Use `governance/source_intake_review_record.template.yaml`. A completed record
lives under `data/source_statuses/<source_id>.yaml`, with a matching
`<source_id>.json` that conforms to `schemas/source_status.schema.json`. A record
counts only after a human fills SIR-3, SIR-6, SIR-7 and SIR-8. This workflow
does not give that sign-off.

## Re-review Triggers

Re-open a completed review when:

- the edition, translation, or rights holder changes;
- new evidence changes attribution or forgery status;
- the trust level or tradition scope is challenged;
- a downstream repo wants a use level the record did not grant;
- `logos-governance-architecture` changes a trust, rung, or contamination rule.

## Downstream Use

- `logos-doctrine-genealogy` may reference a boundary source ID only after SIR-8
  sign-off. It must use the citation mode and locator the record allows.
- `logos-scripture-graph` never receives boundary source text, and never takes
  boundary trust levels as canonical status.
- A trust level is not a doctrine authority rung. Use
  `governance/AUTHORITY_LADDER_CROSSWALK.md` to map between them.

## Non-Authorization

This workflow does not authorize:

- source text import, download, or staging;
- source rows or records under `data/`;
- canonical Scripture records or changes to canonical Scripture;
- doctrine-lineage records or doctrine authority;
- new trust levels, acquisition status values, or relationship types.

If a review needs a value that does not exist, stop and route the question to
`logos-governance-architecture`.
