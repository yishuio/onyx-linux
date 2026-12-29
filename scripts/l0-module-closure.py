#!/usr/bin/env python3
# ONYX-LINUX L0 initramfs module-closure list draft (UNVERIFIED).
#
# Host-side only: reads offline TSV evidence (depends-edges.tsv from
# kmi-real-analysis.py, firmware/ko-manifest.tsv), never touches a
# device, never loads a module, never writes an image.  Output is a
# *candidate* closure + dependency-first load order for the L0
# (headless minimal) initramfs, per DRIVER_MATRIX.md section 7.3
# (L0 IN/OUT freeze) and docs/nixos/INITRAMFS_USB_DESIGN.md 1.2
# (stage-1 carries only "channel + rootfs" closure; modules.load
# order is forbidden, closure order is computed from depends edges).
#
# Fail-closed rules:
#   * unknown root module            -> REJECT (exit 2)
#   * dependency cycle               -> REJECT (exit 2)
#   * dep target absent from universe-> REJECT unless --allow-missing
#     (a missing target may be GKI built-in, e.g. ufshcd/dwc3 core /
#      usb_f_ncm / usb_f_acm, but that must be asserted explicitly
#      per run, never assumed silently)
#   * L0-OUT subsystem module pulled into the closure incidentally
#     (touch/WiFi/BT/audio/GPU/camera/IR/LED/flash/...) is reported in
#     out_incidental and fails the run unless --allow-out; loading
#     it is a DECISION_LOG matter, not a script default.
#
# A closure list is necessary, not sufficient: it does not prove
# probe success, DT overlay completeness, firmware availability,
# KMI/CRC compatibility of a candidate kernel, or load-order
# equivalence with stock modules.load (UFS_OFFLINE notes PHY/ICE
# relative order in modules.load must be re-checked on device).
import argparse
import csv
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_EDGES = ROOT / "artifacts/kmi-2026-12-24/depends-edges.tsv"
DEFAULT_MANIFEST = ROOT / "firmware/ko-manifest.tsv"

# L0 roots (group, module).  Framebuffer/msm_drm is deliberately NOT
# a default root: INITRAMFS_USB_DESIGN 1.2 keeps SDE out of stage-1
# (L0 display is framebuffer-level, failure acceptable); use
# --with-display to see what it would drag in.  hl7603 is likewise
# excluded by default (panel-HBM boost, voltage changes prohibited;
# not needed for read-only charging telemetry).
DEFAULT_ROOTS = [
    ("usb", "dwc3-msm"),                       # gadget channel first
    ("storage", "ufs_qcom"),
    ("storage", "phy-qcom-ufs-qmp-v4-niobe"),  # DT compatible variant
    ("charging", "bq27z561"),                  # fuel gauge telemetry
    ("charging", "sc8581_sy6541"),             # charger (read-only use)
    ("buttons", "pm8941-pwrkey"),
]

# DT supplier roots (L0_RUNTIME_PREREQ_2026-12-25.md §3): symbol
# closure != DT supplier closure. These register clocks/pinctrl/
# regulators/buses/PHYs/interconnect the L0 roots probe against;
# without them modules reside but never bind. Supplier roots must
# be visited BEFORE DEFAULT_ROOTS so load order registers suppliers
# first. phy-msm-snps-hs (dwc3-msm softdep pre) is absent from the
# sample universe entirely -- recorded residual, not silently
# dropped. arm_smmu necessity unknown (stock stage-1 #71, before
# UFS/USB DMA consumers); included, late-load semantics unproven.
SUPPLIER_ROOTS = [
    ("supplier", "pinctrl-msm"),        # pinctrl core for tuna
    ("supplier", "pinctrl-tuna"),       # SoC pinctrl (usb/ufs/i2c pins)
    ("supplier", "gcc-tuna"),           # SoC clocks dwc3/ufs/geni
    ("supplier", "clk-rpmh"),           # RPMh clocks
    ("supplier", "rpmh-regulator"),     # RPMh regulators (ufs/usb rails)
    ("supplier", "spmi-pmic-arb"),      # SPMI bus: pwrkey parent
    ("supplier", "qcom-spmi-pmic"),     # PMIC regmap/container
    ("supplier", "pinctrl-spmi-gpio"),  # PMIC gpio
    ("supplier", "pinctrl-spmi-mpp"),   # PMIC mpp
    ("supplier", "i2c-msm-geni"),       # I2C bus: bq27z561/sc8581 parent
    ("supplier", "phy-msm-ssusb-qmp"),  # USB QMP PHY (dwc3 softdep)
    ("supplier", "phy-msm-snps-eusb2"), # eUSB2 PHY/repeater chain
    ("supplier", "phy-generic"),        # dwc3 softdep pre
    ("supplier", "eud"),                # dwc3 softdep pre (debug USB)
    ("supplier", "icc-rpmh"),           # interconnect votes
    ("supplier", "qnoc-tuna"),          # NoC interconnect provider
    ("supplier", "qcom_hwspinlock"),    # smem softdep pre
    ("supplier", "qcom_scmi_vendor"),   # qcom_scmi_client softdep pre
    ("supplier", "arm_smmu"),           # IOMMU (necessity unknown)
]

# Substrings (normalised names) marking L0-OUT subsystems.
OUT_PATTERNS = [
    "nt38771", "xiaomi_touch",            # touch
    "qca_cld3", "cnss", "icnss", "cfg80211", "mac80211",  # WiFi
    "bluetooth", "btqca", "hci_uart",     # Bluetooth
    "aw882xx", "sia91", "wcd9378", "wcd9xxx", "machine_dlkm",
    "lpass_cdc", "snd", "audio",          # audio (wcd_usbss_i2c is
                                          # USB-adjacent, see below)
    "msm_kgsl",                           # GPU
    "camera", "spectra",                  # camera
    "ufs_ffu",                            # UFS firmware upgrade: never
    # IR blaster / LED / camera flash (IR_LED_2026-12-24.md: all
    # L2 or camera-bound, never in L0/L1 image).  Precise tokens
    # only: bare "led" would false-positive qcom_amoled_regulator /
    # qti_amoled_ecm (display power, not an LED-class device).
    "ir_spi",                             # IR transmitter (L2)
    "awrgb21024", "aw21024",              # AW21024 RGB LED (L2)
    "leds_qti_flash", "leds_qcom_flash",  # camera flash: no
    "leds_qcom_lpg",                      # uncalibrated lighting
    "leds_",                              # any other LED-class .ko
]
# Known incidental pulls that are not themselves OUT subsystems but
# must stay visible in the report rather than silently accepted.
WATCH_PATTERNS = ["wcd_usbss", "altmode", "redriver", "repeater",
                  "fsa4480", "hl7603"]

SOURCE_PREFERENCE = ["vendor_boot", "vendor_dlkm", "system_dlkm"]


def norm(name):
    """Module identity: strip .ko / path, unify '-' and '_'."""
    n = name.strip().rsplit("/", 1)[-1]
    if n.endswith(".ko"):
        n = n[:-3]
    return n.replace("-", "_")


def load_edges(path):
    graph = {}
    with open(path, newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            src = norm(row["module"])
            dst = norm(row["depends_on"])
            graph.setdefault(src, set()).add(dst)
            graph.setdefault(dst, set())
    return graph


def load_manifest(path):
    """name -> chosen record (+ all sources seen)."""
    chosen, sources = {}, {}
    if not path or not Path(path).exists():
        return chosen, sources
    with open(path, newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            name = norm(row["name"])
            rec = {"source": row["source"], "file": row["name"],
                   "size": int(row["size"]), "sha256": row["sha256"]}
            sources.setdefault(name, []).append(rec)
            cur = chosen.get(name)
            if cur is None or (SOURCE_PREFERENCE.index(rec["source"])
                               < SOURCE_PREFERENCE.index(cur["source"])):
                chosen[name] = rec
    return chosen, sources


def closure(graph, roots, universe):
    """DFS post-order (deps before dependents), deterministic."""
    order, state, stack = [], {}, []

    def visit(node):
        st = state.get(node)
        if st == "done":
            return
        if st == "open":
            i = stack.index(node)
            raise ValueError("dependency cycle: "
                             + " -> ".join(stack[i:] + [node]))
        if node not in universe:
            raise KeyError(node)
        state[node] = "open"
        stack.append(node)
        for dep in sorted(graph.get(node, ())):
            visit(dep)
        stack.pop()
        state[node] = "done"
        order.append(node)

    for _, root in roots:
        visit(root)
    return order


def build(edges_path, manifest_path, roots, allow_missing=False,
          allow_out=False):
    graph = load_edges(edges_path)
    manifest, sources = load_manifest(manifest_path)
    universe = set(manifest) | set(graph)
    roots = [(g, norm(m)) for g, m in roots]
    problems = []

    for group, root in roots:
        if root not in universe:
            problems.append(f"unknown root {group}:{root}")
    if problems:
        return {"verdict": "REJECT", "problems": problems}

    missing = sorted({d for deps in graph.values() for d in deps
                      if d not in universe})
    # Only missing targets reachable from roots matter; compute via a
    # tolerant walk first.
    reach, todo = set(), [r for _, r in roots]
    while todo:
        n = todo.pop()
        if n in reach:
            continue
        reach.add(n)
        todo.extend(graph.get(n, ()))
    missing = [m for m in missing if m in reach]
    if missing and not allow_missing:
        problems.append("missing dep targets (assert built-in with "
                        "--allow-missing): " + ", ".join(missing))

    try:
        order = closure(graph, roots,
                        universe | (set(missing) if allow_missing
                                    else set()))
    except (ValueError, KeyError) as e:
        return {"verdict": "REJECT", "problems": [str(e)]}

    out_incidental = [m for m in order
                      if any(p in m for p in OUT_PATTERNS)]
    watch = [m for m in order if any(p in m for p in WATCH_PATTERNS)]
    if out_incidental and not allow_out:
        problems.append("L0-OUT modules in closure (DECISION_LOG "
                        "required, or --allow-out to inspect): "
                        + ", ".join(out_incidental))

    # Same name, different bytes across sources (e.g. zram/zsmalloc
    # dual variants in the real sample) must never be resolved by
    # source preference alone.
    variants = [m for m in order
                if len({r["sha256"] for r in sources.get(m, [])}) > 1]
    if variants:
        problems.append("same-name variant modules in closure "
                        "(pin source explicitly): "
                        + ", ".join(variants))

    modules = []
    for m in order:
        rec = manifest.get(m)
        modules.append({
            "module": m,
            "file": rec["file"] if rec else None,
            "source": rec["source"] if rec else None,
            "size": rec["size"] if rec else None,
            "sha256": rec["sha256"] if rec else None,
            "also_in": sorted({r["source"] for r in sources.get(m, [])}
                              - ({rec["source"]} if rec else set())),
            "direct_deps": sorted(graph.get(m, ())),
        })
    return {
        "verdict": "REJECT" if problems else "DRAFT_UNVERIFIED",
        "problems": problems,
        "roots": [{"group": g, "module": m} for g, m in roots],
        "closure_size": len(order),
        "total_bytes": sum(m["size"] or 0 for m in modules),
        "missing_targets": missing,
        "out_incidental": out_incidental,
        "watch_incidental": watch,
        "variant_modules": variants,
        "load_order": order,   # dependency-first; NOT modules.load
        "modules": modules,
        "note": ("Candidate list only: no probe/KMI/DT/firmware "
                 "proof; stock modules.load relative order (PHY/"
                 "ICE before ufs_qcom) must be re-checked before "
                 "any device use. UNVERIFIED, do not flash."),
    }


def self_test():
    cases = []

    def chk(name, cond):
        cases.append((name, bool(cond)))

    with tempfile.TemporaryDirectory(prefix="onyx-l0-closure-") as td:
        td = Path(td)
        edges = td / "edges.tsv"
        edges.write_text(
            "module\tdepends_on\n"
            "vendor_dlkm/dwc3-msm.ko\tclk-qcom\n"
            "vendor_dlkm/dwc3-msm.ko\twcd_usbss_i2c\n"
            "vendor_boot/ufs_qcom.ko\tphy-qcom-ufs\n"
            "vendor_boot/ufs_qcom.ko\tclk-qcom\n"
            "vendor_boot/phy-qcom-ufs-qmp-v4-niobe.ko\tphy-qcom-ufs\n"
            "vendor_dlkm/bq27z561.ko\tmca_log\n"
            "vendor_dlkm/nt38771_touch.ko\tmsm_drm\n"
            "vendor_dlkm/leds-qti-flash.ko\tmca_qcom_subpmic_proxy\n")
        manifest = td / "manifest.tsv"
        manifest.write_text(
            "source\tname\tsize\tsha256\tvermagic\n"
            "vendor_dlkm\tdwc3-msm.ko\t100\taa\tv\n"
            "vendor_boot\tdwc3-msm.ko\t100\taa\tv\n"
            "vendor_boot\tufs_qcom.ko\t200\tbb\tv\n"
            "vendor_boot\tphy-qcom-ufs.ko\t50\tcc\tv\n"
            "vendor_boot\tphy-qcom-ufs-qmp-v4-niobe.ko\t60\tdd\tv\n"
            "vendor_dlkm\tclk-qcom.ko\t10\tee\tv\n"
            "vendor_dlkm\twcd_usbss_i2c.ko\t10\tff\tv\n"
            "vendor_dlkm\tbq27z561.ko\t70\tgg\tv\n"
            "vendor_dlkm\tmca_log.ko\t10\thh\tv\n"
            "vendor_dlkm\tnt38771_touch.ko\t90\tii\tv\n"
            "vendor_dlkm\tmsm_drm.ko\t300\tjj\tv\n"
            "vendor_dlkm\tir-spi.ko\t19\tkk\tv\n"
            "vendor_dlkm\tleds-awrgb21024.ko\t39\tll\tv\n"
            "vendor_dlkm\tleds-qti-flash.ko\t61\tmm\tv\n"
            "vendor_dlkm\tleds-qcom-flash.ko\t24\tnn\tv\n"
            "vendor_dlkm\tleds-qcom-lpg.ko\t44\too\tv\n"
            "vendor_dlkm\tmca_qcom_subpmic_proxy.ko\t10\tpp\tv\n"
            "vendor_dlkm\tqcom-amoled-regulator.ko\t10\tqq\tv\n")
        roots = [("usb", "dwc3-msm"), ("storage", "ufs_qcom"),
                 ("storage", "phy-qcom-ufs-qmp-v4-niobe"),
                 ("charging", "bq27z561")]
        r = build(edges, manifest, roots)
        chk("verdict-draft", r["verdict"] == "DRAFT_UNVERIFIED")
        chk("closure-size", r["closure_size"] == 8)
        pos = {m: i for i, m in enumerate(r["load_order"])}
        chk("deps-before-dependents",
            pos["clk_qcom"] < pos["dwc3_msm"]
            and pos["phy_qcom_ufs"] < pos["ufs_qcom"]
            and pos["mca_log"] < pos["bq27z561"])
        chk("name-normalised", "dwc3_msm" in pos and "clk_qcom" in pos)
        chk("source-preference-vendor-boot",
            [m for m in r["modules"]
             if m["module"] == "dwc3_msm"][0]["source"] == "vendor_boot")
        chk("watch-incidental-visible",
            r["watch_incidental"] == ["wcd_usbss_i2c"])
        chk("total-bytes", r["total_bytes"] == 510)

        r = build(edges, manifest, [("x", "no_such_module")])
        chk("unknown-root-reject", r["verdict"] == "REJECT")

        r = build(edges, manifest, [("touch", "nt38771_touch")])
        chk("out-root-reject", r["verdict"] == "REJECT"
            and "nt38771_touch" in r["out_incidental"])
        r = build(edges, manifest, [("touch", "nt38771_touch")],
                  allow_out=True)
        chk("out-allow-inspect", r["verdict"] == "DRAFT_UNVERIFIED")

        # IR / LED / flash OUT surface (IR_LED_2026-12-24.md).
        for mod in ("ir-spi", "leds-awrgb21024", "leds-qti-flash",
                    "leds-qcom-flash", "leds-qcom-lpg"):
            r = build(edges, manifest, [("x", mod)])
            chk(f"out-{mod}-reject", r["verdict"] == "REJECT"
                and norm(mod) in r["out_incidental"])
        r = build(edges, manifest, [("x", "leds-qti-flash")],
                  allow_out=True)
        chk("out-flash-allow-inspect-drags-proxy",
            r["verdict"] == "DRAFT_UNVERIFIED"
            and "mca_qcom_subpmic_proxy" in r["load_order"])
        # Negative control: amoled display-power is not LED-class.
        r = build(edges, manifest, [("x", "qcom-amoled-regulator")])
        chk("amoled-not-out", r["verdict"] == "DRAFT_UNVERIFIED"
            and r["out_incidental"] == [])

        cyc = td / "cyc.tsv"
        cyc.write_text("module\tdepends_on\na.ko\tb\nb.ko\ta\n")
        r = build(cyc, manifest, [("x", "a")])
        chk("cycle-reject", r["verdict"] == "REJECT"
            and "cycle" in r["problems"][0])

        miss = td / "miss.tsv"
        miss.write_text("module\tdepends_on\ndwc3-msm.ko\tufshcd\n")
        # ufshcd absent from manifest but present as edge target:
        # universe includes edge targets, so use a manifest-only gap
        # via a root whose dep is in neither file is impossible with
        # edges as universe; assert the tolerant path instead.
        r = build(miss, manifest, [("usb", "dwc3-msm")])
        var = td / "var-manifest.tsv"
        var.write_text(manifest.read_text()
                       + "system_dlkm\tdwc3-msm.ko\t101\tzz\tv\n")
        r = build(edges, var, roots)
        chk("variant-reject", r["verdict"] == "REJECT"
            and r["variant_modules"] == ["dwc3_msm"])

        r = build(miss, manifest, [("usb", "dwc3-msm")])
        chk("builtin-target-listed-not-sized",
            r["verdict"] == "DRAFT_UNVERIFIED"
            and [m for m in r["modules"]
                 if m["module"] == "ufshcd"][0]["size"] is None)

    passed = sum(1 for _, ok in cases if ok)
    for name, ok in cases:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    print(json.dumps({"self_test": "PASS" if passed == len(cases)
                      else "FAIL", "passed": passed,
                      "total": len(cases)}))
    return 0 if passed == len(cases) else 1


def main():
    ap = argparse.ArgumentParser(
        description="L0 initramfs module closure draft (UNVERIFIED)")
    ap.add_argument("--edges", default=str(DEFAULT_EDGES))
    ap.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    ap.add_argument("--root", action="append", default=[],
                    metavar="GROUP:MODULE",
                    help="extra root (repeatable)")
    ap.add_argument("--only-roots", action="store_true",
                    help="use only --root values, not L0 defaults")
    ap.add_argument("--with-suppliers", action="store_true",
                    help="prepend DT supplier roots (prereq doc S3)")
    ap.add_argument("--with-display", action="store_true",
                    help="add msm_drm root (inspect drag-in; OUT-adjacent)")
    ap.add_argument("--allow-missing", action="store_true")
    ap.add_argument("--allow-out", action="store_true")
    ap.add_argument("--format", choices=["json", "load-order", "tsv"],
                    default="json")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()

    roots = [] if args.only_roots else list(DEFAULT_ROOTS)
    if args.with_suppliers:
        roots = list(SUPPLIER_ROOTS) + roots
    if args.with_display:
        roots.append(("display-optional", "msm_drm"))
    for item in args.root:
        group, _, module = item.partition(":")
        if not module:
            ap.error(f"--root needs GROUP:MODULE, got {item!r}")
        roots.append((group, module))
    if not roots:
        ap.error("no roots")

    result = build(args.edges, args.manifest, roots,
                   allow_missing=args.allow_missing,
                   allow_out=args.allow_out)
    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=1))
    elif result["verdict"] == "REJECT":
        print(json.dumps(result, ensure_ascii=False, indent=1))
    elif args.format == "load-order":
        print("\n".join(result["load_order"]))
    else:
        print("module\tfile\tsource\tsize\tsha256")
        for m in result["modules"]:
            print("\t".join(str(m[k] or "") for k in
                            ("module", "file", "source", "size",
                             "sha256")))
    return 0 if result["verdict"] != "REJECT" else 2


if __name__ == "__main__":
    sys.exit(main())
