# T816 handoff: manuscript photo and historic-scan crawl for the NAS

- Agent: claude (Opus 5.5). Branch: claude/project-thread-q9caqm. Date: 2026-12-10.
- Scope: `tools/nas_archive/image_crawl/` (catalog of 78 items, crawler, Windows runner and
  scheduled-task installer). No images, no registry rows, no schema or validator changes.
- Split with T815 (NAS archive thread): T816 owns images and page scans; T815 owns digital texts.
- Owner direction (2026-12-10): collect manuscript photos, fathers' and theologians' works
  (texts and photos) for personal use on the NAS; keep a record of anything incomplete and
  keep retrying; draft permission requests for restricted holders for her review.
- Tested: planning against archive.org metadata and search APIs; downloads could not be
  tested from the cloud sandbox (archive.org data nodes and most IIIF hosts are blocked here).
- Open: 26 `lookup` items need targets; 11 holders need permission (letters drafted in the
  plan doc, not sent).
- Next agent: read `<dest>/_manifest/image_crawl/STATUS.md` (copy in the owner's
  `03_World_View/_logos_image_crawl_status/`), fix failing targets in `build_catalog.py`,
  rebuild `catalog.json`, push to this branch.

## Weekly pass 2026-12-13
- Laptop offline since 2026-12-10 01:58 UTC; the setup run never reported, so no crawl status exists yet.
- Added 14 British Library Hebrew Bible codices on OPenn (Gaster Bibles, King's Bible, Lisbon Bible...) as one `http_index` item with several listings (crawler now accepts `index_urls`).
- Stephanus 1550: BSB copy bsb11058944 (NoC-NC, personal_use), MDZ IIIF manifest unverified.

## Weekly pass 2026-12-20
- Status (laptop, 12:45 UTC): 28 complete, 2 partial, 1 failed, 24 pending; 3,088 files, 99.1 GB. Nightly task healthy (no log for Dec 18; the Dec 17 run stopped early).
- Hand downloads: the owner (with Grok's help) filled `20_restricted/manuscript_images/manual/<id>/`. New `import_manual_inbox()` copies those files (never moves or deletes) into each `manual` item's folder with sha256/md5 and keeps SOURCE.txt notes as `owner_source_notes`. Folder names `<id>` or `img.<id>`. Note files alone don't mark an item complete. The `gap.*`, `nas.*` and `od.*` folders there belong to other jobs and are left alone.
- Now `manual`: chester_beatty_papyri_cbl, michigan_p46, claromontanus_gallica, codex_argenteus_uppsala, coptic_versions_morgan (plus ephraemi_gallica).
- url_template: a numbered image that returns 404 is recorded as `missing_at_source` and left out of the plan (fixes bodmer_p72_jude, stuck at 107/108 on _001).
- sinaiticus_tischendorf_1862: five DLI scans on archive.org now have PDFs and JP2 zips; switched to `ia` (rev 2).
- codex_argenteus_1927: ia_search had matched one unrelated museum photo; now lookup (rev 2). The stray file stays on the NAS.
- chester_beatty_kenyon_1933: every archive.org copy is lending-only; now lookup.
- Inbox contents checked (laptop, read-only): CBL 292 PDFs (BP I-XII, CC BY 4.0); Michigan P46 60 JPEGs (public domain, now `open`); Morgan 20 small page JPEGs; Claromontanus 2 Gallica PDFs (Grec 107 whole, 107 A); Uppsala folder holds the complete 1927 Argenteus facsimile (958 pp., PDM). `manual` items may name their inbox folder (`fetch.inbox`); two new items file the owner's `img.fathers_manuscripts` (Augustine, BnF lat. 1951; note says "binding only", check) and `img.creeds_councils_oldest_mss` (Rylands Greek P 6; contents unconfirmed). Filing happens at the start of the next nightly run.

## Weekly pass 2026-12-27
- Added Cod. Sang. 1395 (oldest Vulgate Gospels fragments, e-codices IIIF, CC BY-NC, personal_use).
- codex_argenteus_1927 -> link_only: the facsimile is held under codex_argenteus_uppsala (owner's Alvin PDF).
- Ginsburg 1897-98 facsimiles and the Vaticanus phototypic editions are still not on archive.org (searched again); HathiTrust, Google Books and e-codices can't be reached from the cloud sandbox.
