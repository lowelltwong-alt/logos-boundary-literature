#!/usr/bin/env python3
"""Fixity (tamper-evidence) checks for the Logos NAS archive.

  create : hash every file under ROOT and write _manifest/fixity/SHA256SUMS-<date>.txt
           (standard `sha256sum` format) plus a small summary JSON.
  verify : re-hash every file listed in a SHA256SUMS file and report files that are
           changed, missing, or new since that list was made. Exit code 1 if anything differs.

Read-only on the archive itself; it only writes into _manifest/fixity/.
Keep a copy of each SHA256SUMS file somewhere else too (USB drive, printout, email to
yourself), so the files and their fingerprints can never be changed together.

  python logos_nas_fixity.py create Z:\\01-Projects\\Logos\\staging\\logos-archive
  python logos_nas_fixity.py verify Z:\\...\\logos-archive Z:\\...\\_manifest\\fixity\\SHA256SUMS-2026-12-14.txt
"""
import datetime, hashlib, json, os, sys
from pathlib import Path

SKIP_DIRS = {"#recycle", "@Recycle", "#snapshot", ".git"}

def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(4 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def walk(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS
                             and not (Path(dirpath).name == "_manifest" and d == "fixity"))
        for name in sorted(filenames):
            p = Path(dirpath) / name
            yield p.relative_to(root).as_posix(), p

def create(root):
    root = Path(root)
    out_dir = root / "_manifest" / "fixity"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.date.today().isoformat()
    out = out_dir / f"SHA256SUMS-{stamp}.txt"
    n = total = errors = 0
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        for rel, p in walk(root):
            try:
                f.write(f"{sha256(p)}  {rel}\n")
                n += 1; total += p.stat().st_size
            except OSError as e:
                errors += 1; print("unreadable:", rel, e)
            if n % 5000 == 0 and n:
                print(f"  {n} files hashed")
    digest = sha256(out)
    summary = {"created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
               "root": str(root), "files": n, "bytes": total, "unreadable": errors,
               "sums_file": out.name, "sums_file_sha256": digest}
    (out_dir / f"SUMMARY-{stamp}.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))
    print("Write down or print the sums_file_sha256 above and keep it away from the NAS.")

def verify(root, sums):
    root = Path(root)
    expected = {}
    for line in open(sums, encoding="utf-8"):
        h, rel = line.rstrip("\n").split("  ", 1)
        expected[rel] = h
    changed, missing, seen = [], [], set()
    for rel, h in expected.items():
        p = root / rel
        seen.add(rel)
        if not p.exists():
            missing.append(rel); continue
        if sha256(p) != h:
            changed.append(rel)
    new = [rel for rel, _ in walk(root) if rel not in seen]
    report = {"checked": len(expected), "changed": len(changed), "missing": len(missing), "new": len(new)}
    print(json.dumps(report, indent=1))
    for label, items in (("CHANGED", changed), ("MISSING", missing), ("NEW", new)):
        for rel in items[:200]:
            print(label, rel)
    return 1 if changed or missing else 0

if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "create":
        create(sys.argv[2])
    elif len(sys.argv) >= 4 and sys.argv[1] == "verify":
        sys.exit(verify(sys.argv[2], sys.argv[3]))
    else:
        print(__doc__); sys.exit(2)
