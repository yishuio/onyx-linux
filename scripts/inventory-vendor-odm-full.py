#!/usr/bin/env python3
"""ONYX vendor/odm FULL supply manifest (host-side, read-only).

Walks extracted vendor_a/odm_a trees (EROFS, from verified same-version
Fastboot package OS3.0.303.0.WOLCNXM) and emits the supply-side manifest
per docs/hardware/VENDOR_SUPPLY_2026-12-24.md section 4 schema:
  source  path  size  sha256  link_target  type
Only paths/sizes/hashes are recorded; proprietary contents are never
copied or transcribed. Symlinks are not followed (target recorded).
Special files (fifo/socket/device) are recorded with type and no hash.

Usage:
  inventory-vendor-odm-full.py <vendor_dir> <odm_dir> <out_tsv> <out_json>
"""
import hashlib
import json
import os
import stat
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def sha256_of(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def walk(source: str, root: Path):
    rows = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames.sort()
        # os.walk puts symlinks-to-dirs in dirnames; record, don't descend
        real_dirs = []
        for d in dirnames:
            p = Path(dirpath) / d
            rel = p.relative_to(root).as_posix()
            if p.is_symlink():
                rows.append((source, rel, 0, "", os.readlink(p), "symlink"))
            else:
                rows.append((source, rel, 0, "", "", "dir"))
                real_dirs.append(d)
        dirnames[:] = real_dirs
        for fn in sorted(filenames):
            p = Path(dirpath) / fn
            rel = p.relative_to(root).as_posix()
            st = p.lstat()
            if stat.S_ISLNK(st.st_mode):
                rows.append((source, rel, 0, "", os.readlink(p), "symlink"))
            elif stat.S_ISREG(st.st_mode):
                rows.append((source, rel, st.st_size, sha256_of(p), "", "file"))
            else:
                kind = ("fifo" if stat.S_ISFIFO(st.st_mode) else
                        "socket" if stat.S_ISSOCK(st.st_mode) else
                        "char" if stat.S_ISCHR(st.st_mode) else
                        "block" if stat.S_ISBLK(st.st_mode) else "other")
                rows.append((source, rel, 0, "", "", kind))
    rows.sort(key=lambda r: (r[0], r[1]))
    return rows


def main():
    vendor_dir, odm_dir, out_tsv, out_json = sys.argv[1:5]
    rows = walk("vendor_a", Path(vendor_dir)) + walk("odm_a", Path(odm_dir))
    with open(out_tsv, "w", encoding="utf-8", newline="\n") as f:
        f.write("source\tpath\tsize\tsha256\tlink_target\ttype\n")
        for r in rows:
            f.write("\t".join(str(x) for x in r) + "\n")
    summary = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "sample": "OS3.0.303.0.WOLCNXM official Fastboot package (firmware/PROVENANCE.md)",
        "schema": "source path size sha256 link_target type (VENDOR_SUPPLY_2026-12-24.md s4 + type)",
        "sources": {},
    }
    for source in ("vendor_a", "odm_a"):
        sub = [r for r in rows if r[0] == source]
        files = [r for r in sub if r[5] == "file"]
        summary["sources"][source] = {
            "entries": len(sub),
            "types": dict(Counter(r[5] for r in sub)),
            "file_bytes": sum(r[2] for r in files),
            "unique_file_hashes": len({r[3] for r in files}),
            "top_level_dirs": sorted({r[1].split("/")[0] for r in sub if r[5] == "dir" and "/" not in r[1]}),
        }
    # cross-source same-path hash comparison (fork detection, BO s5.1)
    vmap = {r[1]: r[3] for r in rows if r[0] == "vendor_a" and r[5] == "file"}
    omap = {r[1]: r[3] for r in rows if r[0] == "odm_a" and r[5] == "file"}
    common = set(vmap) & set(omap)
    summary["cross_source_same_path"] = {
        "common_paths": len(common),
        "identical_hash": sum(1 for p in common if vmap[p] == omap[p]),
        "differing_hash": sum(1 for p in common if vmap[p] != omap[p]),
    }
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
