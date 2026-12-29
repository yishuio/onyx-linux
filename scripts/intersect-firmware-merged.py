#!/usr/bin/env python3
# ONYX-LINUX firmware demand x merged supply intersection (LM).
#
# Reruns the IC 369-token intersection (BO sec.5-6) against the
# merged supply: vendor_a+odm_a (GI manifest) plus the four
# independent images NON-HLOS/BTFM/MODEM-FW/dspso (IW manifest).
# Reuses scripts/intersect-firmware-manifest.py classification
# verbatim (imported, not copied) so classes stay comparable;
# only post-adjusts judgment labels that named the now-searched
# independent images as the expected location:
#   ONYX-EXPECTED-ELSEWHERE      -> ONYX-UNRESOLVED-AFTER-MERGED
#   EXPECTED-INDEPENDENT-IMAGE   -> REMOTE-UNRESOLVED-AFTER-MERGED
# (still absent from all six searched sources; other sources such
# as mi_ext/product/system/persist/tz were not inventoried, so
# this is not a true-missing verdict). SUPPLIED-AMBIG rows whose
# multi-hash hits split kiwi (other chip, prohibited) vs wcn7750
# get the take-wcn7750 resolution recorded in the judgment field;
# the class stays SUPPLIED-AMBIG until layout定版 (BO sec.5.2).
#
# Independent outputs; IC originals are never overwritten:
#   firmware/firmware-intersection-merged.tsv
#   firmware/firmware-intersection-merged-reverse.tsv
#   firmware/firmware-intersection-merged.json
# Reverse table: IC-comparable vendor/odm firmware/ unhit rows
# (same rule as IC) plus IW files not exact-hit by demand or the
# onyx subset, grouped (template instances do NOT count as hits
# in the IW view; mdt .bNN segments are companion supply).
# Also enumerates .mdt segment sets (BO sec.6.4) and the class
# transitions versus the IC TSV.
# Exit: 0 = counts close (NOT supply closure; R-070 per BO sec.6
# is judged in the LM document), 1 = failure, 2 = usage/input.
# Host-side read-only; never touches a device or package scripts.
import argparse
import csv
import hashlib
import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path, PurePosixPath

TOOL = "intersect-firmware-merged.py"
VERSION = "1.0.0"
ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CLOSURE = ROOT / "docs/hardware/FIRMWARE_CLOSURE_2026-12-24.md"
DEFAULT_MANIFESTS = [ROOT / "firmware/vendor-odm-manifest.tsv",
                     ROOT / "firmware/independent-images-manifest.tsv"]
DEFAULT_IC_TSV = ROOT / "firmware/firmware-intersection.tsv"
DEFAULT_OUT = ROOT / "firmware"
IW_SOURCES = {"NON-HLOS", "BTFM", "MODEM-FW", "dspso"}
JUDGMENT_REMAP = {
    "ONYX-EXPECTED-ELSEWHERE": "ONYX-UNRESOLVED-AFTER-MERGED",
    "EXPECTED-INDEPENDENT-IMAGE": "REMOTE-UNRESOLVED-AFTER-MERGED",
}
MDT_SETS = ["adsp", "cdsp", "modem", "wcnss", "wpss", "slpi",
            "spss1t", "adsp_dtb", "cdsp_dtb", "modem_dtb"]


def load_ic():
    spec = importlib.util.spec_from_file_location(
        "intersect_ic", ROOT / "scripts/intersect-firmware-manifest.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def adjust(row):
    if row["class"] == "MISSING" and row["judgment"] in JUDGMENT_REMAP:
        row["judgment"] = JUDGMENT_REMAP[row["judgment"]]
    if row["class"] == "SUPPLIED-AMBIG":
        dirs = {str(PurePosixPath(h["path"]).parent)
                for h in row["_hits"]}
        if any(d.endswith("kiwi") for d in dirs) and \
                any(d.endswith("wcn7750") for d in dirs):
            row["judgment"] = ("multi-hash-exact;take-wcn7750;"
                               "kiwi-prohibited")
    return row


def mdt_enumeration(supply_rows):
    out = {}
    for name in MDT_SETS:
        hits = [r for r in supply_rows
                if re.fullmatch(re.escape(name) + r"\.(mdt|b\d+)",
                                PurePosixPath(r["path"]).name)]
        head = [r for r in hits if r["path"].endswith(".mdt")]
        segs = [r for r in hits if re.search(r"\.b\d+$", r["path"])]
        out[name] = {
            "mdt": [f"{r['source']}:{r['path']}[{r['size']}]"
                    for r in head],
            "segments": len(segs),
            "segment_ids": sorted(
                PurePosixPath(r["path"]).suffix for r in segs),
            "total_bytes_incl_mdt": sum(int(r["size"]) for r in hits),
        }
    return out


def iw_group(r):
    p = r["path"]
    if p.startswith("image/wcn7750/"):
        return "wcn7750-remainder"
    if p.startswith("image/kiwi/"):
        return "kiwi-other-chip-prohibited"
    if p.startswith("image/modem_pr/"):
        return "modem_pr-mcfg"
    if re.match(r"image/(hmt|hmtnv)", p):
        return "hmt-prohibited"
    if p.startswith("image/orn"):
        return "orn-extra"
    if re.match(r"image/[^/]+\.b\d+$", p):
        return "mdt-segment-companion"
    if p.startswith(("adsp/", "cdsp/")):
        return "dspso-userspace-so"
    return "other"


def run(ic, demand, supply_rows, ic_rows):
    supply = ic.Supply(supply_rows)
    rows_out = []
    for token, requesters in demand:
        cls, judgment, hits = ic.classify(token, requesters, supply)
        rows_out.append(adjust({
            "token": token, "requesters": ",".join(requesters),
            "class": cls, "judgment": judgment,
            "hits": ic.fmt_hits(hits), "_hits": hits}))
    counts = Counter(r["class"] for r in rows_out)
    assert sum(counts.values()) == len(demand), "count closure failed"
    judgments = Counter(r["judgment"] for r in rows_out
                        if r["class"] == "MISSING")
    demand_map = dict(demand)
    subset = []
    for token in ic.ONYX_SUBSET:
        req = demand_map.get(token, ["(closure-sec3/4)"])
        cls, judgment, hits = ic.classify(token, req, supply)
        row = adjust({"token": token, "class": cls,
                      "judgment": judgment, "hits": ic.fmt_hits(hits),
                      "_hits": hits})
        subset.append(row)
    # reverse: IC-comparable firmware/ view (IC rule, template hits
    # count) + IW strict view (exact demand/subset hits only).
    unhit_fw, groups_fw = ic.reverse_table(demand, supply, rows_out)
    exact_hit = set()
    for row in rows_out + subset:
        if row["class"] in ("SUPPLIED", "SUPPLIED-AMBIG",
                            "PERSIST-ONLY", "OUT-OF-SCOPE"):
            for h in row["_hits"]:
                exact_hit.add((h["source"], h["path"]))
    iw_unhit = [r for r in supply_rows
                if r["source"] in IW_SOURCES
                and (r["source"], r["path"]) not in exact_hit]
    iw_groups = Counter(iw_group(r) for r in iw_unhit)
    transitions = []
    for row in rows_out:
        old = ic_rows.get(row["token"])
        if old and old["class"] != row["class"]:
            transitions.append({
                "token": row["token"], "ic_class": old["class"],
                "merged_class": row["class"],
                "judgment": row["judgment"], "hits": row["hits"]})
    templates = {r["token"]: len(r["_hits"]) for r in rows_out
                 if r["class"] == "TEMPLATE-INST"}
    summary = {
        "tool": TOOL, "version": VERSION,
        "verdict": "MERGED_INTERSECTION_DONE_SUPPLY_UNCLOSED",
        "scope": "vendor_a+odm_a+NON-HLOS+BTFM+MODEM-FW+dspso; "
                 "mi_ext/product/system/persist/tz not inventoried; "
                 "R-070 judged per BO sec.6 in LM document",
        "demand_total": len(demand),
        "supply_file_symlink_by_source": dict(sorted(Counter(
            r["source"] for r in supply_rows).items())),
        "class_counts": dict(sorted(counts.items())),
        "missing_judgments": dict(sorted(judgments.items())),
        "transitions_vs_ic": transitions,
        "onyx_subset_counts": dict(sorted(
            Counter(s["class"] for s in subset).items())),
        "onyx_subset": [{k: s[k] for k in
                         ("token", "class", "judgment", "hits")}
                        for s in subset],
        "template_instance_counts": templates,
        "mdt_segment_sets": mdt_enumeration(supply_rows),
        "reverse_firmware_unhit_ic_rule": len(unhit_fw),
        "reverse_firmware_groups_ic_rule": dict(sorted(
            groups_fw.items())),
        "reverse_iw_unhit_strict": len(iw_unhit),
        "reverse_iw_groups_strict": dict(sorted(iw_groups.items())),
    }
    return rows_out, unhit_fw, iw_unhit, summary


def write_outputs(out_dir, rows_out, unhit_fw, iw_unhit, summary):
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "firmware-intersection-merged.tsv", "w",
              newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["token", "requesters", "class", "judgment", "hits"])
        for r in rows_out:
            w.writerow([r["token"], r["requesters"], r["class"],
                        r["judgment"], r["hits"]])
    with open(out_dir / "firmware-intersection-merged-reverse.tsv",
              "w", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["view", "group", "source", "path", "size",
                    "sha256", "link_target", "type"])
        for r in unhit_fw:
            w.writerow(["firmware-ic-rule", "", r["source"], r["path"],
                        r["size"], r["sha256"], r["link_target"],
                        r["type"]])
        for r in iw_unhit:
            w.writerow(["iw-strict", iw_group(r), r["source"],
                        r["path"], r["size"], r["sha256"],
                        r["link_target"], r["type"]])
    with open(out_dir / "firmware-intersection-merged.json", "w") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
        f.write("\n")


def self_test(ic):
    demand = [("bdwlan.elf", ["icnss2.ko"]),
              ("wcn7750/athwlan.bin", ["icnss2.ko"]),
              ("wcnss.mdt", ["qcom_q6v5_pas.ko"]),
              ("ornbtfw10.mbn", ["(closure-sec3/4)"])]
    def row(src, path, size="1", sha="aa"):
        return {"source": src, "path": path, "size": size,
                "sha256": sha, "link_target": "", "type": "file"}
    supply = [row("NON-HLOS", "image/kiwi/bdwlan.elf", sha="aa"),
              row("NON-HLOS", "image/wcn7750/bdwlan.elf", sha="bb"),
              row("BTFM", "image/ornbtfw10.mbn"),
              row("NON-HLOS", "image/adsp.mdt"),
              row("NON-HLOS", "image/adsp.b00"),
              row("BTFM", "image/hmtbtfw20.tlv")]
    rows_out, unhit_fw, iw_unhit, summary = run(
        ic, demand, supply,
        {"bdwlan.elf": {"class": "MISSING"}})
    got = {r["token"]: (r["class"], r["judgment"]) for r in rows_out}
    assert got["bdwlan.elf"] == (
        "SUPPLIED-AMBIG",
        "multi-hash-exact;take-wcn7750;kiwi-prohibited"), got
    assert got["wcn7750/athwlan.bin"] == (
        "MISSING", "ONYX-UNRESOLVED-AFTER-MERGED"), got
    assert got["wcnss.mdt"] == (
        "MISSING", "REMOTE-UNRESOLVED-AFTER-MERGED"), got
    assert got["ornbtfw10.mbn"][0] == "SUPPLIED", got
    assert summary["mdt_segment_sets"]["adsp"]["segments"] == 1
    assert summary["transitions_vs_ic"][0]["token"] == "bdwlan.elf"
    groups = summary["reverse_iw_groups_strict"]
    assert groups.get("hmt-prohibited") == 1, groups
    assert groups.get("mdt-segment-companion") == 1, groups
    print("self-test PASS (ambig resolution, judgment remap, "
          "mdt enumeration, transitions, iw reverse groups)")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--closure", type=Path, default=DEFAULT_CLOSURE)
    ap.add_argument("--manifest", type=Path, action="append",
                    dest="manifests")
    ap.add_argument("--ic-tsv", type=Path, default=DEFAULT_IC_TSV)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--no-write", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    ic = load_ic()
    if args.self_test:
        return self_test(ic)
    manifests = args.manifests or DEFAULT_MANIFESTS
    try:
        closure_text = args.closure.read_text()
        demand = ic.parse_demand(closure_text)
        supply_rows, inputs = [], []
        for path in manifests:
            text = path.read_text()
            rows = ic.parse_manifest(text)
            supply_rows += rows
            inputs.append({
                "manifest": str(path),
                "manifest_sha256": hashlib.sha256(
                    text.encode()).hexdigest(),
                "rows_file_symlink": len(rows)})
        with open(args.ic_tsv, newline="") as f:
            ic_rows = {r["token"]: r
                       for r in csv.DictReader(f, delimiter="\t")}
    except (OSError, ValueError) as e:
        print(f"input error: {e}", file=sys.stderr)
        return 2
    rows_out, unhit_fw, iw_unhit, summary = run(
        ic, demand, supply_rows, ic_rows)
    summary["inputs"] = {
        "closure": str(args.closure),
        "closure_sha256": hashlib.sha256(
            closure_text.encode()).hexdigest(),
        "manifests": inputs,
        "ic_tsv": str(args.ic_tsv),
        "ic_tsv_sha256": hashlib.sha256(
            args.ic_tsv.read_bytes()).hexdigest(),
    }
    if not args.no_write:
        write_outputs(args.out_dir, rows_out, unhit_fw, iw_unhit,
                      summary)
    print(json.dumps({k: summary[k] for k in (
        "verdict", "demand_total", "class_counts",
        "missing_judgments", "onyx_subset_counts",
        "template_instance_counts",
        "reverse_firmware_unhit_ic_rule",
        "reverse_iw_unhit_strict", "reverse_iw_groups_strict")},
        indent=2, ensure_ascii=False))
    print(f"transitions_vs_ic={len(summary['transitions_vs_ic'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
