#!/usr/bin/env python3
"""ONYX vendor/odm audio offline inventory (host-side, read-only).

Walks already-extracted vendor/ and odm/ trees (from the verified same-version
Fastboot package super.img) and emits a manifest of audio-relevant files:
relative path, size, SHA256, category. Proprietary file *contents* are never
copied or transcribed; for small text configs (mixer/PAL XML) only keyword
occurrence counts are recorded, to help discriminate AW882xx/SIA9187 roles.

Usage:
  inventory-vendor-odm-audio.py <vendor_dir> <odm_dir> <out_tsv> <out_json>

Categories (first match wins):
  acdb        ACDB calibration sets (*.acdb, acdbdata/, AudioCalibration)
  acf-aw      Awinic ACF / AW882xx firmware & tuning
  fw-sia      SIA91xx firmware/tuning candidates
  mixer       mixer_paths / mixer overlay XML
  pal-config  PAL/AGM/ARGS/AudioReach config (audioreach, pal, agm, gsl)
  adsp-fw     ADSP/LPASS firmware images & pd-mapper data
  audio-lib   audio HAL / PAL / AGM / ARGS shared libraries & services
  audio-etc   other audio-named config under etc/
  acdb-aux    models/haptics data under acdbdata/ (not calibration proper)
"""
import hashlib
import json
import os
import re
import sys
from pathlib import Path

KEYWORDS = [
    "aw882xx", "aw882", "sia91", "sia9187", "si_pa", "spkr", "speaker",
    "receiver", "earpiece", "wcd9378", "lpass", "adsp", "acdb", "pal",
    "agm", "gsl", "audioreach", "smartpa", "tfa", "tas25", "cs35",
]
TEXT_EXT = {".xml", ".conf", ".txt", ".ini", ".json", ".prop", ".rc"}
MAX_TEXT = 4 * 1024 * 1024

RULES = [
    # ACDB calibration data proper; models/haptics under acdbdata are aux.
    ("acdb", re.compile(r"etc/acdbdata/.*\.(acdb|qwsp)$", re.I)),
    ("acdb-aux", re.compile(r"etc/acdbdata/", re.I)),
    ("acf-aw", re.compile(r"(firmware/aw882|init\.awinic|_acf\.bin$)", re.I)),
    ("fw-sia", re.compile(r"firmware/(sipa|sia91)[^/]*$", re.I)),
    ("mixer", re.compile(r"(mixer_paths|libagm.*mixer)", re.I)),
    ("pal-config", re.compile(
        r"(resourcemanager_|audio_module_config|audioreach|"
        r"lib(ar-)?(pal|gsl|agm)[^/]*\.so$|libpal|libagm|vendor\.qti\.hardware\.(pal|agm))", re.I)),
    ("adsp-fw", re.compile(
        r"(bin/(audio)?adsprpcd$|bin/pd-mapper$|lib/rfsa/adsp/|"
        r"adsp_sleep_monitor|audio-adsprpc|libadsprpc|libadsp_)", re.I)),
    ("audio-lib", re.compile(r"(audio|pal|agm|gsl|acdb).*\.(so|elf)$", re.I)),
    ("audio-etc", re.compile(r"(^|/)etc/.*(audio|snd|sound|alsa)", re.I)),
]


def categorize(rel: str):
    base = rel.rsplit("/", 1)[-1]
    for cat, rx in RULES:
        if rx.search(rel) or rx.search(base):
            return cat
    return None


def sha256_of(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def keyword_counts(p: Path):
    if p.suffix.lower() not in TEXT_EXT or p.stat().st_size > MAX_TEXT:
        return None
    try:
        text = p.read_bytes().decode("utf-8", "ignore").lower()
    except OSError:
        return None
    counts = {k: text.count(k) for k in KEYWORDS if text.count(k)}
    return counts or None


def walk(root: Path, label: str):
    rows = []
    total_files = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            p = Path(dirpath) / name
            total_files += 1
            rel = f"{label}/" + str(p.relative_to(root))
            cat = categorize(rel)
            if cat is None:
                continue
            if p.is_symlink():
                rows.append(dict(path=rel, category=cat, size=0,
                                 sha256="", symlink=os.readlink(p)))
                continue
            rows.append(dict(path=rel, category=cat, size=p.stat().st_size,
                             sha256=sha256_of(p),
                             keywords=keyword_counts(p)))
    return rows, total_files


def main():
    if len(sys.argv) != 5:
        print(__doc__)
        return 2
    vendor, odm, out_tsv, out_json = map(Path, sys.argv[1:5])
    rows, totals = [], {}
    for root, label in ((vendor, "vendor"), (odm, "odm")):
        r, n = walk(root, label)
        rows.extend(r)
        totals[label] = n
    rows.sort(key=lambda r: (r["category"], r["path"]))
    with open(out_tsv, "w") as f:
        f.write("category\tpath\tsize\tsha256\tsymlink_or_keywords\n")
        for r in rows:
            extra = r.get("symlink") or (
                json.dumps(r["keywords"], sort_keys=True) if r.get("keywords") else "")
            f.write(f"{r['category']}\t{r['path']}\t{r['size']}\t{r['sha256']}\t{extra}\n")
    by_cat = {}
    for r in rows:
        c = by_cat.setdefault(r["category"], dict(count=0, bytes=0))
        c["count"] += 1
        c["bytes"] += r["size"]
    summary = dict(total_files_scanned=totals, audio_rows=len(rows),
                   by_category=by_cat)
    out_json.write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(summary, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
