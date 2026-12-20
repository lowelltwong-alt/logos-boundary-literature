#!/usr/bin/env python3
"""Slow, resumable crawler for the Logos manuscript and historic-scan photo archive (T816).

Reads catalog.json (next to this script) and downloads the items whose rights class
allows a personal-use copy into the owner's NAS. It remembers what is incomplete in a
tracking file on the NAS and, on every run, finishes partial items first, retries failed
ones with a back-off, and only then starts new ones. Nothing is ever deleted.

Rights classes in catalog.json:
  open              public domain / CC BY / CC BY-SA        -> <dest>/10_open/...
  personal_use      non-commercial or personal-use terms     -> <dest>/20_restricted/...
  permission_needed  never downloaded; listed in STATUS.md as awaiting permission
  link_only         never downloaded
An item with "fetch": {"kind": "lookup"} is a target still being researched.

Fetch kinds: ia (archive.org identifiers), ia_search (archive.org query, resolved once a
month), iiif (IIIF v2/v3 manifest URLs), http (direct file URLs).

Usage (Windows, NAS mapped as Z:):
  python image_crawl.py --dest "Z:\\01-Projects\\Logos\\staging\\logos-archive" --dry-run
  python image_crawl.py --dest "Z:\\..." --max-hours 6 --max-gb 40 --rate-mbps 3
  python image_crawl.py --dest "Z:\\..." --status-only
Needs Python 3.9+ only (standard library).
"""
import argparse, datetime, hashlib, json, os, re, sys, time, urllib.parse, urllib.request
import urllib.error
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Use the operating system's certificate store where possible (some library servers send
# incomplete chains that Windows can complete but Python's bundled store cannot).
try:
    import truststore
except ImportError:
    try:
        from pip._vendor import truststore
    except ImportError:
        truststore = None
if truststore:
    truststore.inject_into_ssl()
UA = "Mozilla/5.0 (compatible; logos-personal-archive-crawler/1.1; personal non-commercial study; one request at a time)"
DOWNLOAD_CLASSES = {"open": "10_open", "personal_use": "20_restricted"}
IA_KEEP_FORMATS = {
    "Single Page Processed JP2 ZIP", "Single Page Original JP2 ZIP", "Single Page Original JP2 Tar",
    "Single Page Processed TIFF ZIP", "Single Page Original TIFF ZIP", "Text PDF", "Image Container PDF",
    "Additional Text PDF", "JPEG", "PNG", "TIFF", "JPEG 2000", "Portable Document Format",
}
SEARCH_REFRESH_DAYS = 30
MAX_BACKOFF_DAYS = 14


def now():
    return datetime.datetime.now(datetime.timezone.utc)


def iso(t=None):
    return (t or now()).isoformat(timespec="seconds")


def parse_iso(s):
    return datetime.datetime.fromisoformat(s) if s else None


class Budget:
    def __init__(self, max_hours, max_gb, rate_mbps, dry):
        self.start = time.monotonic()
        self.deadline = self.start + max_hours * 3600
        self.max_bytes = int(max_gb * 1e9)
        self.rate = rate_mbps * 1e6 / 8 if rate_mbps else 0  # bytes per second
        self.bytes = 0
        self.dry = dry

    def exhausted(self):
        return time.monotonic() > self.deadline or self.bytes >= self.max_bytes

    def throttle(self, n):
        self.bytes += n
        if self.rate:
            expected = self.bytes / self.rate
            elapsed = time.monotonic() - self.start
            if expected > elapsed:
                time.sleep(min(expected - elapsed, 5))


class HostPacer:
    def __init__(self, delay):
        self.delay = delay
        self.last = {}

    def wait(self, url):
        host = urllib.parse.urlparse(url).netloc
        gap = time.monotonic() - self.last.get(host, 0)
        if gap < self.delay:
            time.sleep(self.delay - gap)
        self.last[host] = time.monotonic()


PACER = HostPacer(1.5)


def http_get(url, timeout=120):
    PACER.wait(url)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=timeout)


def get_json(url):
    for attempt in range(3):
        try:
            with http_get(url, timeout=90) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < 2:
                time.sleep(60 * (attempt + 1))
                continue
            raise


def file_hashes(path):
    h, m = hashlib.sha256(), hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
            m.update(chunk)
    return h.hexdigest(), m.hexdigest()


def download(url, out, budget, expected_size=None, expected_md5=None):
    """Download url to out via a .part file. Returns (bytes, sha256, md5)."""
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".part")
    h, m = hashlib.sha256(), hashlib.md5()
    n = 0
    for attempt in range(3):
        try:
            with http_get(url, timeout=300) as r, open(tmp, "wb") as f:
                while True:
                    chunk = r.read(1 << 18)
                    if not chunk:
                        break
                    f.write(chunk)
                    h.update(chunk)
                    m.update(chunk)
                    n += len(chunk)
                    budget.throttle(len(chunk))
            break
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < 2:
                h, m, n = hashlib.sha256(), hashlib.md5(), 0
                time.sleep(120 * (attempt + 1))
                continue
            raise
    if n == 0:
        tmp.unlink(missing_ok=True)
        raise IOError(f"empty response for {url}")
    if expected_size and int(expected_size) != n:
        tmp.unlink(missing_ok=True)
        raise IOError(f"size mismatch for {url}: got {n}, expected {expected_size}")
    if expected_md5 and m.hexdigest() != expected_md5:
        tmp.unlink(missing_ok=True)
        raise IOError(f"md5 mismatch for {url}: the file differs from what the source published")
    os.replace(tmp, out)
    return n, h.hexdigest(), m.hexdigest()


def safe_name(s, limit=120):
    s = re.sub(r"[<>:\"/\\|?*\x00-\x1f]", "_", s).strip(" .")
    return s[:limit] or "file"


# ---------------------------------------------------------------- planning ----------

def plan_ia_identifier(ident):
    meta = get_json(f"https://archive.org/metadata/{urllib.parse.quote(ident)}")
    if not meta or "files" not in meta:
        raise IOError(f"archive.org item not found: {ident}")
    if meta.get("metadata", {}).get("access-restricted-item") in (True, "true"):
        raise IOError(f"archive.org item {ident} is lending-library only (borrow, not download); skipped")
    files = []
    for f in meta["files"]:
        fmt = f.get("format", "")
        if fmt not in IA_KEEP_FORMATS:
            continue
        if fmt == "Text PDF" and any(x.get("format") in ("Image Container PDF", "Portable Document Format")
                                     and x.get("source") == "original" for x in meta["files"]):
            continue  # prefer the original PDF over the derived one
        name = f["name"]
        files.append({
            "rel": f"{safe_name(ident)}/{name.replace('/', os.sep)}",
            "url": f"https://archive.org/download/{urllib.parse.quote(ident)}/{urllib.parse.quote(name)}",
            "size": f.get("size"),
            "sha1": f.get("sha1"),
            "md5": f.get("md5"),
        })
    info = {k: meta.get("metadata", {}).get(k) for k in ("title", "date", "creator", "publisher", "volume", "rights", "licenseurl",
             "possible-copyright-status", "contributor", "sponsor", "scanningcenter", "scandate", "call_number")}
    info["metadata_read_at"] = iso()
    return files, {ident: info}


def resolve_ia_search(fetch, item_state):
    last = parse_iso(item_state.get("search_resolved_at"))
    if last and (now() - last).days < SEARCH_REFRESH_DAYS and item_state.get("search_ids"):
        return item_state["search_ids"]
    q = urllib.parse.quote(fetch["query"])
    rows = int(fetch.get("max_items", 50))
    url = (f"https://archive.org/advancedsearch.php?q={q}&fl[]=identifier&fl[]=date&rows={rows}"
           f"&sort[]={urllib.parse.quote(fetch.get('sort', 'identifier asc'))}&output=json")
    docs = get_json(url)["response"]["docs"]
    ids = [d["identifier"] for d in docs if d["identifier"] not in set(fetch.get("exclude", []))]
    item_state["search_ids"] = ids
    item_state["search_resolved_at"] = iso()
    return ids


def _pick_body(body):
    """Return the image resource to fetch; for a Choice (e.g. visible / raking light) take the first."""
    if isinstance(body, list):
        body = body[0] if body else {}
    if not isinstance(body, dict):
        return {}
    if body.get("type") in ("Choice", "oa:Choice") or body.get("@type") == "oa:Choice":
        opts = body.get("items") or ([body["default"]] if body.get("default") else []) + (body.get("item") or [])
        body = opts[0] if opts else {}
    return body


def _image_url(res, v3):
    svc = res.get("service", [])
    svc = svc[0] if isinstance(svc, list) and svc else svc
    sid = isinstance(svc, dict) and (svc.get("id") or svc.get("@id"))
    if sid:
        return sid.rstrip("/") + ("/full/max/0/default.jpg" if v3 and "ImageService2" not in str(svc.get("type", "")) else "/full/full/0/default.jpg")
    return res.get("id") or res.get("@id")


def plan_iiif(manifest_url, idx, item_state=None):
    man = get_json(manifest_url)
    files, missing = [], 0
    label = f"m{idx:02d}"
    if "sequences" in man:  # IIIF v2
        canvases = (man.get("sequences") or [{}])[0].get("canvases", [])
        for i, c in enumerate(canvases, 1):
            imgs = c.get("images", [])
            url = _image_url(_pick_body(imgs[0].get("resource", {})), False) if imgs else None
            if url:
                files.append({"rel": f"{label}/{i:04d}.jpg", "url": url})
            else:
                missing += 1
    else:  # IIIF v3
        for i, c in enumerate(man.get("items", []), 1):
            try:
                body = _pick_body(c["items"][0]["items"][0]["body"])
            except (KeyError, IndexError, TypeError):
                body = {}
            url = _image_url(body, True) if body else None
            if url:
                files.append({"rel": f"{label}/{i:04d}.jpg", "url": url})
            else:
                missing += 1
    if missing and item_state is not None:
        item_state.setdefault("plan_errors", {})[manifest_url] = f"{missing} canvases had no usable image"
    return files, man


def build_plan(item, item_state, dest_dir):
    fetch = item["fetch"]
    kind = fetch["kind"]
    files, extra = [], {}
    if kind == "ia":
        for ident in fetch["identifiers"]:
            f, info = plan_ia_identifier(ident)
            files += f
            extra.update(info)
    elif kind == "ia_search":
        for ident in resolve_ia_search(fetch, item_state):
            try:
                f, info = plan_ia_identifier(ident)
            except Exception as e:  # one bad item should not block the series
                item_state.setdefault("plan_errors", {})[ident] = str(e)[:300]
                continue
            files += f
            extra.update(info)
    elif kind == "iiif":
        for i, m in enumerate(fetch["manifests"], 1):
            f, man = plan_iiif(m, i, item_state)
            files += f
            dest_dir.mkdir(parents=True, exist_ok=True)
            (dest_dir / f"m{i:02d}_manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    elif kind == "http_index":
        # plain directory listing (e.g. OPenn); take links matching the pattern
        indexes = fetch.get("index_urls") or [fetch["index_url"]]
        pat = re.compile(fetch.get("pattern", r"\.(jpe?g|tiff?|xml)$"), re.I)
        for index_url in indexes:
            # several listings: one subfolder each, named after the part before /data/
            sub = "" if len(indexes) == 1 else safe_name(index_url.split("/data/")[0].rstrip("/").split("/")[-1]) + "/"
            try:
                with http_get(index_url) as r:
                    html = r.read().decode("utf-8", "replace")
            except Exception as e:
                item_state.setdefault("plan_errors", {})[index_url] = str(e)[:300]
                continue
            for href in sorted(set(re.findall(r'href="([^"?#]+)"', html))):
                if pat.search(href):
                    files.append({"rel": sub + safe_name(urllib.parse.unquote(href.split("/")[-1])),
                                  "url": urllib.parse.urljoin(index_url, href)})
    elif kind == "url_template":
        # numbered images with no manifest: probe from start until `stop_after` misses in a row
        tpl, n, misses = fetch["template"], int(fetch.get("start", 1)), 0
        known = item_state.get("template_count")
        end = known or int(fetch.get("max", 2000))
        while n <= end and misses < int(fetch.get("stop_after", 3)):
            u = tpl.format(n=n)
            if known:
                if f"{n:04d}.jpg" not in item_state.get("missing_at_source", []):
                    files.append({"rel": f"{n:04d}.jpg", "url": u})
            else:
                try:
                    PACER.wait(u)
                    urllib.request.urlopen(urllib.request.Request(u, method="HEAD", headers={"User-Agent": UA}), timeout=60).close()
                    files.append({"rel": f"{n:04d}.jpg", "url": u})
                    misses = 0
                except urllib.error.HTTPError:
                    misses += 1
            n += 1
        if files and not known:
            item_state["template_count"] = int(files[-1]["rel"].split(".")[0])
    elif kind == "http":
        for u in fetch["urls"]:
            files.append({"rel": safe_name(urllib.parse.unquote(u.rstrip("/").split("/")[-1].split("?")[0])), "url": u})
    else:
        raise ValueError(f"unsupported fetch kind {kind}")
    return files, extra


# ---------------------------------------------------------------- state -------------

def load_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def save_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, path)


def item_dir(dest, item):
    cls = DOWNLOAD_CLASSES[item["rights_class"]]
    return dest / cls / item["nas_subdir"] / item["id"]


def due_for_retry(st):
    if st.get("status") != "failed":
        return True
    last = parse_iso(st.get("last_attempt"))
    wait_days = min(2 ** max(st.get("attempts", 1) - 1, 0), MAX_BACKOFF_DAYS)
    return not last or now() - last >= datetime.timedelta(days=wait_days)


def order_items(catalog, state):
    rank = {"partial": 0, "failed": 1, "pending": 2, "complete": 3}
    work = []
    for it in catalog["items"]:
        if it["rights_class"] not in DOWNLOAD_CLASSES or it["fetch"]["kind"] in ("lookup", "manual"):
            continue
        st = state["items"].setdefault(it["id"], {"status": "pending"})
        if it.get("revision", 1) > st.get("revision", 1):  # catalog fixed this item: re-plan it
            st.update({"status": "pending", "attempts": 0, "revision": it["revision"]})
        if st["status"] == "complete" and it["fetch"]["kind"] != "ia_search":
            continue
        if st["status"] == "complete":  # series: recheck monthly for new volumes
            last = parse_iso(st.get("search_resolved_at"))
            if last and (now() - last).days < SEARCH_REFRESH_DAYS:
                continue
        if not due_for_retry(st):
            continue
        work.append((rank.get(st["status"], 2), it.get("priority", 9), it["id"], it))
    return [w[-1] for w in sorted(work, key=lambda w: w[:3])]


HOSTS = {"archive.org": "Internet Archive (archive.org)", "cudl.lib.cam.ac.uk": "Cambridge Digital Library",
         "bl.digirati.io": "British Library", "openn.library.upenn.edu": "OPenn, University of Pennsylvania Libraries",
         "iiif.hedera.unige.ch": "Bodmer Lab, University of Geneva", "www.manuscripta.se": "manuscripta.se",
         "www.e-codices.unifr.ch": "e-codices", "www.digitalcollections.manchester.ac.uk": "Manchester Digital Collections",
         "api.digitale-sammlungen.de": "Munich Digitization Center (MDZ), Bayerische Staatsbibliothek"}


def custody_block(item, extra, d, done, complete):
    """SourceCopy record (custody pack): citation, where our copy came from, when, licence, checksums."""
    fetch = item["fetch"]
    if fetch["kind"] == "manual":
        times = sorted(v["at"] for v in done.values()) if done else []
        return {"class": "SourceCopy",
                "citation": f"{item['title']}. Held by {item.get('holder')}. Digital copy from {fetch.get('host')}.",
                "copy_status": "held" if complete else "planned", "source_url": fetch.get("source_url"),
                "hosted_by": fetch.get("host"), "publisher": item.get("holder"), "nas_path": str(d),
                "rights_class": item["rights_class"], "license": item.get("terms_note"), "license_url": item.get("terms_url"),
                "license_verified": False, "attribution": item.get("holder"),
                "commercial_use_allowed": False if item["rights_class"] == "personal_use" else None,
                "use": "Personal, non-commercial study only.", "downloaded_at": times[-1] if times else None,
                "fetched_by": "Downloaded by hand by the owner with the site's own Download button", "fetch_kind": "manual",
                "catalogued_by": "Claude for the project owner",
                "files": {k: {"bytes": v["bytes"], "sha256": v.get("sha256"), "md5": v.get("md5"), "original_name": v.get("original_name")}
                          for k, v in sorted(done.items())},
                "custody_events": [{"custody_event_type": "downloaded", "at": times[-1], "by": "owner, by hand"}] if times else []}
    first_url = (fetch.get("manifests") or fetch.get("index_urls") or [fetch.get("index_url") or fetch.get("template") or ""])[0]
    if fetch["kind"] in ("ia", "ia_search"):
        first_url = "https://archive.org/details/" + (next(iter(extra), "") if extra else "")
    host = urllib.parse.urlparse(first_url).netloc
    times = sorted(v["at"] for v in done.values()) if done else []
    c = {
        "class": "SourceCopy",
        "citation": f"{item['title']}. Held by {item.get('holder') or 'see source'}. Digital copy from {HOSTS.get(host, host)}.",
        "copy_status": "held" if complete else "planned",
        "source_url": first_url,
        "hosted_by": HOSTS.get(host, host),
        "publisher": item.get("holder") or HOSTS.get(host, host),
        "nas_path": str(d),
        "rights_class": item["rights_class"],
        "license": item.get("terms_note"),
        "license_url": item.get("terms_url"),
        "license_verified": False,
        "attribution": item.get("holder"),
        "commercial_use_allowed": False if item["rights_class"] == "personal_use" else None,
        "use": "Personal, non-commercial study only.",
        "downloaded_at": times[-1] if times else None,
        "first_file_at": times[0] if times else None,
        "fetched_by": "image_crawl.py (T816) on the owner's laptop",
        "fetch_kind": fetch["kind"],
        "catalogued_by": "Claude for the project owner",
        "files": {k: {"bytes": v["bytes"], "sha256": v.get("sha256"), "md5": v.get("md5"),
                      "md5_verified_against_source": v.get("md5_verified_against_source", False)} for k, v in sorted(done.items())},
        "custody_events": ([{"custody_event_type": "downloaded", "at": times[-1]}] if times else [])
                          + ([{"custody_event_type": "checksum_verified", "at": times[-1], "note": "md5 matched the source's published value for every archive.org file"}]
                             if done and all(v.get("md5_verified_against_source") for v in done.values()) else []),
    }
    scans = []
    for ident, m in (extra or {}).items():
        def j(v):
            return "; ".join(v) if isinstance(v, list) else v
        scans.append({"archive_org_identifier": ident, "landing_url": f"https://archive.org/details/{ident}",
                      "title_at_source": j(m.get("title")), "creator_at_source": j(m.get("creator")), "publisher": j(m.get("publisher")),
                      "publication_date": j(m.get("date")), "volume": j(m.get("volume")),
                      "physical_copy_held_by": j(m.get("contributor")), "digitised_by": j(m.get("sponsor")),
                      "scanning_centre": j(m.get("scanningcenter")), "scan_date": j(m.get("scandate")),
                      "library_call_number": j(m.get("call_number")),
                      "rights_statement_at_source": j(m.get("possible-copyright-status")) or j(m.get("rights")) or j(m.get("licenseurl")),
                      "metadata_snapshot_url": f"https://archive.org/metadata/{ident}", "metadata_read_at": m.get("metadata_read_at")})
    if scans:
        c["scans"] = scans
    return c


def process_item(item, st, dest, budget, log, dry):
    d = item_dir(dest, item)
    done_path = d / "_crawl_done.json"
    done = load_json(done_path, {})
    st["attempts"] = st.get("attempts", 0) + 1
    st["last_attempt"] = iso()
    print(f"\n== {item['id']} [{item['rights_class']}] -> {d}")
    if dry:
        print(f"   would plan {item['fetch']['kind']}")
        return
    st.pop("plan_errors", None)  # rebuilt on every attempt; any left after planning keep the item partial
    files, extra = build_plan(item, st, d)
    d.mkdir(parents=True, exist_ok=True)
    src = {k: item.get(k) for k in ("id", "title", "holder", "rights_class", "terms_url", "terms_note", "why", "group")}
    src.update({"fetch": item["fetch"], "archive_org_metadata": extra or None, "planned_files": len(files),
                "updated_at": iso(), "use": "Personal, non-commercial study only. Do not redistribute."})
    save_json(d / "_source.json", src)
    st["files_total"] = len(files)
    errors = 0
    for f in files:
        if f["rel"] in done:
            continue
        if budget.exhausted():
            break
        out = d / f["rel"]
        try:
            if out.exists() and f.get("size") and out.stat().st_size == int(f["size"]):
                n = out.stat().st_size
                sha, md5 = file_hashes(out)
                if f.get("md5") and md5 != f["md5"]:
                    raise IOError("existing file's md5 differs from the source; left in place, not counted")
            else:
                n, sha, md5 = download(f["url"], out, budget, f.get("size"), f.get("md5"))
            done[f["rel"]] = {"bytes": n, "sha256": sha, "md5": md5, "md5_verified_against_source": bool(f.get("md5")),
                              "url": f["url"], "at": iso()}
            st["bytes"] = st.get("bytes", 0) + n
            log({"event": "file", "item": item["id"], "file": f["rel"], "bytes": n})
            if len(done) % 25 == 0:
                save_json(done_path, done)
        except Exception as e:
            if item["fetch"]["kind"] == "url_template" and getattr(e, "code", None) == 404:
                # a numbered image the source does not have: note it and leave it out of the plan
                st.setdefault("missing_at_source", []).append(f["rel"])
                log({"event": "missing_at_source", "item": item["id"], "file": f["rel"]})
                continue
            errors += 1
            st["last_error"] = f"{f['url']}: {e}"[:400]
            log({"event": "file_error", "item": item["id"], "file": f["rel"], "error": str(e)[:300]})
            if errors >= 10:
                break
    save_json(done_path, done)
    files = [f for f in files if f["rel"] not in st.get("missing_at_source", [])]
    st["files_total"] = len(files)
    st["files_done"] = sum(1 for f in files if f["rel"] in done)
    complete = bool(files) and st["files_done"] == len(files) and not st.get("plan_errors")
    src["custody"] = custody_block(item, extra, d, done, complete)
    src["tags"] = item.get("tags", [])
    save_json(d / "_source.json", src)
    plan_errors = st.get("plan_errors")
    if plan_errors:
        st["last_error"] = "could not list: " + "; ".join(f"{k}: {v}" for k, v in plan_errors.items())[:400]
    if files and st["files_done"] == len(files) and not plan_errors:
        st["status"] = "complete"
        st["attempts"] = 0
        st.pop("last_error", None)
    elif not files:
        st["status"] = "failed"
        st["last_error"] = st.get("last_error") or "nothing to download (empty plan)"
    elif errors and budget.exhausted() is False:
        st["status"] = "failed" if st["files_done"] == 0 else "partial"
    else:
        st["status"] = "partial"
    print(f"   {st['status']}: {st['files_done']}/{len(files)} files")


NOTE_EXT = (".txt", ".md", ".json", ".url", ".html", ".htm")


def import_manual_inbox(it, dest):
    """Copy the owner's hand downloads from manual/<id>/ (or manual/img.<id>/) into the item's folder.

    Copies only; the inbox is never changed or emptied. New files added later are picked up on the next run.
    """
    inbox_root = dest / "20_restricted" / "manuscript_images" / "manual"
    names = [it["fetch"]["inbox"]] if it["fetch"].get("inbox") else [it["id"], "img." + it["id"]]
    inbox = next((inbox_root / n for n in names if (inbox_root / n).is_dir()), None)
    if inbox is None:
        return
    d = item_dir(dest, it)
    done = load_json(d / "_crawl_done.json", {})
    notes = {}
    new = 0
    for f in sorted(p for p in inbox.rglob("*") if p.is_file()):
        rel = f.relative_to(inbox).as_posix()
        if f.suffix.lower() in NOTE_EXT:
            if f.stat().st_size < 20000:
                notes[rel] = f.read_text(encoding="utf-8", errors="replace")
            continue
        if rel in done and done[rel].get("bytes") == f.stat().st_size:
            continue
        out = d / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, out)
        sha, md5 = file_hashes(out)
        if file_hashes(f)[0] != sha:
            out.unlink()
            raise IOError(f"copy of {f} does not match the original")
        done[rel] = {"bytes": out.stat().st_size, "sha256": sha, "md5": md5, "original_name": f.name,
                     "copied_from": str(f), "at": iso(datetime.datetime.fromtimestamp(f.stat().st_mtime, datetime.timezone.utc))}
        new += 1
    if done:
        save_json(d / "_crawl_done.json", done)
    if notes:
        save_json(d / "_owner_notes.json", notes)
    if new:
        print(f"   filed {new} hand-downloaded file(s) for {it['id']} from {inbox}")


def refresh_records(catalog, state, dest):
    """Rewrite custody and tags for finished items from local files only (no network)."""
    for it in catalog["items"]:
        if it["fetch"]["kind"] == "manual" and it["rights_class"] in DOWNLOAD_CLASSES:
            try:
                import_manual_inbox(it, dest)
            except Exception as e:
                print(f"   could not file hand downloads for {it['id']}: {e}")
            done = load_json(item_dir(dest, it) / "_crawl_done.json", {})
            if done:  # filed by hand: mark complete
                state["items"][it["id"]] = {"status": "complete", "files_done": len(done), "files_total": len(done),
                                            "bytes": sum(v.get("bytes", 0) for v in done.values()),
                                            "last_attempt": max(v["at"] for v in done.values())}
        st = state["items"].get(it["id"], {})
        if it["rights_class"] not in DOWNLOAD_CLASSES or st.get("status") != "complete":
            continue
        d = item_dir(dest, it)
        src = load_json(d / "_source.json", None)
        if src is None:
            if it["fetch"]["kind"] != "manual":
                continue
            src = {"id": it["id"], "rights_class": it["rights_class"], "fetch": it["fetch"],
                   "use": "Personal, non-commercial study only. Do not redistribute."}
        done = load_json(d / "_crawl_done.json", {})
        src["custody"] = custody_block(it, src.get("archive_org_metadata") or {}, d, done, True)
        src["tags"] = it.get("tags", [])
        for k in ("title", "holder", "terms_url", "terms_note", "why", "group"):
            src[k] = it.get(k)
        notes = load_json(d / "_owner_notes.json", None)
        if notes:
            src["owner_source_notes"] = notes
        save_json(d / "_source.json", src)


# ---------------------------------------------------------------- report ------------

def write_status(catalog, state, dest, copy_to):
    rows = []
    counts = {}
    for it in catalog["items"]:
        st = state["items"].get(it["id"], {})
        if it["rights_class"] == "permission_needed":
            status = "awaiting_permission"
        elif it["rights_class"] == "link_only":
            status = "link_only"
        elif it["fetch"]["kind"] == "lookup":
            status = "needs_lookup"
        elif it["fetch"]["kind"] == "manual":
            status = st.get("status") if st.get("status") == "complete" else "awaiting_manual_download"
        else:
            status = st.get("status", "pending")
        counts[status] = counts.get(status, 0) + 1
        rows.append({"id": it["id"], "title": it["title"], "priority": it.get("priority"), "rights_class": it["rights_class"],
                     "status": status, "files_done": st.get("files_done"), "files_total": st.get("files_total"),
                     "gb": round(st.get("bytes", 0) / 1e9, 2), "attempts": st.get("attempts", 0),
                     "last_attempt": st.get("last_attempt"), "last_error": st.get("last_error")})
    report = {"generated_at": iso(), "counts": counts, "items": rows, "last_run": state.get("last_run")}
    out = dest / "_manifest" / "image_crawl"
    save_json(out / "status.json", report)
    lines = [f"# Manuscript and historic-scan archive status", "", f"Updated {report['generated_at']} UTC", "",
             "| status | items |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(counts.items())]
    for title, keys in (("Incomplete (retried automatically)", ("partial", "failed", "pending")),
                        ("Awaiting permission", ("awaiting_permission",)), ("Still being researched", ("needs_lookup",)),
                        ("Complete", ("complete",))):
        sel = [r for r in rows if r["status"] in keys]
        if sel:
            lines += ["", f"## {title}", ""]
            for r in sorted(sel, key=lambda r: (r["priority"] or 9, r["id"])):
                prog = f" {r['files_done']}/{r['files_total']} files, {r['gb']} GB" if r["files_total"] else ""
                err = f" (last error: {r['last_error'][:120]})" if r["last_error"] and r["status"] != "complete" else ""
                lines.append(f"- P{r['priority']} **{r['title']}** [{r['status']}]{prog}{err}")
    (out / "STATUS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_index(catalog, state, dest, out)
    if copy_to:
        try:
            save_json(Path(copy_to) / "status.json", report)
            (Path(copy_to) / "STATUS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        except OSError as e:
            print(f"could not copy status to {copy_to}: {e}")
    return counts


def write_index(catalog, state, dest, out):
    """Searchable index of every item: tags, folder, status, rights (CSV for Excel, JSON for tools)."""
    import csv
    rows = []
    for it in catalog["items"]:
        st = state["items"].get(it["id"], {})
        folder = str(item_dir(dest, it)) if it["rights_class"] in DOWNLOAD_CLASSES else ""
        rows.append({"id": it["id"], "title": it["title"], "group": it["group"], "priority": it.get("priority"),
                     "tags": "; ".join(it.get("tags", [])), "holder": it.get("holder"), "rights_class": it["rights_class"],
                     "status": st.get("status", "pending") if folder else it["rights_class"], "files": st.get("files_done"),
                     "gb": round(st.get("bytes", 0) / 1e9, 2), "folder": folder, "why": it.get("why"), "terms_url": it.get("terms_url")})
    save_json(out / "catalog_index.json", rows)
    with open(out / "catalog_index.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


# ---------------------------------------------------------------- main --------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dest", required=True, help="archive root, e.g. Z:\\01-Projects\\Logos\\staging\\logos-archive")
    ap.add_argument("--catalog", default=str(HERE / "catalog.json"))
    ap.add_argument("--max-hours", type=float, default=6)
    ap.add_argument("--max-gb", type=float, default=60)
    ap.add_argument("--rate-mbps", type=float, default=0, help="bandwidth cap in megabits/s (0 = none)")
    ap.add_argument("--only", help="comma-separated item ids")
    ap.add_argument("--max-priority", type=int, default=9)
    ap.add_argument("--status-copy", help="also write STATUS.md/status.json to this folder")
    ap.add_argument("--status-only", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    dest = Path(a.dest)
    if not dest.exists():
        sys.exit(f"destination not reachable: {dest} (is the NAS mapped and the laptop on the home network?)")
    catalog = json.loads(Path(a.catalog).read_text(encoding="utf-8"))
    mdir = dest / "_manifest" / "image_crawl"
    mdir.mkdir(parents=True, exist_ok=True)
    state_path = mdir / "state.json"
    state = load_json(state_path, {"items": {}})
    lock = mdir / "crawl.lock"
    if a.status_only:
        refresh_records(catalog, state, dest)
        print(write_status(catalog, state, dest, a.status_copy))
        return
    if lock.exists() and time.time() - lock.stat().st_mtime < 12 * 3600:
        sys.exit("another crawl run is active (crawl.lock is less than 12 hours old)")
    lock.write_text(iso())
    logf = open(mdir / "crawl_log.jsonl", "a", encoding="utf-8")

    def log(ev):
        ev["at"] = iso()
        logf.write(json.dumps(ev, ensure_ascii=False) + "\n")
        logf.flush()

    if not a.dry_run:
        refresh_records(catalog, state, dest)
    budget = Budget(a.max_hours, a.max_gb, a.rate_mbps, a.dry_run)
    only = set(a.only.split(",")) if a.only else None
    log({"event": "run_start", "args": vars(a)})
    try:
        for item in order_items(catalog, state):
            if only and item["id"] not in only:
                continue
            if item.get("priority", 9) > a.max_priority:
                continue
            if budget.exhausted():
                break
            st = state["items"][item["id"]]
            try:
                process_item(item, st, dest, budget, log, a.dry_run)
            except Exception as e:
                st["status"] = "partial" if st.get("files_done") else "failed"
                st["last_error"] = str(e)[:400]
                log({"event": "item_error", "item": item["id"], "error": str(e)[:300]})
                print(f"   error: {e}")
            if not a.dry_run:
                save_json(state_path, state)
                lock.write_text(iso())
    finally:
        state["last_run"] = {"finished_at": iso(), "gb": round(budget.bytes / 1e9, 3)}
        if not a.dry_run:
            save_json(state_path, state)
        counts = write_status(catalog, state, dest, a.status_copy)
        log({"event": "run_end", "gb": round(budget.bytes / 1e9, 3), "counts": counts})
        logf.close()
        lock.unlink(missing_ok=True)
        print("\nstatus:", counts)


if __name__ == "__main__":
    main()
