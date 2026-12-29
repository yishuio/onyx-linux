#!/usr/bin/env python3
# ONYX-LINUX firmware demand x supply intersection (UNVERIFIED, host-side).
#
# Implements docs/hardware/VENDOR_SUPPLY_2026-12-24.md (BO) sec.5-6
# for the supply sources that exist so far: vendor_a + odm_a only
# (firmware/vendor-odm-manifest.tsv, parallel GI). Independent images
# (NON-HLOS/BTFM/MODEM-FW/dspso) have no member manifest yet, so a
# MISSING verdict here means "absent from vendor/odm", never "absent
# from the package"; every MISSING row carries a judgment subclass
# (expected-elsewhere / other-device residue / renamed candidate /
# unresolved) per BO sec.5.2. R-070 stays open until those sources
# are inventoried and intersected too.
#
# Demand: the 369 unique tokens in FIRMWARE_CLOSURE_2026-12-24.md
# sec.6 (632 canonical .ko string scan), parsed from that document
# so the table cannot drift from its source. Classes (BO sec.5.2,
# exactly one per token, precedence top-down):
#   PERSIST-ONLY    wlan_mac forms (symlink into persist; value is
#                   per-device, sample value must never be reused)
#   TEMPLATE-INST   %-template tokens; instances enumerated in the
#                   JSON summary, not mixed into the 369 count
#   OUT-OF-SCOPE    camera/video/other-PA requesters only (first
#                   release OUT; supply existence still recorded)
#   SUPPLIED        EXACT path-suffix hit, unique or same-hash;
#                   symlink hits recorded with their target
#   SUPPLIED-AMBIG  EXACT hits with differing hashes, or BASENAME-
#                   only hits (directory differs; adaptation needed)
#   MISSING         no same-name hit in vendor/odm (judgment given;
#                   numbered-prefix RTP renames are candidates only,
#                   never upgraded to SUPPLIED without a proven
#                   name-mapping)
# Six-class counts must sum to the demand total (BO sec.6.3) or the
# run fails. Also emits the onyx-subset verdicts (closure sec.3 +
# sec.4 bluetooth) and the reverse table (BO sec.5.4): firmware/
# supply entries hit by no demand token, grouped.
#
# Outputs (paths/sizes/hashes only, no proprietary content):
#   firmware/firmware-intersection.tsv          one row per token
#   firmware/firmware-intersection-reverse.tsv  unhit firmware/ rows
#   firmware/firmware-intersection.json         summary + templates
# Options: --closure PATH --manifest PATH --out-dir DIR --no-write
#          --self-test (synthetic fixtures; proves it can fail)
# Exit: 0 = intersection computed and counts close (NOT supply
# closure; verdict field says so), 1 = count/input failure,
# 2 = usage error. Host-side read-only w.r.t. device/package;
# never touches a device, never runs package scripts.
import argparse
import csv
import hashlib
import io
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath

TOOL = "intersect-firmware-manifest.py"
VERSION = "1.0.0"
ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CLOSURE = ROOT / "docs/hardware/FIRMWARE_CLOSURE_2026-12-24.md"
DEFAULT_MANIFEST = ROOT / "firmware/vendor-odm-manifest.tsv"
DEFAULT_OUT = ROOT / "firmware"

PERSIST_TOKENS = {"wlan_mac.bin", "wlan/qca_cld/wcn7750/wlan_mac.bin"}
OUT_REQUESTERS = {"camera.ko", "msm-eva.ko", "msm_video.ko",
                  "cs40l26-core.ko", "snd-soc-cs40l26.ko",
                  "cs35l43_dlkm.ko", "tas25xx_dlkm.ko"}
# onyx subset: closure sec.3 rows expanded + sec.4 bluetooth pair.
ONYX_SUBSET = [
    "gen80600_gmu.bin",
    "wcn7750/athwlan.bin", "wcn7750/athsetup.bin",
    "wlan/qca_cld/wcn7750/WCNSS_qcom_cfg.ini",
    "wifi_module_param.ini", "config.ini",
    "wlan/qca_cld/wcn7750/wlan_mac.bin",
    "bd_o10u.elf", "bd_o10ugl.elf", "bd_o10uin.elf",
    "bdwlan.bin", "bdwlan.elf", "phy_ucode.elf", "aux_ucode.elf",
    "regdb_xiaomi.bin", "qdss_trace_config.cfg",
    "novatek_nt38771_o10u_fw_tm.bin", "novatek_nt38771_o10u_fw_csot.bin",
    "novatek_nt38771_o10u_mp_tm.bin", "novatek_nt38771_o10u_mp_csot.bin",
    "o10u_nova_tm_thp_config.ini", "o10u_nova_csot_thp_config.ini",
    "aw882xx_acf.bin",
    "aw882xx_pid_1852_monitor.bin", "aw882xx_pid_2013_monitor.bin",
    "aw882xx_pid_2032_monitor.bin", "aw882xx_pid_2055_monitor.bin",
    "aw882xx_pid_2055a_monitor.bin", "aw882xx_pid_2071_monitor.bin",
    "aw882xx_pid_2113_monitor.bin", "aw882xx_pid_2308_monitor.bin",
    "sipa.bin",
    "adsp.mdt", "cdsp.mdt", "modem.mdt", "wcnss.mdt", "wpss.mdt",
    "slpi.mdt", "soccp.mbn", "adsp_dtb.mdt", "cdsp_dtb.mdt",
    "modem_dtb.mdt", "spss1t.mdt", "Q6-SFR.bin", "lt9611uxc_fw.bin",
    "aw8697_haptic.bin", "aw8697_haptic_nv.bin",
    "ornbtfw10.mbn", "ornnv10.bin",
]
WIFI_ONYX = {"bdwlan.bin", "bdwlan.elf", "phy_ucode.elf",
             "aux_ucode.elf", "regdb_xiaomi.bin",
             "qdss_trace_config.cfg", "config.ini",
             "wifi_module_param.ini"}


def parse_demand(text):
    m = re.search(r"## 6\..*?```\n(.*?)```", text, re.S)
    if not m:
        raise ValueError("closure sec.6 token block not found")
    demand = []
    seen = set()
    for line in m.group(1).strip().splitlines():
        if " | " not in line:
            raise ValueError(f"bad demand line: {line!r}")
        token, requesters = line.split(" | ", 1)
        token = token.strip()
        if token in seen:
            raise ValueError(f"duplicate demand token: {token}")
        seen.add(token)
        demand.append((token, [r.strip() for r in requesters.split(",")]))
    return demand


def parse_manifest(text):
    rows = list(csv.DictReader(io.StringIO(text), delimiter="\t"))
    need = {"source", "path", "size", "sha256", "link_target", "type"}
    if not rows or not need.issubset(rows[0].keys()):
        raise ValueError("manifest header missing BO sec.4 columns")
    return [r for r in rows if r["type"] != "dir"]


def template_regex(token):
    out, i = [], 0
    while i < len(token):
        if token.startswith("%08x", i):
            out.append(r"[0-9a-fA-F]{8}"); i += 4
        elif token.startswith("%s", i):
            out.append(r".+"); i += 2
        elif token.startswith("%d", i):
            out.append(r"[0-9]+"); i += 2
        elif token[i] == "%":
            out.append(r".+"); i += 1
        else:
            out.append(re.escape(token[i])); i += 1
    return re.compile("^" + "".join(out) + "$")


class Supply:
    def __init__(self, rows):
        self.rows = rows
        self.by_basename = defaultdict(list)
        self.renamed = defaultdict(list)  # lower name -> numbered rows
        for r in rows:
            base = PurePosixPath(r["path"]).name
            self.by_basename[base].append(r)
            m = re.match(r"^[0-9]+_(.+)$", base)
            if m:
                self.renamed[m.group(1).lower()].append(r)

    def exact(self, token):
        return [r for r in self.by_basename.get(
            PurePosixPath(token).name, [])
            if r["path"] == token or r["path"].endswith("/" + token)]

    def basename_only(self, token):
        ex = {id(r) for r in self.exact(token)}
        return [r for r in self.by_basename.get(
            PurePosixPath(token).name, []) if id(r) not in ex]

    def renamed_candidates(self, token):
        return self.renamed.get(
            PurePosixPath(token).name.lower(), [])


def fmt_hits(hits):
    return ";".join(
        f"{r['source']}:{r['path']}"
        + (f"->{r['link_target']}" if r["type"] == "symlink"
           else f"[{r['size']}]")
        for r in hits)


def missing_judgment(token, requesters, renamed):
    req = set(requesters)
    if renamed:
        return "RENAMED-CANDIDATE"
    if token.startswith("aw882xx_pid_"):
        return "ONYX-UNRESOLVED"
    if token in ("ornbtfw10.mbn", "ornnv10.bin"):
        return "EXPECTED-INDEPENDENT-IMAGE"  # BTFM, closure sec.4
    if token == "aw8697_haptic_nv.bin":
        return "NV-UNRESOLVED"
    if req & {"qcom_q6v5_pas.ko", "qcom_spss.ko", "mhi.ko"}:
        return "EXPECTED-INDEPENDENT-IMAGE"
    if "o10u" in token or token.startswith("wcn7750/") \
            or token in WIFI_ONYX:
        return "ONYX-EXPECTED-ELSEWHERE"
    if req & {"cnss2.ko", "icnss2.ko", "qca_cld3_wcn7750.ko"}:
        return "OTHER-DEVICE-RESIDUE"
    if req == {"msm_kgsl.ko"}:
        return "OTHER-GEN-RESIDUE"
    if req & {"aw8697-haptic.ko", "si_haptic.ko"}:
        return "WAVEFORM-RENAMED-OR-ABSENT"
    if token.startswith("novatek_ts_"):
        return "GENERIC-FALLBACK-ABSENT"
    if req == {"msm_drm.ko"}:
        return "DISPLAY-UNRESOLVED"
    if req == {"lt9611uxc.ko"}:
        return "ASSEMBLY-UNKNOWN"
    return "UNRESOLVED"


def classify(token, requesters, supply):
    """Return (class, judgment, hits)."""
    exact = supply.exact(token)
    if token in PERSIST_TOKENS:
        return "PERSIST-ONLY", "persist-symlink" if exact else \
            "persist-expected", exact
    if "%" in token:
        rx = template_regex(PurePosixPath(token).name)
        inst = [r for r in supply.rows
                if rx.match(PurePosixPath(r["path"]).name)]
        return "TEMPLATE-INST", f"instances={len(inst)}", inst
    if set(requesters) <= OUT_REQUESTERS:
        return "OUT-OF-SCOPE", "supplied" if exact else "absent", exact
    if exact:
        hashes = {r["sha256"] for r in exact if r["type"] == "file"}
        if len(hashes) > 1:
            return "SUPPLIED-AMBIG", "multi-hash-exact", exact
        kind = "symlink" if all(r["type"] == "symlink" for r in exact) \
            else "file"
        return "SUPPLIED", f"exact-{kind}", exact
    base = supply.basename_only(token)
    if base:
        return "SUPPLIED-AMBIG", "basename-only", base
    renamed = supply.renamed_candidates(token)
    return "MISSING", missing_judgment(token, requesters, renamed), renamed


def reverse_table(demand, supply, rows_out):
    hit_paths = set()
    for row in rows_out:
        if row["class"] == "MISSING":
            continue  # renamed candidates are not proven hits
        for hit in row["_hits"]:
            hit_paths.add((hit["source"], hit["path"]))
    # template instances also count as hit (already in _hits);
    # numbered renamed candidates do NOT: mapping unproven.
    unhit = [r for r in supply.rows
             if r["path"].startswith("firmware/")
             and (r["source"], r["path"]) not in hit_paths]
    def group(r):
        base = PurePosixPath(r["path"]).name
        if re.match(r"^[0-9]+_.*_RTP\.bin$", base, re.I) or \
                re.match(r"^[0-9]+_.*_rtp\.bin$", base):
            return "rtp-numbered-waveform"
        if base.startswith("CAMERA_ICP"):
            return "camera-icp-segment"
        if base.startswith(("evass", "vpu")):
            return "eva-vpu"
        if base.startswith(("gen", "gmu_")):
            return "gpu-other-gen"
        if "/wlan/qca_cld/" in r["path"]:
            return "wlan-other-chip-symlink"
        return "other"
    groups = Counter(group(r) for r in unhit)
    return unhit, groups


def run(demand, supply_rows):
    supply = Supply(supply_rows)
    rows_out = []
    for token, requesters in demand:
        cls, judgment, hits = classify(token, requesters, supply)
        rows_out.append({
            "token": token, "requesters": ",".join(requesters),
            "class": cls, "judgment": judgment,
            "hits": fmt_hits(hits), "_hits": hits})
    counts = Counter(r["class"] for r in rows_out)
    assert sum(counts.values()) == len(demand), "count closure failed"
    judgments = Counter(r["judgment"] for r in rows_out
                        if r["class"] == "MISSING")
    per_requester = {}
    for token, requesters in demand:
        cls = next(r["class"] for r in rows_out if r["token"] == token)
        for q in requesters:
            per_requester.setdefault(q, Counter())[cls] += 1
    subset = []
    demand_map = dict(demand)
    for token in ONYX_SUBSET:
        req = demand_map.get(token, ["(closure-sec3/4)"])
        cls, judgment, hits = classify(token, req, supply)
        subset.append({"token": token, "class": cls,
                       "judgment": judgment, "hits": fmt_hits(hits)})
    unhit, groups = reverse_table(demand, supply, rows_out)
    templates = {r["token"]: [f"{h['source']}:{h['path']}"
                              for h in r["_hits"]]
                 for r in rows_out if r["class"] == "TEMPLATE-INST"}
    summary = {
        "tool": TOOL, "version": VERSION,
        "verdict": "INTERSECTION_DONE_SUPPLY_UNCLOSED",
        "scope": "vendor_a+odm_a only; NON-HLOS/BTFM/MODEM-FW/dspso "
                 "not yet inventoried; R-070 remains open",
        "demand_total": len(demand),
        "class_counts": dict(sorted(counts.items())),
        "missing_judgments": dict(sorted(judgments.items())),
        "per_requester": {k: dict(sorted(v.items()))
                          for k, v in sorted(per_requester.items())},
        "onyx_subset_counts": dict(sorted(
            Counter(s["class"] for s in subset).items())),
        "onyx_subset": subset,
        "template_instances": templates,
        "reverse_firmware_unhit": len(unhit),
        "reverse_groups": dict(sorted(groups.items())),
    }
    return rows_out, unhit, summary


def write_outputs(out_dir, rows_out, unhit, summary):
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "firmware-intersection.tsv", "w",
              newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["token", "requesters", "class", "judgment", "hits"])
        for r in rows_out:
            w.writerow([r["token"], r["requesters"], r["class"],
                        r["judgment"], r["hits"]])
    with open(out_dir / "firmware-intersection-reverse.tsv", "w",
              newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["source", "path", "size", "sha256",
                    "link_target", "type"])
        for r in unhit:
            w.writerow([r["source"], r["path"], r["size"],
                        r["sha256"], r["link_target"], r["type"]])
    with open(out_dir / "firmware-intersection.json", "w") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
        f.write("\n")


def self_test():
    demand = [("a.bin", ["x.ko"]), ("dir/b.ini", ["x.ko"]),
              ("c.bin", ["x.ko"]), ("d.bin", ["x.ko"]),
              ("wlan_mac.bin", ["x.ko"]), ("%s.mdt", ["y.ko"]),
              ("e_RTP.bin", ["aw8697-haptic.ko"]),
              ("CAMERA_ICP.elf", ["camera.ko"]),
              ("f.bin", ["x.ko"])]
    def row(src, path, size="1", sha="aa", link="", typ="file"):
        return {"source": src, "path": path, "size": size,
                "sha256": sha, "link_target": link, "type": typ}
    supply = [row("vendor_a", "firmware/a.bin"),
              row("vendor_a", "etc/b.ini"),  # basename-only for dir/b
              row("vendor_a", "firmware/c.bin", sha="aa"),
              row("odm_a", "firmware/c.bin", sha="bb"),  # multi-hash
              row("vendor_a", "firmware/wlan_mac.bin", size="0",
                  sha="", link="/mnt/vendor/persist/wlan_mac.bin",
                  typ="symlink"),
              row("odm_a", "firmware/9_e_RTP.bin"),
              row("vendor_a", "firmware/CAMERA_ICP.elf"),
              row("vendor_a", "firmware/adsp.mdt"),
              row("vendor_a", "firmware/unhit.bin")]
    rows_out, unhit, summary = run(demand, supply)
    got = {r["token"]: (r["class"], r["judgment"]) for r in rows_out}
    expect = {
        "a.bin": ("SUPPLIED", "exact-file"),
        "dir/b.ini": ("SUPPLIED-AMBIG", "basename-only"),
        "c.bin": ("SUPPLIED-AMBIG", "multi-hash-exact"),
        "d.bin": ("MISSING", "UNRESOLVED"),
        "wlan_mac.bin": ("PERSIST-ONLY", "persist-symlink"),
        "%s.mdt": ("TEMPLATE-INST", "instances=1"),
        "e_RTP.bin": ("MISSING", "RENAMED-CANDIDATE"),
        "CAMERA_ICP.elf": ("OUT-OF-SCOPE", "supplied"),
        "f.bin": ("MISSING", "UNRESOLVED"),
    }
    assert got == expect, f"{got} != {expect}"
    assert sum(summary["class_counts"].values()) == len(demand)
    assert any(r["path"] == "firmware/unhit.bin" for r in unhit)
    assert any(r["path"] == "firmware/9_e_RTP.bin" for r in unhit), \
        "renamed candidate must stay in reverse table"
    for bad in ("no block here", "## 6. x\n```\na.bin | x.ko\n"
                "a.bin | x.ko\n```"):
        try:
            parse_demand(bad)
            raise AssertionError("bad demand accepted")
        except ValueError:
            pass
    print("self-test PASS (9 tokens, 6 classes exercised, "
          "reverse + failure cases ok)")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--closure", type=Path, default=DEFAULT_CLOSURE)
    ap.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--no-write", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    try:
        closure_text = args.closure.read_text()
        manifest_text = args.manifest.read_text()
        demand = parse_demand(closure_text)
        supply_rows = parse_manifest(manifest_text)
    except (OSError, ValueError) as e:
        print(f"input error: {e}", file=sys.stderr)
        return 2
    rows_out, unhit, summary = run(demand, supply_rows)
    summary["inputs"] = {
        "closure": str(args.closure),
        "closure_sha256": hashlib.sha256(
            closure_text.encode()).hexdigest(),
        "manifest": str(args.manifest),
        "manifest_sha256": hashlib.sha256(
            manifest_text.encode()).hexdigest(),
        "manifest_rows_file_symlink": len(supply_rows),
    }
    if not args.no_write:
        write_outputs(args.out_dir, rows_out, unhit, summary)
    print(json.dumps({k: summary[k] for k in
                      ("verdict", "demand_total", "class_counts",
                       "missing_judgments", "onyx_subset_counts",
                       "reverse_firmware_unhit", "reverse_groups")},
                     indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
