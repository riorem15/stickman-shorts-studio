#!/usr/bin/env python3
"""Search and download openly licensed images and audio from Openverse (https://openverse.org)
through its official public API (https://api.openverse.org/v1/). Standard library only.

  python openverse.py search audio "whoosh" --license cc0,pdm --category sound_effect -n 10
  python openverse.py search images "office interior" --license cc0,pdm,by --commercial -n 10
  python openverse.py info audio <ID>
  python openverse.py download audio <ID> --out assets/sfx/library/whoosh
  python openverse.py credits assets            # rebuild CREDITS.md from every *.credit.json under a folder

Every download writes <file>.credit.json next to the file (title, creator, licence, source URL, attribution text) and
appends a line to CREDITS.md in the output folder, so attribution for CC BY / BY-SA material is never lost.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.openverse.org/v1"
UA = "openverse-skill/1.0 (Claude Code local skill)"
KINDS = {"audio": "audio", "audios": "audio", "image": "images", "images": "images"}
SAFE_LICENSES_FOR_VIDEO = {"cc0", "pdm", "by", "by-sa"}  # usable in a published video with credit where needed


def _get(url, retries=3):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    tok = os.environ.get("OPENVERSE_TOKEN")
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    for i in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429 and i < retries - 1:
                time.sleep(5 * (i + 1))
                continue
            body = e.read().decode("utf-8", "replace")[:300]
            sys.exit(f"Openverse API error {e.code}: {body}")
        except urllib.error.URLError as e:
            if i < retries - 1:
                time.sleep(2)
                continue
            sys.exit(f"network error: {e}")


def _endpoint(kind):
    k = KINDS.get(kind)
    if not k:
        sys.exit("kind must be audio or images")
    return k


def search(a):
    ep = _endpoint(a.kind)
    q = {"q": a.query, "page_size": a.n, "page": a.page}
    if a.license:
        q["license"] = a.license
    if a.commercial:
        q["license_type"] = "commercial"
    if a.modification:
        q["license_type"] = ",".join(filter(None, [q.get("license_type"), "modification"]))
    if a.category:
        q["category"] = a.category
    if a.source:
        q["source"] = a.source
    if a.extension:
        q["extension"] = a.extension
    if ep == "audio" and a.max_duration:
        # Openverse length buckets: shortest < 30 s, short 30 s - 2 min, medium 2 - 10 min, long > 10 min
        q["length"] = ("shortest" if a.max_duration <= 30 else "short" if a.max_duration <= 120
                       else "medium" if a.max_duration <= 600 else "long")
        q["page_size"] = max(a.n, 20)  # filtered again below by exact duration, so fetch a fuller page
    if ep == "images" and a.aspect:
        q["aspect_ratio"] = a.aspect
    data = _get(f"{API}/{ep}/?{urllib.parse.urlencode(q)}")
    rows = data.get("results", [])
    if ep == "audio" and a.max_duration:
        rows = [r for r in rows if (r.get("duration") or 0) <= a.max_duration * 1000][:a.n]
    if a.json:
        print(json.dumps(rows, indent=2, ensure_ascii=False))
        return
    print(f"{data.get('result_count', '?')} results (page {a.page}/{data.get('page_count', '?')}), showing {len(rows)}")
    for r in rows:
        lic = f"{r.get('license')} {r.get('license_version') or ''}".strip()
        extra = ""
        if ep == "audio":
            d = r.get("duration")
            extra = f"{d / 1000:.1f}s " if d else ""
            extra += r.get("category") or ""
        else:
            extra = f"{r.get('width')}x{r.get('height')}"
        print(f"- {r['id']}  [{lic}] {r.get('source')}  {extra}\n    {r.get('title')!s:.90}  by {r.get('creator')}\n"
              f"    {r.get('foreign_landing_url')}")


def info(a):
    ep = _endpoint(a.kind)
    print(json.dumps(_get(f"{API}/{ep}/{a.id}/"), indent=2, ensure_ascii=False))


def _slug(s, n=48):
    s = re.sub(r"[^A-Za-z0-9]+", "-", s or "untitled").strip("-").lower()
    return s[:n] or "untitled"


def _attribution(r):
    if r.get("attribution"):
        return r["attribution"]
    lic = f"CC {r.get('license', '').upper()} {r.get('license_version') or ''}".strip()
    return f"\"{r.get('title')}\" by {r.get('creator')} is licensed under {lic}. {r.get('foreign_landing_url')}"


def download(a):
    ep = _endpoint(a.kind)
    r = _get(f"{API}/{ep}/{a.id}/")
    lic = (r.get("license") or "").lower()
    if lic not in SAFE_LICENSES_FOR_VIDEO and not a.allow_nc:
        sys.exit(f"licence '{lic}' is not cleared for a published video (allowed: {sorted(SAFE_LICENSES_FOR_VIDEO)}); "
                 "pass --allow-nc only for private, non-commercial work")
    url = r.get("url")
    if not url:
        sys.exit("this record has no downloadable file url")
    ext = (r.get("filetype") or Path(urllib.parse.urlparse(url).path).suffix.lstrip(".") or "bin").lower()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    name = a.name or f"{_slug(r.get('title'))}_{r['id'][:8]}"
    dst = out / f"{name}.{ext}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = resp.read(300 * 1024 * 1024)
    except Exception as e:  # noqa: BLE001
        sys.exit(f"download failed from {url}: {e}")
    dst.write_bytes(data)
    credit = {
        "file": dst.name, "openverse_id": r["id"], "kind": ep, "title": r.get("title"), "creator": r.get("creator"),
        "creator_url": r.get("creator_url"), "license": lic, "license_version": r.get("license_version"),
        "license_url": r.get("license_url"), "source": r.get("source"), "provider": r.get("provider"),
        "landing_url": r.get("foreign_landing_url"), "file_url": url, "duration_ms": r.get("duration"),
        "attribution": _attribution(r), "needs_credit": lic not in ("cc0", "pdm"),
        "downloaded": time.strftime("%Y-%m-%d"),
    }
    Path(str(dst) + ".credit.json").write_text(json.dumps(credit, indent=2, ensure_ascii=False), encoding="utf-8")
    with open(out / "CREDITS.md", "a", encoding="utf-8") as f:
        f.write(f"- {dst.name}: {credit['attribution']}\n")
    print(f"saved {dst} ({len(data) / 1024:.0f} KB) [{lic}{' - credit required' if credit['needs_credit'] else ''}]")


def credits(a):
    root = Path(a.folder)
    items = sorted(root.rglob("*.credit.json"))
    lines = ["# Credits (Openverse)", ""]
    for p in items:
        c = json.loads(p.read_text(encoding="utf-8"))
        tag = "" if c.get("needs_credit") else " (no credit required)"
        lines.append(f"- {p.parent.relative_to(root).as_posix()}/{c['file']}: {c['attribution']}{tag}")
    (root / "CREDITS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(items)} credited files -> {root / 'CREDITS.md'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("kind")
    s.add_argument("query")
    s.add_argument("--license", default="cc0,pdm,by", help="comma list: cc0,pdm,by,by-sa (default cc0,pdm,by)")
    s.add_argument("--commercial", action="store_true", help="only licences that allow commercial use")
    s.add_argument("--modification", action="store_true", help="only licences that allow modification")
    s.add_argument("--category", help="audio: sound_effect, music, podcast...; images: illustration, photograph, digitized_artwork")
    s.add_argument("--source", help="e.g. freesound, wikimedia_audio, jamendo, flickr, wikimedia")
    s.add_argument("--extension", help="e.g. wav, mp3, png, svg")
    s.add_argument("--max-duration", type=float, help="audio: keep only clips up to N seconds")
    s.add_argument("--aspect", help="images: tall, wide or square")
    s.add_argument("-n", type=int, default=10)
    s.add_argument("--page", type=int, default=1)
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=search)
    i = sub.add_parser("info")
    i.add_argument("kind")
    i.add_argument("id")
    i.set_defaults(fn=info)
    d = sub.add_parser("download")
    d.add_argument("kind")
    d.add_argument("id")
    d.add_argument("--out", required=True)
    d.add_argument("--name")
    d.add_argument("--allow-nc", action="store_true")
    d.set_defaults(fn=download)
    c = sub.add_parser("credits")
    c.add_argument("folder")
    c.set_defaults(fn=credits)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
