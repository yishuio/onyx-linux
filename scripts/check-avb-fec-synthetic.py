#!/usr/bin/env python3
"""AVB / dm-verity FEC (Reed-Solomon) verification: design + synthetic proof.

LJ line, 2026-12-24. Host-side only. This script never contacts a device,
never writes to any input, and does not touch EC's hashtree scratch.

What it proves (synthetic, self-consistent + public-format conformance):
  * GF(256) / RS(255, 255-roots) encoder matching the public dm-verity FEC
    parameters: field polynomial 0x11d, primitive element alpha = x,
    first consecutive root alpha^0, systematic BCH-view code
    (kernel init_rs(8, 0x11d, 0, 1, roots); cryptsetup FEC_PARAMS).
  * Parity byte order cross-checked against an independent transcription
    of libfec's encode_rs.h LFSR algorithm.
  * Maximal interleaving exactly as documented: codeword c = n*block + b
    (round n, byte-in-block b) takes symbol j from covered offset
    block*(n + j*rounds) + b, zero-padded past the covered area;
    its `roots` parity bytes sit at fec[c*roots:(c+1)*roots].
  * Layout arithmetic fec_size = ceil(covered_blocks/rsn)*block*roots
    reproduces all 8 onyx sample descriptors (6 super + 2 dlkm).
  * Correction envelope of RS(255,253): <=2 erasures (known positions)
    or <=1 unknown error; 2 unknown errors are NOT claimed correctable.

What it does NOT prove: that any real partition's stored FEC is valid.
--sample-file can later recompute parity for a seeded stratified sample of
codewords from a regular file (read-only, scattered seeks). Even then the
verdict is PASS_SAMPLED_ONLY and fec_verified stays false: sampling is
evidence, not full verification. Full verification of e.g. product
(20,004,864 codewords) needs a vectorised/C implementation, not this
pure-Python reference.

Usage:
  check-avb-fec-synthetic.py [--self-test]
  check-avb-fec-synthetic.py --layout IMAGE_SIZE TREE_SIZE FEC_SIZE
                             [--roots 2] [--block-size 4096]
  check-avb-fec-synthetic.py --sample-file PATH --image-size N
                             --tree-size N --fec-offset N --fec-size N
                             [--roots 2] [--block-size 4096]
                             [--samples 1024] [--seed 20261224]

Exit: 0 pass, 1 verification failure, 2 input/usage error.
"""

import argparse
import hashlib
import json
import math
import random
import sys

# ---------------------------------------------------------------- GF(256)
# Field polynomial x^8+x^4+x^3+x^2+1 (0x11d); primitive element alpha = x.
_EXP = [0] * 512
_LOG = [0] * 256
_x = 1
for _i in range(255):
    _EXP[_i] = _x
    _LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _EXP[_i] = _EXP[_i - 255]


def gf_mul(a, b):
    if a == 0 or b == 0:
        return 0
    return _EXP[_LOG[a] + _LOG[b]]


def gf_div(a, b):
    if b == 0:
        raise ZeroDivisionError("GF division by zero")
    if a == 0:
        return 0
    return _EXP[(_LOG[a] - _LOG[b]) % 255]


def gf_pow(a, p):
    if a == 0:
        return 0
    return _EXP[(_LOG[a] * p) % 255]


def generator_poly(roots):
    """Coefficients low->high of prod_{i=0}^{roots-1} (x + alpha^i)."""
    g = [1]
    for i in range(roots):
        root = _EXP[i]  # alpha^i, first consecutive root alpha^0 = 1
        ng = [0] * (len(g) + 1)
        for j, c in enumerate(g):
            ng[j] ^= gf_mul(c, root)
            ng[j + 1] ^= c
        g = ng
    return g


def encode_parity(data, roots):
    """Systematic parity for `data` (len 255-roots), polynomial division.

    data[0] is the highest-degree coefficient; returned parity[0] is the
    coefficient of x^(roots-1). Cross-checked in the self-test against a
    transcription of libfec encode_rs.h, which fixes the stored order.
    """
    if not 2 <= roots <= 24:
        raise ValueError("roots must be in [2, 24] (dm-verity FEC range)")
    if len(data) != 255 - roots:
        raise ValueError("data length must be 255-roots")
    desc = generator_poly(roots)[::-1]  # highest degree first, desc[0]=1
    work = list(data) + [0] * roots
    for i in range(len(data)):
        coef = work[i]
        if coef:
            for j in range(1, roots + 1):
                work[i + j] ^= gf_mul(desc[j], coef)
    return bytes(work[-roots:])


def encode_parity_libfec_lfsr(data, roots):
    """Independent transcription of libfec encode_rs.h (self-test only)."""
    gen_log = [_LOG[c] for c in generator_poly(roots)]  # low->high, log form
    parity = [0] * roots
    for d in data:
        feedback = d ^ parity[0]
        if feedback:
            fbl = _LOG[feedback]
            for j in range(1, roots):
                parity[j] ^= _EXP[(fbl + gen_log[roots - j]) % 255]
        parity = parity[1:] + [
            _EXP[(_LOG[feedback] + gen_log[0]) % 255] if feedback else 0
        ]
    return bytes(parity)


def syndromes(codeword, roots):
    """Evaluate codeword polynomial at alpha^0..alpha^(roots-1).

    codeword[0] is the coefficient of x^254. All-zero <=> valid codeword.
    """
    if len(codeword) != 255:
        raise ValueError("codeword must be 255 symbols")
    out = []
    for t in range(roots):
        acc = 0
        for c in codeword:  # Horner, highest degree first
            acc = gf_mul(acc, _EXP[t]) ^ c
        out.append(acc)
    return out


def correct_erasures(codeword, positions, roots):
    """Recover symbols at known `positions` (<= roots). Returns bytes.

    Solves sum_j u_j * (alpha^t)^(254-pos_j) = syndrome_t for t<roots
    with the erased symbols zeroed, via GF Gaussian elimination.
    """
    if len(positions) > roots:
        raise ValueError("more erasures than roots: uncorrectable")
    if len(set(positions)) != len(positions):
        raise ValueError("duplicate erasure positions")
    recv = bytearray(codeword)
    for p in positions:
        if not 0 <= p < 255:
            raise ValueError("erasure position out of range")
        recv[p] = 0
    syn = syndromes(bytes(recv), roots)
    n = len(positions)
    if n == 0:
        if any(syn):
            raise ValueError("nonzero syndrome, no erasures given")
        return bytes(recv)
    # Augmented matrix rows t=0..n-1 (first n syndrome equations suffice;
    # remaining equations are checked afterwards via full syndrome).
    rows = []
    for t in range(n):
        row = [gf_pow(_EXP[t], 254 - p) for p in positions]
        row.append(syn[t])
        rows.append(row)
    for col in range(n):
        pivot = next((r for r in range(col, n) if rows[r][col]), None)
        if pivot is None:
            raise ValueError("singular erasure system")
        rows[col], rows[pivot] = rows[pivot], rows[col]
        inv = gf_div(1, rows[col][col])
        rows[col] = [gf_mul(v, inv) for v in rows[col]]
        for r in range(n):
            if r != col and rows[r][col]:
                factor = rows[r][col]
                rows[r] = [a ^ gf_mul(factor, b)
                           for a, b in zip(rows[r], rows[col])]
    for j, p in enumerate(positions):
        recv[p] = rows[j][n]
    if any(syndromes(bytes(recv), roots)):
        raise ValueError("erasure recovery failed syndrome check")
    return bytes(recv)


def correct_one_error(codeword):
    """RS(255,253) single unknown-error correction via syndromes.

    Returns (corrected_bytes, position_or_None). Raises ValueError when
    the syndrome pattern cannot be a single error (s0=0, s1!=0).
    Two unknown errors may alias; callers must not claim correction.
    """
    s0, s1 = syndromes(codeword, 2)
    if s0 == 0 and s1 == 0:
        return bytes(codeword), None
    if s0 == 0:
        raise ValueError("s0=0, s1!=0: not a single error")
    # s0 = e, s1 = e * alpha^(254-pos)
    exponent = _LOG[gf_div(s1, s0)]
    pos = 254 - exponent
    recv = bytearray(codeword)
    recv[pos] ^= s0
    if any(syndromes(bytes(recv), 2)):
        raise ValueError("single-error correction failed syndrome check")
    return bytes(recv), pos


# ------------------------------------------------------------------ layout
def fec_layout(covered_bytes, block_size=4096, roots=2):
    """dm-verity FEC geometry for a covered area (data + tree [+ meta]).

    covered_blocks = ceil(covered/block); rsn = 255-roots;
    rounds = ceil(covered_blocks/rsn); codewords = rounds*block;
    parity_bytes = codewords*roots. The covered area is conceptually
    zero-padded to rounds*rsn blocks.
    """
    if covered_bytes <= 0 or block_size <= 0:
        raise ValueError("covered_bytes and block_size must be positive")
    if not 2 <= roots <= 24:
        raise ValueError("roots must be in [2, 24]")
    rsn = 255 - roots
    covered_blocks = math.ceil(covered_bytes / block_size)
    rounds = math.ceil(covered_blocks / rsn)
    return {
        "covered_bytes": covered_bytes,
        "block_size": block_size,
        "roots": roots,
        "rsn": rsn,
        "covered_blocks": covered_blocks,
        "rounds": rounds,
        "padded_blocks": rounds * rsn,
        "padding_blocks": rounds * rsn - covered_blocks,
        "codewords": rounds * block_size,
        "parity_bytes": rounds * block_size * roots,
    }


def symbol_offset(layout, codeword_index, symbol_index):
    """Covered-area offset of symbol j of codeword c (may exceed covered).

    c = n*block + b  ->  offset = block*(n + j*rounds) + b.
    Offsets >= covered_bytes are zero padding.
    """
    block = layout["block_size"]
    rounds = layout["rounds"]
    if not 0 <= codeword_index < layout["codewords"]:
        raise ValueError("codeword index out of range")
    if not 0 <= symbol_index < layout["rsn"]:
        raise ValueError("symbol index out of range")
    n, b = divmod(codeword_index, block)
    return block * (n + symbol_index * rounds) + b


def gather_codeword(read_at, layout, codeword_index):
    """253 data symbols via read_at(offset)->byte (0 past covered area)."""
    return bytes(
        read_at(symbol_offset(layout, codeword_index, j))
        for j in range(layout["rsn"])
    )


# ------------------------------------------------------- onyx sample table
# image_size / tree_size / fec_size copied from the descriptor table in
# scripts/check-hashtree-super.py EXPECTED (CJ/BK arithmetic). Used only
# for layout arithmetic; no sample bytes are read by the self-test.
ONYX_SAMPLE = {
    "mi_ext":      (49922048,   397312,   401408),
    "system_ext":  (691937280,  5455872,  5513216),
    "system":      (894607360,  7053312,  7135232),
    "odm":         (1590304768, 12529664, 12673024),
    "vendor":      (1727602688, 13611008, 13770752),
    "product":     (5021589504, 39542784, 40009728),
    "vendor_dlkm": (46309376,   368640,   376832),
    "system_dlkm": (14843904,   122880,   122880),
}


def stratified_sample(codewords, samples, seed):
    """Deterministic sample: edges + round boundaries + seeded random.

    Always includes first/last codeword; the caller adds block-boundary
    indices. Returns sorted unique indices, size <= samples (edges may
    make a tiny request slightly larger; that is intentional/fail-safe).
    """
    if samples <= 0:
        raise ValueError("samples must be positive")
    picks = {0, codewords - 1}
    rng = random.Random(seed)
    while len(picks) < min(samples, codewords):
        picks.add(rng.randrange(codewords))
    return sorted(picks)


# ---------------------------------------------------------------- self-test
def self_test():
    cases = []

    def case(name, ok, detail=""):
        cases.append({"name": name, "pass": bool(ok), "detail": detail})

    rng = random.Random(20261224)

    # 1. Generator polynomials: roots=2 -> (x+1)(x+alpha) = x^2+3x+2.
    case("generator-roots2", generator_poly(2) == [2, 3, 1],
         f"gen2={generator_poly(2)}")
    case("generator-roots4", generator_poly(4) == [64, 120, 54, 15, 1],
         f"gen4={generator_poly(4)}")

    # 2. Division encoder == libfec LFSR transcription, several roots.
    ok = True
    for roots in (2, 3, 4, 8, 24):
        for _ in range(20):
            data = bytes(rng.randrange(256) for _ in range(255 - roots))
            if encode_parity(data, roots) != \
                    encode_parity_libfec_lfsr(data, roots):
                ok = False
    case("encoder-eq-libfec-lfsr", ok, "roots 2/3/4/8/24 x20 random")

    # 3. Fixed known vector (recorded in the LJ document).
    vec_data = bytes(range(253))
    vec_parity = encode_parity(vec_data, 2)
    case("known-vector-range253",
         vec_parity.hex() == "3ec2" and
         not any(syndromes(vec_data + vec_parity, 2)),
         f"parity(range(253))={vec_parity.hex()}")
    zero_parity = encode_parity(bytes(253), 2)
    case("known-vector-zero", zero_parity == b"\x00\x00")

    # 4. Layout arithmetic reproduces all 8 onyx sample fec_size values.
    layout_rows = {}
    ok = True
    for name, (image, tree, fec) in ONYX_SAMPLE.items():
        lay = fec_layout(image + tree, 4096, 2)
        layout_rows[name] = {**lay, "descriptor_fec_size": fec,
                             "match": lay["parity_bytes"] == fec}
        ok &= lay["parity_bytes"] == fec
    case("onyx-sample-fec-size-8of8", ok,
         "product rounds=%d codewords=%d" % (
             layout_rows["product"]["rounds"],
             layout_rows["product"]["codewords"]))

    # 5. Synthetic interleaved image: small block, >1 round, padding.
    block, roots, covered_blocks = 64, 2, 300
    covered = bytes(rng.randrange(256)
                    for _ in range(covered_blocks * block))
    lay = fec_layout(len(covered), block, roots)
    case("synthetic-layout",
         lay["rounds"] == 2 and lay["padded_blocks"] == 506
         and lay["padding_blocks"] == 206
         and lay["codewords"] == 128 and lay["parity_bytes"] == 256,
         json.dumps(lay, sort_keys=True))

    def read_at(off):
        return covered[off] if off < len(covered) else 0

    fec = bytearray()
    codewords = []
    for c in range(lay["codewords"]):
        data = gather_codeword(read_at, lay, c)
        parity = encode_parity(data, roots)
        codewords.append(data + parity)
        fec += parity
    # Re-gather + recompute every codeword from covered+fec bytes only.
    ok = True
    for c in range(lay["codewords"]):
        data = gather_codeword(read_at, lay, c)
        stored = bytes(fec[c * roots:(c + 1) * roots])
        if encode_parity(data, roots) != stored:
            ok = False
        if any(syndromes(data + stored, roots)):
            ok = False
    case("synthetic-full-recompute", ok, f"{lay['codewords']} codewords")

    # Interleaving spot checks against the documented formula:
    # c = n*block+b, symbol j at block*(n + j*rounds)+b.
    ok = True
    for c, j in [(0, 0), (0, 252), (63, 1), (64, 0), (127, 252), (65, 100)]:
        n, b = divmod(c, block)
        expect_off = block * (n + j * lay["rounds"]) + b
        if symbol_offset(lay, c, j) != expect_off:
            ok = False
        if codewords[c][j] != read_at(expect_off):
            ok = False
    # Padding symbols (block index >= covered_blocks) must be zero.
    pad_zero = all(
        codewords[c][j] == 0
        for c in range(lay["codewords"]) for j in range(lay["rsn"])
        if symbol_offset(lay, c, j) >= len(covered)
    )
    case("interleave-formula-and-padding", ok and pad_zero)

    # 6. Stratified sample recompute (the mode later used on real files).
    picks = stratified_sample(lay["codewords"], 32, 20261224)
    ok = picks[0] == 0 and picks[-1] == lay["codewords"] - 1 and all(
        encode_parity(gather_codeword(read_at, lay, c), roots)
        == bytes(fec[c * roots:(c + 1) * roots]) for c in picks)
    case("stratified-sample-recompute", ok, f"{len(picks)} codewords")

    # 7. Erasure correction: 1 and 2 erasures, incl. parity positions.
    ok = True
    for c in picks[:8]:
        cw = codewords[c]
        for positions in ([0], [252], [253], [254], [0, 254],
                          [17, 200], [253, 254]):
            damaged = bytearray(cw)
            for p in positions:
                damaged[p] ^= 0xA5
            if correct_erasures(bytes(damaged), list(positions), 2) != cw:
                ok = False
    case("erasure-correction-1-and-2", ok)
    try:
        correct_erasures(codewords[0], [0, 1, 2], 2)
        case("erasure-over-limit-rejected", False)
    except ValueError:
        case("erasure-over-limit-rejected", True)

    # 8. Single unknown-error correction at data and parity positions.
    ok = True
    for c in picks[:8]:
        cw = codewords[c]
        for pos in (0, 1, 128, 252, 253, 254):
            damaged = bytearray(cw)
            damaged[pos] ^= 0x5A
            fixed, found = correct_one_error(bytes(damaged))
            if fixed != cw or found != pos:
                ok = False
    case("single-error-correction", ok)

    # 9. Tamper detection: flipped parity or data byte breaks syndrome
    #    and parity recompute (detection, not silent acceptance).
    cw = bytearray(codewords[3])
    cw[254] ^= 0x01
    case("tampered-parity-detected",
         any(syndromes(bytes(cw), 2))
         and encode_parity(bytes(cw[:253]), 2) != bytes(cw[253:]))
    cw = bytearray(codewords[3])
    cw[10] ^= 0x01
    case("tampered-data-detected", any(syndromes(bytes(cw), 2)))

    # 10. Two unknown errors: never claim the original is recovered.
    #     (May raise, or miscorrect to a different valid codeword; both
    #     are outside the RS(255,253) guarantee and must be reported so.)
    outcomes = {"raised": 0, "miscorrected": 0, "recovered": 0}
    for c in picks:
        damaged = bytearray(codewords[c])
        damaged[10] ^= 0x11
        damaged[200] ^= 0x22
        try:
            fixed, _ = correct_one_error(bytes(damaged))
            outcomes["recovered" if fixed == codewords[c]
                     else "miscorrected"] += 1
        except ValueError:
            outcomes["raised"] += 1
    case("two-errors-not-claimed", outcomes["recovered"] == 0,
         json.dumps(outcomes))

    # 11. Roots>2 erasure path (format generality, not onyx config).
    data = bytes(rng.randrange(256) for _ in range(251))
    cw4 = data + encode_parity(data, 4)
    damaged = bytearray(cw4)
    for p in (0, 100, 253, 254):
        damaged[p] ^= 0xFF
    case("erasure-roots4",
         correct_erasures(bytes(damaged), [0, 100, 253, 254], 4) == cw4)

    passed = sum(1 for c in cases if c["pass"])
    return {
        "verdict": "PASS_SYNTHETIC_ONLY" if passed == len(cases) else "FAIL",
        "fec_verified": False,
        "scope": "synthetic small sample + public format; no real "
                 "partition FEC bytes were read or verified",
        "cases_passed": passed,
        "cases_total": len(cases),
        "cases": cases,
        "known_vector": {
            "data": "bytes(range(253))",
            "parity_hex": vec_parity.hex(),
            "codeword_sha256": hashlib.sha256(
                vec_data + vec_parity).hexdigest(),
        },
        "onyx_sample_layout": layout_rows,
    }


# ------------------------------------------------------------- sample-file
def sample_file(path, image_size, tree_size, fec_offset, fec_size,
                roots, block_size, samples, seed):
    """Read-only sampled parity recompute over a regular file.

    Covered area = [0, image_size+tree_size); FEC area =
    [fec_offset, fec_offset+fec_size). Fail-closed on any geometry
    inconsistency. Verdict is at most PASS_SAMPLED_ONLY.
    """
    covered = image_size + tree_size
    lay = fec_layout(covered, block_size, roots)
    errors = []
    if fec_offset < covered:
        errors.append(f"fec_offset {fec_offset} < covered {covered} "
                      "(extra metadata between tree and FEC is not "
                      "modelled; refusing to guess)")
    if fec_size != lay["parity_bytes"]:
        errors.append(f"fec_size {fec_size} != computed "
                      f"{lay['parity_bytes']}")
    with open(path, "rb") as fh:
        fh.seek(0, 2)
        file_size = fh.tell()
        if fec_offset + fec_size > file_size:
            errors.append("FEC area extends past end of file")
        if errors:
            return {"verdict": "FAIL", "fec_verified": False,
                    "errors": errors, "layout": lay}
        cache = {}

        def read_at(off):
            if off >= covered:
                return 0
            if off not in cache:
                fh.seek(off)
                chunk = fh.read(1)
                if len(chunk) != 1:
                    raise IOError(f"short read at {off}")
                cache[off] = chunk[0]
            return cache[off]

        picks = stratified_sample(lay["codewords"], samples, seed)
        # Add round/block boundary codewords deterministically.
        for extra in (block_size - 1, block_size,
                      lay["codewords"] - block_size):
            if 0 <= extra < lay["codewords"] and extra not in picks:
                picks.append(extra)
        picks.sort()
        mismatches = []
        for c in picks:
            data = gather_codeword(read_at, lay, c)
            fh.seek(fec_offset + c * roots)
            stored = fh.read(roots)
            if len(stored) != roots:
                raise IOError("short read in FEC area")
            if encode_parity(data, roots) != stored:
                mismatches.append(c)
                if len(mismatches) >= 16:
                    break
    return {
        "verdict": "PASS_SAMPLED_ONLY" if not mismatches else "FAIL",
        "fec_verified": False,
        "scope": f"{len(picks)} of {lay['codewords']} codewords "
                 "recomputed; sampling is not full verification",
        "layout": lay,
        "sampled_codewords": len(picks),
        "seed": seed,
        "mismatch_codewords_first16": mismatches,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--self-test", action="store_true",
                    help="synthetic self-test (default)")
    ap.add_argument("--layout", nargs=3, type=int,
                    metavar=("IMAGE", "TREE", "FEC"),
                    help="print layout JSON and check fec_size")
    ap.add_argument("--sample-file", metavar="PATH",
                    help="read-only sampled recompute over a regular file")
    ap.add_argument("--image-size", type=int)
    ap.add_argument("--tree-size", type=int)
    ap.add_argument("--fec-offset", type=int)
    ap.add_argument("--fec-size", type=int)
    ap.add_argument("--roots", type=int, default=2)
    ap.add_argument("--block-size", type=int, default=4096)
    ap.add_argument("--samples", type=int, default=1024)
    ap.add_argument("--seed", type=int, default=20261224)
    args = ap.parse_args(argv)

    try:
        if args.layout:
            image, tree, fec = args.layout
            lay = fec_layout(image + tree, args.block_size, args.roots)
            result = {"verdict": "PASS_LAYOUT_ONLY"
                      if lay["parity_bytes"] == fec else "FAIL",
                      "fec_verified": False, "layout": lay,
                      "descriptor_fec_size": fec}
        elif args.sample_file:
            missing = [n for n in ("image_size", "tree_size",
                                   "fec_offset", "fec_size")
                       if getattr(args, n) is None]
            if missing:
                ap.error("--sample-file requires " +
                         ", ".join("--" + m.replace("_", "-")
                                   for m in missing))
            result = sample_file(args.sample_file, args.image_size,
                                 args.tree_size, args.fec_offset,
                                 args.fec_size, args.roots,
                                 args.block_size, args.samples, args.seed)
        else:
            result = self_test()
    except (ValueError, IOError, OSError) as exc:
        print(json.dumps({"verdict": "ERROR", "fec_verified": False,
                          "error": str(exc)}, indent=2))
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["verdict"].startswith("PASS") else 1


if __name__ == "__main__":
    sys.exit(main())
