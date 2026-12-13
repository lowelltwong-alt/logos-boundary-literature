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
