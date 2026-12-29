#!/usr/bin/env python3
# Host-side, read-only, stdlib-only analysis of real stock .ko files.
# Parses ELF64 sections __versions/.modinfo/__ksymtab*/__kcrctab*/.symtab.
# Never executes inputs, never touches a device, no subprocess/network.
# Outputs JSON summary + symvers-style export tables (symbol names/CRCs only).
import argparse, collections, csv, hashlib, json, pathlib, struct, sys
from pathlib import Path

def parse_elf(data, path):
    if len(data) < 64 or data[:4] != b"\x7fELF" or data[4] != 2 or data[5] != 1:
        raise ValueError(f"{path}: not ELF64-LE")
    e_shoff, = struct.unpack_from("<Q", data, 0x28)
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", data, 0x3a)
    secs = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        name, typ, flags, addr, offset, size, link, info, align, entsize = \
            struct.unpack_from("<IIQQQQIIQQ", data, off)
        secs.append(dict(name_off=name, type=typ, addr=addr, offset=offset,
                         size=size, link=link, info=info, entsize=entsize))
    def sec_bytes(s):
        return data[s["offset"]:s["offset"]+s["size"]] if s["type"] != 8 else b""
    shstr = sec_bytes(secs[e_shstrndx]) if e_shstrndx < len(secs) else b""
    def cstr(tab, off):
        end = tab.find(b"\0", off)
        return tab[off:end if end >= 0 else len(tab)].decode("utf-8", "replace")
    for s in secs:
        s["name"] = cstr(shstr, s["name_off"])
    by_name = {}
    for s in secs:
        by_name.setdefault(s["name"], []).append(s)
    # modinfo
    modinfo = collections.defaultdict(list)
    for s in by_name.get(".modinfo", []):
        for item in sec_bytes(s).split(b"\0"):
            if b"=" in item:
                k, v = item.split(b"=", 1)
                modinfo[k.decode()].append(v.decode("utf-8", "replace"))
    # __versions: 64B entries {u64 crc; char name[56]}
    versions = {}
    ext = [n for n in by_name if n.startswith("__version_ext")]
    for s in by_name.get("__versions", []):
        raw = sec_bytes(s)
        for i in range(0, len(raw) - 63, 64):
            crc, = struct.unpack_from("<Q", raw, i)
            name = raw[i+8:i+64].split(b"\0")[0].decode()
            if name:
                versions[name] = crc & 0xffffffff
    # symtab
    symbols = []  # (name, info, shndx, value)
    for s in secs:
        if s["type"] == 2 and s["entsize"]:  # SYMTAB
            strtab = sec_bytes(secs[s["link"]])
            raw = sec_bytes(s)
            for i in range(0, len(raw) - 23, 24):
                noff, info, other, shndx, value, size = struct.unpack_from("<IBBHQQ", raw, i)
                symbols.append((cstr(strtab, noff), info, shndx, value))
    undefined = sorted({n for n, info, shndx, v in symbols if n and shndx == 0})
    # exports: __ksymtab_<sym> local symbols give entry offset in section;
    # entry is 12B (3x s32 relative), index=offset/12; CRC in matching
    # __kcrctab[_gpl...] u32 array at same index. Section of the
    # __ksymtab_<sym> symbol tells which table (plain/gpl/...).
    exports = {}
    export_kind = {}
    sec_by_idx = secs
    for name, info, shndx, value in symbols:
        if not name.startswith("__ksymtab_") or shndx == 0 or shndx >= len(sec_by_idx):
            continue
        sym = name[len("__ksymtab_"):]
        ksec = sec_by_idx[shndx]["name"]  # __ksymtab / __ksymtab_gpl / ...
        suffix = ksec[len("__ksymtab"):]  # '' or '_gpl' etc
        crc_secs = by_name.get("__kcrctab" + suffix, [])
        crc = None
        if crc_secs and value % 12 == 0:
            idx = value // 12
            raw = sec_bytes(crc_secs[0])
            if idx * 4 + 4 <= len(raw):
                crc, = struct.unpack_from("<I", raw, idx * 4)
        exports[sym] = crc
        export_kind[sym] = "EXPORT_SYMBOL" + suffix.upper()
    return dict(modinfo={k: v for k, v in modinfo.items()}, versions=versions,
                undefined=undefined, exports=exports, export_kind=export_kind,
                ext_sections=ext,
                sections=sorted(by_name.keys()))

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(Path(__file__).resolve().parent.parent))
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = Path(args.root); out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    manifest = root / "firmware/ko-manifest.tsv"
    src_dirs = {
        "vendor_dlkm": root / "firmware/modules/vendor_dlkm/lib/modules",
        "vendor_boot": root / "firmware/modules/vendor_boot/lib/modules",
        "system_dlkm": root / "firmware/modules/system_dlkm/flatten/lib/modules",
    }
    rows = list(csv.DictReader(manifest.open(), delimiter="\t"))
    mods = []
    errors = []
    for r in rows:
        p = src_dirs[r["source"]] / r["name"]
        try:
            data = p.read_bytes()
            sha = hashlib.sha256(data).hexdigest()
            if sha != r["sha256"]:
                errors.append(f"hash mismatch {r['source']}/{r['name']}")
            info = parse_elf(data, p)
        except Exception as e:
            errors.append(str(e)); continue
        mods.append(dict(source=r["source"], name=r["name"],
                         module=r["name"][:-3].replace("-", "_"),
                         size=len(data), sha256=sha, **info))
    # canonical: dedupe identical name+hash (vendor_boot copies of vendor_dlkm)
    seen = {}; canonical = []; dup_identical = 0; dup_variants = []
    for m in mods:
        key = m["name"]
        if key in seen:
            if seen[key]["sha256"] == m["sha256"]:
                dup_identical += 1
                seen[key].setdefault("also_in", []).append(m["source"])
                continue
            dup_variants.append(m["name"])
            canonical.append(m)  # keep both variants (zram/zsmalloc)
        else:
            seen[key] = m; canonical.append(m)
    # import CRC consistency across all records
    import_crc = collections.defaultdict(dict)  # sym -> crc -> [mods]
    for m in mods:
        for sym, crc in m["versions"].items():
            import_crc[sym].setdefault(crc, []).append(f"{m['source']}/{m['name']}")
    import_conflicts = {s: {hex(c): v[:5] for c, v in d.items()}
                        for s, d in import_crc.items() if len(d) > 1}
    # export table (canonical), conflicts
    export_crc = collections.defaultdict(dict)
    for m in canonical:
        for sym, crc in m["exports"].items():
            export_crc[sym].setdefault(crc, []).append(f"{m['source']}/{m['name']}")
    export_conflicts = {s: {str(c): v for c, v in d.items()}
                        for s, d in export_crc.items() if len(d) > 1}
    providers = {}
    for m in canonical:
        for sym, crc in m["exports"].items():
            providers.setdefault(sym, []).append((m, crc))
    # internal consistency: import satisfied by module set?
    satisfied = mismatch = unresolved = 0
    mismatch_list = []; unresolved_syms = collections.Counter()
    unresolved_by_source = collections.Counter()
    for m in canonical:
        for sym, crc in m["versions"].items():
            if sym in providers:
                if any(c == crc for _, c in providers[sym]):
                    satisfied += 1
                else:
                    mismatch += 1
                    mismatch_list.append(dict(symbol=sym, importer=f"{m['source']}/{m['name']}",
                        import_crc=hex(crc),
                        provider_crcs=[hex(c) if c is not None else None for _, c in providers[sym]],
                        providers=[f"{p['source']}/{p['name']}" for p, _ in providers[sym]]))
            else:
                unresolved += 1; unresolved_syms[sym] += 1
                unresolved_by_source[m["source"]] += 1
    # module_layout CRC by source (ABI fingerprint)
    layout = collections.defaultdict(collections.Counter)
    for m in mods:
        if "module_layout" in m["versions"]:
            layout[m["source"]][hex(m["versions"]["module_layout"])] += 1
    vermagic = collections.defaultdict(collections.Counter)
    for m in mods:
        for v in m["modinfo"].get("vermagic", []):
            vermagic[m["source"]][v] += 1
    # dependency graph from modinfo depends (canonical, name-keyed)
    name_to_mod = {}
    for m in canonical:
        name_to_mod.setdefault(m["module"].replace("-","_"), m)
    edges = {}; missing_deps = collections.Counter()
    for m in canonical:
        deps = []
        for d in m["modinfo"].get("depends", []):
            deps += [x for x in d.split(",") if x]
        edges[f"{m['source']}/{m['name']}"] = deps
        for d in deps:
            if d.replace("-","_") not in name_to_mod:
                missing_deps[d] += 1
    # cycles via DFS on module-name graph
    graph = {m["module"].replace("-","_"): [d.replace("-","_") for d in sum((x.split(",") for x in m["modinfo"].get("depends", [])), []) if d]
             for m in canonical}
    cycles = []; state = {}; stack = []
    sys.setrecursionlimit(10000)
    def dfs(n):
        state[n] = 1; stack.append(n)
        for d in graph.get(n, []):
            if d not in graph: continue
            if state.get(d) == 1:
                cycles.append(stack[stack.index(d):] + [d])
            elif state.get(d, 0) == 0:
                dfs(d)
        stack.pop(); state[n] = 2
    for n in list(graph):
        if state.get(n, 0) == 0: dfs(n)
    # modules.load / dep coverage
    load_files = {
        "vendor_boot": root/"firmware/modules/vendor_boot/lib/modules/modules.load",
        "vendor_dlkm": root/"firmware/modules/vendor_dlkm/lib/modules/modules.load",
    }
    sys_load = list((root/"firmware/modules/system_dlkm/lib/modules").glob("*/modules.load"))
    if sys_load: load_files["system_dlkm"] = sys_load[0]
    loads = {}
    all_names = {m["name"] for m in mods}
    for k, p in load_files.items():
        names = [l.strip() for l in p.read_text().splitlines() if l.strip()]
        base=[pathlib.Path(n).name for n in names]
        loads[k] = dict(count=len(names), unique=len(set(base)),
                        not_in_manifest=sorted(set(base) - all_names))
    # undefined vs __versions cross-check
    undef_not_versioned = collections.Counter(); versioned_not_undef = 0
    for m in canonical:
        u = set(m["undefined"]); v = set(m["versions"])
        for s in u - v: undef_not_versioned[s] += 1
        versioned_not_undef += len(v - u)
    # key L0 modules presence + closure size
    key = ["phy_qcom_ufs","ufshcd","ufs_qcom","dwc3","dwc3_msm","usb_f_ncm",
           "usb_f_acm","msm_drm","msm_kgsl","nt38771_touch","qca_cld3_wcn7750",
           "cnss2","bq27z561","sc8581","hl7603","aw882xx_dlkm","wcd9378_dlkm"]
    key_info = {}
    for k in key:
        m = name_to_mod.get(k)
        if m:
            # transitive depends closure
            clo = set(); todo = [k]
            while todo:
                n = todo.pop()
                if n in clo: continue
                clo.add(n); todo += graph.get(n, [])
            key_info[k] = dict(present=f"{m['source']}/{m['name']}",
                               direct_deps=graph.get(k, []), closure_size=len(clo))
        else:
            key_info[k] = dict(present=None)
    summary = dict(
        manifest_rows=len(rows), parsed=len(mods), errors=errors,
        by_source=dict(collections.Counter(m["source"] for m in mods)),
        canonical_modules=len(canonical), dup_identical_records=dup_identical,
        dup_variant_names=sorted(set(dup_variants)),
        vermagic={k: dict(v) for k, v in vermagic.items()},
        module_layout_crc={k: dict(v) for k, v in layout.items()},
        import_symbols_unique=len(import_crc),
        import_edges_canonical=sum(len(m["versions"]) for m in canonical),
        import_crc_conflicts=import_conflicts,
        export_symbols_unique=len(export_crc),
        export_edges_canonical=sum(len(m["exports"]) for m in canonical),
        exports_without_crc=sum(1 for m in canonical for c in m["exports"].values() if c is None),
        export_crc_conflicts=export_conflicts,
        internal=dict(satisfied_edges=satisfied, mismatch_edges=mismatch,
                      unresolved_edges=unresolved,
                      unresolved_unique_symbols=len(unresolved_syms),
                      unresolved_by_source=dict(unresolved_by_source),
                      mismatch_list=mismatch_list[:50]),
        ext_version_sections=sorted({s for m in mods for s in m["ext_sections"]}),
        undefined_not_in_versions_top=undef_not_versioned.most_common(30),
        undefined_not_in_versions_unique=len(undef_not_versioned),
        versioned_not_undefined_edges=versioned_not_undef,
        missing_depends_targets=dict(missing_deps),
        dependency_cycles=cycles[:20], cycle_count=len(cycles),
        modules_load=loads, key_modules=key_info,
        top_unresolved=unresolved_syms.most_common(40),
        top_providers=sorted(((len(m["exports"]), f"{m['source']}/{m['name']}")
                              for m in canonical), reverse=True)[:20],
        top_importers=sorted(((len(m["versions"]), f"{m['source']}/{m['name']}")
                              for m in canonical), reverse=True)[:20],
    )
    (out/"kmi-real-summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False))
    # vendor export symvers (canonical; conflicts excluded and reported)
    lines = []
    for m in sorted(canonical, key=lambda x: x["name"]):
        for sym in sorted(m["exports"]):
            crc = m["exports"][sym]
            if crc is None or sym in export_conflicts: continue
            lines.append(f"0x{crc:08x}\t{sym}\t{m['source']}/{m['name'][:-3]}\t{m['export_kind'][sym]}")
    (out/"vendor-exports.symvers").write_text("\n".join(sorted(set(lines))) + "\n")
    # required imports symvers (union, conflict-free only)
    lines = []
    for sym, d in sorted(import_crc.items()):
        if len(d) == 1:
            crc = next(iter(d))
            lines.append(f"0x{crc:08x}\t{sym}\trequired-by-vendor\tEXPORT_SYMBOL")
    (out/"required-imports.symvers").write_text("\n".join(lines) + "\n")
    # unresolved (presumed kernel-provided) required set
    lines = []
    for sym in sorted(unresolved_syms):
        d = import_crc[sym]
        if len(d) == 1:
            lines.append(f"0x{next(iter(d)):08x}\t{sym}\trequired-from-kernel\tEXPORT_SYMBOL")
    (out/"required-from-kernel.symvers").write_text("\n".join(lines) + "\n")
    # dependency edges tsv
    with (out/"depends-edges.tsv").open("w") as f:
        f.write("module\tdepends_on\n")
        for mod in sorted(edges):
            for d in edges[mod]:
                f.write(f"{mod}\t{d}\n")
    print(json.dumps({k: summary[k] for k in
          ["manifest_rows","parsed","canonical_modules","import_symbols_unique",
           "export_symbols_unique","internal","module_layout_crc"]},
          indent=1, ensure_ascii=False))
    return 0 if not errors else 1

if __name__ == "__main__":
    sys.exit(main())
