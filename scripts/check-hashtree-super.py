#!/usr/bin/env python3
# ONYX-LINUX super hashtree re-verification checker (UNVERIFIED, host-side).
#
# Implements the execution design in
# docs/recovery/HASHTREE_REST_2026-12-24.md (parallel CJ), which is
# sec.6 item 1 of docs/recovery/VBMETA_CHAIN_2026-12-24.md (BK):
# BK re-verified 2/8 hashtree descriptors (vendor_dlkm/system_dlkm,
# outside super); the remaining six (mi_ext/system_ext/system/odm/
# vendor/product) live inside super logical partitions.
#
# What this script does (real mode):
#   1. Parses the sparse super chunk map (RAW/FILL/DONT_CARE/CRC) and
#      the liblp geometry/header/tables through a sparse-aware reader.
#      No partition image is materialised; reads stream per block.
#   2. Re-parses hashtree descriptors at runtime from vbmeta.img and
#      vbmeta_system.img (full salt/root_digest from the descriptor
#      bytes, never transcribed from docs; doc prefixes are only a
#      second cross-check). Descriptor arithmetic and LP sizes are
#      compared against the CJ sec.1 table; any mismatch stops the
#      run before re-verification (sample/parse drift, investigate
#      first). --no-expect-table disables the onyx table for
#      synthetic fixtures only.
#   3. Regression vectors first: vendor_dlkm_a.img / system_dlkm_a.img
#      from --regression-dir must reproduce their descriptor roots
#      and stored trees through the same code path before any of the
#      six super partitions is touched (CJ sec.4). Without a
#      regression dir the overall verdict is INCOMPLETE unless
#      --allow-no-regression is given, and even then it is never a
#      full PASS_STATIC_ONLY.
#   4. Per partition, in CJ order (image_size ascending):
#      data blocks hashed SHA256(salt||block), tree rebuilt level by
#      level (128 digests per 4 KiB hash block, last block zero
#      padded, every level salted, dm-verity v1), root compared in
#      full, stored tree compared byte-for-byte in top-level-first
#      storage order with the first mismatch located by level/block.
#      Root-ok/tree-bad and root-bad/tree-ok are distinct FAILs.
#      FEC region is hashed and registered only: Reed-Solomon is NOT
#      re-verified, and a PASS never claims FEC validity. The tail
#      AVB footer and embedded unsigned vbmeta descriptor copy must
#      agree with the signed descriptor; tail non-zero intervals are
#      registered (offsets/hashes only, content never exported).
#   5. JSON checkpoint (--json-out) is rewritten after each partition
#      so an interrupted run keeps finished partitions on record.
#
# Inputs are read-only. Proprietary partition bytes are never
# exported: the report carries sizes, hashes, roots and intervals.
# AVB signatures are NOT verified by this script (BK verified them
# offline; algorithm/flags/rollback are registered). A PASS proves
# only that the same-version official sample is internally
# consistent. It does not prove the signing key equals the device
# trust root, byte-equality with the user's device (U1), device
# ARB/rollback state, FEC validity, or flashability. Probe and
# destructive operations remain NO-GO. Host-side only: never touches
# a device, never runs package scripts, never mounts/unpacks the
# filesystems.
#
# Usage:
#   check-hashtree-super.py --self-test
#   check-hashtree-super.py --super-sparse super.img \
#       --vbmeta vbmeta.img --vbmeta-system vbmeta_system.img \
#       --regression-dir firmware/partitions \
#       [--lp-metadata-json firmware/lp-metadata.json] \
#       [--partition NAME ...] [--json-out checkpoint.json] [--text]
#
# Exit: 0 = PASS_STATIC_ONLY (all six + regression), 1 = FAIL or
# INCOMPLETE, 2 = usage/input error.
import argparse
import bisect
import hashlib
import json
import os
import re
import struct
import sys
import tempfile
import time

TOOL = "check-hashtree-super.py"
VERSION = "1.0.0"
BLOCK = 4096
DIGEST = 32
PER_BLOCK = BLOCK // DIGEST  # 128 digests per hash block

SPARSE_MAGIC = 0xED26FF3A
CHUNK_RAW, CHUNK_FILL, CHUNK_DONT_CARE, CHUNK_CRC = \
    0xCAC1, 0xCAC2, 0xCAC3, 0xCAC4
LP_GEOMETRY_MAGIC = 0x616C4467
LP_HEADER_MAGIC = 0x414C5030
SECTOR = 512

# CJ sec.1 table (arithmetic cross-checked there) + BK sec.4 dlkm
# regression vectors. Salt/root are 8-hex prefixes only, as a second
# cross-check; full values always come from runtime descriptor parse.
EXPECTED = {
    "mi_ext": dict(lp_size=50728960, image_size=49922048,
                   tree_size=397312, fec_size=401408,
                   salt_prefix="a907cc3d", root_prefix="e3d9be97",
                   source="vbmeta"),
    "system_ext": dict(lp_size=705228800, image_size=691937280,
                       tree_size=5455872, fec_size=5513216,
                       salt_prefix="9a9ea086", root_prefix="86d366db",
                       source="vbmeta_system"),
    "system": dict(lp_size=911765504, image_size=894607360,
                   tree_size=7053312, fec_size=7135232,
                   salt_prefix="9a9ea086", root_prefix="ea03ca93",
                   source="vbmeta_system"),
    "odm": dict(lp_size=1620733952, image_size=1590304768,
                tree_size=12529664, fec_size=12673024,
                salt_prefix="a57c695e", root_prefix="7bd403a9",
                source="vbmeta"),
    "vendor": dict(lp_size=1760661504, image_size=1727602688,
                   tree_size=13611008, fec_size=13770752,
                   salt_prefix="f49051eb", root_prefix="c64ea341",
                   source="vbmeta"),
    "product": dict(lp_size=5117489152, image_size=5021589504,
                    tree_size=39542784, fec_size=40009728,
                    salt_prefix="87defebc", root_prefix="d7a25e95",
                    source="vbmeta_system"),
    "vendor_dlkm": dict(lp_size=47276032, image_size=46309376,
                        tree_size=368640, fec_size=376832,
                        salt_prefix="a57c695e", root_prefix="cd7136e9",
                        source="vbmeta"),
    "system_dlkm": dict(lp_size=15212544, image_size=14843904,
                        tree_size=122880, fec_size=122880,
                        salt_prefix="a57c695e", root_prefix="47ac4642",
                        source="vbmeta"),
}
SIX_ORDER = ["mi_ext", "system_ext", "system", "odm", "vendor",
             "product"]
REGRESSION = ["vendor_dlkm", "system_dlkm"]
EXPECT_RAW_SIZE = 11811160064       # CJ sec.3.2 (11.0 GiB)
EXPECT_SPARSE_SIZE = 10196658420    # CJ sec.3.2, selective extract


class InputError(Exception):
    """Unreadable/malformed input: exit 2, never a verdict."""


# ---------------------------------------------------------------- readers
class BytesReader:
    def __init__(self, data):
        self.data = bytes(data)
        self.size = len(self.data)

    def read_at(self, off, length):
        if off < 0 or length < 0 or off + length > self.size:
            raise InputError(f"read [{off},{off+length}) outside "
                             f"{self.size} B")
        return self.data[off:off + length]


class FileReader:
    def __init__(self, path):
        self.path = path
        self.f = open(path, "rb")
        self.f.seek(0, os.SEEK_END)
        self.size = self.f.tell()

    def read_at(self, off, length):
        if off < 0 or length < 0 or off + length > self.size:
            raise InputError(f"read [{off},{off+length}) outside "
                             f"{self.path} ({self.size} B)")
        self.f.seek(off)
        data = self.f.read(length)
        if len(data) != length:
            raise InputError(f"short read on {self.path}")
        return data

    def close(self):
        self.f.close()


class SparseReader:
    """Android sparse image, random access over expanded bytes.

    DONT_CARE reads as zeros, FILL as its 4-byte pattern; sparse file
    offsets are never confused with expanded offsets (CJ sec.4.1).
    """

    def __init__(self, path):
        self.path = path
        self.f = open(path, "rb")
        hdr = self.f.read(28)
        if len(hdr) != 28:
            raise InputError("sparse header truncated")
        (magic, _maj, _min, file_hdr, chunk_hdr, self.blk,
         self.total_blks, total_chunks, _ck) = struct.unpack(
            "<IHHHHIIII", hdr)
        if magic != SPARSE_MAGIC:
            raise InputError(f"sparse magic {magic:#010x}")
        if file_hdr != 28 or chunk_hdr != 12:
            raise InputError(f"sparse header sizes {file_hdr}/"
                             f"{chunk_hdr}")
        if self.blk == 0 or self.blk % 4:
            raise InputError(f"sparse block size {self.blk}")
        self.file_size = os.fstat(self.f.fileno()).st_size
        self.chunks = []  # (raw_blk_start, num_blks, type, data_off, fill)
        self.f.seek(file_hdr)
        raw_blk = 0
        for _ in range(total_chunks):
            chdr = self.f.read(12)
            if len(chdr) != 12:
                raise InputError("sparse chunk header truncated")
            ctype, _res, chunk_blks, total_sz = struct.unpack(
                "<HHII", chdr)
            if total_sz < 12:
                raise InputError("sparse chunk total_sz < header")
            data_off = self.f.tell()
            data_sz = total_sz - 12
            if data_off + data_sz > self.file_size:
                raise InputError("sparse chunk overruns file")
            fill = None
            if ctype == CHUNK_RAW:
                if data_sz != chunk_blks * self.blk:
                    raise InputError("RAW chunk size mismatch")
            elif ctype == CHUNK_FILL:
                if data_sz != 4:
                    raise InputError("FILL chunk size mismatch")
                fill = self.f.read(4)
            elif ctype == CHUNK_DONT_CARE:
                if data_sz != 0:
                    raise InputError("DONT_CARE chunk has payload")
            elif ctype == CHUNK_CRC:
                if chunk_blks != 0 or data_sz != 4:
                    raise InputError("CRC chunk shape mismatch")
                self.f.seek(data_off + data_sz)
                continue
            else:
                raise InputError(f"unknown sparse chunk {ctype:#06x}")
            self.chunks.append((raw_blk, chunk_blks, ctype,
                                data_off, fill))
            raw_blk += chunk_blks
            self.f.seek(data_off + data_sz)
        if raw_blk != self.total_blks:
            raise InputError(f"sparse blocks {raw_blk} != header "
                             f"{self.total_blks}")
        self.size = self.total_blks * self.blk
        self._starts = [c[0] for c in self.chunks]

    def read_at(self, off, length):
        if off < 0 or length < 0 or off + length > self.size:
            raise InputError(f"sparse read [{off},{off+length}) "
                             f"outside {self.size} B")
        out = bytearray()
        while length > 0:
            blk = off // self.blk
            idx = bisect.bisect_right(self._starts, blk) - 1
            if idx < 0:
                raise InputError(f"raw block {blk} not mapped")
            start, num, ctype, data_off, fill = self.chunks[idx]
            if blk >= start + num:
                raise InputError(f"raw block {blk} not mapped")
            avail = (start + num) * self.blk - off
            take = min(length, avail)
            if ctype == CHUNK_RAW:
                self.f.seek(data_off + (off - start * self.blk))
                data = self.f.read(take)
                if len(data) != take:
                    raise InputError("short RAW chunk read")
                out += data
            elif ctype == CHUNK_FILL:
                # Pattern is aligned to the block start and blk % 4
                # == 0, so byte phase is simply off % 4.
                phase = off % 4
                pat = fill[phase:] + fill[:phase]
                out += (pat * (take // 4 + 1))[:take]
            else:  # DONT_CARE
                out += b"\0" * take
            off += take
            length -= take
        return bytes(out)

    def close(self):
        self.f.close()


class PartitionReader:
    """Logical partition view over (super_offset, length) extents."""

    def __init__(self, base, extents):
        self.base = base
        self.extents = list(extents)
        self.size = sum(n for _o, n in self.extents)
        self._starts = []
        acc = 0
        for _o, n in self.extents:
            self._starts.append(acc)
            acc += n

    def read_at(self, off, length):
        if off < 0 or length < 0 or off + length > self.size:
            raise InputError(f"partition read [{off},{off+length}) "
                             f"outside {self.size} B")
        out = bytearray()
        while length > 0:
            idx = bisect.bisect_right(self._starts, off) - 1
            if idx < 0:
                raise InputError("partition offset not mapped")
            base_off, ext_len = self.extents[idx]
            within = off - self._starts[idx]
            take = min(length, ext_len - within)
            out += self.base.read_at(base_off + within, take)
            off += take
            length -= take
        return bytes(out)


def sha256_stream(reader, off, length, chunk=1 << 20):
    h = hashlib.sha256()
    done = 0
    while done < length:
        take = min(chunk, length - done)
        h.update(reader.read_at(off + done, take))
        done += take
    return h.hexdigest()


def sha256_file(path, chunk=4 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            data = f.read(chunk)
            if not data:
                break
            h.update(data)
    return h.hexdigest()


# ---------------------------------------------------------------- AVB parse
# libavb big-endian structures. Header 256 B; descriptors live in the
# auxiliary block. Only hashtree descriptors are interpreted; other
# tags are bounds-checked and skipped. Signatures are not verified.
TAG_PROPERTY, TAG_HASHTREE, TAG_HASH, TAG_CMDLINE, TAG_CHAIN = \
    0, 1, 2, 3, 4
HASHTREE_FIXED = 164  # bytes following the 16 B descriptor header


def parse_vbmeta(data, source):
    if len(data) < 256 or data[:4] != b"AVB0":
        raise InputError(f"{source}: vbmeta magic missing")
    (_magic, major, minor, auth_size, aux_size,
     algo) = struct.unpack_from(">4sIIQQI", data, 0)
    if major != 1:
        raise InputError(f"{source}: vbmeta major {major}")
    fields = {}
    off = 32
    for name in ("hash", "signature", "public_key",
                 "public_key_metadata", "descriptors"):
        o, s = struct.unpack_from(">QQ", data, off)
        fields[name] = (o, s)
        off += 16
    rollback, flags, rb_location = struct.unpack_from(">QII", data, off)
    aux_off = 256 + auth_size
    if aux_off + aux_size > len(data):
        raise InputError(f"{source}: aux block overruns file")
    desc_off, desc_size = fields["descriptors"]
    if desc_off + desc_size > aux_size:
        raise InputError(f"{source}: descriptors overrun aux block")
    p = aux_off + desc_off
    end = p + desc_size
    hashtree = {}
    other_tags = []
    while p < end:
        if p + 16 > end:
            raise InputError(f"{source}: descriptor header truncated")
        tag, nbf = struct.unpack_from(">QQ", data, p)
        if p + 16 + nbf > end:
            raise InputError(f"{source}: descriptor overruns aux")
        q = p + 16
        if tag == TAG_HASHTREE:
            if nbf < HASHTREE_FIXED:
                raise InputError(f"{source}: hashtree descriptor short")
            (ver, image_size, tree_offset, tree_size, dbs, hbs,
             fec_roots, fec_offset, fec_size) = struct.unpack_from(
                ">IQQQIIIQQ", data, q)
            algo_name = data[q + 56:q + 88].split(b"\0")[0].decode(
                "ascii", "replace")
            name_len, salt_len, root_len, dflags = \
                struct.unpack_from(">IIII", data, q + 88)
            need = HASHTREE_FIXED + name_len + salt_len + root_len
            if need > nbf:
                raise InputError(f"{source}: hashtree strings overrun")
            r = q + HASHTREE_FIXED
            name = data[r:r + name_len].decode("utf-8", "strict")
            salt = data[r + name_len:r + name_len + salt_len]
            root = data[r + name_len + salt_len:
                        r + name_len + salt_len + root_len]
            if name in hashtree:
                raise InputError(f"{source}: duplicate hashtree "
                                 f"descriptor {name}")
            hashtree[name] = dict(
                partition=name, source=source, dm_verity_version=ver,
                image_size=image_size, tree_offset=tree_offset,
                tree_size=tree_size, data_block_size=dbs,
                hash_block_size=hbs, fec_num_roots=fec_roots,
                fec_offset=fec_offset, fec_size=fec_size,
                hash_algorithm=algo_name, flags=dflags,
                salt=salt, root_digest=root)
        else:
            other_tags.append(tag)
        p += 16 + nbf
    if p != end:
        raise InputError(f"{source}: descriptor walk ended {p} != {end}")
    return dict(source=source, major=major, minor=minor,
                algorithm_type=algo, rollback_index=rollback,
                flags=flags, rollback_index_location=rb_location,
                hashtree=hashtree, other_descriptor_tags=other_tags,
                signature_verified=False)


def parse_footer(reader, lp_size):
    """AVB footer is the last 64 B of the logical partition."""
    if lp_size < 64 or lp_size > reader.size:
        return None, f"lp_size {lp_size} vs reader {reader.size}"
    foot = reader.read_at(lp_size - 64, 64)
    if foot[:4] != b"AVBf":
        return None, "footer magic AVBf missing"
    major, minor, orig, vb_off, vb_size = struct.unpack_from(
        ">IIQQQ", foot, 4)
    return dict(major=major, minor=minor, original_image_size=orig,
                vbmeta_offset=vb_off, vbmeta_size=vb_size), None


# ---------------------------------------------------------------- LP parse
def parse_lp(reader):
    """liblp geometry (offset 4096) + header/tables (offset 12288)."""
    geo = reader.read_at(4096, 4096)
    magic, _ss, _ck, meta_max, meta_slots, logical = \
        struct.unpack_from("<II32sIII", geo, 0)
    if magic != LP_GEOMETRY_MAGIC:
        raise InputError(f"LP geometry magic {magic:#010x}")
    hdr_off = 12288
    hdr = reader.read_at(hdr_off, 4096)
    magic, major, minor, header_size = struct.unpack_from(
        "<IHHI", hdr, 0)
    if magic != LP_HEADER_MAGIC:
        raise InputError(f"LP header magic {magic:#010x}")
    desc_off = struct.calcsize("<IHHI32sI32s")
    descs = [struct.unpack_from("<III", hdr, desc_off + i * 12)
             for i in range(4)]  # partitions, extents, groups, bdevs
    tables_base = hdr_off + header_size

    def table(idx):
        o, num, esz = descs[idx]
        if num and esz == 0:
            raise InputError(f"LP table {idx} entry size 0")
        data = reader.read_at(tables_base + o, num * esz)
        return [data[i * esz:(i + 1) * esz] for i in range(num)]

    parts = []
    seen = set()
    for e in table(0):
        if len(e) < 52:
            raise InputError("LP partition entry short")
        name = e[:36].split(b"\0")[0].decode("utf-8", "strict")
        attrs, first, num_ext, group = struct.unpack_from(
            "<IIII", e, 36)
        if name in seen:
            raise InputError(f"LP duplicate partition {name}")
        seen.add(name)
        parts.append(dict(name=name, attributes=attrs,
                          first_extent=first, num_extents=num_ext,
                          group=group))
    extents = []
    for e in table(1):
        if len(e) < 24:
            raise InputError("LP extent entry short")
        ns, tt, td, ts = struct.unpack_from("<QIQI", e, 0)
        extents.append(dict(num_sectors=ns, target_type=tt,
                            target_data=td, target_source=ts))
    for p in parts:
        if p["first_extent"] + p["num_extents"] > len(extents):
            raise InputError(f"LP {p['name']} extents out of range")
        p["size"] = sum(
            extents[p["first_extent"] + i]["num_sectors"]
            for i in range(p["num_extents"])) * SECTOR
    return dict(metadata_max_size=meta_max, metadata_slots=meta_slots,
                logical_block_size=logical, major=major, minor=minor,
                partitions=parts, extents=extents,
                group_count=descs[2][1], block_device_count=descs[3][1])


def partition_extents(meta, name, raw_size):
    """Validated (offset, length) list; linear extents only."""
    part = next((p for p in meta["partitions"] if p["name"] == name),
                None)
    if part is None:
        raise InputError(f"LP partition {name} missing")
    out = []
    for i in range(part["num_extents"]):
        e = meta["extents"][part["first_extent"] + i]
        if e["target_type"] != 0:
            raise InputError(f"{name}: non-linear extent type "
                             f"{e['target_type']}")
        off = e["target_data"] * SECTOR
        length = e["num_sectors"] * SECTOR
        if off + length > raw_size:
            raise InputError(f"{name}: extent overruns super raw size")
        out.append((off, length))
    return part, out


# ---------------------------------------------------------------- verify
def tree_levels(data_blocks):
    """Hash-block counts per level, leaf level first, top = 1."""
    if data_blocks <= 0:
        raise InputError("data_blocks must be positive")
    levels = []
    n = data_blocks
    while True:
        n = -(-n // PER_BLOCK)
        levels.append(n)
        if n == 1:
            return levels


def descriptor_errors(desc, lp_size):
    """Arithmetic/shape checks; any error is a FAIL, not a crash."""
    errs = []
    if desc["dm_verity_version"] != 1:
        errs.append(f"dm_verity_version={desc['dm_verity_version']}")
    if desc["hash_algorithm"] != "sha256":
        errs.append(f"hash_algorithm={desc['hash_algorithm']}")
    if desc["data_block_size"] != BLOCK or \
            desc["hash_block_size"] != BLOCK:
        errs.append(f"block sizes {desc['data_block_size']}/"
                    f"{desc['hash_block_size']}")
    if desc["fec_num_roots"] != 2:
        errs.append(f"fec_num_roots={desc['fec_num_roots']}")
    if desc["flags"] != 0:
        errs.append(f"descriptor flags={desc['flags']}")
    if len(desc["root_digest"]) != DIGEST:
        errs.append(f"root_digest len {len(desc['root_digest'])}")
    if desc["image_size"] <= 0 or desc["image_size"] % BLOCK:
        errs.append(f"image_size {desc['image_size']} not block "
                    f"multiple")
        return errs
    if desc["tree_offset"] != desc["image_size"]:
        errs.append(f"tree_offset {desc['tree_offset']} != image_size")
    levels = tree_levels(desc["image_size"] // BLOCK)
    want_tree = sum(levels) * BLOCK
    if desc["tree_size"] != want_tree:
        errs.append(f"tree_size {desc['tree_size']} != computed "
                    f"{want_tree} (levels {levels})")
    if desc["fec_offset"] != desc["image_size"] + desc["tree_size"]:
        errs.append(f"fec_offset {desc['fec_offset']} != image+tree")
    tail_start = desc["fec_offset"] + desc["fec_size"]
    if tail_start + 64 > lp_size:
        errs.append(f"image+tree+fec+footer {tail_start + 64} > "
                    f"lp_size {lp_size}")
    return errs


def rebuild_tree(reader, desc):
    """Return (root_digest, levels_leaf_first as bytearray blocks).

    Streams the data region; peak extra memory is the rebuilt tree
    plus one read chunk (product: ~40 MB tree, CJ sec.2 budget).
    """
    salt = desc["salt"]
    data_blocks = desc["image_size"] // BLOCK
    levels = []
    # Leaf level: digest of each data block packed into hash blocks.
    leaf_blocks = -(-data_blocks // PER_BLOCK)
    level = bytearray(leaf_blocks * BLOCK)
    done_blocks = 0
    chunk_blocks = 1024  # 4 MiB read chunk
    while done_blocks < data_blocks:
        take = min(chunk_blocks, data_blocks - done_blocks)
        data = reader.read_at(done_blocks * BLOCK, take * BLOCK)
        for i in range(take):
            blk = data[i * BLOCK:(i + 1) * BLOCK]
            digest = hashlib.sha256(salt + blk).digest()
            pos = (done_blocks + i) * DIGEST
            level[pos:pos + DIGEST] = digest
        done_blocks += take
    levels.append(level)
    while len(level) > BLOCK:
        parent_blocks = -(-(len(level) // BLOCK) // PER_BLOCK)
        parent = bytearray(parent_blocks * BLOCK)
        for i in range(len(level) // BLOCK):
            digest = hashlib.sha256(
                salt + bytes(level[i * BLOCK:(i + 1) * BLOCK])
            ).digest()
            parent[i * DIGEST:i * DIGEST + DIGEST] = digest
        levels.append(parent)
        level = parent
    root = hashlib.sha256(salt + bytes(level)).digest()
    return root, levels


def compare_stored_tree(reader, desc, levels):
    """Byte-compare rebuilt tree (top first) vs stored region."""
    level_blocks = [len(lv) // BLOCK for lv in levels]
    stored_order = list(reversed(range(len(levels))))  # top first
    # Cumulative stored offset of each level (leaf-first index key).
    level_stored_off = {}
    acc = 0
    for li in stored_order:
        level_stored_off[li] = acc
        acc += len(levels[li])
    first = None
    deepest = None
    compared = 0
    for li in stored_order:
        want = levels[li]
        base = desc["tree_offset"] + level_stored_off[li]
        done = 0
        while done < len(want):
            take = min(1 << 20, len(want) - done)
            got = reader.read_at(base + done, take)
            seg = bytes(want[done:done + take])
            if got != seg:
                diff = next(i for i in range(take)
                            if got[i] != seg[i])
                stored_pos = level_stored_off[li] + done + diff
                hit = dict(
                    level_from_leaf=li,
                    level_from_top=len(levels) - 1 - li,
                    block_in_level=(done + diff) // BLOCK,
                    byte_in_block=(done + diff) % BLOCK,
                    stored_tree_offset=stored_pos,
                    partition_offset=desc["tree_offset"] + stored_pos)
                if first is None:
                    first = hit
                if deepest is None or \
                        li < deepest["level_from_leaf"]:
                    deepest = hit
            done += take
            compared += take
    return dict(compared_bytes=compared,
                level_blocks_leaf_first=level_blocks,
                storage_order="top-level-first",
                match=first is None, first_mismatch=first,
                deepest_mismatch=deepest)


NONZERO_RE = re.compile(rb"[^\x00]+")


def scan_tail(reader, start, lp_size, cap=4096):
    """Non-zero intervals + hash of [start, lp_size); offsets only."""
    h = hashlib.sha256()
    intervals = []
    total_intervals = 0
    open_start = None
    open_end = None
    done = 0
    length = lp_size - start
    while done < length:
        take = min(1 << 20, length - done)
        data = reader.read_at(start + done, take)
        h.update(data)
        for m in NONZERO_RE.finditer(data):
            s, e = start + done + m.start(), start + done + m.end()
            if open_start is not None and s == open_end:
                open_end = e
                continue
            if open_start is not None:
                total_intervals += 1
                if len(intervals) < cap:
                    intervals.append([open_start, open_end])
            open_start, open_end = s, e
        done += take
    if open_start is not None:
        total_intervals += 1
        if len(intervals) < cap:
            intervals.append([open_start, open_end])
    return dict(start=start, size=length, sha256=h.hexdigest(),
                nonzero_intervals=intervals,
                nonzero_interval_count=total_intervals,
                intervals_truncated=total_intervals > len(intervals))


def verify_partition(reader, desc, lp_size, name):
    """Full CJ sec.4 check for one logical partition. Never raises
    for verification mismatches; InputError from reads is converted
    to a FAIL record so one bad partition cannot mask the rest."""
    t0 = time.monotonic()
    rec = dict(partition=name, descriptor_source=desc["source"],
               lp_size=lp_size, image_size=desc["image_size"],
               tree_size=desc["tree_size"], fec_size=desc["fec_size"],
               data_blocks=desc["image_size"] // BLOCK
               if desc["image_size"] % BLOCK == 0 else None,
               salt_sha256=hashlib.sha256(desc["salt"]).hexdigest(),
               salt_prefix=desc["salt"].hex()[:8],
               descriptor_root=desc["root_digest"].hex(),
               fec_verified=False,
               errors=[], verdict="FAIL")
    try:
        errs = descriptor_errors(desc, lp_size)
        rec["errors"].extend(errs)
        if lp_size > reader.size:
            rec["errors"].append(
                f"lp_size {lp_size} > reader size {reader.size}")
            return rec
        if errs:
            return rec
        rec["level_blocks_leaf_first"] = tree_levels(
            desc["image_size"] // BLOCK)
        root, levels = rebuild_tree(reader, desc)
        rec["computed_root"] = root.hex()
        rec["root_match"] = root == desc["root_digest"]
        if not rec["root_match"]:
            rec["errors"].append("root_digest mismatch")
        tree = compare_stored_tree(reader, desc, levels)
        rec["stored_tree"] = tree
        if not tree["match"]:
            rec["errors"].append("stored tree mismatch")
        # FEC: register hash only; RS re-verification is out of
        # scope and a PASS must not claim FEC validity (CJ sec.4.4).
        rec["fec_sha256"] = sha256_stream(
            reader, desc["fec_offset"], desc["fec_size"]) \
            if desc["fec_size"] else None
        tail_start = desc["fec_offset"] + desc["fec_size"]
        rec["tail"] = scan_tail(reader, tail_start, lp_size)
        footer, ferr = parse_footer(reader, lp_size)
        rec["footer"] = footer
        if ferr:
            rec["errors"].append(f"footer: {ferr}")
        else:
            if footer["original_image_size"] != desc["image_size"]:
                rec["errors"].append(
                    "footer original_image_size "
                    f"{footer['original_image_size']} != image_size")
            vo, vs = footer["vbmeta_offset"], footer["vbmeta_size"]
            if vo < tail_start or vo + vs > lp_size - 64:
                rec["errors"].append(
                    f"embedded vbmeta [{vo},{vo+vs}) outside tail")
            else:
                emb = parse_vbmeta(reader.read_at(vo, vs),
                                   f"{name}-embedded")
                rec["embedded"] = dict(
                    algorithm_type=emb["algorithm_type"],
                    flags=emb["flags"], vbmeta_offset=vo,
                    vbmeta_size=vs)
                copy = emb["hashtree"].get(
                    name.rsplit("_a", 1)[0]
                    if name.endswith("_a") else name)
                if copy is None:
                    # Descriptor names carry no slot suffix; try the
                    # descriptor's own partition name verbatim.
                    copy = emb["hashtree"].get(desc["partition"])
                if copy is None:
                    rec["errors"].append(
                        "embedded vbmeta has no hashtree descriptor "
                        f"for {desc['partition']}")
                else:
                    for key in ("image_size", "tree_offset",
                                "tree_size", "fec_offset", "fec_size",
                                "data_block_size", "hash_block_size",
                                "fec_num_roots", "flags",
                                "dm_verity_version"):
                        if copy[key] != desc[key]:
                            rec["errors"].append(
                                f"embedded copy {key} {copy[key]} "
                                f"!= signed {desc[key]}")
                    if copy["salt"] != desc["salt"]:
                        rec["errors"].append("embedded copy salt "
                                              "mismatch")
                    if copy["root_digest"] != desc["root_digest"]:
                        rec["errors"].append("embedded copy root "
                                              "mismatch")
                    rec["embedded"]["descriptor_copy_match"] = \
                        not any("embedded" in e
                                for e in rec["errors"])
        if not rec["errors"] and rec.get("root_match") and \
                rec["stored_tree"]["match"]:
            rec["verdict"] = "PASS"
    except InputError as exc:
        rec["errors"].append(f"input: {exc}")
    except Exception as exc:  # fail closed, keep the record
        rec["errors"].append(f"error: {type(exc).__name__}: {exc}")
    rec["elapsed_s"] = round(time.monotonic() - t0, 3)
    return rec


def expected_errors(name, desc, lp_size, source):
    """CJ sec.1 table + BK prefix cross-check (second check only)."""
    exp = EXPECTED[name]
    errs = []
    if source != exp["source"]:
        errs.append(f"{name}: descriptor in {source}, expected "
                    f"{exp['source']}")
    for key in ("image_size", "tree_size", "fec_size"):
        if desc[key] != exp[key]:
            errs.append(f"{name}: {key} {desc[key]} != table "
                        f"{exp[key]}")
    if lp_size != exp["lp_size"]:
        errs.append(f"{name}: lp_size {lp_size} != table "
                    f"{exp['lp_size']}")
    if desc["salt"].hex()[:8] != exp["salt_prefix"]:
        errs.append(f"{name}: salt prefix mismatch vs BK table")
    if desc["root_digest"].hex()[:8] != exp["root_prefix"]:
        errs.append(f"{name}: root prefix mismatch vs BK table")
    return errs


def write_checkpoint(path, report):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=1, sort_keys=True)
        f.write("\n")
    os.replace(tmp, path)


def run_real(super_path, vbmeta_path, vbmeta_system_path,
             regression_dir=None, lp_metadata_json=None,
             partitions=None, json_out=None, expect_table=True,
             expect_raw_size=EXPECT_RAW_SIZE,
             expect_sparse_size=EXPECT_SPARSE_SIZE,
             hash_super=True, allow_no_regression=False):
    """CJ sec.3-5 execution. Returns (report, exit_code)."""
    report = dict(tool=TOOL, version=VERSION,
                  mode="super-hashtree", errors=[], warnings=[],
                  regression=[], partitions=[],
                  fec_verified=False, signature_verified=False,
                  verdict="FAIL")
    requested = list(partitions) if partitions else list(SIX_ORDER)
    unknown = [p for p in requested if p not in SIX_ORDER]
    if unknown:
        raise InputError(f"unknown partitions {unknown}; choose "
                         f"from {SIX_ORDER}")
    # Preserve CJ order regardless of CLI order.
    requested = [p for p in SIX_ORDER if p in requested]

    with open(vbmeta_path, "rb") as f:
        vb = parse_vbmeta(f.read(), "vbmeta")
    with open(vbmeta_system_path, "rb") as f:
        vbs = parse_vbmeta(f.read(), "vbmeta_system")
    descriptors = {}
    for parsed in (vb, vbs):
        report.setdefault("vbmeta_structures", []).append(dict(
            source=parsed["source"],
            algorithm_type=parsed["algorithm_type"],
            flags=parsed["flags"],
            rollback_index=parsed["rollback_index"],
            hashtree_partitions=sorted(parsed["hashtree"])))
        if parsed["flags"] != 0:
            report["errors"].append(
                f"{parsed['source']}: header flags "
                f"{parsed['flags']} != 0 (BK recorded 0)")
        for name, desc in parsed["hashtree"].items():
            if name in descriptors:
                report["errors"].append(
                    f"hashtree descriptor {name} in both vbmeta "
                    f"structures")
            descriptors[name] = desc
    for name in SIX_ORDER + REGRESSION:
        if name not in descriptors:
            report["errors"].append(f"descriptor missing: {name}")

    sparse = SparseReader(super_path)
    try:
        report["super"] = dict(
            path=super_path, sparse_size=sparse.file_size,
            sparse_block_size=sparse.blk, raw_size=sparse.size,
            chunk_count=len(sparse.chunks),
            sparse_sha256=sha256_file(super_path)
            if hash_super else None)
        if not hash_super:
            report["warnings"].append(
                "super sparse SHA256 not computed (--no-hash-super); "
                "checkpoint resume premise (CJ sec.2) unproven")
        if sparse.blk != BLOCK:
            report["errors"].append(
                f"sparse block size {sparse.blk} != 4096")
        if expect_raw_size and sparse.size != expect_raw_size:
            report["errors"].append(
                f"sparse raw size {sparse.size} != expected "
                f"{expect_raw_size}")
        if expect_sparse_size and \
                sparse.file_size != expect_sparse_size:
            report["errors"].append(
                f"sparse file size {sparse.file_size} != expected "
                f"{expect_sparse_size} (CJ sec.3.2); stop and "
                f"investigate before re-verification")
        meta = parse_lp(sparse)
        report["lp"] = dict(
            major=meta["major"], minor=meta["minor"],
            logical_block_size=meta["logical_block_size"],
            metadata_slots=meta["metadata_slots"],
            partitions=[dict(name=p["name"], size=p["size"],
                             num_extents=p["num_extents"])
                        for p in meta["partitions"]])
        if meta["logical_block_size"] != BLOCK:
            report["errors"].append("LP logical block size != 4096")
        lp_by_name = {p["name"]: p for p in meta["partitions"]}
        if lp_metadata_json:
            with open(lp_metadata_json, encoding="utf-8") as f:
                ref = json.load(f)
            for rp in ref.get("partitions", []):
                cur = lp_by_name.get(rp["name"])
                if cur is None or cur["size"] != rp["size"] or \
                        cur["num_extents"] != rp["num_extents"]:
                    report["errors"].append(
                        f"LP {rp['name']} differs from "
                        f"{lp_metadata_json}")
        # A-slot single extent, B-slot empty, for the eight names.
        for name in SIX_ORDER + REGRESSION:
            a = lp_by_name.get(name + "_a")
            b = lp_by_name.get(name + "_b")
            if a is None:
                report["errors"].append(f"LP {name}_a missing")
                continue
            if expect_table and a["num_extents"] != 1:
                report["errors"].append(
                    f"LP {name}_a num_extents {a['num_extents']} "
                    f"!= 1")
            if expect_table and b is not None and b["size"] != 0:
                report["errors"].append(
                    f"LP {name}_b size {b['size']} != 0")
            if name in descriptors and expect_table:
                report["errors"].extend(expected_errors(
                    name, descriptors[name], a["size"],
                    descriptors[name]["source"]))
        if report["errors"]:
            report["verdict"] = "FAIL"
            if json_out:
                write_checkpoint(json_out, report)
            return report, 1

        # Regression vectors before the six (CJ sec.4).
        if regression_dir:
            for name in REGRESSION:
                path = os.path.join(regression_dir, name + "_a.img")
                if not os.path.isfile(path):
                    report["errors"].append(
                        f"regression image missing: {path}")
                    continue
                reader = FileReader(path)
                try:
                    rec = verify_partition(
                        reader, descriptors[name], reader.size, name)
                finally:
                    reader.close()
                rec["image_path"] = path
                report["regression"].append(rec)
            if any(r["verdict"] != "PASS"
                   for r in report["regression"]) or \
                    len(report["regression"]) != len(REGRESSION):
                report["errors"].append(
                    "regression vector failed; six super partitions "
                    "not attempted (CJ sec.4)")
                if json_out:
                    write_checkpoint(json_out, report)
                return report, 1
        elif not allow_no_regression:
            report["verdict"] = "INCOMPLETE"
            report["errors"].append(
                "no --regression-dir: dlkm regression vectors are "
                "mandatory before the six (CJ sec.4)")
            if json_out:
                write_checkpoint(json_out, report)
            return report, 1
        else:
            report["warnings"].append(
                "regression vectors skipped by explicit flag; "
                "verdict cannot be full PASS_STATIC_ONLY")

        for name in requested:
            part, extents = partition_extents(
                meta, name + "_a", sparse.size)
            reader = PartitionReader(sparse, extents)
            rec = verify_partition(reader, descriptors[name],
                                   part["size"], name)
            rec["extents"] = [list(e) for e in extents]
            report["partitions"].append(rec)
            if json_out:
                write_checkpoint(json_out, report)
    finally:
        sparse.close()

    all_pass = len(report["partitions"]) == len(requested) and \
        all(r["verdict"] == "PASS" for r in report["partitions"])
    regression_pass = len(report["regression"]) == len(REGRESSION) \
        and all(r["verdict"] == "PASS" for r in report["regression"])
    if all_pass and regression_pass and requested == SIX_ORDER:
        report["verdict"] = "PASS_STATIC_ONLY"
        report["g_d5_hashtree"] = "8/8 (sample-internal only)"
        code = 0
    elif all_pass and regression_pass:
        report["verdict"] = "PASS_STATIC_ONLY_SUBSET"
        report["g_d5_hashtree"] = "not closed: subset run"
        code = 0
    elif all_pass and allow_no_regression:
        report["verdict"] = "INCOMPLETE_NO_REGRESSION"
        code = 1
    else:
        report["verdict"] = "FAIL"
        code = 1
    if json_out:
        write_checkpoint(json_out, report)
    return report, code


# ---------------------------------------------------------------- synthetic
def synth_block(i):
    return struct.pack("<Q", i) * (BLOCK // 8)


def synth_descriptor(name, data_blocks, salt, root, fec_size,
                     source="vbmeta"):
    image_size = data_blocks * BLOCK
    tree_size = sum(tree_levels(data_blocks)) * BLOCK
    return dict(partition=name, source=source, dm_verity_version=1,
                image_size=image_size, tree_offset=image_size,
                tree_size=tree_size, data_block_size=BLOCK,
                hash_block_size=BLOCK, fec_num_roots=2,
                fec_offset=image_size + tree_size, fec_size=fec_size,
                hash_algorithm="sha256", flags=0, salt=salt,
                root_digest=root)


def build_tree_bytes(data_blocks, salt, block_fn=synth_block):
    """Independent-ish construction for fixtures: same dm-verity
    rules, written from the spec side (levels packed bottom-up,
    stored top-first)."""
    digests = [hashlib.sha256(salt + block_fn(i)).digest()
               for i in range(data_blocks)]
    levels = []
    while True:
        blocks = []
        for i in range(0, len(digests), PER_BLOCK):
            chunk = b"".join(digests[i:i + PER_BLOCK])
            blocks.append(chunk + b"\0" * (BLOCK - len(chunk)))
        levels.append(blocks)
        if len(blocks) == 1:
            break
        digests = [hashlib.sha256(salt + b).digest() for b in blocks]
    root = hashlib.sha256(salt + levels[-1][0]).digest()
    stored = b"".join(b for level in reversed(levels) for b in level)
    return root, stored


def build_vbmeta_bytes(descriptors, extra_descriptors=b"",
                       algorithm=0):
    """Minimal AVB image: 256 B header + aux(descriptors)."""
    desc = bytearray(extra_descriptors)
    for d in descriptors:
        name = d["partition"].encode()
        fixed = struct.pack(
            ">IQQQIIIQQ", d["dm_verity_version"], d["image_size"],
            d["tree_offset"], d["tree_size"], d["data_block_size"],
            d["hash_block_size"], d["fec_num_roots"], d["fec_offset"],
            d["fec_size"])
        fixed += d["hash_algorithm"].encode().ljust(32, b"\0")
        fixed += struct.pack(">IIII", len(name), len(d["salt"]),
                             len(d["root_digest"]), d["flags"])
        fixed += b"\0" * 60
        assert len(fixed) == HASHTREE_FIXED
        body = fixed + name + d["salt"] + d["root_digest"]
        body += b"\0" * (-len(body) % 8)
        desc += struct.pack(">QQ", TAG_HASHTREE, len(body)) + body
    aux = bytes(desc)
    hdr = bytearray(256)
    struct.pack_into(">4sIIQQI", hdr, 0, b"AVB0", 1, 0, 0, len(aux),
                     algorithm)
    # descriptors offset/size at field index 4 (byte 32+64=96)
    struct.pack_into(">QQ", hdr, 96, 0, len(aux))
    return bytes(hdr) + aux


def build_partition_bytes(name, data_blocks, salt, fec_size=BLOCK,
                          tail_pad=8192, source="vbmeta"):
    root, stored = build_tree_bytes(data_blocks, salt)
    desc = synth_descriptor(name, data_blocks, salt, root, fec_size,
                            source)
    data = b"".join(synth_block(i) for i in range(data_blocks))
    fec = bytes([0xA5]) * fec_size
    embedded = build_vbmeta_bytes([desc], algorithm=0)
    tail_len = max(tail_pad, len(embedded) + 64)
    tail_len += -tail_len % BLOCK
    tail = bytearray(tail_len)
    tail[:len(embedded)] = embedded
    footer = bytearray(64)
    struct.pack_into(">4sIIQQQ", footer, 0, b"AVBf", 1, 0,
                     desc["image_size"],
                     desc["fec_offset"] + fec_size, len(embedded))
    tail[-64:] = footer
    return data + stored + fec + bytes(tail), desc


class GeneratedPartitionReader:
    """Data region generated per block; suffix (tree/fec/tail) held.

    Lets the 128^2+1 boundary case run without materialising 64 MiB
    of data on a memory-tight host."""

    def __init__(self, data_blocks, suffix):
        self.data_size = data_blocks * BLOCK
        self.suffix = suffix
        self.size = self.data_size + len(suffix)

    def read_at(self, off, length):
        if off < 0 or off + length > self.size:
            raise InputError("generated read outside")
        out = bytearray()
        while length > 0:
            if off < self.data_size:
                blk = off // BLOCK
                within = off % BLOCK
                take = min(length, BLOCK - within,
                           self.data_size - off)
                out += synth_block(blk)[within:within + take]
            else:
                take = min(length, self.size - off)
                out += self.suffix[off - self.data_size:
                                   off - self.data_size + take]
            off += take
            length -= take
        return bytes(out)


def build_sparse_bytes(chunks, blk=BLOCK):
    """chunks: (type, num_blocks, payload_or_fill4_or_None)."""
    total_blks = sum(n for _t, n, _p in chunks)
    out = bytearray(struct.pack("<IHHHHIIII", SPARSE_MAGIC, 1, 0, 28,
                                12, blk, total_blks, len(chunks), 0))
    for ctype, num, payload in chunks:
        if ctype == CHUNK_RAW:
            assert len(payload) == num * blk
            body = payload
        elif ctype == CHUNK_FILL:
            body = payload
        elif ctype == CHUNK_DONT_CARE:
            body = b""
        elif ctype == CHUNK_CRC:
            body = payload
            num = 0
        else:
            raise ValueError(ctype)
        out += struct.pack("<HHII", ctype, 0, num, 12 + len(body))
        out += body
    return bytes(out)


def build_super_sparse(partitions):
    """Synthetic sparse super with LP metadata.

    partitions: list of (lp_name, bytes). Each gets one linear extent
    starting at 1 MiB, 4096-aligned. A DONT_CARE chunk covers the
    metadata/head gap after the first raw block region is kept RAW
    (metadata must be readable), plus a FILL chunk tail to exercise
    chunk types in the same image.
    """
    head_size = 1 << 20
    offsets = []
    acc = head_size
    for _name, blob in partitions:
        offsets.append(acc)
        acc += len(blob) + (-len(blob) % BLOCK)
    raw_size = acc + BLOCK  # one FILL block at the end
    raw = bytearray(raw_size)
    # LP geometry at 4096
    struct.pack_into("<II32sIII", raw, 4096, LP_GEOMETRY_MAGIC, 52,
                     b"\0" * 32, 65536, 3, BLOCK)
    # Partition + extent tables right after the 128 B header.
    hdr_off = 12288
    header_size = 128
    part_entries = bytearray()
    extent_entries = bytearray()
    for i, ((name, blob), off) in enumerate(zip(partitions, offsets)):
        entry = bytearray(52)
        entry[:len(name)] = name.encode()
        struct.pack_into("<IIII", entry, 36, 1, i, 1, 1)
        part_entries += entry
        extent_entries += struct.pack(
            "<QIQI", (len(blob) + (-len(blob) % BLOCK)) // SECTOR,
            0, off // SECTOR, 0)
    tables_base = hdr_off + header_size
    struct.pack_into("<IHHI", raw, hdr_off, LP_HEADER_MAGIC, 10, 2,
                     header_size)
    desc_off = hdr_off + struct.calcsize("<IHHI32sI32s")
    struct.pack_into("<III", raw, desc_off, 0, len(partitions), 52)
    struct.pack_into("<III", raw, desc_off + 12, len(part_entries),
                     len(partitions), 24)
    struct.pack_into("<III", raw, desc_off + 24,
                     len(part_entries) + len(extent_entries), 0, 0)
    struct.pack_into("<III", raw, desc_off + 36,
                     len(part_entries) + len(extent_entries), 0, 0)
    raw[tables_base:tables_base + len(part_entries)] = part_entries
    raw[tables_base + len(part_entries):
        tables_base + len(part_entries) + len(extent_entries)] = \
        extent_entries
    for (_name, blob), off in zip(partitions, offsets):
        raw[off:off + len(blob)] = blob
    # Sparse form: RAW head+partitions, FILL last block, CRC chunk.
    body = bytes(raw[:acc])
    fill_word = struct.pack("<I", 0x11223344)
    # Make the raw tail block equal the fill pattern so expanded
    # bytes are well-defined (nothing reads it, shape check only).
    sparse = build_sparse_bytes([
        (CHUNK_RAW, acc // BLOCK, body),
        (CHUNK_FILL, 1, fill_word),
        (CHUNK_CRC, 0, b"\0\0\0\0"),
    ])
    return sparse, offsets, raw_size


def self_test():
    cases = []

    def case(name, ok, detail=""):
        cases.append(dict(name=name, ok=bool(ok), detail=detail))

    salt = bytes(range(32))

    # 1. CJ sec.1 arithmetic: levels/tree sizes for all eight.
    want_levels = {
        "mi_ext": [96, 1], "system_ext": [1320, 11, 1],
        "system": [1707, 14, 1], "odm": [3034, 24, 1],
        "vendor": [3296, 26, 1], "product": [9578, 75, 1],
        "vendor_dlkm": [89, 1], "system_dlkm": [29, 1]}
    ok = True
    for name, exp in EXPECTED.items():
        levels = tree_levels(exp["image_size"] // BLOCK)
        ok &= levels == want_levels[name]
        ok &= sum(levels) * BLOCK == exp["tree_size"]
        ok &= exp["image_size"] + exp["tree_size"] + \
            exp["fec_size"] < exp["lp_size"]
    case("cj-table-arithmetic-8", ok)

    # 2. Level boundaries 1/127/128/129 data blocks, materialised.
    for n in (1, 127, 128, 129):
        blob, desc = build_partition_bytes("mi_ext", n, salt)
        rec = verify_partition(BytesReader(blob), desc, len(blob),
                               "mi_ext")
        case(f"boundary-{n}-pass",
             rec["verdict"] == "PASS" and rec["root_match"] and
             rec["stored_tree"]["match"] and
             rec["fec_verified"] is False,
             str(rec["errors"]))

    # 3. 128^2+1 boundary via generated reader (3 tree levels).
    n = PER_BLOCK * PER_BLOCK + 1
    root, stored = build_tree_bytes(n, salt)
    desc = synth_descriptor("mi_ext", n, salt, root, BLOCK)
    embedded = build_vbmeta_bytes([desc])
    tail = bytearray(8192)
    tail[:len(embedded)] = embedded
    footer = bytearray(64)
    struct.pack_into(">4sIIQQQ", footer, 0, b"AVBf", 1, 0,
                     desc["image_size"], desc["fec_offset"] + BLOCK,
                     len(embedded))
    tail[-64:] = footer
    suffix = stored + b"\xa5" * BLOCK + bytes(tail)
    rec = verify_partition(GeneratedPartitionReader(n, suffix),
                           desc, n * BLOCK + len(suffix), "mi_ext")
    case("boundary-16385-pass",
         rec["verdict"] == "PASS" and
         rec["level_blocks_leaf_first"] == [129, 2, 1],
         str(rec["errors"]))

    # 4. Negative: one data byte tampered -> root + tree FAIL.
    blob, desc = build_partition_bytes("mi_ext", 200, salt)
    bad = bytearray(blob)
    bad[12345] ^= 0xFF
    rec = verify_partition(BytesReader(bytes(bad)), desc, len(bad),
                           "mi_ext")
    case("tamper-data-fails",
         rec["verdict"] == "FAIL" and not rec["root_match"] and
         not rec["stored_tree"]["match"] and
         rec["stored_tree"]["first_mismatch"]["level_from_top"] == 0
         and rec["stored_tree"]["deepest_mismatch"]
         ["level_from_leaf"] == 0)

    # 5. Negative: stored-tree byte tampered -> root ok, tree FAIL,
    #    mismatch located in the top level (stored first).
    bad = bytearray(blob)
    bad[desc["tree_offset"] + 7] ^= 0x01
    rec = verify_partition(BytesReader(bytes(bad)), desc, len(bad),
                           "mi_ext")
    fm = rec["stored_tree"]["first_mismatch"]
    case("tamper-stored-tree-fails-root-ok",
         rec["verdict"] == "FAIL" and rec["root_match"] and
         not rec["stored_tree"]["match"] and
         fm["level_from_top"] == 0 and fm["byte_in_block"] == 7)

    # 6. Negative: wrong salt in descriptor.
    wrong = dict(desc, salt=bytes([9]) * 32)
    rec = verify_partition(BytesReader(blob), wrong, len(blob),
                           "mi_ext")
    case("wrong-salt-fails",
         rec["verdict"] == "FAIL" and not rec["root_match"])

    # 7. Negative: truncated partition reader.
    rec = verify_partition(BytesReader(blob[:len(blob) // 2]), desc,
                           len(blob), "mi_ext")
    case("truncated-fails", rec["verdict"] == "FAIL" and
         bool(rec["errors"]))

    # 8. Negative: footer magic destroyed; root/tree still pass.
    bad = bytearray(blob)
    bad[-64] ^= 0xFF
    rec = verify_partition(BytesReader(bytes(bad)), desc, len(bad),
                           "mi_ext")
    case("bad-footer-fails-separately",
         rec["verdict"] == "FAIL" and rec["root_match"] and
         rec["stored_tree"]["match"] and
         any("footer" in e for e in rec["errors"]))

    # 9. Negative: embedded descriptor copy root disagrees.
    blob2, desc2 = build_partition_bytes("mi_ext", 10, salt)
    emb_off = desc2["fec_offset"] + desc2["fec_size"]
    bad = bytearray(blob2)
    # Flip a byte inside the embedded copy's root digest: locate the
    # descriptor body (header 256 + desc hdr 16 + fixed 164 + name).
    root_pos = emb_off + 256 + 16 + HASHTREE_FIXED + \
        len("mi_ext") + len(salt)
    bad[root_pos] ^= 0x01
    rec = verify_partition(BytesReader(bytes(bad)), desc2, len(bad),
                           "mi_ext")
    case("embedded-copy-mismatch-fails",
         rec["verdict"] == "FAIL" and rec["root_match"] and
         any("embedded copy root" in e for e in rec["errors"]),
         str(rec["errors"]))

    # 10. Descriptor arithmetic: tree_size lying -> FAIL pre-hash.
    lying = dict(desc, tree_size=desc["tree_size"] + BLOCK)
    rec = verify_partition(BytesReader(blob), lying, len(blob),
                           "mi_ext")
    case("descriptor-arithmetic-fails",
         rec["verdict"] == "FAIL" and
         any("tree_size" in e for e in rec["errors"]))

    # 11. FEC tamper: verdict unchanged, hash changes, never
    #     claimed verified (CJ sec.4.4 limitation is explicit).
    good = verify_partition(BytesReader(blob), desc, len(blob),
                            "mi_ext")
    bad = bytearray(blob)
    bad[desc["fec_offset"]] ^= 0xFF
    rec = verify_partition(BytesReader(bytes(bad)), desc, len(bad),
                           "mi_ext")
    case("fec-hash-only-not-verified",
         rec["verdict"] == "PASS" and rec["fec_verified"] is False
         and rec["fec_sha256"] != good["fec_sha256"])

    # 12. Tail non-zero intervals registered, content not exported.
    case("tail-intervals",
         good["tail"]["nonzero_interval_count"] >= 2 and
         good["tail"]["start"] ==
         desc["fec_offset"] + desc["fec_size"] and
         all(s < e for s, e in good["tail"]["nonzero_intervals"]))

    # 13. Sparse RAW/FILL/DONT_CARE/CRC expansion + cross-boundary.
    with tempfile.TemporaryDirectory() as td:
        raw_blk = synth_block(7)
        sparse = build_sparse_bytes([
            (CHUNK_RAW, 1, raw_blk),
            (CHUNK_FILL, 2, struct.pack("<I", 0xAABBCCDD)),
            (CHUNK_DONT_CARE, 1, None),
            (CHUNK_CRC, 0, b"\1\2\3\4"),
            (CHUNK_RAW, 1, synth_block(8)),
        ])
        path = os.path.join(td, "s.img")
        with open(path, "wb") as f:
            f.write(sparse)
        reader = SparseReader(path)
        try:
            ok = reader.size == 5 * BLOCK
            ok &= reader.read_at(0, BLOCK) == raw_blk
            fill = reader.read_at(BLOCK + 2, 8)
            ok &= fill == (struct.pack("<I", 0xAABBCCDD) * 3)[2:10]
            ok &= reader.read_at(3 * BLOCK, BLOCK) == b"\0" * BLOCK
            cross = reader.read_at(BLOCK - 4, 8)
            ok &= cross[:4] == raw_blk[-4:]
            ok &= reader.read_at(4 * BLOCK, BLOCK) == synth_block(8)
        finally:
            reader.close()
        case("sparse-chunk-expansion", ok)
        # Bad magic is an input error, not a verdict.
        with open(path, "wb") as f:
            f.write(b"\0" * 64)
        try:
            SparseReader(path)
            case("sparse-bad-magic-input-error", False)
        except InputError:
            case("sparse-bad-magic-input-error", True)

    # 14. AVB descriptor walk with property/hash/chain neighbours.
    def other_desc(tag, body):
        body = body + b"\0" * (-len(body) % 8)
        return struct.pack(">QQ", tag, len(body)) + body
    extra = other_desc(TAG_PROPERTY, b"\x00" * 20)
    extra += other_desc(TAG_CHAIN, b"\x00" * 76 + b"boot" +
                        b"\x00" * 16)
    extra += other_desc(TAG_HASH, b"\x00" * 116 + b"boot" +
                        b"\x00" * 64)
    _b, d1 = build_partition_bytes("mi_ext", 5, salt)
    parsed = parse_vbmeta(
        build_vbmeta_bytes([d1], extra_descriptors=extra,
                           algorithm=2), "vbmeta")
    case("avb-descriptor-walk",
         parsed["hashtree"]["mi_ext"]["root_digest"] ==
         d1["root_digest"] and
         parsed["other_descriptor_tags"] == [0, 4, 2] and
         parsed["signature_verified"] is False)
    try:
        parse_vbmeta(build_vbmeta_bytes([d1])[:300], "vbmeta")
        case("avb-truncated-input-error", False)
    except InputError:
        case("avb-truncated-input-error", True)

    # 15. Expected-table cross-check catches drift.
    errs = expected_errors("mi_ext", d1, 12345, "vbmeta_system")
    case("expected-table-drift-caught", len(errs) >= 4, str(errs))

    # 16. End-to-end synthetic run_real: sparse super + LP + both
    #     vbmeta files + dlkm regression dir, subset verdict.
    with tempfile.TemporaryDirectory() as td:
        # Full eight-partition synthetic super (six + two dlkm, A
        # slots populated, B slots empty) so run_real's LP/descriptor
        # completeness checks run unmodified.
        blobs, descs = {}, {}
        for nm, nblk in (("mi_ext", 300), ("system_ext", 3),
                         ("system", 3), ("odm", 3), ("vendor", 3),
                         ("product", 3), ("vendor_dlkm", 150),
                         ("system_dlkm", 40)):
            src = "vbmeta_system" if nm in ("system_ext", "system",
                                            "product") else "vbmeta"
            blobs[nm], descs[nm] = build_partition_bytes(
                nm, nblk, salt, source=src)
        mi_blob, vd_blob = blobs["mi_ext"], blobs["vendor_dlkm"]

        def super_bytes(mi):
            parts = [(nm + "_a", mi if nm == "mi_ext" else blobs[nm])
                     for nm in SIX_ORDER + REGRESSION]
            parts += [(nm + "_b", b"")
                      for nm in SIX_ORDER + REGRESSION]
            return build_super_sparse(parts)[0]

        super_path = os.path.join(td, "super.img")
        with open(super_path, "wb") as f:
            f.write(super_bytes(mi_blob))
        vb_path = os.path.join(td, "vbmeta.img")
        with open(vb_path, "wb") as f:
            f.write(build_vbmeta_bytes(
                [descs[nm] for nm in ("mi_ext", "odm", "vendor",
                                      "vendor_dlkm", "system_dlkm")],
                algorithm=2))
        vbs_path = os.path.join(td, "vbmeta_system.img")
        with open(vbs_path, "wb") as f:
            f.write(build_vbmeta_bytes(
                [descs[nm] for nm in ("system_ext", "system",
                                      "product")], algorithm=2))
        reg_dir = os.path.join(td, "partitions")
        os.makedirs(reg_dir)
        with open(os.path.join(reg_dir, "vendor_dlkm_a.img"),
                  "wb") as f:
            f.write(vd_blob)
        with open(os.path.join(reg_dir, "system_dlkm_a.img"),
                  "wb") as f:
            f.write(blobs["system_dlkm"])
        ckpt = os.path.join(td, "checkpoint.json")
        report, code = run_real(
            super_path, vb_path, vbs_path, regression_dir=reg_dir,
            partitions=["mi_ext"], json_out=ckpt, expect_table=False,
            expect_raw_size=0, expect_sparse_size=0,
            hash_super=True)
        ck_ok = os.path.isfile(ckpt) and \
            json.load(open(ckpt))["verdict"] == report["verdict"]
        case("e2e-synthetic-subset-pass",
             code == 0 and
             report["verdict"] == "PASS_STATIC_ONLY_SUBSET" and
             len(report["regression"]) == 2 and
             report["partitions"][0]["verdict"] == "PASS" and ck_ok,
             str(report["errors"]))

        # 17. Regression tamper aborts before the six.
        with open(os.path.join(reg_dir, "vendor_dlkm_a.img"),
                  "r+b") as f:
            f.seek(100)
            f.write(b"\xff")
        report, code = run_real(
            super_path, vb_path, vbs_path, regression_dir=reg_dir,
            partitions=["mi_ext"], expect_table=False,
            expect_raw_size=0, expect_sparse_size=0,
            hash_super=False)
        case("e2e-regression-tamper-aborts",
             code == 1 and report["partitions"] == [] and
             any("regression" in e for e in report["errors"]))

        # 18. No regression dir -> INCOMPLETE, never PASS.
        report, code = run_real(
            super_path, vb_path, vbs_path, partitions=["mi_ext"],
            expect_table=False, expect_raw_size=0,
            expect_sparse_size=0, hash_super=False)
        case("e2e-no-regression-incomplete",
             code == 1 and report["verdict"] == "INCOMPLETE")

        # 19. Tampered super partition -> FAIL record, not crash.
        bad_mi = bytearray(mi_blob)
        bad_mi[999] ^= 0x10
        with open(super_path, "wb") as f:
            f.write(super_bytes(bytes(bad_mi)))
        with open(os.path.join(reg_dir, "vendor_dlkm_a.img"),
                  "wb") as f:
            f.write(vd_blob)
        report, code = run_real(
            super_path, vb_path, vbs_path, regression_dir=reg_dir,
            partitions=["mi_ext"], expect_table=False,
            expect_raw_size=0, expect_sparse_size=0,
            hash_super=False)
        case("e2e-tampered-super-partition-fails",
             code == 1 and report["verdict"] == "FAIL" and
             len(report["partitions"]) == 1 and
             report["partitions"][0]["verdict"] == "FAIL" and
             not report["partitions"][0]["root_match"],
             str(report["errors"]))

    passed = sum(1 for c in cases if c["ok"])
    return dict(tool=TOOL, version=VERSION, mode="self-test",
                self_test=f"{passed}/{len(cases)}", cases=cases,
                verdict="PASS_STATIC_ONLY" if passed == len(cases)
                else "FAIL")


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="ONYX super hashtree re-verification "
                    "(CJ design; host-side, read-only)")
    ap.add_argument("--self-test", action="store_true",
                    help="synthetic fixtures only; no real images")
    ap.add_argument("--super-sparse")
    ap.add_argument("--vbmeta")
    ap.add_argument("--vbmeta-system")
    ap.add_argument("--regression-dir",
                    help="dir holding vendor_dlkm_a.img and "
                         "system_dlkm_a.img (mandatory for PASS)")
    ap.add_argument("--lp-metadata-json")
    ap.add_argument("--partition", action="append", dest="partitions",
                    help="subset of the six (repeatable); default "
                         "all six in CJ order")
    ap.add_argument("--json-out", help="checkpoint JSON path")
    ap.add_argument("--text", action="store_true",
                    help="human summary instead of JSON")
    ap.add_argument("--no-expect-table", action="store_true",
                    help="synthetic fixtures only: skip CJ table "
                         "and onyx size expectations")
    ap.add_argument("--no-hash-super", action="store_true",
                    help="skip sparse super SHA256 registration")
    ap.add_argument("--allow-no-regression", action="store_true",
                    help="run without dlkm regression vectors; "
                         "verdict stays INCOMPLETE-grade")
    args = ap.parse_args(argv)

    if args.self_test:
        report = self_test()
        print(json.dumps(report, indent=1, sort_keys=True))
        return 0 if report["verdict"] == "PASS_STATIC_ONLY" else 1
    if not (args.super_sparse and args.vbmeta and args.vbmeta_system):
        ap.error("--super-sparse, --vbmeta and --vbmeta-system are "
                 "required (or use --self-test)")
    try:
        report, code = run_real(
            args.super_sparse, args.vbmeta, args.vbmeta_system,
            regression_dir=args.regression_dir,
            lp_metadata_json=args.lp_metadata_json,
            partitions=args.partitions, json_out=args.json_out,
            expect_table=not args.no_expect_table,
            expect_raw_size=0 if args.no_expect_table
            else EXPECT_RAW_SIZE,
            expect_sparse_size=0 if args.no_expect_table
            else EXPECT_SPARSE_SIZE,
            hash_super=not args.no_hash_super,
            allow_no_regression=args.allow_no_regression)
    except InputError as exc:
        print(json.dumps(dict(tool=TOOL, verdict="INPUT_ERROR",
                              error=str(exc)), indent=1))
        return 2
    except OSError as exc:
        print(json.dumps(dict(tool=TOOL, verdict="INPUT_ERROR",
                              error=str(exc)), indent=1))
        return 2
    if args.text:
        for rec in report["regression"]:
            print(f"regression {rec['partition']}: {rec['verdict']}")
        for rec in report["partitions"]:
            print(f"{rec['partition']}: {rec['verdict']} "
                  f"root_match={rec.get('root_match')} "
                  f"errors={rec['errors']}")
        for err in report["errors"]:
            print(f"error: {err}")
        print(f"verdict: {report['verdict']} "
              f"(FEC unverified, signatures unverified by this "
              f"script)")
    else:
        print(json.dumps(report, indent=1, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
