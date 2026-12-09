# Source Intake Policy

No source ingestion is allowed by default. The only exception is the owner's 2026-12-09
public-domain text rule below, which applies one signed-off source at a time.

## Acquisition Status Values

- `public_domain`
- `open_license`
- `citation_only`
- `restricted_do_not_ingest`
- `unknown_license`
- `requires_human_source_review`

## Default

```text
ingestion_allowed: false
citation_allowed: false
source_review_required: true
```

## Intake Requirements

Before any source is imported, stored, cited, or summarized as data:

1. identify the work;
2. identify edition and translation;
3. identify license status;
4. identify trust level;
5. identify canon/tradition scope;
6. identify attribution/forgery status;
7. define allowed and forbidden uses;
8. document provenance;
9. pass human source review.

External contributor changes that affect source-intake policy or source text ingestion require
maintainer review before merge under `BOUNDARY-CONTRIB-001 — External Contributor Review Required`.
This contributor-review policy does not authorize source-text import, real corpus records,
canonical Scripture records, or boundary claims as canonical truth.

## Review Workflow

The ordered review stages, who may complete each one, and the review record template are in
`governance/SOURCE_INTAKE_REVIEW_WORKFLOW.md`. The workflow does not change the defaults above.

## Public-Domain Text Storage (Owner Decision 2026-12-09)

Before 2026-12-09 this section said "No Text Import Yet". On 2026-12-09 the owner (Ama)
chose to also store public-domain texts in this repo (task T981). Text may now be stored
for one source only when **all** of these hold:

1. A completed review record for that source exists under `data/source_statuses/`.
2. A human set `acquisition_status: public_domain` for the exact edition **and**
   translation (SIR-3). An AI-drafted value never counts.
3. A human completed contamination (SIR-6), use (SIR-7, with `ingestion_allowed: true`)
   and sign-off (SIR-8) for that record.
4. The text comes from a copy whose own site terms allow reuse (for example Wikisource,
   tertullian.org or archive.org scans). CCEL, New Advent and Documenta Catholica Omnia
   files are not used as the copy, because their site terms limit republishing.
5. The text lives under `data/texts/<source_id>/` with a `PROVENANCE.yaml` that names the
   edition, translation, translator, publication year, fetch URL, fetch date and checksum.
6. The text is stored as fetched. Agents do not modernise, correct or annotate it.

Everything else stays blocked: copyrighted, `open_license`, `citation_only`,
`restricted_do_not_ingest`, `unknown_license` and `requires_human_source_review`
sources, scoped quotation from them, and any source without a signed record.

Stored texts are reception and background only. They sit below canonical Scripture, never
enter `logos-scripture-graph`, and never change or override a Scripture record. This rule
does not authorize boundary claims as canonical truth, doctrine-lineage records, or new
trust levels.
