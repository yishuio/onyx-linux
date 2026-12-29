#!/usr/bin/env python3
"""Read-only offline scan of onyx dtbo.img for reserved-memory injections.

Usage:
  parse-dtbo-reserved.py <dtbo.img>
  parse-dtbo-reserved.py --check-criteria <dtbo.img>
  parse-dtbo-reserved.py --self-test

Default mode prints a JSON summary covering every overlay fragment:
nodes under a reserved-memory node, *_region / splash / ramoops nodes
anywhere, any memory-region property, __fixups__ labels mentioning
reserved/region/splash, the FDT memory reserve map, and a strings-block
sweep for region-like names. --check-criteria additionally evaluates
the machine-checkable CY criteria registered in
docs/hardware/RESERVED_DTBO_2026-12-24.md section 6 (sample identity
plus fragment@31/34/111 layout); PASS is PASS_CRITERIA_STATIC_ONLY,
never runtime-FDT/device evidence. --self-test uses a synthetic
142-fragment dtbo fixture only. Does not write files or contact a
device. Standard library only.
"""
import hashlib
import json
import re
import struct
import sys

REGION_NAME = re.compile(r"(reserved|splash|ramoops|_region$|_region@|mem_region|dma-pool)", re.I)
INTERESTING_PROP = re.compile(r"(memory|region|reserved|alloc|dma-pool|no-map|reusable|reg$|size$|compatible|status|phandle|label)", re.I)


def parse_fdt(data):
    (magic, total, off_struct, off_strings, off_rsv, ver, _compat, _cpu,
     size_strings, size_struct) = struct.unpack_from(">10I", data, 0)
    if magic != 0xD00DFEED:
        raise ValueError(f"bad FDT magic {magic:#x}")
    strings = data[off_strings:off_strings + size_strings]

    def string(off):
        end = strings.find(b"\x00", off)
        return strings[off:end].decode("utf-8", "replace")

    rsv = []
    pos = off_rsv
    while True:
        addr, size = struct.unpack_from(">QQ", data, pos)
        pos += 16
        if addr == 0 and size == 0:
            break
        rsv.append({"address": hex(addr), "size": hex(size)})

    nodes, stack, pos, end = [], [], off_struct, off_struct + size_struct
    while pos < end:
        token, = struct.unpack_from(">I", data, pos)
        pos += 4
        if token == 1:
            e = data.find(b"\x00", pos)
            name = data[pos:e].decode("utf-8", "replace")
            pos = (e + 4) & ~3
            path = "/" + "/".join(x for x in stack + [name] if x)
            nodes.append({"path": path if path != "/" else "/", "name": name, "props": {}})
            stack.append(name)
        elif token == 2:
            if stack:
                stack.pop()
        elif token == 3:
            length, nameoff = struct.unpack_from(">II", data, pos)
            pos += 8
            nodes[-1]["props"][string(nameoff)] = data[pos:pos + length]
            pos += (length + 3) & ~3
        elif token == 9:
            break
        elif token != 4:
            raise ValueError(f"bad token {token} at {pos}")
    all_strings = [s.decode("utf-8", "replace") for s in strings.split(b"\x00") if s]
    return total, nodes, rsv, all_strings


def cells(v):
    return list(struct.unpack(">%dI" % (len(v) // 4), v)) if v and len(v) % 4 == 0 else None


def text(v):
    if not v:
        return None
    try:
        s = v.rstrip(b"\x00").decode("utf-8")
    except UnicodeDecodeError:
        return None
    return s if s and all(32 <= ord(c) < 127 for c in s) else None


def fmt_prop(name, v):
    t = text(v)
    if t is not None and name not in ("reg", "size", "alloc-ranges"):
        return t
    c = cells(v)
    if c is not None:
        return [hex(x) for x in c]
    return {"bytes": len(v), "sha256": hashlib.sha256(v).hexdigest()}


def scan_dtbo(data):
    magic, total, hdr, esz, cnt, eoff, page, ver = struct.unpack_from(">8I", data, 0)
    if magic != 0xD7B7AB1E:
        raise ValueError(f"bad dtbo magic {magic:#x}")
    out = {"dtbo_img_bytes": len(data), "dtbo_img_sha256": hashlib.sha256(data).hexdigest(),
           "table": {"total": total, "header_size": hdr, "entry_size": esz,
                     "entry_count": cnt, "page_size": page, "version": ver},
           "entries": []}
    for i in range(cnt):
        size, off, dt_id, rev = struct.unpack_from(">4I", data, eoff + i * esz)
        custom = struct.unpack_from(">4I", data, eoff + i * esz + 16) if esz >= 32 else ()
        blob = data[off:off + size]
        fdt_total, nodes, rsv, all_strings = parse_fdt(blob)
        by_path = {n["path"]: n for n in nodes}
        fragments = [n for n in nodes if re.fullmatch(r"/fragment@\d+", n["path"])]
        # Resolve each fragment's target label from __fixups__ entries of
        # the form "<label> = /fragment@N:target:0".
        target_labels = {}
        fixups = by_path.get("/__fixups__", {"props": {}})["props"]
        for label, v in fixups.items():
            for s in v.decode("utf-8", "replace").split("\x00"):
                m = re.fullmatch(r"/fragment@(\d+):target:0", s)
                if m:
                    target_labels.setdefault(int(m.group(1)), []).append(label)
        entry = {"index": i, "size": size, "offset": off, "id": dt_id, "rev": rev,
                 "custom": list(custom),
                 "sha256": hashlib.sha256(blob).hexdigest(),
                 "fdt_total": fdt_total, "node_count": len(nodes),
                 "fragment_count": len(fragments),
                 "root_model": text(nodes[0]["props"].get("model", b"")),
                 "fdt_reserve_map": rsv,
                 "fragment_target_labels": {str(k): v for k, v in sorted(target_labels.items())},
                 "reserved_target_fragments": [],
                 "reserved_nodes": [], "memory_region_props": [],
                 "fixup_labels_of_interest": [], "strings_of_interest": []}
        # Every fragment whose target label is reserved-memory itself or a
        # *_mem label: dump overlay direct props (they rewrite the target
        # node) and all overlay children regardless of name (e.g. shm@...).
        for frag_no, labels in sorted(target_labels.items()):
            if not any(l == "reserved_memory" or l.endswith("_mem") for l in labels):
                continue
            prefix = f"/fragment@{frag_no}/__overlay__"
            children = []
            for n in nodes:
                if n["path"].startswith(prefix + "/"):
                    children.append({"path": n["path"], "props": {
                        k: fmt_prop(k, v) for k, v in n["props"].items()}})
            overlay = by_path.get(prefix, {"props": {}})
            entry["reserved_target_fragments"].append({
                "fragment": f"/fragment@{frag_no}", "target_labels": labels,
                "overlay_direct_props": {k: fmt_prop(k, v)
                                         for k, v in overlay["props"].items()},
                "children": children})
        for n in nodes:
            path, name, props = n["path"], n["name"], n["props"]
            under_reserved = "/reserved-memory" in path
            if under_reserved or REGION_NAME.search(name):
                frag = re.match(r"(/fragment@\d+)", path)
                target_path = None
                if frag and frag.group(1) in by_path:
                    target_path = text(by_path[frag.group(1)]["props"].get("target-path", b""))
                entry["reserved_nodes"].append({
                    "path": path, "fragment": frag.group(1) if frag else None,
                    "fragment_target_path": target_path,
                    "props": {k: fmt_prop(k, v) for k, v in props.items()
                              if INTERESTING_PROP.search(k)},
                    "all_prop_names": sorted(props.keys()),
                })
            for k, v in props.items():
                if "memory-region" in k or k in ("memory-region-names",):
                    entry["memory_region_props"].append(
                        {"path": path, "prop": k, "value": fmt_prop(k, v)})
            if path == "/__fixups__":
                for k, v in props.items():
                    if REGION_NAME.search(k) or "reserved" in k or k.endswith("_mem"):
                        entry["fixup_labels_of_interest"].append(
                            {"label": k,
                             "value": [s for s in v.decode("utf-8", "replace").split("\x00") if s]})
        entry["strings_of_interest"] = sorted(
            {s for s in all_strings if REGION_NAME.search(s)})
        out["entries"].append(entry)
    return out


# ------------------------------------------------- CY criteria (EG)
# Registered in docs/hardware/RESERVED_DTBO_2026-12-24.md section 6.
# Identity constants bind the check to the same-version official
# sample OS3.0.303.0.WOLCNXM; a different dtbo must FAIL identity
# rather than silently inherit the CY layout conclusions.
SAMPLE_IDENTITY = {
    "dtbo_img_bytes": 18874368,
    "dtbo_img_sha256":
        "d46764e47e28fc0ab3b63879abaae93979a741fa4ef2e0164d868968dc3a952b",
    "entry_count": 1,
    "overlay_bytes": 440076,
    "overlay_sha256":
        "fd7c8a4c61a07dd101d5a1d8ddd00290f0c03867bf51c0b9304d49344cf1d70b",
    "node_count": 1682,
    "fragment_count": 142,
}


def _hexcells(values):
    return [hex(v) for v in values]


def _frag_entry(entry, frag_no):
    for item in entry["reserved_target_fragments"]:
        if item["fragment"] == f"/fragment@{frag_no}":
            return item
    return None


def _child(item, suffix):
    if item is None:
        return None
    for child in item["children"]:
        if child["path"].endswith("/" + suffix):
            return child
    return None


def _reg64(child):
    """(addr, size) from a 2+2-cell reg prop as formatted by fmt_prop."""
    if child is None:
        return None
    reg = child["props"].get("reg")
    if not isinstance(reg, list) or len(reg) != 4:
        return None
    try:
        hi_a, lo_a, hi_s, lo_s = (int(x, 16) for x in reg)
    except ValueError:
        return None
    return (hi_a << 32) | lo_a, (hi_s << 32) | lo_s


def evaluate_criteria(out, require_identity=True):
    """Return [(name, ok, detail)] for the CY section 6 criteria."""
    cases = []

    def case(name, ok, detail=""):
        cases.append((name, bool(ok), detail))

    entries = out.get("entries") or []
    entry = entries[0] if len(entries) == 1 else {}
    if require_identity:
        ident = SAMPLE_IDENTITY
        case("identity:dtbo-img",
             out.get("dtbo_img_bytes") == ident["dtbo_img_bytes"]
             and out.get("dtbo_img_sha256") == ident["dtbo_img_sha256"],
             f"bytes={out.get('dtbo_img_bytes')} "
             f"sha256={str(out.get('dtbo_img_sha256'))[:12]}...")
        case("identity:single-overlay",
             len(entries) == ident["entry_count"]
             and entry.get("size") == ident["overlay_bytes"]
             and entry.get("sha256") == ident["overlay_sha256"]
             and entry.get("node_count") == ident["node_count"]
             and entry.get("fragment_count") == ident["fragment_count"],
             f"entries={len(entries)} overlay={entry.get('size')} "
             f"nodes={entry.get('node_count')} "
             f"fragments={entry.get('fragment_count')}")
    labels = entry.get("fragment_target_labels") or {}
    case("coverage:all-fragments-have-target",
         entry.get("fragment_count", 0) > 0
         and len(labels) == entry.get("fragment_count"),
         f"resolved={len(labels)}/{entry.get('fragment_count')}")
    by_label = {}
    for frag_no, frag_labels in labels.items():
        for label in frag_labels:
            by_label.setdefault(label, set()).add(int(frag_no))
    case("targets:reserved-memory-exactly-34-111",
         by_label.get("reserved_memory") == {34, 111},
         f"reserved_memory={sorted(by_label.get('reserved_memory', ()))}")
    case("targets:qseecom-ta-mem-exactly-31",
         by_label.get("qseecom_ta_mem") == {31},
         f"qseecom_ta_mem={sorted(by_label.get('qseecom_ta_mem', ()))}")
    frag31 = _frag_entry(entry, 31)
    case("frag31:qseecom-size-200mib",
         frag31 is not None
         and frag31["overlay_direct_props"].get("size")
         == _hexcells([0, 0xC800000]),
         f"size={frag31['overlay_direct_props'].get('size') if frag31 else None}")
    frag34 = _frag_entry(entry, 34)
    oem = _child(frag34, "oem_vm_region@f7c00000")
    shm = _child(frag34, "shm@fb400000")
    case("frag34:oem-vm-56mib",
         _reg64(oem) == (0xF7C00000, 0x3800000),
         f"reg={_reg64(oem)}")
    case("frag34:shm-4mib-no-map-gunyah3",
         _reg64(shm) == (0xFB400000, 0x400000)
         and shm is not None and "no-map" in shm["props"]
         and shm["props"].get("gunyah-label") == _hexcells([3]),
         f"reg={_reg64(shm)} props={sorted(shm['props']) if shm else None}")
    frag111 = _frag_entry(entry, 111)
    splash = _child(frag111, "splash_region")
    case("frag111:splash-43mib-plain",
         _reg64(splash) == (0xFC800000, 0x2B00000)
         and splash is not None
         and splash["props"].get("label") == "cont_splash_region"
         and not ({"no-map", "reusable", "compatible"}
                  & set(splash["props"])),
         f"reg={_reg64(splash)} "
         f"props={sorted(splash['props']) if splash else None}")
    case("frag110:rdump-is-soc-not-reserved",
         by_label.get("soc") is not None and 110 in by_label["soc"]
         and _frag_entry(entry, 110) is None
         and any(n["path"].endswith(
             "/fragment@110/__overlay__/disp_rdump_region@FC800000")
             for n in entry.get("reserved_nodes", [])),
         "rdump under /soc overlay, absent from reserved targets")
    case("absence:no-ramoops-in-dtbo",
         not any("ramoops" in s.lower()
                 for s in entry.get("strings_of_interest", []))
         and not any("ramoops" in n["path"].lower()
                     for n in entry.get("reserved_nodes", [])),
         "ramoops lives in base FDT only (BF)")
    case("absence:fdt-reserve-map-empty",
         entry.get("fdt_reserve_map") == [],
         f"reserve_map={entry.get('fdt_reserve_map')}")
    case("refs:gh-secure-vm-memory-region",
         any("gh-secure-vm-loader" in p["path"]
             for p in entry.get("memory_region_props", [])),
         f"memory_region_props={len(entry.get('memory_region_props', []))}")
    regs = [_reg64(oem), _reg64(shm), _reg64(splash)]
    layout_ok = all(regs) and regs[0][0] + regs[0][1] == regs[1][0] \
        and regs[1][0] + regs[1][1] == 0xFB800000 \
        and regs[2][0] - (regs[1][0] + regs[1][1]) == 0x1000000 \
        and regs[2][0] + regs[2][1] == 0xFF300000
    case("layout:oem-shm-splash-chain-no-overlap", layout_ok,
         f"regs={regs}")
    return cases


# ------------------------------------------------------- self-test
def _fdt_blob(nodes):
    """Build a minimal FDT from [(name, [(prop, bytes)], [children])]."""
    strings, offsets = bytearray(), {}

    def stroff(name):
        if name not in offsets:
            offsets[name] = len(strings)
            strings.extend(name.encode() + b"\x00")
        return offsets[name]

    def pad4(buf):
        while len(buf) % 4:
            buf.append(0)

    struct_blk = bytearray()

    def emit(node):
        name, props, children = node
        struct_blk.extend(struct.pack(">I", 1))
        struct_blk.extend(name.encode() + b"\x00")
        pad4(struct_blk)
        for prop, value in props:
            struct_blk.extend(struct.pack(
                ">III", 3, len(value), stroff(prop)))
            struct_blk.extend(value)
            pad4(struct_blk)
        for child in children:
            emit(child)
        struct_blk.extend(struct.pack(">I", 2))

    emit(nodes)
    struct_blk.extend(struct.pack(">I", 9))
    header_size = 40
    rsv = struct.pack(">QQ", 0, 0)
    off_rsv = header_size
    off_struct = off_rsv + len(rsv)
    off_strings = off_struct + len(struct_blk)
    total = off_strings + len(strings)
    header = struct.pack(
        ">10I", 0xD00DFEED, total, off_struct, off_strings, off_rsv,
        17, 16, 0, len(strings), len(struct_blk))
    return header + rsv + bytes(struct_blk) + bytes(strings)


def _cells(*values):
    return struct.pack(">%dI" % len(values), *values)


def _str(value):
    return value.encode() + b"\x00"


def _synthetic_dtbo(qseecom_size=0xC800000, shm_addr=0xFB400000,
                    extra_reserved=False, splash_no_map=False,
                    ramoops=False):
    """142-fragment synthetic dtbo mirroring the CY layout values."""
    special = {
        15: ("ufsphy_mem", [("ufsphy@1", [("status", _str("okay"))], [])]),
        16: ("ufshc_mem", [("ufshc@1", [("status", _str("okay"))], [])]),
        31: ("qseecom_ta_mem", []),
        34: ("reserved_memory", [
            ("oem_vm_region@f7c00000",
             [("reg", _cells(0, 0xF7C00000, 0, 0x3800000)),
              ("phandle", _cells(0x12))], []),
            ("shm@fb400000",
             [("reg", _cells(0, shm_addr, 0, 0x400000)),
              ("no-map", b""), ("gunyah-label", _cells(3)),
              ("phandle", _cells(0x13))], []),
        ]),
        35: ("soc", [
            ("gh-secure-vm-loader@1",
             [("memory-region", _cells(0x12, 0xFFFFFFFF))], []),
            ("mitee-oemvm", [("shared-buffer", _cells(0x13))], []),
        ]),
        110: ("soc", [
            ("disp_rdump_region@FC800000",
             [("label", _str("disp_rdump_region")),
              ("reg", _cells(0xFC800000, 0x800000)),
              ("phandle", _cells(0x195))], []),
        ]),
        111: ("reserved_memory", [
            ("splash_region",
             [("label", _str("cont_splash_region")),
              ("reg", _cells(0, 0xFC800000, 0, 0x2B00000)),
              ("phandle", _cells(0x196))]
             + ([("no-map", b"")] if splash_no_map else []), []),
        ]),
    }
    if ramoops:
        special[40] = ("soc", [("ramoops@a3500000",
                                [("reg", _cells(0, 0xA3500000, 0, 0x400000))],
                                [])])
    fragments, fixups = [], {}
    for frag_no in range(142):
        label, children = special.get(frag_no, ("soc", []))
        if extra_reserved and frag_no == 40:
            label = "reserved_memory"
        overlay_props = []
        if frag_no == 31:
            overlay_props = [("size", _cells(0, qseecom_size))]
        fragments.append((
            f"fragment@{frag_no}", [("target", _cells(0xFFFFFFFF))],
            [("__overlay__", overlay_props, children)]))
        fixups.setdefault(label, []).append(f"/fragment@{frag_no}:target:0")
    fixup_node = ("__fixups__",
                  [(label, b"".join(_str(v) for v in values))
                   for label, values in sorted(fixups.items())], [])
    root = ("", [("model", _str("Synthetic Onyx"))],
            fragments + [fixup_node])
    blob = _fdt_blob(root)
    header_size, entry_size = 32, 32
    offset = header_size + entry_size
    header = struct.pack(">8I", 0xD7B7AB1E, offset + len(blob),
                         header_size, entry_size, 1, header_size,
                         4096, 0)
    entry = struct.pack(">8I", len(blob), offset, 0, 0, 0, 0, 0, 0)
    return header + entry + blob


def self_test():
    results = []

    def check(name, ok):
        results.append((name, bool(ok)))
        print(f"{'PASS' if ok else 'FAIL'} {name}")

    def core_cases(data):
        return {name: ok for name, ok, _ in
                evaluate_criteria(scan_dtbo(data), require_identity=False)}

    good = core_cases(_synthetic_dtbo())
    check("synthetic-142frag-core-criteria-all-pass",
          len(good) == 12 and all(good.values()))
    check("synthetic-scan-shape",
          scan_dtbo(_synthetic_dtbo())["entries"][0]["fragment_count"]
          == 142)
    mutated = core_cases(_synthetic_dtbo(qseecom_size=0x1400000))
    check("mutation-qseecom-20mib-fails",
          mutated["frag31:qseecom-size-200mib"] is False
          and sum(mutated.values()) == len(mutated) - 1)
    mutated = core_cases(_synthetic_dtbo(shm_addr=0xFB800000))
    check("mutation-shm-shifted-fails",
          mutated["frag34:shm-4mib-no-map-gunyah3"] is False
          and mutated["layout:oem-shm-splash-chain-no-overlap"] is False)
    mutated = core_cases(_synthetic_dtbo(extra_reserved=True))
    check("mutation-extra-reserved-fragment-fails",
          mutated["targets:reserved-memory-exactly-34-111"] is False)
    mutated = core_cases(_synthetic_dtbo(splash_no_map=True))
    check("mutation-splash-no-map-fails",
          mutated["frag111:splash-43mib-plain"] is False)
    mutated = core_cases(_synthetic_dtbo(ramoops=True))
    check("mutation-ramoops-in-dtbo-fails",
          mutated["absence:no-ramoops-in-dtbo"] is False)
    ident = {name: ok for name, ok, _ in evaluate_criteria(
        scan_dtbo(_synthetic_dtbo()), require_identity=True)}
    check("identity-synthetic-sample-rejected",
          ident["identity:dtbo-img"] is False
          and ident["identity:single-overlay"] is False)
    try:
        scan_dtbo(b"\x00" * 64)
        bad_magic_rejected = False
    except Exception:
        bad_magic_rejected = True
    check("bad-magic-rejected", bad_magic_rejected)
    passed = sum(1 for _, ok in results if ok)
    print(f"self-test: {passed}/{len(results)} PASS")
    return 0 if passed == len(results) else 1


def main(argv):
    if argv == ["--self-test"]:
        return self_test()
    if len(argv) == 2 and argv[0] == "--check-criteria":
        with open(argv[1], "rb") as fh:
            out = scan_dtbo(fh.read())
        cases = evaluate_criteria(out, require_identity=True)
        ok = all(case_ok for _, case_ok, _ in cases)
        print(json.dumps({
            "verdict": "PASS_CRITERIA_STATIC_ONLY" if ok else "FAIL",
            "dtbo_img_sha256": out["dtbo_img_sha256"],
            "cases": [{"name": name, "ok": case_ok, "detail": detail}
                      for name, case_ok, detail in cases],
            "note": "sample-bound static criteria only; not runtime "
                    "FDT, overlay-merge, KMI or device evidence; "
                    "probe NO-GO unchanged",
        }, indent=2, ensure_ascii=False))
        return 0 if ok else 1
    if len(argv) != 1 or argv[0].startswith("-"):
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[0], "rb") as fh:
        out = scan_dtbo(fh.read())
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
