#!/usr/bin/env python3
"""LX: seeded stratified sampled FEC parity recompute over real sample.

Host-side, read-only. Reuses LJ encoder/layout (check-avb-fec-synthetic.py)
and EC SparseReader (check-hashtree-super.py). Partitions: 6 super logical
partitions inside firmware/scratch-hashtree/super.img (sparse, extents from
checkpoint-full.json) + vendor_dlkm/system_dlkm regular files.
Verdict ceiling PASS_SAMPLED_ONLY; fec_verified stays false.
Seed fixed 20261224, samples 4096/partition + deterministic boundary picks.
Also rehashes each FEC area against checkpoint fec_sha256 to bind inputs.
--self-test runs a synthetic in-memory partition only (no sample read).
"""
import hashlib, importlib.util, json, os, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

LJ = load("lj", "scripts/check-avb-fec-synthetic.py")
HT = load("ht", "scripts/check-hashtree-super.py")

SEED, SAMPLES, ROOTS, BLOCK = 20261224, 4096, 2, 4096

def boundary_picks(lay, image_size):
    picks = {0, lay["codewords"] - 1, BLOCK - 1, BLOCK,
             lay["codewords"] - BLOCK}
    for blk in (image_size // BLOCK, lay["covered_blocks"] - 1,
                lay["covered_blocks"]):
        j, n = blk // lay["rounds"], blk % lay["rounds"]
        if j < lay["rsn"]:
            for b in (0, BLOCK - 1):
                picks.add(n * BLOCK + b)
    return {c for c in picks if 0 <= c < lay["codewords"]}

def check_partition(name, read_at, part):
    image, tree, fec_size = part["image_size"], part["tree_size"], part["fec_size"]
    covered = image + tree
    fec_offset = covered  # descriptor: fec_offset == image+tree (LJ sec.1)
    lay = LJ.fec_layout(covered, BLOCK, ROOTS)
    errors = []
    if fec_size != lay["parity_bytes"]:
        errors.append(f"fec_size {fec_size} != computed {lay['parity_bytes']}")
    # Bind FEC area to EC checkpoint hash.
    h = hashlib.sha256(); off = fec_offset
    while off < fec_offset + fec_size:
        take = min(1 << 20, fec_offset + fec_size - off)
        h.update(read_at(off, take)); off += take
    fec_hash_match = (h.hexdigest() == part["fec_sha256"])
    if not fec_hash_match:
        errors.append("fec area sha256 != checkpoint fec_sha256")
    picks = set(LJ.stratified_sample(lay["codewords"], SAMPLES, SEED))
    picks |= boundary_picks(lay, image)
    picks = sorted(picks)
    # Collect all symbol requests, read in ascending offset order
    # (scattered codeword order thrashes page cache on multi-GB sparse).
    reqs = []
    for ci, c in enumerate(picks):
        for j in range(lay["rsn"]):
            o = LJ.symbol_offset(lay, c, j)
            if o < covered:
                reqs.append((o, ci, j))
    reqs.sort()
    datas = [bytearray(lay["rsn"]) for _ in picks]
    for o, ci, j in reqs:
        datas[ci][j] = read_at(o, 1)[0]
    mismatches = []
    for ci, c in enumerate(picks):
        stored = read_at(fec_offset + c * ROOTS, ROOTS)
        if LJ.encode_parity(bytes(datas[ci]), ROOTS) != stored:
            mismatches.append(c)
            if len(mismatches) >= 16: break
    return {
        "partition": name,
        "verdict": "PASS_SAMPLED_ONLY" if not mismatches and not errors else "FAIL",
        "fec_verified": False,
        "codewords_total": lay["codewords"],
        "sampled_codewords": len(picks),
        "seed": SEED,
        "fec_sha256_match_checkpoint": fec_hash_match,
        "mismatch_codewords_first16": mismatches,
        "errors": errors,
        "layout": {k: lay[k] for k in ("covered_blocks", "rounds",
                                        "padding_blocks", "parity_bytes")},
    }

def self_test():
    global SAMPLES
    ok = total = 0
    def check(name, cond):
        nonlocal ok, total
        total += 1; ok += bool(cond)
        print(("PASS " if cond else "FAIL ") + name)
    lay = LJ.fec_layout(12288, BLOCK, ROOTS)
    picks = boundary_picks(lay, 8192)
    check("boundary-in-range",
          bool(picks) and all(0 <= c < lay["codewords"] for c in picks))
    check("boundary-edges", 0 in picks and lay["codewords"] - 1 in picks)
    check("seed-anchors", SEED == 20261224 and SAMPLES == 4096)
    # Synthetic covered area (image 8192 + tree 4096) with correct
    # parity for every codeword; sampled subset must pass, a flipped
    # parity byte on sampled codeword 0 must fail. SAMPLES is shrunk
    # for speed only; seed/boundary logic is the real code path.
    covered = 12288
    buf = bytearray((i * 37 + 11) % 256 for i in range(covered))
    parity = bytearray(lay["parity_bytes"])
    for c in range(lay["codewords"]):
        data = bytes(buf[LJ.symbol_offset(lay, c, j)]
                     if LJ.symbol_offset(lay, c, j) < covered else 0
                     for j in range(lay["rsn"]))
        parity[c * ROOTS:(c + 1) * ROOTS] = LJ.encode_parity(data, ROOTS)
    blob = bytes(buf) + bytes(parity)
    part = {"image_size": 8192, "tree_size": 4096,
            "fec_size": lay["parity_bytes"],
            "fec_sha256": hashlib.sha256(parity).hexdigest()}
    saved, SAMPLES = SAMPLES, 64
    try:
        good = check_partition(
            "synth", lambda o, n: blob[o:o + n], part)
        bad_blob = blob[:covered] + bytes([blob[covered] ^ 0xFF]) \
            + blob[covered + 1:]
        bad = check_partition(
            "synth", lambda o, n: bad_blob[o:o + n], part)
    finally:
        SAMPLES = saved
    check("synth-sampled-pass", good["verdict"] == "PASS_SAMPLED_ONLY"
          and good["fec_sha256_match_checkpoint"] is True
          and good["mismatch_codewords_first16"] == [])
    check("synth-fec-not-verified", good["fec_verified"] is False
          and bad["fec_verified"] is False)
    check("synth-tamper-fail", bad["verdict"] == "FAIL"
          and 0 in bad["mismatch_codewords_first16"])
    print("self-test %d/%d %s" % (ok, total, "PASS" if ok == total else "FAIL"))
    return 0 if ok == total else 1

def main():
    if sys.argv[1:] == ["--self-test"]:
        return self_test()
    t0 = time.time()
    ck = json.load(open(os.path.join(
        ROOT, "firmware/scratch-hashtree/checkpoint-full.json")))
    assert ck["verdict"] == "PASS_STATIC_ONLY" and ck["fec_verified"] is False
    sparse = HT.SparseReader(os.path.join(
        ROOT, "firmware/scratch-hashtree/super.img"))
    results = []
    for part in ck["regression"]:
        fh = open(os.path.join(ROOT, part["image_path"]), "rb")
        def read_at(off, length, fh=fh):
            fh.seek(off); d = fh.read(length)
            if len(d) != length: raise IOError(f"short read {off}")
            return d
        r = check_partition(part["partition"], read_at, part)
        fh.close(); results.append(r); print(json.dumps(r), flush=True)
    for part in ck["partitions"]:
        extents = part["extents"]
        assert len(extents) == 1, (part["partition"], extents)
        base, lp_size = extents[0]
        assert lp_size == part["lp_size"]
        def read_at(off, length, base=base):
            return sparse.read_at(base + off, length)
        r = check_partition(part["partition"], read_at, part)
        results.append(r); print(json.dumps(r), flush=True)
    ok = all(r["verdict"] == "PASS_SAMPLED_ONLY" for r in results)
    summary = {
        "verdict": "PASS_SAMPLED_ONLY" if ok else "FAIL",
        "fec_verified": False,
        "scope": f"{sum(r['sampled_codewords'] for r in results)} of "
                 f"{sum(r['codewords_total'] for r in results)} codewords "
                 f"across 8 partitions; sampling is not full verification",
        "seed": SEED, "samples_per_partition": SAMPLES,
        "elapsed_s": round(time.time() - t0, 1),
        "partitions": results,
    }
    out = os.path.join(ROOT, "docs/recovery/AVB_FEC_SAMPLED_LX_RESULT.json")
    with open(out, "w") as fh:
        json.dump(summary, fh, indent=2, sort_keys=True); fh.write("\n")
    print(json.dumps({k: summary[k] for k in
                      ("verdict", "fec_verified", "scope", "elapsed_s")}))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
