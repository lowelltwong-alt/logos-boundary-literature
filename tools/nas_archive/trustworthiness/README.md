# Trustworthiness archive: download list (owner-approved 2026-12-14)

Writings that carry the case for the Bible's faithful transmission, translation, interpretation,
and the history of orthodox doctrine and the schisms. Human-readable list: Claude doc
"What to download to preserve the case for the Bible's trustworthiness".

- `trust_manifest.json` - 137 items in the `logos_nas_archive_manifest.v1` format, so the existing
  `nas-archive-plan/logos_nas_fetch.py` reads it unchanged:
  - 89 archive.org works (309 scans; PDF page images + OCR text via `--glob "*.pdf|*_djvu.txt"`)
  - 15 CCEL PDFs that complete the 38-volume Ante-Nicene and Nicene Fathers
  - 4 unfoldingWord git repos (Translation Notes, Academy, Words, Questions), 1 OAPEN PDF
  - 6 manual items (written to `_manifest/manual_todo.md`), 22 books to buy (to `30_links/links.md`)
- Every item has a `graph` block: ontology_core node class, evidence role, date block,
  and where known era, event, doctrine locus, tradition scope and side (doctrine-genealogy fields).
- `spec.py` / `build.py` - how the list was made (archive.org search by title, author and date).
  The archive.org copies were picked automatically; multi-volume sets may have gaps or duplicates.

Run (Windows, NAS mapped as Z:, from the nas-archive-plan folder; needs `pip install internetarchive`):

    python logos_nas_fetch.py --manifest ..\trustworthiness-archive\trust_manifest.json --dest Z:\logos-archive --tiers T1-open,T2-open,T3-open --dry-run
    python logos_nas_fetch.py --manifest ..\trustworthiness-archive\trust_manifest.json --dest Z:\logos-archive --tiers T1-open,T2-open,T3-open

Size: roughly 10 GB. Licences: pre-1930 public domain by date (`licence_verified: false` until
checked on each archive.org page); CCEL files personal use; only the owner decides rights for any use
beyond private study.
