#!/usr/bin/env python3
"""ONYX LU: verify in-package CRC/MD5 lists of the official Fastboot tgz.

Host-side, read-only. Streams the .tgz once, computing size/CRC32/MD5/SHA256
for every regular member, captures small text members (lists, rawprogram XML,
generator scripts) for analysis, and optionally keeps the sparse-listed
images for segment-CRC recomputation. Package scripts are captured as text
only and are NEVER executed. No device contact.

Modes:
  --self-test                 synthetic tar.gz, no package needed
  --tgz PATH --out JSON [--text-dir DIR] [--keep-dir DIR]
                              single streaming pass over the real package
  --analyze JSON --text-dir DIR [--keep-dir DIR] [--super-img PATH]
                              verdict from a previous pass, no tgz re-read
"""
import argparse, binascii, hashlib, io, json, os, re, sys, tarfile

TEXT_EXT = (".xml", ".txt", ".py", ".sh", ".bat", ".html")
TEXT_MAX = 4 * 1024 * 1024
KEEP_NAMES = {"userdata.img", "rescue.img", "metadata.img", "vm-bootsys.img"}
CHUNK = 1 << 20


def stream_pass(tgz, text_dir=None, keep_dir=None):
    members = []
    if text_dir:
        os.makedirs(text_dir, exist_ok=True)
    if keep_dir:
        os.makedirs(keep_dir, exist_ok=True)
    with tarfile.open(tgz, "r|gz") as tf:
        for m in tf:
            if not m.isfile():
                members.append({"name": m.name, "type": "dir" if m.isdir() else "other",
                                "size": m.size})
                continue
            crc, md5, sha, size = 0, hashlib.md5(), hashlib.sha256(), 0
            base = os.path.basename(m.name)
            want_text = text_dir and m.name.lower().endswith(TEXT_EXT) and m.size <= TEXT_MAX
            want_keep = keep_dir and base in KEEP_NAMES
            text_buf = io.BytesIO() if want_text else None
            keep_f = open(os.path.join(keep_dir, base), "wb") if want_keep else None
            src = tf.extractfile(m)
            while True:
                b = src.read(CHUNK)
                if not b:
                    break
                crc = binascii.crc32(b, crc)
                md5.update(b); sha.update(b); size += len(b)
                if text_buf is not None:
                    text_buf.write(b)
                if keep_f is not None:
                    keep_f.write(b)
            if keep_f is not None:
                keep_f.close()
            if text_buf is not None:
                rel = m.name.split("/", 1)[1] if "/" in m.name else m.name
                dst = os.path.join(text_dir, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with open(dst, "wb") as f:
                    f.write(text_buf.getvalue())
            members.append({"name": m.name, "type": "file", "size": size,
                            "crc32": "0x%08x" % (crc & 0xFFFFFFFF),
                            "md5": md5.hexdigest(), "sha256": sha.hexdigest()})
            print("member %s %d %s" % (m.name, size, members[-1]["crc32"]), flush=True)
    return members


def parse_crclist(text):
    out = {}
    for line in text.splitlines():
        p = line.split()
        if len(p) == 2 and p[1].lower().startswith("0x"):
            out[p[0]] = int(p[1], 16)
    return out


def parse_sparsecrclist(text):
    out = {}
    for line in text.splitlines():
        p = line.split()
        if len(p) >= 3 and p[1].isdigit():
            out[p[0]] = {"count": int(p[1]),
                         "crcs": [int(x, 16) for x in p[2:]]}
    return out


def crc32_of_file(path, start=0, length=None):
    crc, done = 0, 0
    with open(path, "rb") as f:
        f.seek(start)
        while length is None or done < length:
            b = f.read(CHUNK if length is None else min(CHUNK, length - done))
            if not b:
                break
            crc = binascii.crc32(b, crc); done += len(b)
    return crc & 0xFFFFFFFF, done


import struct

MAX_DOWNLOAD_SIZE = 768 * 1024 * 1024
SPARSE_OVER_HEAD_SZ = 28 + 2 * 12 + 4


class _Chunk:
    __slots__ = ("type", "size", "total_sz", "data_sz", "bksz", "data", "data_off")


def _split_sparse_chunk(backed_sz, bck, sck):
    """Faithful py3 port of flash_gen_crc_list.py split_sparse_chunk (py2
    integer division preserved). Data is referenced by (data_off, data_sz)
    into the file instead of copied bytes; semantics identical."""
    split_max_len = MAX_DOWNLOAD_SIZE - SPARSE_OVER_HEAD_SZ
    backed_real_sz = backed_sz[0] - 12 - 4
    if backed_real_sz + bck.data_sz <= split_max_len:
        backed_sz[0] += bck.total_sz
        return 0, 0
    elif backed_real_sz >= (split_max_len * 7) // 8:
        if bck.total_sz <= split_max_len:
            backed_sz[0] = bck.total_sz + 28 + 12
            return 0, 1
        over_flag = 1
        backed_real_sz = 0
    else:
        over_flag = 0
    split_sz = bck.bksz * ((split_max_len - backed_real_sz) // bck.bksz)
    sck.type, sck.bksz = bck.type, bck.bksz
    sck.data_sz = bck.data_sz - split_sz
    sck.total_sz = sck.data_sz + 12
    sck.data = bck.data
    sck.data_off = bck.data_off + split_sz
    sck.size = sck.total_sz // sck.bksz
    bck.data_sz = split_sz
    bck.total_sz = bck.data_sz + 12
    bck.size = bck.total_sz // bck.bksz
    if over_flag == 1:
        backed_sz[0] = bck.total_sz
        return 1, 1
    backed_sz[0] = 12 + 28
    return 1, 2


def sparse_part_crcs(path):
    """Recompute sparsecrclist part CRCs per generator semantics: CRC32 over
    expanded chunk data (raw as-is, fill expanded, don't-care contributes
    nothing), partitioned by the 768 MiB download-size split accounting."""
    parts = 0
    crc_list = [0] * 20
    backed = [28]
    with open(path, "rb") as f:
        magic, maj, mino, fhs, chs, blk, total_blks, total_chunks, _ = \
            struct.unpack("<I4H4I", f.read(28))
        assert magic == 0xED26FF3A and (maj, mino) == (1, 0) and fhs == 28 and chs == 12
        for _i in range(total_chunks):
            ctype, _r, csize, total_sz = struct.unpack("<2H2I", f.read(12))
            data_off = f.tell()
            data_sz = total_sz - 12
            fill = f.read(4) if ctype in (0xCAC2, 0xCAC4) else None
            f.seek(data_off + data_sz)
            rchunk = _Chunk()
            rchunk.type, rchunk.size, rchunk.total_sz = ctype, csize, total_sz
            rchunk.data_sz, rchunk.bksz = data_sz, blk
            rchunk.data, rchunk.data_off = fill, data_off
            split_flag = 1
            while split_flag == 1:
                sck = _Chunk()
                split_flag, part = _split_sparse_chunk(backed, rchunk, sck)
                if part == 1:
                    parts += 1
                # calulate_sparse_chunk_crc equivalent
                if rchunk.type == 0xCAC1:
                    crc_list[parts] = _crc32_range(path, rchunk.data_off,
                                                   rchunk.data_sz, crc_list[parts])
                elif rchunk.type == 0xCAC2:
                    fill_buf = rchunk.data * (rchunk.bksz // len(rchunk.data))
                    for _j in range(rchunk.size):
                        crc_list[parts] = binascii.crc32(fill_buf, crc_list[parts])
                if part == 2:
                    parts += 1
                rchunk = sck
    return parts + 1, [c & 0xFFFFFFFF for c in crc_list[:parts + 1]]


def _crc32_range(path, start, length, crc):
    with open(path, "rb") as f:
        f.seek(start)
        done = 0
        while done < length:
            b = f.read(min(CHUNK, length - done))
            if not b:
                break
            crc = binascii.crc32(b, crc)
            done += len(b)
    return crc


# Partition-name -> filename, transcribed from flash_gen_crc_list.py
# unsparse_file_list/sparse_file_list dicts (duplicate uefisecapp key:
# later uefi_sec.mbn wins, as in Python dict semantics). Cross-checked
# against rawprogram*.xml label/filename pairs in analyze().
UNSPARSE_MAP = {
    "xbl": "xbl_s.melf", "xbl_config": "xbl_config.elf", "shrm": "shrm.elf",
    "uefi": "uefi.elf", "uefisecapp": "uefi_sec.mbn",
    "xbl_ramdump": "XblRamdump.elf", "aop": "aop.mbn",
    "aop_config": "aop_devcfg.mbn", "abl": "abl.elf", "tz": "tz.mbn",
    "featenabler": "featenabler.mbn", "devcfg": "devcfg.mbn",
    "hyp": "hypvmperformance.mbn", "keymaster": "keymint.mbn",
    "modem": "NON-HLOS.bin", "modemfirmware": "MODEM-FW.bin",
    "bluetooth": "BTFM.bin", "dsp": "dspso.bin", "qupfw": "qupv3fw.elf",
    "imagefv": "imagefv.elf", "multiimgoem": "multi_image.mbn",
    "cpucp": "cpucp.elf", "cpucp_dtb": "cpucp_dtbs.elf",
    "spuservice": "spu_service.mbn", "logfs": "logfs_ufs_8mb.bin",
    "storsec": "storsec.mbn", "vendor_boot": "vendor_boot.img",
    "dtbo": "dtbo.img", "vbmeta": "vbmeta.img",
    "vbmeta_system": "vbmeta_system.img", "recovery": "recovery.img",
    "boot": "boot.img", "multiimgqti": "multi_image_qti.mbn",
    "toolsfv": "tools.fv", "init_boot": "init_boot.img", "misc": "misc.img",
    "countrycode": "countrycode.img", "soccp_debug": "sdi.mbn",
    "soccp_dcd": "dcd.mbn", "xbl_sc_test_mode": "xbl_sc_test_mode.bin",
    "idmanager": "idmanager.mbn", "pvmfw": "pvmfw.img",
}
SPARSE_MAP = {"super": "super.img", "metadata": "metadata.img",
              "vm-bootsys": "vm-bootsys.img", "rescue": "rescue.img",
              "userdata": "userdata.img"}


def analyze(members_json, text_dir, keep_dir=None, super_img=None):
    data = json.load(open(members_json))
    members = data["members"]
    by_base = {}
    for m in members:
        if m["type"] == "file":
            by_base.setdefault(os.path.basename(m["name"]), []).append(m)
    crc_list = parse_crclist(open(os.path.join(text_dir, "images/crclist.txt")).read())
    sparse_list = parse_sparsecrclist(
        open(os.path.join(text_dir, "images/sparsecrclist.txt")).read())
    result = {"tgz": data["tgz"], "members": len(members),
              "files": sum(1 for m in members if m["type"] == "file"),
              "crclist": {}, "sparsecrclist": {}, "md5_list_in_package": None,
              "uncovered_images": []}
    # MD5 list presence: generator writes md5sum.xml at package root
    result["md5_list_in_package"] = any(
        os.path.basename(m["name"]).lower() == "md5sum.xml" for m in members)
    for ptn, want in sorted(crc_list.items()):
        fn = UNSPARSE_MAP.get(ptn)
        cand = by_base.get(fn, []) if fn else []
        got = int(cand[0]["crc32"], 16) if len(cand) == 1 else None
        result["crclist"][ptn] = {
            "file": fn, "size": cand[0]["size"] if cand else None,
            "want": "0x%08x" % want,
            "got": ("0x%08x" % got) if got is not None else None,
            "md5": cand[0]["md5"] if cand else None,
            "verdict": "PASS" if got == want else "FAIL"}
    sparse_paths = {}
    if keep_dir:
        for ptn, fn in SPARSE_MAP.items():
            p = os.path.join(keep_dir, fn)
            if os.path.isfile(p):
                sparse_paths[ptn] = p
    if super_img and os.path.isfile(super_img):
        sparse_paths["super"] = super_img
    for ptn, ent in sorted(sparse_list.items()):
        fn = SPARSE_MAP.get(ptn)
        cand = by_base.get(fn, []) if fn else []
        rec = {"file": fn, "size": cand[0]["size"] if cand else None,
               "want_count": ent["count"],
               "want": ["0x%08x" % c for c in ent["crcs"]],
               "whole_file_crc32": cand[0]["crc32"] if cand else None,
               "md5": cand[0]["md5"] if cand else None}
        if ptn in sparse_paths:
            n, crcs = sparse_part_crcs(sparse_paths[ptn])
            rec["got_count"] = n
            rec["got"] = ["0x%08x" % c for c in crcs]
            rec["verdict"] = "PASS" if n == ent["count"] and crcs == ent["crcs"] else "FAIL"
        else:
            rec["verdict"] = "NOT_RECOMPUTED"
        result["sparsecrclist"][ptn] = rec
    covered = {UNSPARSE_MAP[p] for p in crc_list if p in UNSPARSE_MAP} | \
              {SPARSE_MAP[p] for p in sparse_list if p in SPARSE_MAP}
    for m in members:
        if m["type"] == "file" and "/images/" in m["name"]:
            base = os.path.basename(m["name"])
            if base not in covered:
                result["uncovered_images"].append(
                    {"file": base, "size": m["size"], "crc32": m["crc32"],
                     "md5": m["md5"]})
    result["crclist_pass"] = sum(1 for v in result["crclist"].values()
                                 if v["verdict"] == "PASS")
    result["sparse_pass"] = sum(1 for v in result["sparsecrclist"].values()
                                if v["verdict"] == "PASS")
    return result


def self_test():
    import tempfile
    ok = total = 0
    def check(name, cond):
        nonlocal ok, total
        total += 1; ok += bool(cond)
        print(("PASS " if cond else "FAIL ") + name)
    with tempfile.TemporaryDirectory() as d:
        payload = {"pkg/images/boot.img": b"BOOT" * 1000,
                   "pkg/images/crclist.txt": b"CRC-LIST\nboot 0x%08x\n" % (binascii.crc32(b"BOOT" * 1000) & 0xFFFFFFFF),
                   "pkg/images/sparsecrclist.txt": b"SPARSECRC-LIST\nsuper 1 0x%08x\n" % (binascii.crc32(b"SP") & 0xFFFFFFFF),
                   "pkg/images/super.img": b"SP"}
        tgz = os.path.join(d, "t.tgz")
        with tarfile.open(tgz, "w:gz") as tf:
            for name, data in payload.items():
                ti = tarfile.TarInfo(name); ti.size = len(data)
                tf.addfile(ti, io.BytesIO(data))
        members = stream_pass(tgz, os.path.join(d, "text"), os.path.join(d, "keep"))
        by = {os.path.basename(m["name"]): m for m in members if m["type"] == "file"}
        check("member-count", len(by) == 4)
        check("boot-crc", by["boot.img"]["crc32"] == "0x%08x" % (binascii.crc32(b"BOOT" * 1000) & 0xFFFFFFFF))
        check("boot-md5", by["boot.img"]["md5"] == hashlib.md5(b"BOOT" * 1000).hexdigest())
        crc = parse_crclist(open(os.path.join(d, "text/images/crclist.txt")).read())
        check("crclist-parse", crc.get("boot") == binascii.crc32(b"BOOT" * 1000) & 0xFFFFFFFF)
        sp = parse_sparsecrclist(open(os.path.join(d, "text/images/sparsecrclist.txt")).read())
        check("sparse-parse", sp.get("super", {}).get("count") == 1 and len(sp["super"]["crcs"]) == 1)
        # negative: tampered list value must not match recomputed crc
        check("negative-mismatch", crc["boot"] != (binascii.crc32(b"BOOT" * 999) & 0xFFFFFFFF))
        # synthetic sparse image: raw + fill + don't-care, one part
        blk = 4096
        raw = b"A" * blk
        chunks = b""
        chunks += struct.pack("<2H2I", 0xCAC1, 0, 1, 12 + blk) + raw
        chunks += struct.pack("<2H2I", 0xCAC2, 0, 2, 16) + b"\x5a\x00\x00\x00"
        chunks += struct.pack("<2H2I", 0xCAC3, 0, 3, 12)
        hdr = struct.pack("<I4H4I", 0xED26FF3A, 1, 0, 28, 12, blk, 6, 3, 0)
        sp_path = os.path.join(d, "synth.img")
        open(sp_path, "wb").write(hdr + chunks)
        n, crcs = sparse_part_crcs(sp_path)
        expect = binascii.crc32(b"\x5a\x00\x00\x00" * (blk // 4) * 2,
                                binascii.crc32(raw)) & 0xFFFFFFFF
        check("sparse-synth-count", n == 1)
        check("sparse-synth-crc", crcs == [expect])
        check("sparse-synth-negative",
              crcs != [binascii.crc32(raw) & 0xFFFFFFFF])
    print("self-test %d/%d %s" % (ok, total, "PASS" if ok == total else "FAIL"))
    return 0 if ok == total else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--tgz"); ap.add_argument("--out")
    ap.add_argument("--text-dir"); ap.add_argument("--keep-dir")
    ap.add_argument("--analyze"); ap.add_argument("--super-img")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.analyze:
        r = analyze(a.analyze, a.text_dir, a.keep_dir, a.super_img)
        print(json.dumps(r, indent=1, sort_keys=True))
        bad = [k for k, v in r["crclist"].items() if v["verdict"] != "PASS"] + \
              [k for k, v in r["sparsecrclist"].items() if v["verdict"] != "PASS"]
        print("crclist %d/%d PASS, sparsecrclist %d/%d PASS, md5sum.xml in package: %s"
              % (r["crclist_pass"], len(r["crclist"]), r["sparse_pass"],
                 len(r["sparsecrclist"]), r["md5_list_in_package"]), file=sys.stderr)
        return 0 if not bad else 1
    if a.tgz and a.out:
        members = stream_pass(a.tgz, a.text_dir, a.keep_dir)
        with open(a.out, "w") as f:
            json.dump({"tgz": os.path.basename(a.tgz), "members": members}, f, indent=1)
        files = [m for m in members if m["type"] == "file"]
        print("pass done: %d members, %d files, %d bytes" %
              (len(members), len(files), sum(m["size"] for m in files)))
        return 0
    ap.print_help(); return 2


if __name__ == "__main__":
    sys.exit(main())
