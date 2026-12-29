#!/usr/bin/env python3
# ONYX-LINUX .mdt segment-set reconciliation checker (UNVERIFIED, host-side).
#
# Implements the enumeration contract in
# docs/hardware/MDT_SEGMENTS_2026-12-24.md (parallel BV), the .mdt
# sub-contract of docs/hardware/VENDOR_SUPPLY_2026-12-24.md (BO) sec.6.4:
#
#   1. Candidate screening: *.mdt / *.b[0-9]+ (case-sensitive; case
#      variants are registered, never silently ignored), grouped by
#      (source, dir, stem). Same stem in several groups is kept whole.
#   2. Header parse: ELF header + program-header STRUCTURAL fields only
#      (e_phnum, p_type/p_offset/p_filesz/p_memsz/p_flags). Segment
#      content bytes are never exported; hashes/sizes/numbers only.
#   3. Per-segment reconciliation: phdr i <-> "<stem>.b%02d" (minimum
#      width, so segment 100 is b100), size must equal p_filesz.
#      Classes: SEG-OK / SEG-MISSING / SEG-SIZE-MISMATCH /
#      SEG-EMPTY-EXPECTED / SEG-EXTRA. Non-canonical names (b1, b001
#      for index 1) are SEG-EXTRA: the loader requests b%02d exactly.
#   4. Firmware-level conclusions vs the BV sec.2 demand list
#      (adsp/cdsp/modem/wcnss/wpss/slpi + three _dtb + spss1t):
#      SUPPLIED / SUPPLIED-AMBIG / MISSING / INCOMPLETE, plus
#      NON-SPLIT form (all segment ranges inside the header file),
#      NON-ELF, SPLIT-SOURCE notes (segments in another group do NOT
#      count as supplied), reverse enumeration of extra .mdt files
#      (zap-class flagged as other-generation residue candidates),
#      orphan .bNN, companions (same-dir stem-prefixed non-segment
#      files such as modem_pr / modemr.jsn), soccp.mbn registration.
#
# Hash segment: BV leaves the identification method open, so this
# script never asserts HASH-SEG. A segment with p_offset == 0 (the
# segment covering the ELF header) is marked HASH-SEG-CANDIDATE only.
#
# Inputs (at least one):
#   --source NAME=DIR        walk an extracted supply tree (repeatable;
#                            NAME e.g. vendor_a / NON-HLOS / dspso).
#                            Symlinks are registered, never followed.
#   --manifest TSV           BO sec.4 supply manifest
#                            (source/path/size/sha256/link_target).
#   --manifest-root NAME=DIR resolve manifest paths of source NAME
#                            under DIR so headers can be parsed and
#                            manifest size/sha256 verified. Without a
#                            root, header fields are unavailable and
#                            the group verdict is INCOMPLETE (fail
#                            closed), never SUPPLIED on sizes alone.
# Options: --demand NAME (repeatable, replaces the default BV list),
#   --no-demand (inventory only), --tsv PATH (BV sec.6 twelve-column
#   mdt-segments.tsv), --json-out PATH, --text, --strict (warnings
#   fail), --self-test (synthetic fixtures; proves the checker can
#   fail). Default output is JSON on stdout.
#
# Exit: 0 = PASS_STATIC_ONLY (all demand SUPPLIED), 1 = FAIL,
# 2 = usage/input error. PASS proves only that the supplied segment
# sets are complete and size-consistent offline. It does not prove
# PAS authentication, reserved-memory/DT correctness, subsystem state
# at UEFI handoff, or that Linux can load/start anything. L0 freeze
# (remote processors OUT) and probe NO-GO are unchanged. Host-side
# read-only: never touches a device, never runs package scripts.
import argparse
import hashlib
import json
import os
import re
import struct
import sys
import tempfile
from pathlib import Path

TOOL = "check-mdt-segments.py"
VERSION = "1.0.0"
DEFAULT_DEMAND = ["adsp.mdt", "cdsp.mdt", "modem.mdt", "wcnss.mdt",
                  "wpss.mdt", "slpi.mdt", "adsp_dtb.mdt",
                  "cdsp_dtb.mdt", "modem_dtb.mdt", "spss1t.mdt"]
REGISTER_ONLY = ["soccp.mbn"]  # BV sec.2 #11: presence/hash only
MAX_PHDR_BYTES = 16 * 1024 * 1024
SEG_RE = re.compile(r"^(.+)\.b([0-9]+)$")
SEG_RE_CI = re.compile(r"^(.+)\.[bB]([0-9]+)$")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def seg_name(stem, index):
    return f"{stem}.b{index:02d}"  # minimum width: 100 -> b100


# ------------------------------------------------------------- ELF parse

def parse_elf_header(data, file_size):
    """Parse ELF header + phdrs from the head bytes of a .mdt file.

    Returns dict with kind in {elf, non-elf, truncated, unsupported}
    and, for elf, phdrs=[{index,type,offset,filesz,memsz,flags}].
    Only structural numbers are returned, never content bytes.
    """
    if len(data) < 4 or data[:4] != b"\x7fELF":
        return {"kind": "non-elf"}
    if len(data) < 16:
        return {"kind": "truncated", "detail": "e_ident incomplete"}
    ei_class, ei_data = data[4], data[5]
    if ei_class not in (1, 2) or ei_data not in (1, 2):
        return {"kind": "unsupported",
                "detail": f"EI_CLASS={ei_class} EI_DATA={ei_data}"}
    en = "<" if ei_data == 1 else ">"
    try:
        if ei_class == 1:  # ELF32
            if len(data) < 52:
                return {"kind": "truncated", "detail": "ELF32 header"}
            (_t, machine, _v, _e, phoff, _s, _f, _eh,
             phentsize, phnum) = struct.unpack_from(en + "HHIIIIIHHH",
                                                    data, 16)
            phdr_fmt, phdr_min = en + "IIIIIIII", 32
        else:  # ELF64
            if len(data) < 64:
                return {"kind": "truncated", "detail": "ELF64 header"}
            (_t, machine, _v, _e, phoff, _s, _f, _eh,
             phentsize, phnum) = struct.unpack_from(en + "HHIQQQIHHH",
                                                    data, 16)
            phdr_fmt, phdr_min = en + "IIQQQQQQ", 56
    except struct.error as exc:
        return {"kind": "truncated", "detail": str(exc)}
    if phnum == 0xFFFF:
        return {"kind": "unsupported", "detail": "PN_XNUM not handled"}
    if phnum == 0:
        return {"kind": "unsupported", "detail": "e_phnum=0"}
    if phentsize < phdr_min:
        return {"kind": "unsupported",
                "detail": f"e_phentsize={phentsize} < {phdr_min}"}
    table_end = phoff + phnum * phentsize
    if phoff == 0 or table_end > file_size:
        return {"kind": "truncated",
                "detail": f"phdr table [{phoff},{table_end}) "
                          f"outside file size {file_size}"}
    if table_end > len(data):
        return {"kind": "truncated",
                "detail": "phdr table beyond bytes read"}
    phdrs = []
    for i in range(phnum):
        vals = struct.unpack_from(phdr_fmt, data, phoff + i * phentsize)
        if ei_class == 1:
            p_type, p_off, _va, _pa, p_fsz, p_msz, p_flg, _al = vals
        else:
            p_type, p_flg, p_off, _va, _pa, p_fsz, p_msz, _al = vals
        phdrs.append({"index": i, "type": p_type, "offset": p_off,
                      "filesz": p_fsz, "memsz": p_msz, "flags": p_flg})
    return {"kind": "elf", "elf_class": 32 if ei_class == 1 else 64,
            "endian": "le" if ei_data == 1 else "be",
            "machine": machine, "phnum": phnum, "phdrs": phdrs}


def read_header_bytes(path, file_size):
    """Read only enough head bytes to parse header + phdr table."""
    with open(path, "rb") as f:
        head = f.read(min(file_size, 4096))
        if len(head) >= 52 and head[:4] == b"\x7fELF":
            en = "<" if head[5] == 1 else ">"
            try:
                if head[4] == 1:
                    phoff, = struct.unpack_from(en + "I", head, 28)
                    phentsize, phnum = struct.unpack_from(en + "HH",
                                                          head, 42)
                elif head[4] == 2:
                    phoff, = struct.unpack_from(en + "Q", head, 32)
                    phentsize, phnum = struct.unpack_from(en + "HH",
                                                          head, 54)
                else:
                    return head
            except struct.error:
                return head
            need = phoff + phnum * phentsize
            if need > MAX_PHDR_BYTES:
                return head  # parser will report truncated/unsupported
            if need > len(head):
                f.seek(0)
                head = f.read(min(file_size, need))
    return head


# ------------------------------------------------------------- inventory

class Entry:
    __slots__ = ("source", "dir", "file", "size", "sha256",
                 "link_target", "abspath")

    def __init__(self, source, dir_, file_, size, sha256,
                 link_target="", abspath=None):
        self.source, self.dir, self.file = source, dir_, file_
        self.size, self.sha256 = size, sha256
        self.link_target, self.abspath = link_target, abspath

    @property
    def path(self):
        return f"{self.dir}/{self.file}" if self.dir else self.file


def is_candidate(name):
    if name.endswith(".mdt") or SEG_RE.match(name):
        return True
    return name.lower().endswith(".mdt") or bool(SEG_RE_CI.match(name))


def walk_source(name, root):
    """Inventory one extracted tree. Hashes candidate files only;
    other files are recorded by name/size for companion detection."""
    entries, others, errors = [], [], []
    root = Path(root)
    if not root.is_dir():
        return entries, others, [f"source {name}: not a directory: {root}"]
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        rel_dir = os.path.relpath(dirpath, root)
        rel_dir = "" if rel_dir == "." else rel_dir.replace(os.sep, "/")
        # symlinked dirs: register, do not descend (os.walk default
        # already does not follow unless followlinks=True)
        for d in list(dirnames):
            p = Path(dirpath) / d
            if p.is_symlink():
                others.append(Entry(name, rel_dir, d, 0, "",
                                    os.readlink(p), str(p)))
        for fn in sorted(filenames):
            p = Path(dirpath) / fn
            try:
                if p.is_symlink():
                    e = Entry(name, rel_dir, fn, 0, "",
                              os.readlink(p), str(p))
                    (entries if is_candidate(fn) else others).append(e)
                elif p.is_file():
                    size = p.stat().st_size
                    if is_candidate(fn):
                        entries.append(Entry(name, rel_dir, fn, size,
                                             sha256_file(p), "", str(p)))
                    else:
                        others.append(Entry(name, rel_dir, fn, size,
                                            "", "", str(p)))
                else:
                    errors.append(f"{name}:{rel_dir}/{fn}: "
                                  "special file skipped")
            except OSError as exc:
                errors.append(f"{name}:{rel_dir}/{fn}: {exc}")
    return entries, others, errors


def read_manifest(path, roots):
    """BO sec.4 TSV. roots: {source: dir} to resolve/verify files."""
    entries, others, errors = [], [], []
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    if not lines:
        return entries, others, [f"manifest empty: {path}"]
    header = lines[0].split("\t")
    want = ["source", "path", "size", "sha256", "link_target"]
    if header != want:
        errors.append(f"manifest header {header} != {want}")
        return entries, others, errors
    for ln, line in enumerate(lines[1:], 2):
        if not line.strip():
            continue
        cols = line.split("\t")
        if len(cols) != 5:
            errors.append(f"manifest line {ln}: {len(cols)} cols != 5")
            continue
        source, mpath, size_s, sha, link = cols
        if mpath.startswith("/") or ".." in mpath.split("/"):
            errors.append(f"manifest line {ln}: unsafe path {mpath}")
            continue
        dir_, _, fn = mpath.rpartition("/")
        try:
            size = int(size_s)
        except ValueError:
            errors.append(f"manifest line {ln}: bad size {size_s}")
            continue
        abspath = None
        if source in roots and not link:
            cand = Path(roots[source]) / mpath
            if cand.is_file() and not cand.is_symlink():
                abspath = str(cand)
                real_size = cand.stat().st_size
                if real_size != size:
                    errors.append(
                        f"manifest mismatch {source}:{mpath} size "
                        f"{size} != actual {real_size}")
                if is_candidate(fn) and sha:
                    real_sha = sha256_file(cand)
                    if real_sha != sha:
                        errors.append(
                            f"manifest mismatch {source}:{mpath} "
                            "sha256 differs from actual file")
            else:
                errors.append(f"manifest file not found under root: "
                              f"{source}:{mpath}")
        e = Entry(source, dir_, fn, size, sha, link, abspath)
        (entries if is_candidate(fn) else others).append(e)
    return entries, others, errors


# ---------------------------------------------------------- reconciliation

def reconcile(entries, others, demand):
    rows = []          # BV sec.6 TSV rows (dicts)
    groups = []        # per (source,dir,stem) group summaries
    warnings, failures = [], []

    headers, segments, case_variants = {}, {}, []
    for e in entries:
        if e.file.endswith(".mdt") and len(e.file) > 4:
            headers.setdefault((e.source, e.dir, e.file[:-4]),
                               []).append(e)
        elif SEG_RE.match(e.file):
            m = SEG_RE.match(e.file)
            segments.setdefault((e.source, e.dir, m.group(1)),
                                []).append(e)
        else:
            case_variants.append(e)
    for e in case_variants:
        warnings.append(f"case-variant candidate registered, not "
                        f"counted as supply: {e.source}:{e.path}")
        rows.append(row(e, e.file, "orphan", "", "CASE-VARIANT",
                        "case-sensitive match required (BV sec.3)"))

    # segment stems anywhere, for SPLIT-SOURCE detection
    seg_stems_elsewhere = {}
    for (src, dir_, stem), segs in segments.items():
        for s in segs:
            seg_stems_elsewhere.setdefault(stem, set()).add(
                (src, dir_, s.file))

    group_by_firmware = {}
    for key in sorted(headers):
        source, dir_, stem = key
        firmware = stem + ".mdt"
        hdrs = headers[key]
        segs = segments.get(key, [])
        seg_by_file = {s.file: s for s in segs}
        group = {"firmware": firmware, "source": source, "dir": dir_,
                 "stem": stem, "conclusion": None, "form": None,
                 "phnum": None, "segment_counts": {},
                 "total_bytes": None, "notes": []}
        groups.append(group)
        group_by_firmware.setdefault(firmware, []).append(group)
        if len(hdrs) > 1:
            group["conclusion"] = "INCOMPLETE"
            group["notes"].append("duplicate header entries in group")
            failures.append(f"{source}:{dir_}/{firmware}: duplicate "
                            "header entries")
            continue
        hdr = hdrs[0]
        group["header"] = {"file": hdr.file, "size": hdr.size,
                           "sha256": hdr.sha256,
                           "link_target": hdr.link_target}
        if hdr.link_target:
            group["conclusion"] = "INCOMPLETE"
            group["notes"].append("header is a symlink; not followed")
            rows.append(row(hdr, firmware, "header", "", "INCOMPLETE",
                            "symlink header, target=" + hdr.link_target))
            continue
        if hdr.abspath is None:
            group["conclusion"] = "INCOMPLETE"
            group["notes"].append("header bytes unavailable (manifest "
                                  "without --manifest-root); cannot "
                                  "parse phdrs, fail closed")
            rows.append(row(hdr, firmware, "header", "", "INCOMPLETE",
                            "no header bytes; e_phnum unknown"))
            for s in segs:
                rows.append(row(s, firmware, "segment", "", "INCOMPLETE",
                                "header unparsed; segment unreconciled"))
            continue
        parsed = parse_elf_header(
            read_header_bytes(hdr.abspath, hdr.size), hdr.size)
        if parsed["kind"] != "elf":
            group["conclusion"] = ("NON-ELF" if parsed["kind"] == "non-elf"
                                   else "INCOMPLETE")
            group["form"] = parsed["kind"].upper()
            group["notes"].append(parsed.get("detail", parsed["kind"]))
            rows.append(row(hdr, firmware, "header", "",
                            group["conclusion"],
                            parsed.get("detail", parsed["kind"])))
            for s in segs:
                rows.append(row(s, firmware, "segment", "", "SEG-EXTRA",
                                "header not parseable as ELF"))
                group["segment_counts"]["SEG-EXTRA"] = \
                    group["segment_counts"].get("SEG-EXTRA", 0) + 1
            continue
        group["phnum"] = parsed["phnum"]
        group["elf"] = {k: parsed[k] for k in
                        ("elf_class", "endian", "machine")}
        phdrs = parsed["phdrs"]
        non_split = (not segs and all(
            p["offset"] + p["filesz"] <= hdr.size for p in phdrs))
        counts, total, missing_elsewhere = {}, hdr.size, []
        expected_files = set()
        for p in phdrs:
            fn = seg_name(stem, p["index"])
            expected_files.add(fn)
            s = seg_by_file.get(fn)
            note = f"p_type={p['type']}"
            if p["offset"] == 0:
                note += "; HASH-SEG-CANDIDATE (p_offset=0, unproven)"
            if p["filesz"] == 0:
                cls = "SEG-EMPTY-EXPECTED"
                if s is not None:
                    note += f"; file present size={s.size}"
                    total += s.size
                rows.append(seg_row(s, source, dir_, firmware, fn,
                                    p, cls, note))
            elif non_split:
                cls = "SEG-OK"
                rows.append(seg_row(None, source, dir_, firmware, fn,
                                    p, cls, note + "; NON-SPLIT in-header"))
            elif s is None:
                cls = "SEG-MISSING"
                elsewhere = [f"{a}:{b}/{c}" for (a, b, c) in
                             sorted(seg_stems_elsewhere.get(stem, []))
                             if c == fn and (a, b) != (source, dir_)]
                if elsewhere:
                    missing_elsewhere.append(fn)
                    note += "; SPLIT-SOURCE candidate: " + \
                        ",".join(elsewhere)
                rows.append(seg_row(None, source, dir_, firmware, fn,
                                    p, cls, note))
            elif s.link_target:
                cls = "SEG-SIZE-MISMATCH"
                note += f"; symlink segment not followed -> " \
                        f"{s.link_target}"
                rows.append(seg_row(s, source, dir_, firmware, fn,
                                    p, cls, note))
            elif s.size != p["filesz"]:
                cls = "SEG-SIZE-MISMATCH"
                total += s.size
                rows.append(seg_row(s, source, dir_, firmware, fn,
                                    p, cls, note))
            else:
                cls = "SEG-OK"
                total += s.size
                rows.append(seg_row(s, source, dir_, firmware, fn,
                                    p, cls, note))
            counts[cls] = counts.get(cls, 0) + 1
        for s in segs:
            if s.file not in expected_files:
                m = SEG_RE.match(s.file)
                idx = int(m.group(2))
                why = ("non-canonical name, loader requests " +
                       seg_name(stem, idx)
                       if idx < parsed["phnum"] else
                       f"index {idx} >= e_phnum {parsed['phnum']}")
                counts["SEG-EXTRA"] = counts.get("SEG-EXTRA", 0) + 1
                total += s.size
                rows.append(row(s, firmware, "segment", idx,
                                "SEG-EXTRA", why))
        group["segment_counts"] = counts
        group["total_bytes"] = total
        closure = sum(counts.get(c, 0) for c in
                      ("SEG-OK", "SEG-MISSING", "SEG-SIZE-MISMATCH",
                       "SEG-EMPTY-EXPECTED"))
        if closure != parsed["phnum"]:
            failures.append(f"{source}:{dir_}/{firmware}: segment "
                            f"closure {closure} != e_phnum "
                            f"{parsed['phnum']}")
        if non_split:
            group["form"] = "NON-SPLIT"
            group["conclusion"] = "SUPPLIED"
        elif counts.get("SEG-MISSING") or \
                counts.get("SEG-SIZE-MISMATCH"):
            group["conclusion"] = "MISSING"
            if missing_elsewhere:
                group["notes"].append(
                    "SPLIT-SOURCE: " + ",".join(missing_elsewhere) +
                    " exist in another group; not counted supplied, "
                    "Linux-side merge layout must be registered")
        else:
            group["form"] = "SPLIT"
            group["conclusion"] = "SUPPLIED"
        if counts.get("SEG-EXTRA"):
            warnings.append(f"{source}:{dir_}/{firmware}: "
                            f"{counts['SEG-EXTRA']} SEG-EXTRA file(s)")
        rows.append(row(hdr, firmware, "header", "",
                        group["conclusion"],
                        f"e_phnum={parsed['phnum']}; form="
                        f"{group['form'] or 'SPLIT'}",
                        p_filesz="", p_memsz=""))

    # orphan segments: no header in same group
    orphans = []
    for key in sorted(segments):
        if key in headers:
            continue
        source, dir_, stem = key
        for s in segments[key]:
            elsewhere = [f"{a}:{b}" for (a, b, st) in headers
                         if st == stem]
            note = ("header exists in another group: " +
                    ",".join(elsewhere) + " (SPLIT-SOURCE candidate)"
                    if elsewhere else "no header anywhere")
            orphans.append({"source": source, "dir": dir_,
                            "file": s.file, "size": s.size,
                            "sha256": s.sha256, "note": note})
            warnings.append(f"orphan segment {source}:{s.path} ({note})")
            rows.append(row(s, stem + ".mdt", "orphan",
                            int(SEG_RE.match(s.file).group(2)),
                            "ORPHAN", note))

    # companions: same group dir, stem-prefixed, not header/segment and
    # not a longer firmware stem of its own (modem_pr, modemr.jsn)
    stems_by_dir = {}
    for (source, dir_, stem) in headers:
        stems_by_dir.setdefault((source, dir_), []).append(stem)
    companions = []
    for e in others:
        for stem in sorted(stems_by_dir.get((e.source, e.dir), []),
                           key=len, reverse=True):
            if e.file.startswith(stem) and \
                    not e.file.endswith(".mdt") and \
                    not SEG_RE.match(e.file):
                companions.append({"source": e.source, "dir": e.dir,
                                   "file": e.file, "size": e.size,
                                   "sha256": e.sha256,
                                   "for_firmware": stem + ".mdt"})
                rows.append(row(e, stem + ".mdt", "companion", "",
                                "COMPANION",
                                "necessity unproven; registered only"))
                break

    # demand conclusions
    demand_results = {}
    for fw in demand:
        gs = group_by_firmware.get(fw, [])
        if not gs:
            demand_results[fw] = {"conclusion": "MISSING",
                                  "groups": 0,
                                  "note": "no group in any source; "
                                          "判读 required (unsupplied "
                                          "source / TZ preload / true "
                                          "missing)"}
            failures.append(f"demand {fw}: MISSING (no group in any "
                            "source)")
            continue
        conclusions = [g["conclusion"] for g in gs]
        if len(gs) == 1:
            concl = conclusions[0]
            note = ""
        else:
            fingerprints = set()
            for g in gs:
                fp = tuple(sorted(
                    (r["file"], r["sha256"]) for r in rows
                    if r["firmware"] == fw and r["source"] == g["source"]
                    and r["dir"] == g["dir"] and r["sha256"]))
                fingerprints.add(fp)
            if len(fingerprints) == 1 and \
                    all(c == "SUPPLIED" for c in conclusions):
                concl, note = "SUPPLIED", f"{len(gs)} identical copies"
            elif all(c == "MISSING" for c in conclusions):
                concl, note = "MISSING", f"{len(gs)} groups, all missing"
            elif "INCOMPLETE" in conclusions or "NON-ELF" in conclusions:
                concl, note = "INCOMPLETE", f"group conclusions {conclusions}"
            else:
                concl = "SUPPLIED-AMBIG"
                note = (f"{len(gs)} groups, hashes/conclusions differ "
                        f"{conclusions}; selection must be registered")
        demand_results[fw] = {"conclusion": concl, "groups": len(gs),
                              "note": note}
        if concl != "SUPPLIED":
            failures.append(f"demand {fw}: {concl} {note}".strip())

    register_results = {}
    for fw in REGISTER_ONLY:
        hits = [e for e in entries + others if e.file == fw]
        register_results[fw] = {
            "present": bool(hits),
            "copies": [{"source": e.source, "path": e.path,
                        "size": e.size, "sha256": e.sha256}
                       for e in hits]}
        if not hits:
            warnings.append(f"{fw}: not found (register-only, BV #11)")

    extra_mdt = sorted({g["firmware"] for g in groups
                        if g["firmware"] not in demand})
    for fw in extra_mdt:
        tag = " zap-class: other-generation residue candidate" \
            if "_zap" in fw else ""
        warnings.append(f"reverse-enumeration extra .mdt: {fw}{tag} "
                        "(registered; template instance or residue, "
                        "判读 required)")

    seg_counts = {}
    for r in rows:
        if r["class"].startswith("SEG-"):
            seg_counts[r["class"]] = seg_counts.get(r["class"], 0) + 1
    return {"rows": rows, "groups": groups, "orphans": orphans,
            "companions": companions, "demand": demand_results,
            "register_only": register_results,
            "extra_mdt": extra_mdt, "segment_class_counts": seg_counts,
            "warnings": warnings, "failures": failures}


def row(e, firmware, role, seg_index, cls, note, p_filesz="",
        p_memsz=""):
    return {"firmware": firmware, "source": e.source, "dir": e.dir,
            "role": role, "seg_index": seg_index, "file": e.file,
            "size": e.size, "sha256": e.sha256, "p_filesz": p_filesz,
            "p_memsz": p_memsz, "class": cls, "note": note}


def seg_row(s, source, dir_, firmware, fn, phdr, cls, note):
    e = s if s is not None else Entry(source, dir_, fn, "", "")
    return row(e, firmware, "segment", phdr["index"], cls, note,
               p_filesz=phdr["filesz"], p_memsz=phdr["memsz"])


TSV_COLS = ["firmware", "source", "dir", "role", "seg_index", "file",
            "size", "sha256", "p_filesz", "p_memsz", "class", "note"]


def write_tsv(rows, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(TSV_COLS) + "\n")
        for r in sorted(rows, key=lambda r: (r["firmware"], r["source"],
                                             r["dir"], r["role"],
                                             str(r["seg_index"]),
                                             r["file"])):
            f.write("\t".join(str(r[c]).replace("\t", " ")
                              for c in TSV_COLS) + "\n")


# --------------------------------------------------------------- self-test

def make_elf32(phdrs, pad_to=0):
    """phdrs: list of (p_offset, p_filesz). Returns header bytes."""
    phoff = 52
    eh = bytearray(52)
    eh[:4] = b"\x7fELF"
    eh[4], eh[5], eh[6] = 1, 1, 1
    struct.pack_into("<HHIIIIIHHHHHH", eh, 16, 2, 40, 1, 0, phoff, 0,
                     0, 52, 32, len(phdrs), 0, 0, 0)
    out = bytes(eh)
    for off, fsz in phdrs:
        out += struct.pack("<IIIIIIII", 1, off, 0, 0, fsz, fsz, 5, 0)
    if pad_to > len(out):
        out += b"\0" * (pad_to - len(out))
    return out


def make_elf64(phdrs):
    phoff = 64
    eh = bytearray(64)
    eh[:4] = b"\x7fELF"
    eh[4], eh[5], eh[6] = 2, 1, 1
    struct.pack_into("<HHIQQQIHHHHHH", eh, 16, 2, 183, 1, 0, phoff, 0,
                     0, 64, 56, len(phdrs), 0, 0, 0)
    out = bytes(eh)
    for off, fsz in phdrs:
        out += struct.pack("<IIQQQQQQ", 1, 5, off, 0, 0, fsz, fsz, 0)
    return out


def self_test():
    results = []

    def check(name, cond, detail=""):
        results.append((name, bool(cond), detail))

    def run(files, demand=("adsp.mdt",), extra_sources=None):
        """files: {relpath: bytes|('link',target)} in one source."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "src"
            root.mkdir()
            for rel, content in files.items():
                p = root / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                if isinstance(content, tuple):
                    p.symlink_to(content[1])
                else:
                    p.write_bytes(content)
            entries, others, errors = walk_source("test", root)
            for src_name, src_files in (extra_sources or {}).items():
                r2 = Path(td) / src_name
                r2.mkdir()
                for rel, content in src_files.items():
                    p = r2 / rel
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes(content)
                e2, o2, err2 = walk_source(src_name, r2)
                entries += e2
                others += o2
                errors += err2
            res = reconcile(entries, others, list(demand))
            res["errors"] = errors
            return res

    split = {"image/adsp.mdt": make_elf32([(0, 16), (16, 8), (24, 0)]),
             "image/adsp.b00": b"A" * 16, "image/adsp.b01": b"B" * 8}
    r = run(split)
    check("complete-split-supplied",
          r["demand"]["adsp.mdt"]["conclusion"] == "SUPPLIED" and
          r["segment_class_counts"].get("SEG-OK") == 2 and
          r["segment_class_counts"].get("SEG-EMPTY-EXPECTED") == 1,
          str(r["demand"]))
    check("hash-seg-candidate-only",
          any("HASH-SEG-CANDIDATE" in x["note"] for x in r["rows"]) and
          not any(x["class"] == "HASH-SEG" for x in r["rows"]))

    r = run({k: v for k, v in split.items() if not k.endswith("b01")})
    check("missing-segment-fails",
          r["demand"]["adsp.mdt"]["conclusion"] == "MISSING" and
          r["segment_class_counts"].get("SEG-MISSING") == 1)

    bad = dict(split, **{"image/adsp.b01": b"B" * 7})
    r = run(bad)
    check("size-mismatch-fails",
          r["demand"]["adsp.mdt"]["conclusion"] == "MISSING" and
          r["segment_class_counts"].get("SEG-SIZE-MISMATCH") == 1)

    r = run(dict(split, **{"image/adsp.b02": b""}))
    check("empty-expected-present-ok",
          r["demand"]["adsp.mdt"]["conclusion"] == "SUPPLIED")

    r = run(dict(split, **{"image/adsp.b09": b"X" * 4}))
    check("extra-segment-warns-not-supplied-loss",
          r["demand"]["adsp.mdt"]["conclusion"] == "SUPPLIED" and
          r["segment_class_counts"].get("SEG-EXTRA") == 1 and
          any("SEG-EXTRA" in w for w in r["warnings"]))

    noncanon = {"image/adsp.mdt": make_elf32([(0, 4), (4, 4)]),
                "image/adsp.b00": b"A" * 4, "image/adsp.b1": b"B" * 4}
    r = run(noncanon)
    check("noncanonical-b1-is-extra-and-b01-missing",
          r["segment_class_counts"].get("SEG-EXTRA") == 1 and
          r["segment_class_counts"].get("SEG-MISSING") == 1 and
          r["demand"]["adsp.mdt"]["conclusion"] == "MISSING")

    # NON-SPLIT: all segment ranges inside header file, no .bNN
    hdr = make_elf32([(0, 52), (52, 32)], pad_to=128)
    r = run({"image/adsp.mdt": hdr})
    check("non-split-supplied",
          r["demand"]["adsp.mdt"]["conclusion"] == "SUPPLIED" and
          r["groups"][0]["form"] == "NON-SPLIT", str(r["groups"]))

    r = run({"image/adsp.mdt": b"not an elf at all........"})
    check("non-elf-fails",
          r["demand"]["adsp.mdt"]["conclusion"] == "NON-ELF")

    trunc = bytearray(make_elf32([(0, 4)]))
    struct.pack_into("<H", trunc, 44, 9)  # e_phnum beyond file
    r = run({"image/adsp.mdt": bytes(trunc), "image/adsp.b00": b"A" * 4})
    check("truncated-phdr-incomplete",
          r["demand"]["adsp.mdt"]["conclusion"] == "INCOMPLETE")

    r = run(split, extra_sources={"other": split})
    check("identical-copies-supplied",
          r["demand"]["adsp.mdt"]["conclusion"] == "SUPPLIED" and
          "identical" in r["demand"]["adsp.mdt"]["note"],
          str(r["demand"]))

    diff = dict(split, **{"image/adsp.b01": b"C" * 8})
    r = run(split, extra_sources={"other": diff})
    check("differing-copies-ambig",
          r["demand"]["adsp.mdt"]["conclusion"] == "SUPPLIED-AMBIG")

    partial = {k: v for k, v in split.items() if not k.endswith("b01")}
    r = run(partial, extra_sources={
        "other": {"image/adsp.b01": b"B" * 8}})
    check("split-source-not-supplied",
          r["demand"]["adsp.mdt"]["conclusion"] == "MISSING" and
          any("SPLIT-SOURCE" in n for g in r["groups"]
              for n in g["notes"]) and len(r["orphans"]) == 1,
          str(r["groups"]))

    many = {"image/adsp.mdt": make_elf32([(i * 4, 4)
                                          for i in range(101)])}
    for i in range(101):
        many[f"image/adsp.b{i:02d}"] = b"Z" * 4
    r = run(many)
    check("segment-100-minimum-width",
          r["demand"]["adsp.mdt"]["conclusion"] == "SUPPLIED" and
          "image/adsp.b100" in many)

    r = run({"image/adsp.mdt": make_elf64([(0, 4)]),
             "image/adsp.b00": b"A" * 4})
    check("elf64-header", r["demand"]["adsp.mdt"]["conclusion"] ==
          "SUPPLIED" and r["groups"][0]["elf"]["elf_class"] == 64)

    r = run({"image/adsp.mdt": make_elf32([(0, 4)]),
             "image/adsp.b00": ("link", "elsewhere.bin")})
    check("symlink-segment-not-followed",
          r["demand"]["adsp.mdt"]["conclusion"] == "MISSING" and
          r["segment_class_counts"].get("SEG-SIZE-MISMATCH") == 1)

    r = run(dict(split, **{"image/modem_pr": b"p",
                           "image/adsp_notes.txt": b"n",
                           "image/a640_zap.mdt": make_elf32([(0, 4)]),
                           "image/a640_zap.b00": b"A" * 4,
                           "image/soccp.mbn": b"S" * 8}))
    check("companion-and-zap-and-soccp",
          any(c["file"] == "adsp_notes.txt" for c in r["companions"]) and
          r["extra_mdt"] == ["a640_zap.mdt"] and
          any("zap-class" in w for w in r["warnings"]) and
          r["register_only"]["soccp.mbn"]["present"])

    r = run({})
    check("empty-supply-demand-missing-fails",
          r["demand"]["adsp.mdt"]["conclusion"] == "MISSING" and
          any("demand adsp.mdt" in f for f in r["failures"]))

    r = run({"image/ADSP.MDT": make_elf32([(0, 4)])})
    check("case-variant-not-supply",
          r["demand"]["adsp.mdt"]["conclusion"] == "MISSING" and
          any("case-variant" in w for w in r["warnings"]))

    # manifest modes: without root -> INCOMPLETE; with root -> verified
    with tempfile.TemporaryDirectory() as td:
        root = Path(td) / "vendor_a"
        (root / "image").mkdir(parents=True)
        for rel, content in split.items():
            (root / rel).write_bytes(content)
        lines = ["source\tpath\tsize\tsha256\tlink_target"]
        for rel, content in sorted(split.items()):
            lines.append(f"vendor_a\t{rel}\t{len(content)}\t"
                         f"{hashlib.sha256(content).hexdigest()}\t")
        man = Path(td) / "manifest.tsv"
        man.write_text("\n".join(lines) + "\n")
        e, o, err = read_manifest(man, {})
        r = reconcile(e, o, ["adsp.mdt"])
        check("manifest-without-root-incomplete",
              r["demand"]["adsp.mdt"]["conclusion"] == "INCOMPLETE"
              and not err, str(err))
        e, o, err = read_manifest(man, {"vendor_a": str(root)})
        r = reconcile(e, o, ["adsp.mdt"])
        check("manifest-with-root-supplied",
              r["demand"]["adsp.mdt"]["conclusion"] == "SUPPLIED"
              and not err, str(err))
        bad_lines = [lines[0]] + [l.replace("\t8\t", "\t9\t")
                                  if l.endswith("b01") or "b01" in l
                                  else l for l in lines[1:]]
        man.write_text("\n".join(bad_lines) + "\n")
        _e, _o, err = read_manifest(man, {"vendor_a": str(root)})
        check("manifest-mismatch-detected",
              any("mismatch" in x for x in err), str(err))

    passed = sum(1 for _n, ok, _d in results if ok)
    for name, ok, detail in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}" +
              (f" -- {detail}" if detail and not ok else ""))
    print(json.dumps({"tool": TOOL, "mode": "self-test",
                      "evidence_grade": "synthetic",
                      "passed": passed, "total": len(results),
                      "verdict": "PASS" if passed == len(results)
                      else "FAIL"}, ensure_ascii=False))
    return 0 if passed == len(results) else 1


# ------------------------------------------------------------------- main

def parse_name_dir(items, flag):
    out = {}
    for item in items or []:
        name, sep, path = item.partition("=")
        if not sep or not name or not path:
            raise SystemExit(f"{flag} expects NAME=DIR, got {item!r}")
        out[name] = path
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="ONYX .mdt segment-set reconciliation "
                    "(host-side, read-only, UNVERIFIED)")
    ap.add_argument("--source", action="append", metavar="NAME=DIR")
    ap.add_argument("--manifest", action="append", metavar="TSV")
    ap.add_argument("--manifest-root", action="append",
                    metavar="NAME=DIR")
    ap.add_argument("--demand", action="append", metavar="NAME")
    ap.add_argument("--no-demand", action="store_true")
    ap.add_argument("--tsv", metavar="PATH")
    ap.add_argument("--json-out", metavar="PATH")
    ap.add_argument("--text", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.source and not args.manifest:
        ap.error("need --source NAME=DIR and/or --manifest TSV "
                 "(or --self-test)")
    sources = parse_name_dir(args.source, "--source")
    roots = parse_name_dir(args.manifest_root, "--manifest-root")
    entries, others, errors = [], [], []
    for name, path in sources.items():
        e, o, err = walk_source(name, path)
        entries += e
        others += o
        errors += err
    for man in args.manifest or []:
        e, o, err = read_manifest(man, roots)
        entries += e
        others += o
        errors += err
    demand = [] if args.no_demand else (args.demand or DEFAULT_DEMAND)
    res = reconcile(entries, others, demand)
    failures = errors + res["failures"]
    if args.strict:
        failures += [f"strict warning: {w}" for w in res["warnings"]]
    verdict = "PASS_STATIC_ONLY" if not failures else "FAIL"
    report = {"tool": TOOL, "version": VERSION,
              "evidence_grade": "offline-supply-inventory",
              "verdict": verdict,
              "demand": res["demand"],
              "register_only": res["register_only"],
              "groups": [{k: v for k, v in g.items() if k != "stem"}
                         for g in res["groups"]],
              "segment_class_counts": res["segment_class_counts"],
              "extra_mdt": res["extra_mdt"],
              "orphans": res["orphans"],
              "companions": res["companions"],
              "warnings": res["warnings"], "failures": failures,
              "boundary": "segment completeness only; not PAS/load/"
                          "start proof; L0 OUT, probe NO-GO unchanged"}
    if args.tsv:
        write_tsv(res["rows"], args.tsv)
        report["tsv"] = args.tsv
        report["tsv_rows"] = len(res["rows"])
    if args.json_out:
        Path(args.json_out).write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    if args.text:
        for fw, d in res["demand"].items():
            print(f"{fw}: {d['conclusion']} groups={d['groups']} "
                  f"{d['note']}")
        print(f"segments: {res['segment_class_counts']}")
        for w in res["warnings"]:
            print(f"[WARN] {w}")
        for f_ in failures:
            print(f"[FAIL] {f_}")
        print(f"verdict: {verdict}")
    else:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if verdict == "PASS_STATIC_ONLY" else 1


if __name__ == "__main__":
    sys.exit(main())
