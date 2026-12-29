#!/usr/bin/env python3
"""Map haptic RTP demand tokens to numbered odm waveform files (host-side).

Inputs are metadata only: firmware/firmware-intersection.tsv (IC demand x
vendor/odm classification) and firmware/vendor-odm-manifest.tsv (GI full
manifest: path/size/sha256). No firmware content is read, no device is
touched, and a name match is reported as a *candidate*, never as proven
supply: who prepends the numeric prefix at runtime (kernel driver, miev,
or the Xiaomi vibrator HAL) is not established by these inputs.

Tiers (demand token vs supply suffix after "<number>_"):
  A  exact suffix, byte-for-byte
  B  suffix differs only by letter case
  C  unique match after normalization (strip "_RTP.bin"/"_rtp.bin" tail,
     drop every non-alphanumeric, case-fold): snake_case token vs
     camelCase supply name
  D  no normalized match in vendor/odm

Confidence is assigned per RENAMED-CANDIDATE (tier A/B) item from
falsifiable metadata predicates only: uniqueness of the suffix, non-zero
size, hash uniqueness across the whole manifest, numeric band coherence
(neighbours also matched), and number <= DT effect_max (197, both haptic
nodes; see docs/hardware/INPUT_MISC_2026-12-24.md section 3.1).
"""

import argparse
import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INTERSECTION = ROOT / "firmware" / "firmware-intersection.tsv"
MANIFEST = ROOT / "firmware" / "vendor-odm-manifest.tsv"
EFFECT_MAX = 197  # dtbo: aw8697 + sih6887 nodes, INPUT_MISC section 3.1
NUMBERED = re.compile(r"^firmware/(\d+)_(.+)$")
RTP_TAIL = re.compile(r"_?rtp\.bin$", re.IGNORECASE)


def norm(name):
    return re.sub(r"[^a-z0-9]", "", RTP_TAIL.sub("", name).lower())


def load_tsv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def supply_index(manifest):
    """number -> (suffix, row) for odm firmware/<n>_*rtp*.bin files."""
    index = {}
    for row in manifest:
        m = NUMBERED.match(row["path"])
        if m and row["source"] == "odm_a" and "rtp" in row["path"].lower():
            number = int(m.group(1))
            assert number not in index, f"duplicate RTP number {number}"
            index[number] = (m.group(2), row)
    return index


def classify(demand, index):
    by_exact = defaultdict(list)
    by_case = defaultdict(list)
    by_norm = defaultdict(list)
    for number, (suffix, row) in index.items():
        by_exact[suffix].append(number)
        by_case[suffix.lower()].append(number)
        by_norm[norm(suffix)].append(number)
    out = []
    for row in demand:
        token = row["token"]
        if token in by_exact:
            tier, numbers = "A", by_exact[token]
        elif token.lower() in by_case:
            tier, numbers = "B", by_case[token.lower()]
        elif norm(token) in by_norm:
            tier, numbers = "C", by_norm[norm(token)]
        else:
            tier, numbers = "D", []
        out.append((row, tier, sorted(numbers)))
    return out


def confidence(tier, number, row, index, matched_numbers, hash_counts):
    codes = []
    if tier == "A":
        codes.append("exact-suffix")
    elif tier == "B":
        codes.append("case-only-diff")
    codes.append("unique-suffix")
    if int(row["size"]) > 0:
        codes.append("nonzero")
    if hash_counts[row["sha256"]] == 1:
        codes.append("hash-unique-in-manifest")
    neighbours = [n for n in range(number - 2, number + 3)
                  if n in index and n != number]
    if neighbours and all(n in matched_numbers for n in neighbours):
        codes.append("neighbours-matched")
    if number <= EFFECT_MAX:
        codes.append(f"n<={EFFECT_MAX}")
    else:
        codes.append(f"n>{EFFECT_MAX}-outlier")
    if number > EFFECT_MAX or not neighbours:
        level = "MEDIUM"
    elif tier == "B":
        level = "MEDIUM-HIGH"
    else:
        level = "HIGH"
    return level, ";".join(codes)


def build_rows(intersection, manifest):
    index = supply_index(manifest)
    demand = [r for r in intersection
              if r["judgment"] in ("RENAMED-CANDIDATE",
                                   "WAVEFORM-RENAMED-OR-ABSENT")]
    classified = classify(demand, index)
    matched_numbers = {n for _, _, numbers in classified for n in numbers}
    hash_counts = Counter(r["sha256"] for r in manifest if r["sha256"])
    rows = []
    for demand_row, tier, numbers in classified:
        if len(numbers) == 1:
            number = numbers[0]
            suffix, supply = index[number]
            level, codes = confidence(tier, number, supply, index,
                                      matched_numbers, hash_counts)
            if demand_row["judgment"] != "RENAMED-CANDIDATE":
                level = "CANDIDATE-C" if tier == "C" else level
            rows.append({
                "token": demand_row["token"],
                "ic_judgment": demand_row["judgment"],
                "tier": tier,
                "candidate": f"odm_a:firmware/{number}_{suffix}",
                "number": number,
                "size": supply["size"],
                "sha256_prefix": supply["sha256"][:12],
                "confidence": level,
                "rationale": codes,
            })
        else:
            rows.append({
                "token": demand_row["token"],
                "ic_judgment": demand_row["judgment"],
                "tier": tier,
                "candidate": ";".join(str(n) for n in numbers),
                "number": "",
                "size": "",
                "sha256_prefix": "",
                "confidence": "UNKNOWN" if tier == "D" else "AMBIGUOUS",
                "rationale": "no-normalized-match" if tier == "D"
                             else "multiple-normalized-matches",
            })
    return rows, index, matched_numbers


def self_test():
    manifest = [
        {"source": "odm_a", "path": "firmware/10_Foo_RTP.bin",
         "size": "100", "sha256": "a" * 64},
        {"source": "odm_a", "path": "firmware/11_bar_RTP.bin",
         "size": "100", "sha256": "b" * 64},
        {"source": "odm_a", "path": "firmware/12_bazQux_RTP.bin",
         "size": "100", "sha256": "c" * 64},
        {"source": "odm_a", "path": "firmware/521_Out_RTP.bin",
         "size": "100", "sha256": "d" * 64},
        {"source": "vendor_a", "path": "firmware/13_Foo_RTP.bin",
         "size": "100", "sha256": "e" * 64},
    ]
    demand = [
        {"token": "Foo_RTP.bin", "judgment": "RENAMED-CANDIDATE"},
        {"token": "bar_rtp.bin", "judgment": "RENAMED-CANDIDATE"},
        {"token": "baz_qux_rtp.bin", "judgment": "WAVEFORM-RENAMED-OR-ABSENT"},
        {"token": "Out_RTP.bin", "judgment": "RENAMED-CANDIDATE"},
        {"token": "Missing_RTP.bin", "judgment": "WAVEFORM-RENAMED-OR-ABSENT"},
    ]
    rows, _, _ = build_rows(demand, manifest)
    got = [(r["tier"], r["confidence"]) for r in rows]
    want = [("A", "HIGH"), ("B", "MEDIUM-HIGH"), ("C", "CANDIDATE-C"),
            ("A", "MEDIUM"), ("D", "UNKNOWN")]
    assert got == want, f"self-test mismatch: {got} != {want}"
    print("self-test PASS (A/B/C/D tiers, outlier downgrade, vendor excluded)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--out", help="write per-item TSV to this path")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0

    intersection = load_tsv(INTERSECTION)
    manifest = load_tsv(MANIFEST)
    rows, index, matched = build_rows(intersection, manifest)

    tiers = Counter(r["tier"] for r in rows)
    cand = [r for r in rows if r["ic_judgment"] == "RENAMED-CANDIDATE"]
    print(f"demand haptic RTP tokens: {len(rows)}")
    print(f"tiers: {dict(sorted(tiers.items()))}")
    print(f"RENAMED-CANDIDATE: {len(cand)} "
          f"confidence={dict(Counter(r['confidence'] for r in cand))}")
    print(f"numbered odm RTP supply: {len(index)} "
          f"matched={len(matched)} unmatched={len(index) - len(matched)}")
    for path in (INTERSECTION, MANIFEST):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        print(f"input {path.relative_to(ROOT)} sha256={digest}")

    # Regression anchors from the 2026-12-24 IC/GI inputs. If inputs are
    # regenerated these must be re-derived, not silently relaxed.
    assert len(rows) == 168, len(rows)
    assert tiers == {"A": 50, "B": 3, "C": 103, "D": 12}, tiers
    assert len(cand) == 53
    assert Counter(r["confidence"] for r in cand) == {
        "HIGH": 49, "MEDIUM-HIGH": 3, "MEDIUM": 1}
    assert len(index) == 195 and len(matched) == 156

    if args.out:
        fields = ["token", "ic_judgment", "tier", "candidate", "number",
                  "size", "sha256_prefix", "confidence", "rationale"]
        with open(args.out, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields, delimiter="\t")
            writer.writeheader()
            writer.writerows(rows)
        print(f"wrote {args.out} ({len(rows)} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
