#!/usr/bin/env python3
# UNVERIFIED / HOST-SIDE READ-ONLY. Raw FAT image SFN hard-rule
# scanner (parallel MA), closing the blind spot registered by
# docs/boot-chain/FAT_NAME_MATCHING_LC_2026-12-24.md SS3.3:
# scan-probe-media.py sees host filenames (LFN view) only, but
# EDK2 EnhancedFatDxe FatSearchODir has an SFN channel that
# matches the 11 raw SFN bytes WITHOUT checking the LFN, so a
# hand-crafted volume can hide a canonical SFN (SIPOLICY.P7B /
# BOOTMGFW.EFI / BOOT / EFI) under a harmless LFN and still be
# opened/deleted by the SecureBootHandler SiPolicy callback
# (fixed path \EFI\Microsoft\Boot\{bootmgfw.efi,SiPolicy.p7b}).
# This scanner parses raw directory entries of a FAT12/16/32
# volume image and applies hard rules on the SFN bytes.
#
# Usage:
#   scan-fat-sfn.py IMAGE [--offset BYTES] [--json]
#   scan-fat-sfn.py --self-test
# IMAGE is a raw FAT volume image (e.g. an ESP partition dump);
# --offset locates the volume inside a larger disk image.
# The image is only read, never mounted, never written.
#
# Rules (LC semantics; FAIL = exit 2):
#   SFN-1 trigger path: root/EFI/Microsoft/Boot reachable by
#         LFN-or-SFN per component (Microsoft is 9 chars, LFN
#         only) containing bootmgfw.efi AND SiPolicy.p7b by
#         LFN-or-SFN: the callback deletion combination.
#   SFN-2 Microsoft dir: EFI/Microsoft present at all
#         (probe-media M-X2), or a canonical leaf
#         (LFN or SFN) under EFI/Microsoft/Boot.
#   SFN-3 concealed canonical SFN: BOOTMGFW.EFI / SIPOLICY.P7B
#         SFN bytes anywhere whose LFN is not the canonical
#         name (alias concealment; not reachable off-path,
#         failed closed as defence in depth), and EFI/BOOT
#         SFN bytes with a mismatched LFN at root / root/EFI.
#   SFN-4 duplicate canonical entry in one directory (which
#         copy FatDxe hits is load-order dependent, LC SS4).
# WARN (recorded, exit stays 0): ~N aliases (MICROS~1,
# BOOTMG~1.EFI, SIPOLI~1.P7B: LC-proven non-triggering on
# EnhancedFatDxe, kept visible for other SFS providers),
# trailing dot/space LFN near-names, deleted (0xE5) or
# volume-id canonical entries (FatDxe skips both), invalid
# LFN sequences (fallback to SFN name, as FatDxe does).
# Structural damage (bad BPB, truncated image, cluster-chain
# loop / out-of-range, exFAT) is INCOMPLETE, exit 3, never
# PASS: an unparseable volume proves nothing.
#
# Limits: EnhancedFatDxe FAT semantics only (LC SS4); closed
# vendor SFS providers unknown. PASS is PASS_SFN_SCAN_ONLY and
# does not replace scan-probe-media.py, P-05M registration or
# probe authorization. Probe remains NO-GO.
import argparse
import hashlib
import json
import re
import struct
import sys

# Canonical 11-byte SFNs (name 8 + ext 3, space padded).
SFN_EFI = b"EFI     " + b"   "
SFN_BOOT = b"BOOT    " + b"   "
SFN_BOOTMGFW = b"BOOTMGFW" + b"EFI"
SFN_SIPOLICY = b"SIPOLICY" + b"P7B"
CANONICAL = {
    SFN_EFI: "efi",
    SFN_BOOT: "boot",
    SFN_BOOTMGFW: "bootmgfw.efi",
    SFN_SIPOLICY: "sipolicy.p7b",
}
LEAF_SFNS = (SFN_BOOTMGFW, SFN_SIPOLICY)
_TILDE = re.compile(r"^(micros|bootmg|sipoli)~\d+(\.(efi|p7b))?$")

ATTR_VOLUME_ID = 0x08
ATTR_DIRECTORY = 0x10
ATTR_LFN = 0x0F


class Incomplete(Exception):
    pass


def sfn_display(raw):
    name = raw[:8].decode("ascii", "replace").rstrip(" ")
    ext = raw[8:11].decode("ascii", "replace").rstrip(" ")
    return name + ("." + ext if ext else "")


def lfn_checksum(sfn):
    total = 0
    for b in sfn:
        total = (((total & 1) << 7) + (total >> 1) + b) & 0xFF
    return total


class FatVolume:
    def __init__(self, data, offset=0):
        self.data = data
        self.off = offset
        if offset < 0 or offset + 512 > len(data):
            raise Incomplete("image too small / offset out of range")
        bs = data[offset:offset + 512]
        if bs[82:90] == b"EXFAT   ":
            raise Incomplete("exFAT volume: SFN rules do not apply, "
                             "matching semantics unassessed")
        self.bps = struct.unpack_from("<H", bs, 11)[0]
        self.spc = bs[13]
        self.reserved = struct.unpack_from("<H", bs, 14)[0]
        self.nfats = bs[16]
        self.root_entries = struct.unpack_from("<H", bs, 17)[0]
        total16 = struct.unpack_from("<H", bs, 19)[0]
        self.spf16 = struct.unpack_from("<H", bs, 22)[0]
        total32 = struct.unpack_from("<I", bs, 32)[0]
        self.spf32 = struct.unpack_from("<I", bs, 36)[0]
        self.root_cluster = struct.unpack_from("<I", bs, 44)[0]
        if bs[510:512] != b"\x55\xaa":
            raise Incomplete("missing boot-sector signature 0x55AA")
        if self.bps not in (512, 1024, 2048, 4096):
            raise Incomplete(f"implausible bytes/sector {self.bps}")
        if self.spc == 0 or self.spc & (self.spc - 1):
            raise Incomplete(f"implausible sectors/cluster {self.spc}")
        if self.reserved == 0 or self.nfats == 0:
            raise Incomplete("reserved sectors / FAT count is zero")
        self.total_sectors = total16 or total32
        self.spf = self.spf16 or self.spf32
        if self.total_sectors == 0 or self.spf == 0:
            raise Incomplete("total sectors / sectors-per-FAT is zero")
        if offset + self.total_sectors * self.bps > len(data):
            raise Incomplete("image truncated vs BPB total sectors")
        self.fat_off = offset + self.reserved * self.bps
        root_secs = ((self.root_entries * 32) + self.bps - 1) // self.bps
        self.root_off = self.fat_off + self.nfats * self.spf * self.bps
        self.data_off = self.root_off + root_secs * self.bps
        self.cluster_bytes = self.spc * self.bps
        data_secs = self.total_sectors - (
            self.reserved + self.nfats * self.spf + root_secs)
        if data_secs <= 0:
            raise Incomplete("no data region per BPB geometry")
        self.cluster_count = data_secs // self.spc
        if self.cluster_count < 4085:
            self.fat_type = 12
        elif self.cluster_count < 65525:
            self.fat_type = 16
        else:
            self.fat_type = 32
        if self.fat_type == 32 and self.root_entries != 0:
            raise Incomplete("FAT32 geometry with root_entries != 0")
        if self.fat_type != 32 and self.root_entries == 0:
            raise Incomplete("FAT12/16 geometry with root_entries == 0")

    def fat_next(self, cluster):
        if self.fat_type == 12:
            pos = self.fat_off + cluster * 3 // 2
            if pos + 2 > len(self.data):
                raise Incomplete("FAT12 table truncated")
            val = struct.unpack_from("<H", self.data, pos)[0]
            return (val >> 4) if cluster & 1 else (val & 0x0FFF)
        if self.fat_type == 16:
            pos = self.fat_off + cluster * 2
            if pos + 2 > len(self.data):
                raise Incomplete("FAT16 table truncated")
            return struct.unpack_from("<H", self.data, pos)[0]
        pos = self.fat_off + cluster * 4
        if pos + 4 > len(self.data):
            raise Incomplete("FAT32 table truncated")
        return struct.unpack_from("<I", self.data, pos)[0] & 0x0FFFFFFF

    def eoc(self, cluster):
        return cluster >= {12: 0x0FF8, 16: 0xFFF8, 32: 0x0FFFFFF8}[self.fat_type]

    def read_chain(self, start, limit=None):
        """Whole cluster chain; loops / bad clusters fail closed."""
        out = bytearray()
        seen = set()
        cluster = start
        while True:
            if cluster < 2 or cluster >= self.cluster_count + 2:
                raise Incomplete(f"cluster {cluster} out of range")
            if cluster in seen:
                raise Incomplete(f"cluster chain loop at {cluster}")
            seen.add(cluster)
            pos = self.data_off + (cluster - 2) * self.cluster_bytes
            chunk = self.data[pos:pos + self.cluster_bytes]
            if len(chunk) < self.cluster_bytes:
                raise Incomplete("cluster data truncated")
            out += chunk
            if limit is not None and len(out) >= limit:
                return bytes(out[:limit])
            nxt = self.fat_next(cluster)
            if self.eoc(nxt):
                return bytes(out)
            if nxt == 0:
                raise Incomplete(f"free cluster in chain at {cluster}")
            cluster = nxt

    def root_bytes(self):
        if self.fat_type == 32:
            return self.read_chain(self.root_cluster)
        size = self.root_entries * 32
        raw = self.data[self.root_off:self.root_off + size]
        if len(raw) < size:
            raise Incomplete("root directory truncated")
        return raw


def parse_dir(buf, path, entries, warnings):
    """Append entry dicts for one directory buffer (non-recursive)."""
    lfn_parts = []
    lfn_expect = None
    lfn_check = None
    lfn_bad = False

    def reset_lfn():
        nonlocal lfn_parts, lfn_expect, lfn_check, lfn_bad
        lfn_parts, lfn_expect, lfn_check, lfn_bad = [], None, None, False

    for i in range(len(buf) // 32):
        e = buf[i * 32:(i + 1) * 32]
        first = e[0]
        if first == 0x00:
            break
        attr = e[11]
        if first == 0xE5:
            if any(e[1:11] == canon[1:11] for canon in CANONICAL):
                warnings.append({
                    "rule": "SFN-W-deleted",
                    "path": path or "/",
                    "detail": f"deleted entry with canonical SFN "
                              f"{sfn_display(e[:11])} (FatDxe skips; "
                              f"residue only)"})
            reset_lfn()
            continue
        if attr == ATTR_LFN:
            seq = first & 0x1F
            last = bool(first & 0x40)
            if last:
                reset_lfn()
                lfn_expect = seq
                lfn_check = e[13]
            if lfn_expect is None or seq != lfn_expect or e[13] != lfn_check:
                lfn_bad = True
            chars = e[1:11] + e[14:26] + e[28:32]
            lfn_parts.append((seq, chars))
            if lfn_expect is not None:
                lfn_expect = seq - 1
            continue
        sfn = bytes(e[:11])
        if sfn[0] == 0x05:
            sfn = b"\xe5" + sfn[1:]
        lfn = None
        if lfn_parts:
            ok = (not lfn_bad and lfn_expect == 0
                  and lfn_check == lfn_checksum(sfn))
            if ok:
                raw = b"".join(c for _, c in sorted(lfn_parts))
                text = raw.decode("utf-16le", "replace")
                lfn = text.split("\x00")[0]
            else:
                warnings.append({
                    "rule": "SFN-W-lfn-invalid",
                    "path": path or "/",
                    "detail": f"invalid LFN sequence/checksum before "
                              f"{sfn_display(sfn)}; FatDxe falls back "
                              f"to SFN-derived name"})
            reset_lfn()
        cluster = (struct.unpack_from("<H", e, 20)[0] << 16
                   | struct.unpack_from("<H", e, 26)[0])
        entries.append({
            "dir": path,
            "lfn": lfn,
            "sfn_raw": sfn,
            "sfn": sfn_display(sfn),
            "attr": attr,
            "cluster": cluster,
            "size": struct.unpack_from("<I", e, 28)[0],
        })


def walk(vol):
    entries, warnings = [], []
    seen_dirs = set()

    def recurse(buf, path):
        local = []
        parse_dir(buf, path, local, warnings)
        entries.extend(local)
        for ent in local:
            if not ent["attr"] & ATTR_DIRECTORY:
                continue
            if ent["attr"] & ATTR_VOLUME_ID:
                continue
            name = ent["lfn"] or ent["sfn"]
            if name in (".", ".."):
                continue
            if ent["cluster"] in seen_dirs:
                raise Incomplete(
                    f"directory cluster {ent['cluster']} revisited "
                    f"(loop or hardlink-like alias)")
            seen_dirs.add(ent["cluster"])
            sub = vol.read_chain(ent["cluster"])
            recurse(sub, path + "/" + name if path else name)

    recurse(vol.root_bytes(), "")
    return entries, warnings


def _fold(name):
    return name.casefold() if name else None


def _matches(ent, canonical_lfn, canonical_sfn):
    """FatDxe hit: LFN StriCmp (ASCII fold) OR SFN byte equality."""
    if ent["attr"] & ATTR_VOLUME_ID:
        return False
    if canonical_sfn is not None and ent["sfn_raw"] == canonical_sfn:
        return True
    return _fold(ent["lfn"]) == canonical_lfn


def scan(data, offset=0):
    vol = FatVolume(data, offset)
    entries, warnings = walk(vol)
    fails = []

    def fail(rule, ent, detail):
        fails.append({"rule": rule,
                      "path": (ent["dir"] + "/" if ent["dir"] else "")
                              + (ent["lfn"] or ent["sfn"]),
                      "lfn": ent["lfn"], "sfn": ent["sfn"],
                      "detail": detail})

    # Directory identity by entry object id for path resolution.
    def children(dirpath):
        return [e for e in entries if e["dir"] == dirpath]

    def dir_path_of(ent):
        name = ent["lfn"] or ent["sfn"]
        return ent["dir"] + "/" + name if ent["dir"] else name

    # SFN-1 / SFN-2: trigger path resolution.
    for efi in children(""):
        if not (efi["attr"] & ATTR_DIRECTORY) or \
                not _matches(efi, "efi", SFN_EFI):
            continue
        for ms in children(dir_path_of(efi)):
            if not (ms["attr"] & ATTR_DIRECTORY) or \
                    not _matches(ms, "microsoft", None):
                continue
            fail("SFN-2", ms, "EFI/Microsoft directory present "
                              "(probe-media M-X2)")
            for boot in children(dir_path_of(ms)):
                if not (boot["attr"] & ATTR_DIRECTORY) or \
                        not _matches(boot, "boot", SFN_BOOT):
                    continue
                kids = children(dir_path_of(boot))
                has_mgfw = [k for k in kids
                            if _matches(k, "bootmgfw.efi", SFN_BOOTMGFW)]
                has_pol = [k for k in kids
                           if _matches(k, "sipolicy.p7b", SFN_SIPOLICY)]
                for k in has_mgfw + has_pol:
                    fail("SFN-2", k, "canonical leaf under "
                                     "EFI/Microsoft/Boot (LFN or SFN)")
                if has_mgfw and has_pol:
                    fail("SFN-1", has_pol[0],
                         "SiPolicy deletion combination reachable: "
                         "bootmgfw.efi + SiPolicy.p7b under "
                         "EFI/Microsoft/Boot via LFN/SFN mix")

    # SFN-3: concealed canonical SFN anywhere.
    for ent in entries:
        canon = CANONICAL.get(ent["sfn_raw"])
        if canon is None:
            continue
        if ent["attr"] & ATTR_VOLUME_ID:
            warnings.append({
                "rule": "SFN-W-volid", "path": ent["dir"] or "/",
                "detail": f"volume-id entry with canonical SFN "
                          f"{ent['sfn']} (FatDxe skips)"})
            continue
        lfn_fold = _fold(ent["lfn"])
        if ent["sfn_raw"] in LEAF_SFNS:
            if lfn_fold is not None and lfn_fold != canon:
                fail("SFN-3", ent,
                     f"concealed canonical SFN {ent['sfn']} under "
                     f"LFN {ent['lfn']!r}")
        else:  # EFI / BOOT directory SFNs near the trigger path
            depth = 0 if ent["dir"] == "" else ent["dir"].count("/") + 1
            near = (ent["sfn_raw"] == SFN_EFI and depth == 0) or \
                   (ent["sfn_raw"] == SFN_BOOT and depth <= 2)
            if near and lfn_fold is not None and lfn_fold != canon:
                fail("SFN-3", ent,
                     f"concealed canonical SFN {ent['sfn']} under "
                     f"LFN {ent['lfn']!r}")

    # SFN-4: duplicate canonical entries in one directory.
    by_dir = {}
    for ent in entries:
        if ent["attr"] & ATTR_VOLUME_ID:
            continue
        for canon_lfn, canon_sfn in (("bootmgfw.efi", SFN_BOOTMGFW),
                                     ("sipolicy.p7b", SFN_SIPOLICY),
                                     ("efi", SFN_EFI),
                                     ("boot", SFN_BOOT),
                                     ("microsoft", None)):
            if _matches(ent, canon_lfn, canon_sfn):
                by_dir.setdefault((ent["dir"], canon_lfn), []).append(ent)
    for (dirpath, canon), group in sorted(by_dir.items()):
        if len(group) > 1:
            fail("SFN-4", group[0],
                 f"{len(group)} entries match canonical {canon!r} "
                 f"in {dirpath or '/'}; hit copy is order-dependent")

    # WARN: ~N aliases and trailing dot/space near-names.
    for ent in entries:
        for cand in (ent["lfn"], ent["sfn"]):
            if cand and _TILDE.match(cand.casefold()):
                warnings.append({
                    "rule": "SFN-W-tilde", "path": ent["dir"] or "/",
                    "detail": f"~N alias {cand!r} (LC: does not "
                              f"trigger on EnhancedFatDxe; other "
                              f"SFS providers unknown)"})
                break
        if ent["lfn"] and ent["lfn"] != ent["lfn"].rstrip(". ") and \
                ent["lfn"].rstrip(". ").casefold() in (
                        "microsoft", "boot", "bootmgfw.efi",
                        "sipolicy.p7b"):
            warnings.append({
                "rule": "SFN-W-trailing", "path": ent["dir"] or "/",
                "detail": f"trailing dot/space LFN {ent['lfn']!r} "
                          f"(LC: does not trigger; defence only)"})

    verdict = "FAIL" if fails else "PASS_SFN_SCAN_ONLY"
    return {
        "verdict": verdict,
        "fat_type": vol.fat_type,
        "entries": len(entries),
        "fails": fails,
        "warnings": warnings,
        "image_sha256": hashlib.sha256(data).hexdigest(),
        "offset": offset,
    }


# ------------------------------------------------------------- self-test
# Synthetic FAT16/FAT32 image builder: sequential cluster alloc,
# LFN entries with correct checksum unless told otherwise.

def _sfn_bytes(name):
    if "." in name:
        base, ext = name.rsplit(".", 1)
    else:
        base, ext = name, ""
    return base.upper().ljust(8).encode()[:8] + \
        ext.upper().ljust(3).encode()[:3]


class _Builder:
    def __init__(self, fat_type=16):
        self.fat_type = fat_type
        self.bps = 512
        self.spc = 1
        self.reserved = 1 if fat_type == 16 else 32
        self.nfats = 1
        self.root_entries = 512 if fat_type == 16 else 0
        self.spf = 32 if fat_type == 16 else 600
        self.total = 8192 if fat_type == 16 else 67500
        root_secs = self.root_entries * 32 // self.bps
        self.data_start_sec = self.reserved + self.nfats * self.spf + root_secs
        self.img = bytearray(self.total * self.bps)
        self.next_cluster = 2
        self.fat = {}
        self.dirs = {"": []}          # path -> list of entry bytes
        self.dir_cluster = {}
        if fat_type == 32:
            self.root_cluster = self._alloc()
            self.dir_cluster[""] = self.root_cluster

    def _alloc(self):
        c = self.next_cluster
        self.next_cluster += 1
        self.fat[c] = 0x0FFFFFFF if self.fat_type == 32 else 0xFFFF
        return c

    def _cluster_off(self, c):
        return (self.data_start_sec + (c - 2) * self.spc) * self.bps

    def add(self, dirpath, lfn, sfn_name, attr=0x20, cluster=0,
            size=0, bad_checksum=False, deleted=False):
        sfn = _sfn_bytes(sfn_name) if isinstance(sfn_name, str) \
            else sfn_name
        out = []
        if lfn is not None:
            raw = lfn.encode("utf-16le") + b"\x00\x00"
            chunks = [raw[i:i + 26] for i in range(0, len(raw), 26)]
            check = lfn_checksum(sfn) ^ (0xFF if bad_checksum else 0)
            for idx in range(len(chunks) - 1, -1, -1):
                e = bytearray(32)
                e[0] = (idx + 1) | (0x40 if idx == len(chunks) - 1 else 0)
                chunk = chunks[idx].ljust(26, b"\xff")
                e[1:11] = chunk[0:10]
                e[11] = ATTR_LFN
                e[13] = check
                e[14:26] = chunk[10:22]
                e[28:32] = chunk[22:26]
                out.append(bytes(e))
        e = bytearray(32)
        e[0:11] = sfn
        e[11] = attr
        struct.pack_into("<H", e, 20, (cluster >> 16) & 0xFFFF)
        struct.pack_into("<H", e, 26, cluster & 0xFFFF)
        struct.pack_into("<I", e, 28, size)
        if deleted:
            e[0] = 0xE5
            out = [bytes(e)]
        else:
            out.append(bytes(e))
        self.dirs.setdefault(dirpath, []).extend(out)
        return cluster

    def mkdir(self, dirpath, lfn, sfn_name):
        cluster = self._alloc()
        self.add(dirpath, lfn, sfn_name, attr=ATTR_DIRECTORY,
                 cluster=cluster)
        path = dirpath + "/" + (lfn or sfn_name) if dirpath \
            else (lfn or sfn_name)
        self.dirs.setdefault(path, [])
        self.dir_cluster[path] = cluster
        # . and ..
        self.add(path, None, b".          ", attr=ATTR_DIRECTORY,
                 cluster=cluster)
        self.add(path, None, b"..         ", attr=ATTR_DIRECTORY,
                 cluster=0)
        return path

    def build(self):
        bs = bytearray(512)
        bs[0:3] = b"\xeb\x3c\x90"
        bs[3:11] = b"ONYXMA  "
        struct.pack_into("<H", bs, 11, self.bps)
        bs[13] = self.spc
        struct.pack_into("<H", bs, 14, self.reserved)
        bs[16] = self.nfats
        struct.pack_into("<H", bs, 17, self.root_entries)
        if self.total < 65536:
            struct.pack_into("<H", bs, 19, self.total)
        else:
            struct.pack_into("<I", bs, 32, self.total)
        if self.fat_type == 16:
            struct.pack_into("<H", bs, 22, self.spf)
        else:
            struct.pack_into("<I", bs, 36, self.spf)
            struct.pack_into("<I", bs, 44, self.root_cluster)
        bs[510:512] = b"\x55\xaa"
        self.img[0:512] = bs
        fat_off = self.reserved * self.bps
        for c, v in self.fat.items():
            if self.fat_type == 16:
                struct.pack_into("<H", self.img, fat_off + c * 2, v)
            else:
                struct.pack_into("<I", self.img, fat_off + c * 4, v)
        if self.fat_type == 16:
            struct.pack_into("<H", self.img, fat_off, 0xFFF8)
            struct.pack_into("<H", self.img, fat_off + 2, 0xFFFF)
        else:
            struct.pack_into("<I", self.img, fat_off, 0x0FFFFFF8)
            struct.pack_into("<I", self.img, fat_off + 4, 0x0FFFFFFF)
        for path, raw_entries in self.dirs.items():
            blob = b"".join(raw_entries)
            if path == "" and self.fat_type == 16:
                off = (self.reserved + self.nfats * self.spf) * self.bps
            else:
                off = self._cluster_off(self.dir_cluster[path])
            if len(blob) > self.spc * self.bps and path != "":
                raise ValueError("synthetic dir exceeds one cluster")
            self.img[off:off + len(blob)] = blob
        return bytes(self.img)


def _clean_esp(fat_type=16):
    b = _Builder(fat_type)
    efi = b.mkdir("", "EFI", "EFI")
    boot = b.mkdir(efi, "BOOT", "BOOT")
    b.add(boot, "BOOTAA64.EFI", "BOOTAA64.EFI", size=1234)
    return b


def _ms_tree(b, leaf_fn):
    efi = b.mkdir("", "EFI", "EFI")
    ms = b.mkdir(efi, "Microsoft", "MICROS~1")
    boot = b.mkdir(ms, "Boot", "BOOT")
    leaf_fn(b, boot)
    return b


def self_test():
    cases = []

    def check(name, data, expect_verdict, expect_rules=(),
              expect_warn=()):
        try:
            res = scan(data)
            got = res["verdict"]
            rules = {f["rule"] for f in res["fails"]}
            warns = {w["rule"] for w in res["warnings"]}
        except Incomplete:
            got, rules, warns = "INCOMPLETE", set(), set()
        ok = got == expect_verdict and set(expect_rules) <= rules \
            and set(expect_warn) <= warns
        cases.append((name, ok, got, sorted(rules), sorted(warns)))

    check("clean ESP passes", _clean_esp().build(),
          "PASS_SFN_SCAN_ONLY")
    check("clean FAT32 ESP passes", _clean_esp(32).build(),
          "PASS_SFN_SCAN_ONLY")

    def std_leaves(b, boot):
        b.add(boot, "bootmgfw.efi", "BOOTMG~1.EFI")
        b.add(boot, "SiPolicy.p7b", "SIPOLI~1.P7B")
    check("standard Windows combo fails",
          _ms_tree(_Builder(), std_leaves).build(),
          "FAIL", ("SFN-1", "SFN-2"))

    def concealed(b, boot):
        b.add(boot, "bootmgfw.efi", "BOOTMG~1.EFI")
        b.add(boot, "evil.bin", SFN_SIPOLICY)
    check("concealed SFN leaf fails SFN-1+SFN-3",
          _ms_tree(_Builder(), concealed).build(),
          "FAIL", ("SFN-1", "SFN-3"))

    def sfn_only(b, boot):
        b.add(boot, None, SFN_BOOTMGFW)
        b.add(boot, None, SFN_SIPOLICY)
    check("SFN-only leaves fail",
          _ms_tree(_Builder(), sfn_only).build(),
          "FAIL", ("SFN-1",))

    def lower(b, boot):
        b.add(boot, "BOOTMGFW.EFI", "BOOTMG~1.EFI")
        b.add(boot, "sipolicy.P7B", "SIPOLI~1.P7B")
    check("case variants fail",
          _ms_tree(_Builder(), lower).build(), "FAIL", ("SFN-1",))

    def mgfw_dir(b, boot):
        b.mkdir(boot, "bootmgfw.efi", "BOOTMG~1.EFI")
        b.add(boot, "SiPolicy.p7b", "SIPOLI~1.P7B", attr=0x21)
    check("bootmgfw as dir + readonly policy fails",
          _ms_tree(_Builder(), mgfw_dir).build(), "FAIL", ("SFN-1",))

    def bad_lfn(b, boot):
        b.add(boot, "bootmgfw.efi", "BOOTMG~1.EFI")
        b.add(boot, "SiPolicy.p7b", SFN_SIPOLICY, bad_checksum=True)
    check("corrupt LFN checksum falls back to SFN, still fails",
          _ms_tree(_Builder(), bad_lfn).build(),
          "FAIL", ("SFN-1",), ("SFN-W-lfn-invalid",))

    # MICROS~1 without LFN: LC non-triggering, warn only.
    b = _Builder()
    efi = b.mkdir("", "EFI", "EFI")
    ms = b.mkdir(efi, None, "MICROS~1")
    boot = b.mkdir(ms, None, "BOOT")
    b.add(boot, None, SFN_BOOTMGFW)
    b.add(boot, None, SFN_SIPOLICY)
    check("MICROS~1-only path does not trigger (warn)",
          b.build(), "PASS_SFN_SCAN_ONLY", (), ("SFN-W-tilde",))

    # ~N leaves under real Microsoft/Boot: SFN-2 for the dir,
    # but no SFN-1 combination.
    def tilde_leaves(b, boot):
        b.add(boot, None, "BOOTMG~1.EFI")
        b.add(boot, None, "SIPOLI~1.P7B")
    try:
        res = scan(_ms_tree(_Builder(), tilde_leaves).build())
        rules = {f["rule"] for f in res["fails"]}
        ok = "SFN-1" not in rules and "SFN-2" in rules
    except Incomplete:
        ok = False
    cases.append(("~N leaves: no SFN-1, dir still SFN-2", ok,
                  "", [], []))

    # Concealed canonical SFN off-path.
    b = _clean_esp()
    foo = b.mkdir("", "FOO", "FOO")
    b.add(foo, "notes.txt", SFN_SIPOLICY)
    check("off-path concealed SFN fails SFN-3", b.build(),
          "FAIL", ("SFN-3",))

    # Concealed EFI dir SFN at root.
    b = _Builder()
    b.mkdir("", "stuff", "EFI")
    check("root dir LFN stuff + SFN EFI fails SFN-3", b.build(),
          "FAIL", ("SFN-3",))

    # Deleted / volume-id canonical entries: warn only.
    b = _clean_esp()
    b.add("", None, SFN_SIPOLICY, deleted=True)
    check("deleted canonical entry warns only", b.build(),
          "PASS_SFN_SCAN_ONLY", (), ("SFN-W-deleted",))
    b = _clean_esp()
    b.add("", "label", SFN_SIPOLICY, attr=ATTR_VOLUME_ID)
    check("volume-id canonical entry warns only", b.build(),
          "PASS_SFN_SCAN_ONLY", (), ("SFN-W-volid",))

    # Duplicate canonical leaves.
    def dup(b, boot):
        b.add(boot, "bootmgfw.efi", "BOOTMG~1.EFI")
        b.add(boot, "SiPolicy.p7b", "SIPOLI~1.P7B")
        b.add(boot, "evil.bin", SFN_SIPOLICY)
    check("duplicate policy entries fail SFN-4",
          _ms_tree(_Builder(), dup).build(), "FAIL", ("SFN-4",))

    # FAT32 concealed combo.
    check("FAT32 concealed combo fails",
          _ms_tree(_Builder(32), concealed).build(),
          "FAIL", ("SFN-1", "SFN-3"))

    # Structural damage fails closed as INCOMPLETE.
    check("zero image incomplete", b"\x00" * 4096, "INCOMPLETE")
    good = _clean_esp().build()
    check("truncated image incomplete", good[:len(good) // 2],
          "INCOMPLETE")
    exfat = bytearray(4096)
    exfat[82:90] = b"EXFAT   "
    check("exFAT incomplete", bytes(exfat), "INCOMPLETE")

    # Cluster-chain loop in a subdirectory.
    b = _clean_esp()
    loop = b.mkdir("", "LOOP", "LOOP")
    img = bytearray(b.build())
    fat_off = b.reserved * b.bps
    c = b.dir_cluster[loop]
    struct.pack_into("<H", img, fat_off + c * 2, c)  # self-loop
    # Directory has no terminator entry visible before chain
    # repeats: fill its cluster with filler entries.
    off = b._cluster_off(c)
    filler = bytearray(32)
    filler[0:11] = b"FILLER     "
    filler[11] = 0x20
    for i in range(b.bps // 32):
        img[off + i * 32:off + (i + 1) * 32] = filler
    check("cluster loop incomplete", bytes(img), "INCOMPLETE")

    failed = [c for c in cases if not c[1]]
    for name, ok, got, rules, warns in cases:
        print(f"{'PASS' if ok else 'FAIL'}  self-test: {name}"
              + ("" if ok else f" (got {got} rules={rules} "
                                f"warns={warns})"))
    print(f"self-test: {len(cases) - len(failed)}/{len(cases)} PASS")
    return 0 if not failed else 1


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Raw FAT image SFN hard-rule scanner (MA)")
    ap.add_argument("image", nargs="?")
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.image:
        ap.error("IMAGE required (or --self-test)")
    with open(args.image, "rb") as f:
        data = f.read()
    try:
        res = scan(data, args.offset)
    except Incomplete as exc:
        res = {"verdict": "INCOMPLETE", "detail": str(exc),
               "image_sha256": hashlib.sha256(data).hexdigest(),
               "offset": args.offset}
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"verdict={res['verdict']}")
        if "fat_type" in res:
            print(f"fat_type={res['fat_type']} "
                  f"entries={res['entries']}")
        for f_ in res.get("fails", []):
            print(f"FAIL {f_['rule']} {f_['path']}: {f_['detail']}")
        for w in res.get("warnings", []):
            print(f"WARN {w['rule']} {w['path']}: {w['detail']}")
        if "detail" in res:
            print(f"detail={res['detail']}")
        print(f"image_sha256={res['image_sha256']}")
    return {"PASS_SFN_SCAN_ONLY": 0, "FAIL": 2,
            "INCOMPLETE": 3}[res["verdict"]]


if __name__ == "__main__":
    sys.exit(main())
