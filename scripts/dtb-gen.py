#!/usr/bin/env python3
"""First-boot minimal DTB generator for ONYX-LINUX (host-side only).

UNVERIFIED / do-not-flash. No device access. Design per Elaina minimal
DTB + live-tree collection checks (2026-12-26, relayed): required nodes
root/cpus/psci/GICv3/timer/memory/chosen/simple-framebuffer/
reserved-memory; ITS+watchdog omitted first boot; GIC/memory/MPIDR
must be measured from ABL/live tree (never copied from sm8750);
framebuffer/reserved may be borrowed from U-Boot control DT only with
explicit --allow-borrowed and are emitted marked BORROWED-UNVERIFIED;
compatible "xiaomi,onyx","qcom,sm8735"; bootargs only in HKUB env,
chosen carries no initrd address. See
docs/boot-chain/DTB_GEN_TOOL_2026-12-26.md.

Subcommands:
  template  emit collection-table JSON template + DTS skeleton
  gen       collection JSON -> DTS (missing required values refused;
            borrowed values refused unless --allow-borrowed)
  verify    reverse-read a generated DTS and compare every value
            against the collection table
  --selftest synthetic collection tests (missing/borrowed/reverse/
            reserved-overlap/determinism; dtc compile if DTC set
            or dtc on PATH, else SKIP)
"""
import argparse, hashlib, json, os, re, shutil, struct, subprocess, sys, tempfile

# field -> (required, borrowed_allowed)
FIELDS = {
    "gicd": (True, False),          # [addr, size]
    "gicr": (True, False),          # [[addr, size], ...] full, never trimmed
    "gicr_stride": (False, False),  # int or null; never invented
    "memory": (True, False),        # [[addr, size], ...] per segment
    "cpus_mpidr": (True, False),    # [mpidr, ...] copied per core
    "psci_method": (True, False),   # "smc" | "hvc"
    "reserved": (True, True),       # [[name, addr, size], ...]
    "framebuffer": (True, True),    # {addr,width,height,stride,format}
    "msm_id": (False, True),
    "board_id": (False, True),
}
FB_FORMATS = {"a8r8g8b8", "a8b8g8r8", "r5g6b5"}

def template():
    return {k: {"value": None, "source": "missing"} for k in FIELDS}

SKELETON = """\
/* onyx first-boot minimal DTS skeleton -- UNVERIFIED, do not flash.
   Values come ONLY from the collection table (dtb-gen.py gen);
   placeholders below must never be hand-filled from another SoC. */
/dts-v1/;
/ {
    model = "Xiaomi Redmi Turbo 4 Pro (onyx) first-boot";
    compatible = "xiaomi,onyx", "qcom,sm8735";
    #address-cells = <2>; #size-cells = <2>;
    chosen { /* bootargs: HKUB env only; no initrd addr here */ };
    psci { compatible = "arm,psci-1.0"; method = "<psci_method>"; };
    cpus { /* cpu@<mpidr> per collected core, enable-method="psci" */ };
    memory@<addr> { device_type = "memory"; reg = <...>; };
    reserved-memory { /* every collected segment, verbatim */ };
    interrupt-controller@<gicd> { compatible = "arm,gic-v3"; reg = <...>; };
    timer { compatible = "arm,armv8-timer"; interrupts = <...>; };
    framebuffer@<addr> { compatible = "simple-framebuffer"; };
};
"""

def validate(coll, allow_borrowed):
    errs, borrowed = [], []
    for k, (req, borr_ok) in FIELDS.items():
        e = coll.get(k)
        if not isinstance(e, dict) or "value" not in e or "source" not in e:
            errs.append(f"{k}: entry missing/malformed"); continue
        src, val = e["source"], e["value"]
        if src not in ("measured", "borrowed", "missing"):
            errs.append(f"{k}: bad source {src!r}"); continue
        if val is None or src == "missing":
            if req: errs.append(f"{k}: required value missing (collect from live tree)")
            continue
        if src == "borrowed":
            borrowed.append(k)
            if not borr_ok:
                errs.append(f"{k}: borrowed value forbidden (must be measured)")
            elif not allow_borrowed:
                errs.append(f"{k}: borrowed value needs --allow-borrowed")
    if errs: return errs, borrowed
    v = {k: coll[k]["value"] for k in FIELDS}
    if v["psci_method"] not in ("smc", "hvc"):
        errs.append("psci_method: must be smc|hvc")
    if len(set(v["cpus_mpidr"])) != len(v["cpus_mpidr"]) or not v["cpus_mpidr"]:
        errs.append("cpus_mpidr: empty or duplicate")
    segs = sorted(v["memory"])
    for (a, s), (a2, _) in zip(segs, segs[1:]):
        if a + s > a2: errs.append("memory: segments overlap")
    if any(s == 0 for _, s in segs): errs.append("memory: zero-size segment")
    total_gicr = sum(s for _, s in v["gicr"])
    n = len(v["cpus_mpidr"])
    if v["gicr_stride"] is not None:
        if total_gicr % v["gicr_stride"] or total_gicr // v["gicr_stride"] < n:
            errs.append("gicr: total/stride inconsistent with cpu count")
    elif total_gicr % n:
        errs.append("gicr: total not divisible by cpu count (stride unknown, stop)")
    fb = v["framebuffer"]
    if fb.get("format") not in FB_FORMATS:
        errs.append("framebuffer: unknown format")
    if fb.get("stride", 0) < fb.get("width", 0) * 4:
        errs.append("framebuffer: stride < width*4")
    splash = [r for r in v["reserved"] if "cont-splash" in r[0]]
    fb_end = fb["addr"] + fb.get("stride", 0) * fb.get("height", 0)
    if splash and not any(a <= fb["addr"] and fb_end <= a + s
                          for _, a, s in splash):
        errs.append("framebuffer: range outside cont-splash reserved segment")
    names = [r[0] for r in v["reserved"]]
    if len(set(names)) != len(names):
        errs.append("reserved: duplicate names")
    rsegs = sorted((a, s, n) for n, a, s in v["reserved"])
    if any(s == 0 for _, s, _ in rsegs):
        errs.append("reserved: zero-size segment")
    for (a, s, n), (a2, _, n2) in zip(rsegs, rsegs[1:]):
        if a + s > a2:
            errs.append(f"reserved: segments overlap ({n} / {n2})")
    for n, a, s in v["reserved"]:
        if not any(ma <= a and a + s <= ma + ms for ma, ms in v["memory"]):
            errs.append(f"reserved: {n} outside memory segments")
    return errs, borrowed

def cells(addr, size):
    return f"<0x{addr >> 32:x} 0x{addr & 0xffffffff:x} 0x{size >> 32:x} 0x{size & 0xffffffff:x}>"

def gen(coll, allow_borrowed=False):
    errs, borrowed = validate(coll, allow_borrowed)
    if errs: raise ValueError("; ".join(errs))
    v = {k: coll[k]["value"] for k in FIELDS}
    mark = lambda k: " /* BORROWED-UNVERIFIED */" if k in borrowed else ""
    L = ["/* generated by dtb-gen.py -- UNVERIFIED, do not flash */",
         "/dts-v1/;", "/ {",
         '\tmodel = "Xiaomi Redmi Turbo 4 Pro (onyx) first-boot";',
         '\tcompatible = "xiaomi,onyx", "qcom,sm8735";',
         "\t#address-cells = <2>; #size-cells = <2>;",
         "\tchosen { };",
         f'\tpsci {{ compatible = "arm,psci-1.0"; method = "{v["psci_method"]}"; }};',
         "\tcpus { #address-cells = <2>; #size-cells = <0>;"]
    for i, m in enumerate(v["cpus_mpidr"]):
        L.append(f'\t\tcpu@{m:x} {{ device_type = "cpu"; compatible = "arm,armv8"; '
                 f'reg = <0x{m >> 32:x} 0x{m & 0xffffffff:x}>; enable-method = "psci"; }};')
    L.append("\t};")
    for a, s in v["memory"]:
        L.append(f"\tmemory@{a:x} {{ device_type = \"memory\"; reg = {cells(a, s)}; }};")
    L.append(f"\treserved-memory {{{mark('reserved')}")
    L.append("\t\t#address-cells = <2>; #size-cells = <2>; ranges;")
    for name, a, s in v["reserved"]:
        L.append(f"\t\t{name}@{a:x} {{ reg = {cells(a, s)}; no-map; }};")
    L.append("\t};")
    reg_cells = " ".join(f"0x{a >> 32:x} 0x{a & 0xffffffff:x} "
                         f"0x{s >> 32:x} 0x{s & 0xffffffff:x}"
                         for a, s in [v["gicd"]] + v["gicr"])
    stride = (f' redistributor-stride = <0x{v["gicr_stride"] >> 32:x} 0x{v["gicr_stride"] & 0xffffffff:x}>;'  # uint64 per binding/live; one-cell breaks of_property_read_u64 (V16)
              if v["gicr_stride"] is not None else "")
    L.append(f'\tgic: interrupt-controller@{v["gicd"][0]:x} {{ compatible = "arm,gic-v3"; '
             f"interrupt-controller; #interrupt-cells = <3>; "
             f"reg = <{reg_cells}>;{stride} }};")
    L.append('\ttimer { compatible = "arm,armv8-timer"; interrupt-parent = <&gic>; '
             "interrupts = <1 13 0xff08>, <1 14 0xff08>, <1 11 0xff08>, <1 12 0xff08>; };")  # live-tree measured 2026-12-26
    fb = v["framebuffer"]
    L.append(f"\tframebuffer@{fb['addr']:x} {{{mark('framebuffer')}")
    L.append(f'\t\tcompatible = "simple-framebuffer"; reg = {cells(fb["addr"], fb["stride"] * fb["height"])};')
    L.append(f'\t\twidth = <{fb["width"]}>; height = <{fb["height"]}>; '
             f'stride = <{fb["stride"]}>; format = "{fb["format"]}";')
    L += ["\t};", "};"]
    return "\n".join(L) + "\n"

def verify(dts, coll, allow_borrowed=False):
    """Reverse-read generated DTS; compare against collection table."""
    errs, _ = validate(coll, allow_borrowed)
    if errs: return errs
    v = {k: coll[k]["value"] for k in FIELDS}
    out = []
    def reg_pairs(text):
        nums = [int(x, 16) for x in re.findall(r"0x[0-9a-fA-F]+", text)]
        return [(nums[i] << 32 | nums[i+1], nums[i+2] << 32 | nums[i+3])
                for i in range(0, len(nums) - 3, 4)]
    mem = []
    for m in re.finditer(r"memory@[0-9a-f]+ \{[^}]*reg = ([^;]+);", dts):
        mem += reg_pairs(m.group(1))
    if sorted(mem) != sorted(map(tuple, v["memory"])): out.append("memory mismatch")
    cpus = [int(a, 16) << 32 | int(b, 16) for a, b in
            re.findall(r'cpu@[0-9a-f]+ \{[^}]*reg = <(0x[0-9a-f]+) (0x[0-9a-f]+)>', dts)]
    if cpus != v["cpus_mpidr"]: out.append("cpus_mpidr mismatch")
    g = re.search(r"interrupt-controller@[0-9a-f]+ \{[^}]*reg = ([^;]+);", dts)
    if not g or reg_pairs(g.group(1)) != [tuple(v["gicd"])] + [tuple(x) for x in v["gicr"]]:
        out.append("gic reg mismatch")
    if f'method = "{v["psci_method"]}"' not in dts: out.append("psci method mismatch")
    res = {}
    for m in re.finditer(r"\t\t([\w-]+)@[0-9a-f]+ \{ reg = ([^;]+);", dts):
        res[m.group(1)] = reg_pairs(m.group(2))[0]
    if res != {n: (a, s) for n, a, s in v["reserved"]}: out.append("reserved mismatch")
    fb = v["framebuffer"]
    for pat, want in [(r"width = <(\d+)>", fb["width"]), (r"height = <(\d+)>", fb["height"]),
                      (r"stride = <(\d+)>", fb["stride"])]:
        m = re.search(pat, dts)
        if not m or int(m.group(1)) != want: out.append(f"framebuffer {pat} mismatch")
    if f'format = "{fb["format"]}"' not in dts: out.append("framebuffer format mismatch")
    if v["gicr_stride"] is not None and f'redistributor-stride = <0x{v["gicr_stride"] >> 32:x} 0x{v["gicr_stride"] & 0xffffffff:x}>' not in dts: out.append("redistributor-stride not uint64")
    if "watchdog" in dts or "msi-controller" in dts: out.append("watchdog/ITS must be omitted")
    if "bootargs" in dts: out.append("bootargs must stay in HKUB env")
    return out

def synthetic():
    m = lambda val: {"value": val, "source": "measured"}
    return {  # SYNTHETIC values only -- not device data, not sm8750 copy
        "gicd": m([0x10000000, 0x10000]),
        "gicr": m([[0x10080000, 0x80000]]), "gicr_stride": m(0x20000),
        "memory": m([[0x80000000, 0x80000000], [0x100000000, 0x300000000]]),
        "cpus_mpidr": m([0x0, 0x100, 0x200, 0x300]),
        "psci_method": m("smc"),
        "reserved": {"value": [["cont-splash", 0xFC800000, 0x2000000],
                               ["hyp", 0x80000000, 0x100000]], "source": "borrowed"},
        "framebuffer": {"value": {"addr": 0xFC800000, "width": 1280, "height": 2772,
                                  "stride": 5120, "format": "a8r8g8b8"},
                        "source": "borrowed"},
        "msm_id": {"value": None, "source": "missing"},
        "board_id": {"value": None, "source": "missing"}}

def selftest():
    ok = total = 0
    def check(name, cond):
        nonlocal ok, total; total += 1; ok += bool(cond)
        print(("PASS " if cond else "FAIL ") + name)
    c = synthetic()
    try: gen(c); check("borrowed refused without flag", False)
    except ValueError as e: check("borrowed refused without flag", "allow-borrowed" in str(e))
    dts = gen(c, allow_borrowed=True)
    check("gen with --allow-borrowed", "simple-framebuffer" in dts)
    check("borrowed marked", dts.count("BORROWED-UNVERIFIED") == 2)
    check("reverse-read clean", verify(dts, c, allow_borrowed=True) == [])
    bad = json.loads(json.dumps(c)); bad["gicd"] = {"value": None, "source": "missing"}
    try: gen(bad, True); check("missing gicd refused", False)
    except ValueError as e: check("missing gicd refused", "gicd" in str(e))
    bad = json.loads(json.dumps(c)); bad["memory"]["source"] = "borrowed"
    try: gen(bad, True); check("borrowed memory forbidden", False)
    except ValueError as e: check("borrowed memory forbidden", "forbidden" in str(e))
    bad = json.loads(json.dumps(c)); bad["gicr_stride"]["value"] = 0x30000
    try: gen(bad, True); check("gicr stride inconsistency refused", False)
    except ValueError: check("gicr stride inconsistency refused", True)
    bad = json.loads(json.dumps(c)); bad["framebuffer"]["value"]["addr"] = 0x90000000
    try: gen(bad, True); check("fb outside cont-splash refused", False)
    except ValueError: check("fb outside cont-splash refused", True)
    tampered = dts.replace("width = <1280>", "width = <720>")
    check("reverse-read catches tamper", verify(tampered, c, True) != [])
    check("template all missing", all(e["source"] == "missing" for e in template().values()))
    check("no watchdog/ITS/bootargs", all(x not in dts for x in
          ("watchdog", "msi-controller", "bootargs")))
    bad = json.loads(json.dumps(c))
    bad["reserved"]["value"].append(["overlap", 0xFC900000, 0x100000])
    try: gen(bad, True); check("reserved overlap refused", False)
    except ValueError as e: check("reserved overlap refused", "overlap" in str(e))
    bad = json.loads(json.dumps(c))
    bad["reserved"]["value"].append(["stray", 0x400000000, 0x100000])
    try: gen(bad, True); check("reserved outside memory refused", False)
    except ValueError as e:
        check("reserved outside memory refused", "outside memory" in str(e))
    h1 = hashlib.sha256(gen(c, allow_borrowed=True).encode()).hexdigest()
    h2 = hashlib.sha256(gen(json.loads(json.dumps(c)),
                            allow_borrowed=True).encode()).hexdigest()
    check("deterministic output hash", h1 == h2)
    dtc = os.environ.get("DTC") or shutil.which("dtc")
    if not dtc:
        print("SKIP dtc compile (no dtc found; set DTC=path)")
    else:
        with tempfile.TemporaryDirectory() as td:
            src, dst = os.path.join(td, "synthetic.dts"), os.path.join(td, "synthetic.dtb")
            open(src, "w").write(dts)
            r = subprocess.run([dtc, "-I", "dts", "-O", "dtb", "-o", dst, src],
                               capture_output=True, text=True)
            blob = open(dst, "rb").read() if r.returncode == 0 else b""
            magic, totalsize = struct.unpack(">II", blob[:8]) if len(blob) >= 8 else (0, 0)
            check("dtc compiles synthetic DTS",
                  r.returncode == 0 and magic == 0xD00DFEED
                  and totalsize == len(blob))
            if r.returncode != 0: print(r.stderr.strip())
    print(f"{ok}/{total} PASS")
    return 0 if ok == total else 1

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--selftest", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("template")
    for name in ("gen", "verify"):
        p = sub.add_parser(name); p.add_argument("collection")
        p.add_argument("--allow-borrowed", action="store_true")
        if name == "verify": p.add_argument("dts")
    a = ap.parse_args()
    if a.selftest: return selftest()
    if a.cmd == "template":
        print(json.dumps(template(), indent=2)); print(SKELETON); return 0
    if a.cmd in ("gen", "verify"):
        coll = json.load(open(a.collection))
        if a.cmd == "gen":
            try: print(gen(coll, a.allow_borrowed), end=""); return 0
            except ValueError as e: print("REFUSED:", e, file=sys.stderr); return 1
        else:
            errs = verify(open(a.dts).read(), coll, a.allow_borrowed)
            print("VERIFY OK" if not errs else "VERIFY FAIL: " + "; ".join(errs))
            return 0 if not errs else 1
    ap.print_help(); return 2

if __name__ == "__main__":
    sys.exit(main())
