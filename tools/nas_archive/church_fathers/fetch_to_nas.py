"""Download the church-fathers NAS manifest to a folder you choose.

Usage:  python fetch_to_nas.py nas_manifest.tsv "\\\\NAS\\Library\\ChurchFathers" [--tier 1]

- Direct file URLs (.pdf/.txt) are downloaded; archive.org "details" pages and
  GitHub repos are listed in TODO.txt for manual download (ia CLI / git clone).
- Writes PROVENANCE.tsv next to the files: source URL, date, rights note.
- Rows in 03_reference_only are never downloaded.
"""
import csv, datetime, os, sys, urllib.request

def main():
    manifest, dest = sys.argv[1], sys.argv[2]
    tier = int(sys.argv[sys.argv.index("--tier") + 1]) if "--tier" in sys.argv else 9
    today = datetime.date.today().isoformat()
    todo, prov = [], []
    for row in csv.DictReader(open(manifest, encoding="utf-8"), delimiter="\t"):
        if int(row["tier"]) > tier:
            continue
        folder = os.path.join(dest, *row["nas_folder"].split("/"))
        url = row["url"]
        if row["nas_folder"].startswith("03_reference_only"):
            todo.append(f"REFERENCE ONLY (do not store): {url}")
            continue
        if not url.lower().endswith((".pdf", ".txt", ".xml")):
            todo.append(f"{row['id']}: download manually into {folder}: {url}")
            continue
        os.makedirs(folder, exist_ok=True)
        target = os.path.join(folder, os.path.basename(url))
        if os.path.exists(target):
            print("have", target); continue
        try:
            urllib.request.urlretrieve(url, target)
            print("got ", target)
            prov.append([row["id"], target, url, today, row["edition_or_translation"], row["rights_call_needed"]])
        except Exception as e:  # report and keep going
            todo.append(f"{row['id']}: FAILED ({e}): {url}")
    with open(os.path.join(dest, "PROVENANCE.tsv"), "a", encoding="utf-8", newline="") as f:
        csv.writer(f, delimiter="\t").writerows(prov)
    with open(os.path.join(dest, "TODO.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(todo) + "\n")
    print(f"done; {len(prov)} downloaded, {len(todo)} items in TODO.txt")

if __name__ == "__main__":
    main()
