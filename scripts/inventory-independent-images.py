#!/usr/bin/env python3
"""ONYX independent-image member manifest (host-side, read-only).

Inventories NON-HLOS.bin / BTFM.bin / MODEM-FW.bin (FAT16, pure-python
parser incl. LFN + cluster chains) and dspso.bin (ext4, via debugfs
rdump into a temp dir) from the verified same-version Fastboot package.
Emits schema: source path size sha256 link_target type
(same as vendor/odm manifest). Only paths/sizes/hashes recorded;
proprietary contents never copied into the repo or transcribed.

Usage:
  inventory-independent-images.py <out_tsv> <out_json> <image...>
Source name = image basename without extension (NON-HLOS, BTFM,
MODEM-FW, dspso). Fails closed on unknown filesystem magic, truncated
cluster chains, or content shorter than the directory size.
"""
import hashlib
import json
import os
import stat
import struct
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def fat16_rows(source: str, data: bytes):
    if data[510:512] != b"\x55\xaa" or b"FAT" not in data[54:62]:
        raise SystemExit(f"{source}: not FAT16 (magic check failed)")
    bps, spc, res, nfat, rootn = struct.unpack_from("<H B H B H", data, 11)
    fatsz = struct.unpack_from("<H", data, 22)[0]
    if bps == 0 or spc == 0 or nfat == 0 or fatsz == 0:
        raise SystemExit(f"{source}: degenerate BPB")
    root_off = (res + nfat * fatsz) * bps
    data_off = root_off + rootn * 32
    clus = bps * spc
    fat = [struct.unpack_from("<H", data, res * bps + i * 2)[0]
           for i in range(fatsz * bps // 2)]

    def chain(c):
        out, seen = [], set()
        while 2 <= c < 0xFFF8:
            if c in seen or c >= len(fat):
                raise SystemExit(f"{source}: bad cluster chain at {c}")
            seen.add(c)
            out.append(c)
            c = fat[c]
        return out

    def cluster_bytes(c):
        return b"".join(
            data[data_off + (x - 2) * clus: data_off + (x - 1) * clus]
            for x in chain(c))

    rows = []

    def walk(dir_data, prefix):
        lfn = []
        for i in range(0, len(dir_data), 32):
            e = dir_data[i:i + 32]
            if len(e) < 32 or e[0] == 0:
                break
            if e[0] == 0xE5:
                lfn = []
                continue
            attr = e[11]
            if attr == 0x0F:
                seq = e[0] & 0x1F
                lfn.append((seq, e[1:11] + e[14:26] + e[28:32]))
                continue
            if attr & 0x08:  # volume label
                lfn = []
                continue
            if lfn:
                name = (b"".join(c for _, c in sorted(lfn))
                        .decode("utf-16le", "ignore")
                        .split("\x00")[0].rstrip("\uffff"))
            else:
                base = e[:8].decode("ascii", "replace").strip()
                ext = e[8:11].decode("ascii", "replace").strip()
                name = base + ("." + ext if ext else "")
            lfn = []
            cl = struct.unpack_from("<H", e, 26)[0]
            size = struct.unpack_from("<I", e, 28)[0]
            if name in (".", "..") or not name:
                continue
            path = prefix + name
            if attr & 0x10:
                rows.append((source, path, 0, "", "", "dir"))
                walk(cluster_bytes(cl), path + "/")
            else:
                content = cluster_bytes(cl)[:size] if cl >= 2 else b""
                if len(content) != size:
                    raise SystemExit(
                        f"{source}:{path} truncated {len(content)}<{size}")
                rows.append((source, path, size, sha256_bytes(content),
                             "", "file"))

    walk(data[root_off:root_off + rootn * 32], "")
    return rows


def ext4_rows(source: str, image: Path):
    with open(image, "rb") as f:
        f.seek(1080)
        if f.read(2) != b"\x53\xef":
            raise SystemExit(f"{source}: not ext4 (magic check failed)")
    rows = []
    with tempfile.TemporaryDirectory(prefix="onyx-iw-") as td:
        dest = Path(td) / "tree"
        dest.mkdir()
        r = subprocess.run(
            ["debugfs", "-R", f"rdump / {dest}", str(image)],
            capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(f"{source}: debugfs rdump failed: {r.stderr}")
        for dirpath, dirnames, filenames in os.walk(dest, followlinks=False):
            dirnames.sort()
            real = []
            for d in dirnames:
                p = Path(dirpath) / d
                rel = p.relative_to(dest).as_posix()
                if p.is_symlink():
                    rows.append((source, rel, 0, "", os.readlink(p),
                                 "symlink"))
                else:
                    rows.append((source, rel, 0, "", "", "dir"))
                    real.append(d)
            dirnames[:] = real
            for fn in sorted(filenames):
                p = Path(dirpath) / fn
                rel = p.relative_to(dest).as_posix()
                st = p.lstat()
                if stat.S_ISLNK(st.st_mode):
                    rows.append((source, rel, 0, "", os.readlink(p),
                                 "symlink"))
                elif stat.S_ISREG(st.st_mode):
                    rows.append((source, rel, st.st_size, sha256_file(p),
                                 "", "file"))
                else:
                    rows.append((source, rel, 0, "", "", "other"))
    # rdump materializes lost+found; keep it (honest inventory)
    return rows


def main():
    out_tsv, out_json, images = sys.argv[1], sys.argv[2], sys.argv[3:]
    if not images:
        raise SystemExit("no images given")
    rows, summary = [], {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "sample": "OS3.0.303.0.WOLCNXM official Fastboot package "
                  "(firmware/PROVENANCE.md)",
        "schema": "source path size sha256 link_target type",
        "images": {},
    }
    for img in images:
        p = Path(img)
        source = p.name.rsplit(".", 1)[0]
        data = p.read_bytes()
        if data[510:512] == b"\x55\xaa" and b"FAT" in data[54:62]:
            kind, r = "FAT16", fat16_rows(source, data)
        elif len(data) > 1082 and data[1080:1082] == b"\x53\xef":
            kind, r = "ext4", ext4_rows(source, p)
        else:
            raise SystemExit(f"{source}: unknown filesystem magic")
        rows += r
        cnt = Counter(x[5] for x in r)
        summary["images"][source] = {
            "file": p.name, "size": len(data),
            "sha256": sha256_bytes(data), "filesystem": kind,
            "entries": len(r), "by_type": dict(sorted(cnt.items())),
            "file_bytes": sum(x[2] for x in r),
        }
    rows.sort(key=lambda x: (x[0], x[1]))
    with open(out_tsv, "w", encoding="utf-8", newline="\n") as f:
        f.write("source\tpath\tsize\tsha256\tlink_target\ttype\n")
        for r in rows:
            f.write("\t".join(str(x) for x in r) + "\n")
    summary["total_entries"] = len(rows)
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
