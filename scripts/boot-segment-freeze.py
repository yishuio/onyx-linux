#!/usr/bin/env python3
"""ONYX boot-chain sample segment freeze table generator (line DX, host-side).

Reads ONLY the already-downloaded official Fastboot package sample:
  - extracted boot/vendor_boot/vbmeta/vbmeta_system under firmware/extracted/
  - streamed tgz members init_boot/dtbo/recovery/vbmeta/pvmfw/countrycode
    (stops after vbmeta.img; never reaches super/boot members, never runs
    package scripts, never touches a device).
Computes DQ BOOT_HASH_COLLECT_2026-12-24.md section 5 sample freeze:
segment SHA-256 (image/tail/file_span/beyond_file, file vs zero-padded
calibers labelled), 1 MiB chunk maps, AVB footer/header metadata, and
salted-hash cross-checks against vbmeta descriptors + BK/CK registered
prefixes. Fail-closed on any cross-check mismatch.
Outputs deterministic TSV/JSON under docs/evidence/.
"""
import hashlib, json, struct, sys, tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXTRACTED = ROOT / "firmware/extracted/onyx_images_OS3.0.303.0.WOLCNXM_16.0/images"
TGZ = ROOT / "firmware/onyx_images_OS3.0.303.0.WOLCNXM_20260414.0000.00_16.0_cn_ee24015b18.tgz"
OUT = ROOT / "docs/evidence"
CHUNK = 1048576
EMPTY_SHA = hashlib.sha256(b"").hexdigest()
PKG_SHA256 = "b3a4f529c5e14b4c8ef6dc4f7ca2a55ff4fbee57969a2bbe3f134542a95c7618"

# partition -> (tier, partition_size or None if device size not measured,
#               expected image_size or None for vbmeta structures,
#               expected file_size, known file sha256 prefix or None,
#               known salted digest prefix or None)
SPEC = {
    "boot":          (1, 100663296, 36409344, 100663296, None,           "d975cf62"),
    "init_boot":     (1, 8388608,   2461696,  8388608,   "e5d7dd7fd77a6482", "01307479"),
    "vendor_boot":   (1, 100663296, 28520448, 100663296, "4a050d92d149551b", "49efa406"),
    "dtbo":          (1, 25165824,  440140,   18874368,  "d46764e47e28fc0a", "e751bf7c"),
    "vbmeta":        (1, 131072,    None,     12288,     "84dd444843a3275d", None),
    "recovery":      (1, 104857600, 29216768, 104857600, "dc3c8b79e8e04097", "a0ea729c"),
    "vbmeta_system": (1, None,      None,     4096,      "5a12fb95",     None),
    "pvmfw":         (2, None,      778240,   1048576,   None,           "fe608b44"),
    "countrycode":   (2, None,      32,       1048576,   None,           "8bbb99c1"),
}
ORDER = list(SPEC)
FROM_TGZ = {"init_boot", "dtbo", "recovery", "vbmeta", "pvmfw", "countrycode"}
FROM_EXTRACTED = {"boot", "vendor_boot", "vbmeta", "vbmeta_system"}

def sha(b): return hashlib.sha256(b).hexdigest()

def parse_vbmeta(d):
    """Return header fields + hash/chain descriptors of a vbmeta structure."""
    if d[:4] != b"AVB0":
        raise ValueError("vbmeta magic mismatch")
    fmt = ">4sIIQQIQQQQQQQQQQQII48s80s"
    v = struct.unpack(fmt, d[:256])
    auth, desc_off, desc_size = v[3], v[14], v[15]
    off, end = 256 + auth + desc_off, 256 + auth + desc_off + desc_size
    hashes, chains, tag_counts = {}, [], {}
    while off < end:
        tag, nbf = struct.unpack(">QQ", d[off:off + 16])
        tag_counts[tag] = tag_counts.get(tag, 0) + 1
        body = d[off + 16:off + 16 + nbf]
        if tag == 2:  # hash descriptor
            isz, algo, pnl, sl, dl, fl = struct.unpack(">Q32sIIII", body[:56])
            rest = body[116:]
            name = rest[:pnl].decode()
            hashes[name] = {"image_size": isz, "algo": algo.split(b"\0")[0].decode(),
                            "salt": rest[pnl:pnl + sl].hex(),
                            "digest": rest[pnl + sl:pnl + sl + dl].hex(), "flags": fl}
        elif tag == 4:  # chain descriptor
            rl, pnl, pkl = struct.unpack(">III", body[:12])
            chains.append({"partition": body[76:76 + pnl].decode(),
                           "rollback_index_location": rl})
        off += 16 + nbf
    return {"algorithm": v[5], "rollback_index": v[16], "flags": v[17],
            "release": v[19].split(b"\0")[0].decode(),
            "hash_descriptors": hashes, "chain_descriptors": chains,
            "descriptor_tag_counts": {str(k): v for k, v in sorted(tag_counts.items())}}

def parse_footer(d):
    foot = d[-64:]
    if foot[:4] != b"AVBf":
        raise ValueError("AVB footer magic mismatch")
    _, maj, mino, ois, vo, vs = struct.unpack(">4sIIQQQ", foot[:36])
    return {"version": f"{maj}.{mino}", "original_image_size": ois,
            "vbmeta_offset": vo, "vbmeta_size": vs}

def nonzero_stats(b, base):
    nz = [i for i, x in enumerate(b) if x]
    return {"length": len(b), "all_zero": not nz, "nonzero_count": len(nz),
            "first_nonzero_offset": (base + nz[0]) if nz else None,
            "last_nonzero_offset": (base + nz[-1]) if nz else None}

def main():
    data, source = {}, {}
    for name in FROM_EXTRACTED:
        data[name] = (EXTRACTED / f"{name}.img").read_bytes()
        source[name] = "firmware/extracted (selective extraction, PROVENANCE.md)"
    streamed_vbmeta = None
    with tarfile.open(TGZ, "r|gz") as tf:
        for m in tf:
            base = Path(m.name).name
            stem = base[:-4] if base.endswith(".img") else None
            if stem in FROM_TGZ and m.isfile():
                blob = tf.extractfile(m).read()
                if stem == "vbmeta":
                    streamed_vbmeta = blob
                    break  # all needed members precede vbmeta; stop, skip super/boot
                data[stem] = blob
                source[stem] = "streamed from tgz member images/%s.img" % stem
    missing = [n for n in ORDER if n not in data]
    if missing or streamed_vbmeta is None:
        sys.exit(f"FAIL missing sample images: {missing} streamed_vbmeta={streamed_vbmeta is not None}")
    checks = []
    def check(label, ok, detail=""):
        checks.append({"check": label, "ok": bool(ok), "detail": detail})
        if not ok:
            sys.exit(f"FAIL {label} {detail}")
    check("streamed vbmeta == extracted vbmeta", streamed_vbmeta == data["vbmeta"])

    top = parse_vbmeta(data["vbmeta"])
    seg_rows, chunk_rows, meta = [], [], {}
    for name in ORDER:
        tier, psize, exp_isz, exp_fsize, file_prefix, salted_prefix = SPEC[name]
        d = data[name]
        check(f"{name} file_size", len(d) == exp_fsize, f"{len(d)} != {exp_fsize}")
        fsha = sha(d)
        if file_prefix:
            check(f"{name} file sha256 prefix", fsha.startswith(file_prefix), fsha)
        info = {"tier": tier, "partition_size": psize, "file_size": len(d),
                "file_sha256": fsha, "source": source[name]}
        isz = exp_isz
        if isz is not None:
            foot = parse_footer(d)
            info["footer"] = foot
            check(f"{name} footer original_image_size == BK/DQ image_size",
                  foot["original_image_size"] == isz, str(foot))
            # salted cross-check: top vbmeta descriptor, or embedded for boot/recovery
            desc = top["hash_descriptors"].get(name)
            if desc is None:
                emb = d[foot["vbmeta_offset"]:foot["vbmeta_offset"] + foot["vbmeta_size"]]
                emb_meta = parse_vbmeta(emb)
                info["embedded_vbmeta"] = {k: emb_meta[k] for k in
                    ("algorithm", "rollback_index", "flags", "release")}
                info["embedded_vbmeta_sha256"] = sha(emb)
                desc = emb_meta["hash_descriptors"][name]
                info["salt_source"] = "embedded vbmeta in sample image"
            else:
                info["salt_source"] = "top vbmeta.img hash descriptor"
            check(f"{name} descriptor image_size", desc["image_size"] == isz)
            salted = hashlib.sha256(bytes.fromhex(desc["salt"]) + d[:isz]).hexdigest()
            info["image_size"] = isz
            info["salt_hex"] = desc["salt"]
            info["salted_sha256_recomputed"] = salted
            info["salted_digest_descriptor"] = desc["digest"]
            check(f"{name} salted hash == descriptor digest", salted == desc["digest"])
            if salted_prefix:
                check(f"{name} salted prefix vs BK", salted.startswith(salted_prefix), salted)
            info["tail_after_image_file_nonzero"] = nonzero_stats(d[isz:], isz)
        else:
            vm = parse_vbmeta(d)
            info["vbmeta_header"] = {k: vm[k] for k in
                ("algorithm", "rollback_index", "flags", "release")}
            if name == "vbmeta":
                info["chain_descriptors"] = vm["chain_descriptors"]
                info["hash_descriptor_partitions"] = sorted(vm["hash_descriptors"])
            info["descriptor_tag_counts"] = vm["descriptor_tag_counts"]
            if name == "vbmeta_system":
                # tag 1 = hashtree descriptor (product/system/system_ext)
                info["hashtree_descriptor_count"] = vm["descriptor_tag_counts"].get("1", 0)
        # --- segments ---
        def seg(sid, caliber, start, end, blob, status="OK"):
            seg_rows.append([name, tier, sid, caliber, start,
                             end if end is not None else "",
                             (end - start) if end is not None else "",
                             sha(blob) if blob is not None else "", status])
        if isz is not None:
            seg("image", "sample_file", 0, isz, d[:isz])
            if psize is not None:
                tail = d[isz:] + b"\0" * (psize - len(d))
                seg("tail_after_image", "sample_zero_padded_to_partition", isz, psize, tail)
                if len(d) < psize:
                    seg("tail_after_image_file", "sample_file", isz, len(d), d[isz:])
            else:
                seg("tail_after_image_file", "sample_file", isz, len(d), d[isz:])
                seg("tail_after_image", "not_frozen_partition_size_unknown",
                    isz, None, None, "NOT_FROZEN")
        seg("file_span", "sample_file", 0, len(d), d)
        if psize is not None:
            beyond = b"\0" * (psize - len(d))
            seg("beyond_file", "sample_zero_padded_to_partition", len(d), psize,
                beyond, "EMPTY" if not beyond else "OK")
            seg("partition_zero_padded", "sample_zero_padded_to_partition",
                0, psize, d + beyond)
            info["beyond_file_nonzero"] = nonzero_stats(beyond, len(d))
        else:
            seg("beyond_file", "not_frozen_partition_size_unknown",
                len(d), None, None, "NOT_FROZEN")
        # --- chunk maps ---
        def chunks(caliber, blob):
            for i in range(0, len(blob), CHUNK):
                c = blob[i:i + CHUNK]
                chunk_rows.append([name, tier, caliber, i // CHUNK, i, len(c), sha(c)])
        if psize is not None and psize == len(d):
            chunks("file_equals_partition", d)
        else:
            chunks("file", d)
            if psize is not None:
                chunks("partition_zero_padded", d + b"\0" * (psize - len(d)))
        meta[name] = info

    seg_path = OUT / "boot-segment-freeze-2026-12-24.tsv"
    chunk_path = OUT / "boot-chunk-map-freeze-2026-12-24.tsv"
    params_path = OUT / "boot-segment-params-2026-12-24.json"
    with seg_path.open("w") as f:
        f.write("partition\ttier\tsegment_id\tcaliber\tstart\tend\tlength\tsha256\tstatus\n")
        for r in seg_rows:
            f.write("\t".join(str(x) for x in r) + "\n")
    with chunk_path.open("w") as f:
        f.write("partition\ttier\tcaliber\tchunk_index\tstart\tlength\tsha256\n")
        for r in chunk_rows:
            f.write("\t".join(str(x) for x in r) + "\n")
    params = {
        "schema": "onyx-boot-segment-freeze/1",
        "generated": "2026-12-24 (line DX, host-side sample freeze; DQ section 5)",
        "sample_package": TGZ.name,
        "sample_package_sha256_registered": PKG_SHA256,
        "sample_package_sha256_note": "registered value from firmware/PROVENANCE.md; "
            "10.78 GB package not recomputed in this line (SKIP-LARGE caliber)",
        "chunk_size": CHUNK,
        "empty_segment_sha256": EMPTY_SHA,
        "empty_segment_convention": "EMPTY rows carry sha256 of empty string",
        "expected_differences_preregistered": {
            "init_boot": "KSU patch compatible difference expected; localize by chunk map",
            "vbmeta": "AVB flags patch compatible difference expected; localize by chunk map",
            "others_tier1": "image/file_span mismatch escalates per DQ section 6, no preset conclusion"},
        "partitions": meta,
        "cross_checks": checks,
        "outputs": {p.name: sha(p.read_bytes()) for p in (seg_path, chunk_path)},
    }
    params_path.write_text(json.dumps(params, indent=2, ensure_ascii=False) + "\n")
    print(f"segments={len(seg_rows)} chunks={len(chunk_rows)} checks={len(checks)} all_ok")
    for p in (seg_path, chunk_path, params_path):
        print(p.name, p.stat().st_size, sha(p.read_bytes()))
    for name in ORDER:
        i = meta[name]
        print(name, "file", i["file_sha256"][:16],
              "image", next(r[7][:16] for r in seg_rows
                            if r[0] == name and r[2] in ("image", "file_span")))

if __name__ == "__main__":
    main()
