# T815 handoff: NAS reference archive manifest and fetch script

- Agent: claude (Opus 5.5). Branch: claude/project-thread-25aw53. Date: 2026-12-10.
- Scope: added `tools/nas_archive/` (pointer manifest, fetch script, church-fathers manifest). No source text, no rows in registries, no validator or schema changes.
- Why here: source intake lives in this repo; the manifest is a pointer list for the owner's NAS mirror.
- Owner decisions used: owner chose "Everything incl. offline Wikipedia" on 2026-12-09; Rahlfs LXX waits for the CCAT user declaration.
- Open: confirm NAS path (proposed `\\192.168.1.201\AI.Workspace\Logos\logos-archive`); owner confirms licence classes before any use beyond personal study.
- Next agent: run `python tools/nas_archive/logos_nas_fetch.py --dest <NAS path> --dry-run` first.
