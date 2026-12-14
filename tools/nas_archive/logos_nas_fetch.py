#!/usr/bin/env python3
"""Fetch approved open sources into the Logos NAS archive.

Reads logos_nas_archive_manifest.json and mirrors the chosen tiers into
<dest>/10_open, <dest>/20_restricted and <dest>/40_offline_tools. It never deletes
anything. Each fetched item gets a _source.json provenance file, and every action is
appended to <dest>/_manifest/fetch_log.jsonl.

Examples (Windows PowerShell, NAS mapped as Z:):
  python logos_nas_fetch.py --dest Z:\\logos-archive --dry-run
  python logos_nas_fetch.py --dest Z:\\logos-archive --tiers P0-open
  python logos_nas_fetch.py --dest Z:\\logos-archive --tiers P0-open,P1-open --allow-large
  python logos_nas_fetch.py --dest Z:\\logos-archive --tiers P0-nc_segregated --include-restricted

Needs: Python 3.9+, git. Optional: `ia` (pip install internetarchive) for archive.org
items, `hf` (pip install huggingface_hub) for the Sefaria export.
Licence classes in the manifest are AI drafts; only the owner decides source rights.
"""
import argparse, datetime, hashlib, json, os, shutil, subprocess, sys, urllib.request
from pathlib import Path

LARGE = 2_000_000_000

def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def run(cmd, dry):
    print("  $", " ".join(cmd))
    if dry:
        return 0, ""
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        print("   ", (p.stderr or p.stdout).strip()[-400:])
    return p.returncode, p.stdout.strip()

def fetch_git(spec, target, dry):
    if (target / ".git").exists():
        rc, _ = run(["git", "-C", str(target), "pull", "--ff-only", "--depth", "1"], dry)
    else:
        if not dry:
            target.parent.mkdir(parents=True, exist_ok=True)
        rc, _ = run(["git", "-c", "core.longpaths=true", "clone", "--depth", "1", spec["repo"], str(target)], dry)
    commit = None
    if not dry and rc == 0:
        commit = run(["git", "-C", str(target), "rev-parse", "HEAD"], False)[1]
    return rc, {"commit": commit}

def fetch_http(spec, target, dry):
    url = spec["url"]
    name = url.rstrip("/").split("/")[-1].split("?")[0] or "download"
    out = target / name
    print(f"  GET {url} -> {out}")
    if dry:
        return 0, {}
    target.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(out.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "logos-archive-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    os.replace(tmp, out)
    return 0, {"file": name, "bytes": out.stat().st_size, "sha256": sha256(out)}

def fetch_ia(spec, target, dry, item=None):
    if not shutil.which("ia") and not dry:
        print("  skipped: install the Internet Archive CLI (pip install internetarchive)")
        return 2, {}
    rc_all = 0
    if not dry:
        target.mkdir(parents=True, exist_ok=True)  # ia --destdir must already exist
    for ident in spec["identifiers"]:
        rc, _ = run(["ia", "download", ident, f"--glob={spec.get('glob', '*')}", "--destdir", str(target)], dry)
        rc_all = rc_all or rc
    extra = {"identifiers": spec["identifiers"]}
    if dry:
        return rc_all, extra
    # Record a checksum for every downloaded file and compare with the custody block.
    expected = {}
    for scan in ((item or {}).get("custody") or {}).get("scans", []) or []:
        for ef in scan.get("expected_files", []) or []:
            expected[(scan.get("archive_org_identifier"), ef.get("name"))] = ef
    files, mismatches = [], []
    for ident in spec["identifiers"]:
        d = target / ident
        if not d.is_dir():
            continue
        for f in sorted(d.iterdir()):
            if not f.is_file():
                continue
            md5 = hashlib.md5()
            with open(f, "rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b""):
                    md5.update(chunk)
            rec = {"identifier": ident, "file": f.name, "bytes": f.stat().st_size,
                   "md5": md5.hexdigest(), "sha256": sha256(f)}
            ef = expected.get((ident, f.name))
            if ef:
                ok = (ef.get("md5") in (None, rec["md5"])) and (str(ef.get("size") or rec["bytes"]) == str(rec["bytes"]))
                rec["matches_custody"] = ok
                if not ok:
                    mismatches.append(rec)
                    print(f"   CUSTODY MISMATCH {ident}/{f.name}: expected md5 {ef.get('md5')} size {ef.get('size')}, got {rec['md5']} {rec['bytes']}")
            files.append(rec)
    for (ident, name), ef in expected.items():
        if ident in spec["identifiers"] and not any(r["identifier"] == ident and r["file"] == name for r in files):
            print(f"   expected file not downloaded: {ident}/{name}")
    extra.update({"files": files, "custody_mismatches": len(mismatches)})
    if mismatches:
        rc_all = rc_all or 3
    return rc_all, extra

def fetch_hf(spec, target, dry):
    exe = shutil.which("hf") or shutil.which("huggingface-cli")
    if not exe and not dry:
        print("  skipped: install huggingface_hub (pip install -U huggingface_hub)")
        return 2, {}
    cmd = [exe or "hf", "download", spec["repo"], "--local-dir", str(target)]
    for pat in spec.get("include", []):
        cmd += ["--include", pat]
    rc, _ = run(cmd, dry)
    return rc, {"include": spec.get("include")}

FETCHERS = {"git": fetch_git, "http": fetch_http, "ia": fetch_ia, "hf": fetch_hf}

def write_catalogues(items, dest, dry, tag=""):
    links = [i for i in items if i["licence_class"] == "link_only"]
    manual = [i for i in items if i["fetch"]["kind"] == "manual"]
    if dry:
        print(f"\nWould write 30_links/links.md ({len(links)} items) and _manifest/manual_todo.md ({len(manual)} items)")
        return
    (dest / "30_links").mkdir(parents=True, exist_ok=True)
    (dest / "_manifest").mkdir(parents=True, exist_ok=True)
    with open(dest / "30_links" / f"links{tag}.md", "w", encoding="utf-8") as f:
        f.write("# Link-only sources (copyrighted or paid; do not mirror)\n\n")
        for i in links:
            f.write(f"- **{i['name']}** ({i['importance']}): {i['landing_url']}. {i['notes']}\n")
    with open(dest / "_manifest" / f"manual_todo{tag}.md", "w", encoding="utf-8") as f:
        f.write("# Items to fetch by hand (no stable direct download)\n\n")
        for i in manual:
            where = i.get("nas_path") or "-"
            f.write(f"- [ ] {i['tier']} **{i['name']}** -> `{where}`: {i['landing_url']} ({i['approx_size']}). {i['notes']}\n")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", default=str(Path(__file__).with_name("logos_nas_archive_manifest.json")))
    ap.add_argument("--dest", required=True, help="archive root on the NAS, e.g. Z:\\logos-archive")
    ap.add_argument("--tiers", default="P0-open", help="comma list, e.g. P0-open,P1-open")
    ap.add_argument("--only", default="", help="comma list of item ids")
    ap.add_argument("--include-restricted", action="store_true", help="allow nc_segregated items (owner approved)")
    ap.add_argument("--allow-large", action="store_true", help="allow items estimated over 2 GB (owner approved)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    data = json.load(open(a.manifest, encoding="utf-8"))
    items = data["items"]
    dest = Path(a.dest)
    tiers = {t.strip() for t in a.tiers.split(",") if t.strip()}
    only = {t.strip() for t in a.only.split(",") if t.strip()}
    log_path = dest / "_manifest" / "fetch_log.jsonl"
    if not a.dry_run:
        log_path.parent.mkdir(parents=True, exist_ok=True)

    done_keys = set()
    counts = {"fetched": 0, "skipped": 0, "failed": 0}
    for it in items:
        if only and it["id"] not in only:
            continue
        if not only and it["tier"] not in tiers:
            continue
        spec = it["fetch"]
        kind = spec["kind"]
        if kind not in FETCHERS:
            continue
        if it["licence_class"] == "nc_segregated" and not a.include_restricted:
            print(f"- {it['id']}: restricted, needs --include-restricted"); counts["skipped"] += 1; continue
        if (it.get("size_bytes_estimate") or 0) >= LARGE and not a.allow_large:
            print(f"- {it['id']}: about {it['approx_size']}, needs --allow-large"); counts["skipped"] += 1; continue
        key = json.dumps(spec, sort_keys=True)
        if key in done_keys:
            continue
        done_keys.add(key)
        target = dest / Path(it["nas_path"])
        print(f"+ {it['id']} [{it['tier']}, {it['licence']}] -> {target}")
        try:
            if kind == "ia":
                rc, extra = fetch_ia(spec, target, a.dry_run, it)
            else:
                rc, extra = FETCHERS[kind](spec, target, a.dry_run)
        except Exception as e:  # keep going on network errors
            print("   error:", e); rc, extra = 1, {"error": str(e)}
        status = "dry_run" if a.dry_run else ("ok" if rc == 0 else "failed")
        counts["fetched" if rc == 0 else "failed"] += 1
        rec = {"id": it["id"], "status": status, "at": now(), "tier": it["tier"], "licence": it["licence"],
               "licence_class": it["licence_class"], "licence_verified": it["licence_verified"],
               "landing_url": it["landing_url"], "fetch": spec, **extra}
        if not a.dry_run:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            if rc == 0:
                target.mkdir(parents=True, exist_ok=True)
                with open(target / "_source.json", "w", encoding="utf-8") as f:
                    json.dump({**rec, "name": it["name"], "attribution_notes": it["notes"],
                               "custody": it.get("custody"), "graph": it.get("graph")}, f, indent=1, ensure_ascii=False)
    stem = Path(a.manifest).stem
    tag = "" if stem == "logos_nas_archive_manifest" else f"_{stem}"
    write_catalogues(items, dest, a.dry_run, tag)
    print(f"\nDone: {counts}")

if __name__ == "__main__":
    sys.exit(main())
