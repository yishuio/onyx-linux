#!/usr/bin/env python3
"""LR read-only: onyx bluetooth voltage rails / GPIO / UART from sample DT.

Usage: parse-bt-vreg-dt.py <vendor_boot.img> <dtbo.img>
       parse-bt-vreg-dt.py --self-test   (synthetic FDT, no sample needed)
Prints the dtbo bt_tuna node (compatible qcom,wcn7750-bt) supplies resolved
through __fixups__ to base-DTB regulator symbols, -config tuples, GPIOs,
clock, and the BT UART overlay target. Standard library only; no device
contact, no writes. Sample = OS3.0.303.0.WOLCNXM official package (U1
this-unit byte equivalence unproven).
"""
import struct
import sys


def parse_fdt(data, base=0):
    magic, total, off_struct, off_strings, _r, _v, _c, _cpu, size_strings, size_struct = \
        struct.unpack_from(">10I", data, base)
    if magic != 0xD00DFEED:
        raise ValueError(f"bad FDT magic {magic:#x}")
    strings = data[base + off_strings:base + off_strings + size_strings]

    def s(off):
        e = strings.find(b"\x00", off)
        return strings[off:e].decode("utf-8", "replace")

    nodes, stack = [], []
    pos, end = base + off_struct, base + off_struct + size_struct
    while pos < end:
        tok, = struct.unpack_from(">I", data, pos)
        pos += 4
        if tok == 1:
            e = data.find(b"\x00", pos)
            name = data[pos:e].decode("utf-8", "replace")
            pos = base + (((e - base) + 4) & ~3)
            path = "/" + "/".join(x for x in stack + [name] if x)
            nodes.append({"path": path, "props": {}})
            stack.append(name)
        elif tok == 2:
            if stack:
                stack.pop()
        elif tok == 3:
            length, nameoff = struct.unpack_from(">II", data, pos)
            pos += 8
            nodes[-1]["props"][s(nameoff)] = data[pos:pos + length]
            pos = base + (((pos - base) + length + 3) & ~3)
        elif tok == 9:
            break
        elif tok not in (0, 4):
            raise ValueError(f"bad token {tok}")
    return total, nodes


def cells(v):
    return list(struct.unpack(">%dI" % (len(v) // 4), v)) if v and len(v) % 4 == 0 else []


def text(v):
    return v.rstrip(b"\x00").decode("utf-8", "replace") if v else ""


def _synth_fdt():
    """Minimal FDT: /bt_tuna with compatible/supply/config/gpio props."""
    props = [("compatible", b"qcom,wcn7750-bt\x00"),
             ("vddio-supply", struct.pack(">I", 7)),
             ("vddio-config", struct.pack(">5I", 1620000, 1800000, 0, 1, 1)),
             ("qcom,bt-reset-gpio", struct.pack(">3I", 9, 4, 0))]
    strings, offsets = b"", {}
    for name, _v in props:
        offsets[name] = len(strings)
        strings += name.encode() + b"\x00"

    def pad(b):
        return b + b"\x00" * (-len(b) % 4)

    def begin(name):
        return struct.pack(">I", 1) + pad(name.encode() + b"\x00")

    struct_block = begin("") + begin("bt_tuna")
    for name, val in props:
        struct_block += struct.pack(">III", 3, len(val), offsets[name]) \
            + pad(val)
    struct_block += struct.pack(">III", 2, 2, 9)
    off_struct = 40
    off_strings = off_struct + len(struct_block)
    total = off_strings + len(strings)
    header = struct.pack(">10I", 0xD00DFEED, total, off_struct,
                         off_strings, 0, 17, 16, 0, len(strings),
                         len(struct_block))
    return header + struct_block + strings


def self_test():
    ok = total = 0

    def check(name, cond):
        nonlocal ok, total
        total += 1
        ok += bool(cond)
        print(("PASS " if cond else "FAIL ") + name)

    blob = _synth_fdt()
    size, nodes = parse_fdt(blob)
    bt = [n for n in nodes if n["path"] == "/bt_tuna"]
    check("synth-fdt-size", size == len(blob))
    check("synth-bt-node", len(bt) == 1)
    props = bt[0]["props"] if bt else {}
    check("synth-compatible",
          text(props.get("compatible", b"")) == "qcom,wcn7750-bt")
    check("synth-supply-cells", cells(props.get("vddio-supply", b"")) == [7])
    check("synth-config-cells",
          cells(props.get("vddio-config", b""))
          == [1620000, 1800000, 0, 1, 1])
    check("synth-gpio-cells",
          cells(props.get("qcom,bt-reset-gpio", b"")) == [9, 4, 0])
    check("cells-odd-length", cells(b"\x00\x01") == [])
    check("text-empty", text(b"") == "")
    try:
        parse_fdt(b"\x00" * 40)
        bad = False
    except ValueError:
        bad = True
    check("bad-magic-rejected", bad)
    # Offset base (vendor_boot DTB area / dtbo entry) must be honoured.
    _s, nodes2 = parse_fdt(b"\xff" * 16 + blob, base=16)
    check("synth-offset-base",
          any(n["path"] == "/bt_tuna" for n in nodes2))
    print("self-test %d/%d %s" % (ok, total, "PASS" if ok == total else "FAIL"))
    return 0 if ok == total else 1


def main():
    if sys.argv[1:] == ["--self-test"]:
        return self_test()
    vb = open(sys.argv[1], "rb").read()
    # first FDT in vendor_boot DTB area
    off = vb.find(b"\xd0\x0d\xfe\xed")
    _t, base_nodes = parse_fdt(vb, off)
    symbols = {}
    for n in base_nodes:
        if n["path"] == "/__symbols__":
            symbols = {k: text(v) for k, v in n["props"].items()}
    by_path = {n["path"]: n for n in base_nodes}

    dtbo = open(sys.argv[2], "rb").read()
    magic, _total, _hdr, esz, cnt, eoff, _page, _ver = struct.unpack_from(">8I", dtbo, 0)
    if magic != 0xD7B7AB1E:
        raise ValueError("bad dtbo magic")
    size, doff, _id, _rev = struct.unpack_from(">4I", dtbo, eoff)
    _t, nodes = parse_fdt(dtbo, doff)

    fixups = {}  # "path:prop:offset" -> symbol
    for n in nodes:
        if n["path"] == "/__fixups__":
            for sym, v in n["props"].items():
                for entry in text(v).split("\x00"):
                    if entry:
                        fixups[entry] = sym

    bt = [n for n in nodes
          if text(n["props"].get("compatible", b"")) == "qcom,wcn7750-bt"]
    assert len(bt) == 1, f"wcn7750-bt nodes: {len(bt)}"
    bt = bt[0]
    print("node", bt["path"], "compatible qcom,wcn7750-bt")
    supplies = sorted(k[:-len("-supply")] for k in bt["props"]
                      if k.endswith("-supply"))
    print(f"supplies {len(supplies)}")
    for name in supplies:
        sym = fixups.get(f"{bt['path']}:{name}-supply:0", "?")
        reg = by_path.get(symbols.get(sym, ""), {})
        rp = reg.get("props", {})
        cfg = cells(bt["props"].get(name + "-config", b""))
        print(f"  {name}: symbol={sym} regulator={text(rp.get('regulator-name', b''))} "
              f"reg_range_uV={cells(rp.get('regulator-min-microvolt', b''))}.."
              f"{cells(rp.get('regulator-max-microvolt', b''))} "
              f"config[min,max,load,retention,fmd]={cfg}")
    for k in sorted(bt["props"]):
        if "gpio" in k or k in ("clocks", "clock-names", "pinctrl-names",
                                "mpm_wake_set_gpios"):
            sym = fixups.get(f"{bt['path']}:{k}:0", "")
            v = bt["props"][k]
            shown = text(v).split("\x00") if v and 32 <= v[0] < 127 else cells(v)
            print(f"  {k} = {shown}"
                  f"{' via ' + sym if sym else ''}")
    # BT UART: fragment whose target fixup symbol is qupv3_se14_4uart
    for entry, sym in fixups.items():
        if sym == "qupv3_se14_4uart":
            frag = entry.split(":")[0]
            ov = [n for n in nodes if n["path"] == frag + "/__overlay__"]
            print("uart overlay", frag, "->", symbols.get(sym),
                  "status", text(ov[0]["props"].get("status", b"")) if ov else "?")
    print("max-speed/local-bd-address/firmware-name in dtbo:",
          [n["path"] for n in nodes
           if any(k in n["props"] for k in
                  ("max-speed", "local-bd-address", "firmware-name"))])


if __name__ == "__main__":
    sys.exit(main())
