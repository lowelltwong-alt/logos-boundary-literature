# NAS reference archive: manifest and fetch script (T815)

Pointers only. This folder holds no source text: just URLs, licence notes and a
download script that mirrors outside sources onto the owner's NAS, outside git.

- `logos_nas_archive_manifest.json` / `.tsv`: 224 candidate sources with priority
  (P0-P3), licence class (`open`, `nc_segregated`, `link_only`), size and URL.
- `logos_nas_fetch.py`: mirrors chosen tiers into `<NAS>/logos-archive/10_open`,
  `20_restricted` and `40_offline_tools`; writes `_source.json` provenance per item and
  `_manifest/fetch_log.jsonl`. Never deletes. Restricted items need
  `--include-restricted`, items over 2 GB need `--allow-large`.
- `church_fathers/`: the church-fathers collection's manifest and script.

**Licence classes are AI drafts.** Per `docs/decisions/OWNER_DECISIONS_2026-12-09.md`,
only the owner decides source rights, allowed uses and sign-off. Nothing fetched to the
NAS may be committed to any Logos repo without going through the source-intake workflow.

Plan: "Logos NAS archive plan" Claude doc (project thread "Plan a local Logos archive for the NAS").
