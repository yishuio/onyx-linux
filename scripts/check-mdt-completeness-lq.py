#!/usr/bin/env python3
"""ONYX .mdt segment completeness check (parallel LQ, host-side only).

Judges adsp/cdsp/modem/wpss (+ three _dtb sets) segment completeness
per the BV contract in docs/hardware/MDT_SEGMENTS_2026-12-24.md,
using the IW independent-image manifest and the LM merged
intersection enumeration as cross-checks. The actual ELF program
header reconciliation is delegated to scripts/check-mdt-segments.py
(single implementation of the BV sec.4 classes); this script adds:

  1. selective extraction of NON-HLOS.bin / MODEM-FW.bin from the
     verified same-version Fastboot tgz (image SHA256 verified
     against firmware/independent-images-manifest.json),
  2. FAT16 extraction to a scratch tree (fail-closed parser,
     path-traversal guarded; scratch deleted afterwards),
  3. extracted-tree vs IW manifest exact cross-check
     (count/size/SHA256 per file for the two sources),
  4. LM mdt_segment_sets cross-check (segment ids/counts/total
     bytes vs manifest sums),
  5. other-source search (vendor_a/odm_a/BTFM/dspso manifests) for
     demand stems: split-source / duplicate-group detection, and
     explicit zero-supply confirmation for wcnss/slpi/spss1t.

Only paths/sizes/hashes/ELF structural numbers are recorded.
Proprietary contents stay in firmware/scratch-lq/ during the run
and are deleted at the end (unless --keep-scratch); nothing is
packaged or distributed. No device contact, no package scripts.

Verdict PRESENT_SETS_COMPLETE_STATIC_ONLY means the seven supplied
sets are segment-complete and size-consistent offline. It does not
prove PAS authentication, reserved-memory/DT correctness, UEFI
handoff subsystem state, or that Linux can load/start anything.
wcnss/slpi/spss1t remain zero-supply MISSING-unresolved, so BO
sec.6.4 / R-070 are not closed by this check alone.
"""
import argparse
import csv
import hashlib
import json
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

TOOL = "check-mdt-completeness-lq.py"
VERSION = "1.0.0"
PRESENT = ["adsp.mdt", "cdsp.mdt", "modem.mdt", "wpss.mdt",
           "adsp_dtb.mdt", "cdsp_dtb.mdt", "modem_dtb.mdt"]
ZERO_SUPPLY = ["wcnss.mdt", "slpi.mdt", "spss1t.mdt"]
IMAGES = {"NON-HLOS": "NON-HLOS.bin", "MODEM-FW": "MODEM-FW.bin"}


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------------------ manifests

def read_manifest(path):
    """6-col schema source/path/size/sha256/link_target/type."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    want = ["source", "path", "size", "sha256", "link_target", "type"]
    if rows and list(rows[0].keys()) != want:
        raise SystemExit(f"{path}: header {list(rows[0].keys())} != {want}")
    for r in rows:
        r["size"] = int(r["size"])
    return rows


def stem_hits(rows, stem):
    """Rows whose basename is <stem>.mdt or <stem>.bNN."""
    import re
    pat = re.compile(r"^" + re.escape(stem) + r"\.(mdt|b[0-9]+)$")
    return [r for r in rows
            if pat.match(r["path"].rsplit("/", 1)[-1])]


# ------------------------------------------------------------ FAT16

def fat16_files(source, data):
    """Return {path: bytes} for all files; fail closed on truncation."""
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

    files = {}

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
            if attr & 0x08:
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
            if "/" in name or "\\" in name or name.startswith("."):
                raise SystemExit(f"{source}: unsafe name {name!r}")
            path = prefix + name
            if attr & 0x10:
                walk(cluster_bytes(cl), path + "/")
            else:
                content = cluster_bytes(cl)[:size] if cl >= 2 else b""
                if len(content) != size:
                    raise SystemExit(
                        f"{source}:{path} truncated {len(content)}<{size}")
                if path in files:
                    raise SystemExit(f"{source}: duplicate path {path}")
                files[path] = content

    walk(data[root_off:root_off + rootn * 32], "")
    return files


# ------------------------------------------------------------ cross-checks

def cross_check_extracted(source, files, manifest_rows):
    """Exact count/size/sha match between extracted tree and IW rows."""
    want = {r["path"]: r for r in manifest_rows
            if r["source"] == source and r["type"] == "file"}
    errors = []
    if set(files) != set(want):
        errors.append(
            f"{source}: path set differs "
            f"only-extracted={sorted(set(files) - set(want))[:5]} "
            f"only-manifest={sorted(set(want) - set(files))[:5]}")
    for path in sorted(set(files) & set(want)):
        content, row = files[path], want[path]
        if len(content) != row["size"]:
            errors.append(f"{source}:{path} size {len(content)} "
                          f"!= manifest {row['size']}")
        elif sha256_bytes(content) != row["sha256"]:
            errors.append(f"{source}:{path} sha256 != manifest")
    return {"source": source, "files": len(files),
            "manifest_files": len(want), "errors": errors}


def cross_check_lm(lm, manifest_rows):
    """LM mdt_segment_sets vs manifest-derived ids/counts/totals."""
    errors, detail = [], {}
    for stem, info in sorted(lm["mdt_segment_sets"].items()):
        hits = stem_hits(manifest_rows, stem)
        seg_ids = sorted("." + r["path"].rsplit(".", 1)[-1]
                         for r in hits
                         if not r["path"].endswith(".mdt"))
        total = sum(r["size"] for r in hits)
        ok = (seg_ids == sorted(info["segment_ids"])
              and len(seg_ids) == info["segments"]
              and total == info["total_bytes_incl_mdt"]
              and len([r for r in hits
                       if r["path"].endswith(".mdt")])
              == len(info["mdt"]))
        detail[stem] = {"segments": len(seg_ids), "total_bytes": total,
                        "lm_agree": ok}
        if not ok:
            errors.append(f"LM mismatch {stem}: manifest seg={seg_ids} "
                          f"total={total} vs LM {info}")
    return detail, errors


def other_source_search(all_rows, extracted_sources):
    """Demand-stem hits outside the extracted trees (split-source)."""
    out = {}
    for fw in PRESENT + ZERO_SUPPLY:
        stem = fw[:-4]
        hits = [f"{r['source']}:{r['path']}"
                for r in stem_hits(all_rows, stem)
                if r["source"] not in extracted_sources]
        out[fw] = hits
    return out


# ------------------------------------------------------------ self-test

def self_test():
    results = []

    def check(name, cond, detail=""):
        results.append((name, bool(cond), detail))

    rows = [
        {"source": "NON-HLOS", "path": "image/adsp.mdt", "size": 10,
         "sha256": "a", "link_target": "", "type": "file"},
        {"source": "NON-HLOS", "path": "image/adsp.b00", "size": 4,
         "sha256": "b", "link_target": "", "type": "file"},
        {"source": "NON-HLOS", "path": "image/adsp.b02", "size": 6,
         "sha256": "c", "link_target": "", "type": "file"},
        {"source": "vendor_a", "path": "firmware/wcnss.mdt", "size": 1,
         "sha256": "d", "link_target": "", "type": "file"},
        {"source": "vendor_a", "path": "etc/adsp_notes.txt", "size": 1,
         "sha256": "e", "link_target": "", "type": "file"},
    ]
    check("stem-hits-exact",
          len(stem_hits(rows, "adsp")) == 3
          and len(stem_hits(rows, "wcnss")) == 1)
    lm = {"mdt_segment_sets": {
        "adsp": {"mdt": ["NON-HLOS:image/adsp.mdt[10]"],
                 "segments": 2, "segment_ids": [".b00", ".b02"],
                 "total_bytes_incl_mdt": 20}}}
    detail, errors = cross_check_lm(lm, rows)
    check("lm-agree", not errors and detail["adsp"]["lm_agree"])
    lm_bad = json.loads(json.dumps(lm))
    lm_bad["mdt_segment_sets"]["adsp"]["total_bytes_incl_mdt"] = 21
    _d, errors = cross_check_lm(lm_bad, rows)
    check("lm-mismatch-detected", len(errors) == 1)
    other = other_source_search(rows, {"NON-HLOS", "MODEM-FW"})
    check("other-source-split-detected",
          other["wcnss.mdt"] == ["vendor_a:firmware/wcnss.mdt"]
          and other["adsp.mdt"] == [])
    files = {"image/adsp.mdt": b"0123456789"}
    man = [{"source": "NON-HLOS", "path": "image/adsp.mdt", "size": 10,
            "sha256": sha256_bytes(b"0123456789"),
            "link_target": "", "type": "file"}]
    check("extracted-cross-ok",
          not cross_check_extracted("NON-HLOS", files, man)["errors"])
    man[0]["sha256"] = "0" * 64
    check("extracted-cross-sha-fails",
          bool(cross_check_extracted("NON-HLOS", files, man)["errors"]))
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "m.tsv"
        p.write_text("source\tpath\tsize\tsha256\tlink_target\ttype\n"
                     "NON-HLOS\timage/adsp.mdt\t10\tabc\t\tfile\n")
        got = read_manifest(p)
        check("manifest-parse", got[0]["size"] == 10
              and got[0]["source"] == "NON-HLOS")
    try:
        fat16_files("x", b"\0" * 1024)
        check("fat-magic-fail-closed", False)
    except SystemExit:
        check("fat-magic-fail-closed", True)
    passed = sum(1 for _n, ok, _d in results if ok)
    for name, ok, detail in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}"
              + (f" -- {detail}" if detail and not ok else ""))
    print(json.dumps({"tool": TOOL, "mode": "self-test",
                      "evidence_grade": "synthetic",
                      "passed": passed, "total": len(results),
                      "verdict": "PASS" if passed == len(results)
                      else "FAIL"}, ensure_ascii=False))
    return 0 if passed == len(results) else 1


# ------------------------------------------------------------ main run

def extract_images(tgz, scratch, iw_summary):
    """Selectively extract the two images; verify SHA256 vs IW json."""
    want = {v: k for k, v in IMAGES.items()}
    found = {}
    img_dir = scratch / "images"
    img_dir.mkdir(parents=True, exist_ok=True)
    with tarfile.open(tgz, "r:gz") as tf:
        for member in tf:
            base = Path(member.name).name
            if base in want and member.isfile():
                src = tf.extractfile(member)
                if src is None:
                    raise SystemExit(f"cannot read member {member.name}")
                dest = img_dir / base
                with open(dest, "wb") as out:
                    shutil.copyfileobj(src, out, 1 << 20)
                found[want[base]] = dest
                if len(found) == len(want):
                    break
    missing = set(IMAGES) - set(found)
    if missing:
        raise SystemExit(f"images not found in tgz: {sorted(missing)}")
    for source, path in sorted(found.items()):
        info = iw_summary["images"][source]
        if path.stat().st_size != info["size"]:
            raise SystemExit(f"{source}: size != IW summary")
        if sha256_file(path) != info["sha256"]:
            raise SystemExit(f"{source}: sha256 != IW summary")
    return found


def main(argv=None):
    repo = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tgz", default=str(repo / "firmware" /
                    "onyx_images_OS3.0.303.0.WOLCNXM_20260414.0000.00"
                    "_16.0_cn_ee24015b18.tgz"))
    ap.add_argument("--iw-manifest", default=str(
        repo / "firmware/independent-images-manifest.tsv"))
    ap.add_argument("--iw-json", default=str(
        repo / "firmware/independent-images-manifest.json"))
    ap.add_argument("--vendor-manifest", default=str(
        repo / "firmware/vendor-odm-manifest.tsv"))
    ap.add_argument("--lm-json", default=str(
        repo / "firmware/firmware-intersection-merged.json"))
    ap.add_argument("--scratch", default=str(
        repo / "firmware/scratch-lq"))
    ap.add_argument("--tsv-out", default=str(
        repo / "firmware/mdt-segments-lq.tsv"))
    ap.add_argument("--checker-json-out", default=str(
        repo / "firmware/mdt-completeness-lq-checker.json"))
    ap.add_argument("--summary-out", default=str(
        repo / "firmware/mdt-completeness-lq-summary.json"))
    ap.add_argument("--keep-scratch", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()

    iw_rows = read_manifest(args.iw_manifest)
    vendor_rows = read_manifest(args.vendor_manifest)
    iw_summary = json.loads(Path(args.iw_json).read_text())
    lm = json.loads(Path(args.lm_json).read_text())
    all_rows = iw_rows + vendor_rows
    scratch = Path(args.scratch)
    if scratch.exists():
        raise SystemExit(f"scratch already exists, refusing: {scratch}")
    errors = []
    try:
        images = extract_images(args.tgz, scratch, iw_summary)
        extracted_check = []
        for source, img_path in sorted(images.items()):
            files = fat16_files(source, img_path.read_bytes())
            extracted_check.append(
                cross_check_extracted(source, files, iw_rows))
            tree = scratch / "tree" / source
            for rel, content in files.items():
                dest = tree / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(content)
        for c in extracted_check:
            errors += c["errors"]

        checker = repo / "scripts/check-mdt-segments.py"
        cmd = [sys.executable, str(checker)]
        for source in sorted(images):
            cmd += ["--source", f"{source}={scratch / 'tree' / source}"]
        for fw in PRESENT:
            cmd += ["--demand", fw]
        cmd += ["--tsv", args.tsv_out,
                "--json-out", args.checker_json_out, "--text"]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        print(proc.stdout, end="")
        if proc.stderr:
            print(proc.stderr, end="", file=sys.stderr)
        checker_report = json.loads(
            Path(args.checker_json_out).read_text())
        if proc.returncode != 0:
            errors.append(f"check-mdt-segments exit {proc.returncode}")

        lm_detail, lm_errors = cross_check_lm(lm, all_rows)
        errors += lm_errors
        other = other_source_search(all_rows, set(images))
        for fw, hits in other.items():
            if hits:
                errors.append(f"other-source hits for {fw}: {hits}")

        groups = {g["firmware"]: g for g in checker_report["groups"]
                  if g["firmware"] in PRESENT}
        verdict = ("PRESENT_SETS_COMPLETE_STATIC_ONLY" if not errors
                   else "FAIL")
        summary = {
            "tool": TOOL, "version": VERSION,
            "evidence_grade": "offline-sample-static",
            "sample": "OS3.0.303.0.WOLCNXM (firmware/PROVENANCE.md); "
                      "U1 this-unit equivalence unproven",
            "verdict": verdict,
            "present_sets": {
                fw: {"conclusion":
                     checker_report["demand"][fw]["conclusion"],
                     "source": groups[fw]["source"],
                     "dir": groups[fw]["dir"],
                     "phnum": groups[fw]["phnum"],
                     "segment_counts": groups[fw]["segment_counts"],
                     "total_bytes": groups[fw]["total_bytes"],
                     "header_sha256": groups[fw]["header"]["sha256"]}
                for fw in PRESENT},
            "zero_supply": {fw: "MISSING-unresolved (six sources, "
                                "no header, no segments)"
                            for fw in ZERO_SUPPLY},
            "segment_class_counts":
                checker_report["segment_class_counts"],
            "extra_mdt_reverse": checker_report["extra_mdt"],
            "orphans": checker_report["orphans"],
            "extracted_vs_iw_manifest": extracted_check,
            "lm_cross_check": lm_detail,
            "other_source_hits": other,
            "inputs_sha256": {
                p: sha256_file(p) for p in
                [args.iw_manifest, args.iw_json, args.vendor_manifest,
                 args.lm_json]},
            "errors": errors,
            "boundary": "segment completeness only; not PAS/load/"
                        "start proof; wcnss/slpi/spss1t unresolved, "
                        "BO sec.6.4/R-070 not closed; L0 OUT, "
                        "probe NO-GO unchanged",
        }
        Path(args.summary_out).write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
        print(json.dumps({k: summary[k] for k in
                          ("verdict", "present_sets", "zero_supply",
                           "segment_class_counts", "errors")},
                         ensure_ascii=False, indent=2))
        return 0 if verdict != "FAIL" else 1
    finally:
        if scratch.exists() and not args.keep_scratch:
            shutil.rmtree(scratch)


if __name__ == "__main__":
    sys.exit(main())
