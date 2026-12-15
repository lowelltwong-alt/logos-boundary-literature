# Manuscript photo and historic-scan crawl (T816)

A slow, months-long crawl that fills the owner's NAS archive with photographs of the key
biblical manuscripts, early printed Bibles, and page scans of the church fathers' and major
theologians' works, for **personal, non-commercial study only**. Pointers and code only:
no images are ever committed here.

- `catalog.json` - the list of what to collect (built from `build_catalog.py`). Each item has a
  priority, holder, why it matters, terms link and quote, and a rights class:
  `open` -> `10_open/`, `personal_use` -> `20_restricted/`, `permission_needed` and
  `link_only` -> never downloaded. `fetch.kind = lookup` marks targets still being researched.
- `image_crawl.py` - standard-library downloader (archive.org items and searches, IIIF v2/v3,
  plain directory listings, numbered image templates). One request at a time, 1.5 s between
  requests per host, bandwidth cap, `.part` files, size checks, `_source.json` per item.
- Tracking: `<dest>/_manifest/image_crawl/state.json` remembers every item's status
  (complete, partial, failed, pending). Each run resumes partial items first, retries failed
  ones with back-off (1, 2, 4 ... max 14 days), then starts new ones by priority.
  `STATUS.md` / `status.json` summarise it, including items awaiting permission.
- `run_crawl.ps1` / `install_task.ps1` - Windows runner and the nightly scheduled task
  (00:30, 7 h window, AC power only, ~6 Mbit/s cap). The runner `git pull`s first, so catalog
  updates pushed to this branch reach the laptop automatically.

Rights classes are AI drafts from each holder's published terms. Only the owner decides rights
for any use beyond private study. Nothing from the NAS may enter a Logos repo without the
source-intake workflow.

Plan and permission letters: Claude doc "Manuscript photo archive: plan and permission requests".

## Records on the NAS (custody and tags)

- Each item folder's `_source.json` carries a `custody` block shaped as a custody-pack `SourceCopy`
  (citation, copy_status, source_url, hosted_by, publisher, nas_path, rights_class, licence,
  downloaded_at, per-file sha256 and md5, custody events; for archive.org scans also the physical
  copy's holder, digitiser, scan date and call number). archive.org files are md5-checked against
  the published value before they are kept.
- `tags` use `prefix:value` (group, type, date, lang, corpus, witness, topic, holder, rights).
- `_manifest/image_crawl/catalog_index.csv` (opens in Excel) and `.json` list every item with tags,
  folder, status and rights, for search and filtering.
