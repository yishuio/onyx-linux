#!/usr/bin/env python3
# UNVERIFIED DRAFT -- HOST-SIDE, READ-ONLY, OFFLINE vendor-module
# dependency analysis. Companion to scripts/kmi-check.py (which compares
# __versions CRCs against a candidate kernel Module.symvers). This tool
# answers the question kmi-check.py explicitly cannot (see
# docs/kernel/KMI_OFFLINE_CHECK_PLAN.md D4 / section 3.3): which vendor
# modules provide the symbols other vendor modules import, i.e. the
# inter-module dependency graph, its load order / cycles, the symbols
# nobody in the set provides (missing), and vermagic/CRC consistency
# across the set.
#
# Hard limits:
#   * Read-only parsing of input files. Never calls fastboot/adb or any
#     device tool; never writes to a device/partition; no subprocess,
#     no network. Python standard library only.
#   * Default-reject: missing input, malformed ELF, a .ko without
#     .modinfo vermagic/name, or duplicate module names => exit 2.
#   * A clean graph is necessary, NOT sufficient: it does not prove
#     modules load/probe/work (signing & protected symbols, CFI, DT
#     binding, firmware, initcall order are separate gates).
#   * NOT validated against real onyx vendor modules: no real .ko
#     sample has been obtained yet (KMI plan D2 still open; no firmware
#     was downloaded for this tool). Only synthetic self-test data has
#     been run. Export extraction prefers __ksymtab_strings (the names
#     the kernel actually exports); the __kcrctab pairing assumes
#     __kcrctab_<sym> symtab entries whose st_value is the offset into
#     __kcrctab -- plausible for ET_REL objects but UNVERIFIED on a
#     real vendor .ko. If __ksymtab_strings is absent, defined global
#     symtab symbols are used as a fallback and flagged as approximate
#     (they include non-exported globals => possible false providers).
#
# Exit codes: 0 = PASS (no missing, no cycles, vermagic policy ok,
#             no inter-module CRC mismatch), 1 = FAIL,
#             2 = usage / input / format error.
#
# Examples:
#   vendor-deps.py --input vendor_dlkm/ --input vendor_boot_modules/ \
#       --kernel-symvers candidate/Module.symvers \
#       --expect-vermagic-suffix "SMP preempt mod_unload modversions aarch64" \
#       --vermagic-policy fail
#   vendor-deps.py --self-test
import argparse
import json
import re
import struct
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

SYMBOL_RE = re.compile(r"^[A-Za-z_.$][A-Za-z0-9_.$]*$")
CRC_RE = re.compile(r"^0x[0-9a-fA-F]{1,8}$")

ELF_MAGIC = b"\x7fELF"
ELFCLASS64 = 2
ELFDATA2LSB = 1
ET_REL = 1
EM_AARCH64 = 183
SHT_SYMTAB = 2
SHT_STRTAB = 3
SHN_UNDEF = 0
SHN_XINDEX = 0xFFFF
STB_GLOBAL = 1
STB_WEAK = 2
STT_NOTYPE = 0
STT_OBJECT = 1
STT_FUNC = 2
MODVERSION_ENTRY_SIZE = 64
MODVERSION_NAME_SIZE = 56


class InputError(Exception):
    """Missing or malformed input: default-reject, exit 2."""


def crc_str(crc):
    return "0x%08x" % crc


def norm_modname(name):
    """Kernel module names treat '-' and '_' as equivalent."""
    return name.replace("-", "_")


# ----------------------------------------------------------------------
# .ko ELF64-LE parsing: symtab, __versions, .modinfo, export sections
# ----------------------------------------------------------------------
def parse_ko(path):
    p = Path(path)
    if not p.is_file():
        raise InputError(".ko file not found: %s" % path)
    try:
        data = p.read_bytes()
    except OSError as exc:
        raise InputError("cannot read %s: %s" % (path, exc))
    if len(data) < 64 or data[:4] != ELF_MAGIC:
        raise InputError("%s: not an ELF file (bad magic/size)" % path)
    if data[4] != ELFCLASS64 or data[5] != ELFDATA2LSB:
        raise InputError("%s: only ELF64 little-endian supported "
                         "(EI_CLASS=%d EI_DATA=%d)"
                         % (path, data[4], data[5]))
    (e_type, e_machine, _v, _e, _ph, e_shoff, _f, _eh, _phe, _phn,
     e_shentsize, e_shnum, e_shstrndx) = struct.unpack_from(
        "<HHIQQQIHHHHHH", data, 16)
    if e_type != ET_REL or e_machine != EM_AARCH64:
        raise InputError("%s: e_type=%d e_machine=%d, expected "
                         "ET_REL/aarch64 .ko" % (path, e_type, e_machine))
    if e_shoff == 0 or e_shentsize != 64:
        raise InputError("%s: no/invalid section header table" % path)

    def read_shdr(i):
        off = e_shoff + i * 64
        if off + 64 > len(data):
            raise InputError("%s: section header %d out of bounds"
                             % (path, i))
        f = struct.unpack_from("<IIQQQQIIQQ", data, off)
        return {"name_off": f[0], "type": f[1], "flags": f[2],
                "addr": f[3], "offset": f[4], "size": f[5],
                "link": f[6], "info": f[7], "align": f[8],
                "entsize": f[9]}

    sh0 = read_shdr(0)
    shnum = sh0["size"] if e_shnum == 0 else e_shnum
    shstrndx = sh0["link"] if e_shstrndx == SHN_XINDEX else e_shstrndx
    if shnum == 0 or shnum > 100000 or shstrndx >= shnum \
            or shstrndx == SHN_UNDEF:
        raise InputError("%s: implausible section table "
                         "(shnum=%d shstrndx=%d)"
                         % (path, shnum, shstrndx))
    sections = [read_shdr(i) for i in range(shnum)]

    def sec_bytes(sec, name):
        off, size = sec["offset"], sec["size"]
        if off > len(data) or size > len(data) - off:
            raise InputError("%s: section %s out of bounds"
                             % (path, name))
        return data[off:off + size]

    shstr = sec_bytes(sections[shstrndx], ".shstrtab")

    def cstr(table, off, what):
        if off >= len(table):
            raise InputError("%s: %s string offset out of bounds"
                             % (path, what))
        end = table.find(b"\x00", off)
        if end < 0:
            raise InputError("%s: unterminated %s string" % (path, what))
        try:
            return table[off:end].decode("utf-8")
        except UnicodeDecodeError:
            raise InputError("%s: non-UTF8 %s string" % (path, what))

    by_name = {}
    for sec in sections:
        name = cstr(shstr, sec["name_off"], "section name")
        sec["name"] = name
        # __ksymtab may appear once; per-symbol subsections in some
        # builds are named __ksymtab_<sym> and are handled via symtab.
        if name in ("__versions", ".modinfo", "__ksymtab_strings",
                    "__kcrctab", ".symtab"):
            if name in by_name:
                raise InputError("%s: duplicate %s section"
                                 % (path, name))
            by_name[name] = sec

    # .modinfo (required: name + vermagic identify the module)
    if ".modinfo" not in by_name:
        raise InputError("%s: no .modinfo section -- default-reject"
                         % path)
    modinfo = {}
    for entry in sec_bytes(by_name[".modinfo"], ".modinfo").split(b"\x00"):
        if not entry or b"=" not in entry:
            continue
        key, _, value = entry.partition(b"=")
        try:
            modinfo.setdefault(key.decode("utf-8"),
                               []).append(value.decode("utf-8"))
        except UnicodeDecodeError:
            raise InputError("%s: non-UTF8 .modinfo entry" % path)
    name = (modinfo.get("name") or [""])[0]
    vermagic = (modinfo.get("vermagic") or [""])[0]
    if not name or not vermagic:
        raise InputError("%s: .modinfo lacks name/vermagic -- "
                         "default-reject" % path)
    depends = []
    for raw in modinfo.get("depends", []):
        depends += [norm_modname(d) for d in raw.split(",") if d]

    # __versions: imported symbol -> expected CRC (may be absent for a
    # module importing nothing versioned; unlike kmi-check.py that is
    # not fatal here, but it is reported).
    versions = {}
    if "__versions" in by_name:
        raw = sec_bytes(by_name["__versions"], "__versions")
        if len(raw) % MODVERSION_ENTRY_SIZE:
            raise InputError("%s: __versions size %d not a multiple "
                             "of %d" % (path, len(raw),
                                        MODVERSION_ENTRY_SIZE))
        for i in range(0, len(raw), MODVERSION_ENTRY_SIZE):
            crc64, = struct.unpack_from("<Q", raw, i)
            name_raw = raw[i + 8:i + MODVERSION_ENTRY_SIZE]
            nul = name_raw.find(b"\x00")
            if nul <= 0:
                raise InputError("%s: __versions entry %d empty name"
                                 % (path, i // 64))
            sym = name_raw[:nul].decode("utf-8", "strict") \
                if _utf8_ok(name_raw[:nul]) else None
            if sym is None or not SYMBOL_RE.match(sym):
                raise InputError("%s: __versions bad symbol name"
                                 % path)
            if crc64 > 0xFFFFFFFF:
                raise InputError("%s: __versions CRC for %s exceeds "
                                 "32 bits" % (path, sym))
            if sym in versions and versions[sym] != crc64:
                raise InputError("%s: duplicate __versions %s with "
                                 "conflicting CRC" % (path, sym))
            versions[sym] = crc64

    # .symtab: undefined = imports; defined global/weak = candidates.
    undefined, defined_global, kcrctab_syms = set(), set(), {}
    if ".symtab" in by_name:
        symtab = by_name[".symtab"]
        if symtab["entsize"] != 24 or symtab["size"] % 24:
            raise InputError("%s: bad .symtab entsize/size" % path)
        link = symtab["link"]
        if link >= shnum or sections[link]["type"] != SHT_STRTAB:
            raise InputError("%s: .symtab string table link invalid"
                             % path)
        strtab = sec_bytes(sections[link], ".strtab")
        raw = sec_bytes(symtab, ".symtab")
        for i in range(0, len(raw), 24):
            st_name, st_info, _other, st_shndx, st_value, _sz = \
                struct.unpack_from("<IBBHQQ", raw, i)
            if st_name == 0:
                continue
            sym = cstr(strtab, st_name, "symbol")
            bind, typ = st_info >> 4, st_info & 0xF
            if sym.startswith("__kcrctab_"):
                kcrctab_syms[sym[len("__kcrctab_"):]] = st_value
                continue
            if sym.startswith(("__ksymtab_", "__kstrtab_")):
                continue
            if st_shndx == SHN_UNDEF:
                if bind in (STB_GLOBAL, STB_WEAK) and SYMBOL_RE.match(sym):
                    undefined.add(sym)
            elif bind in (STB_GLOBAL, STB_WEAK) \
                    and typ in (STT_NOTYPE, STT_OBJECT, STT_FUNC) \
                    and SYMBOL_RE.match(sym):
                defined_global.add(sym)

    # Exports: __ksymtab_strings is authoritative when present.
    exports, export_source = set(), "symtab-defined-global (approximate)"
    if "__ksymtab_strings" in by_name:
        raw = sec_bytes(by_name["__ksymtab_strings"],
                        "__ksymtab_strings")
        exports = {s.decode("utf-8") for s in raw.split(b"\x00")
                   if s and _utf8_ok(s) and SYMBOL_RE.match(
                       s.decode("utf-8"))}
        export_source = "__ksymtab_strings"
    else:
        exports = set(defined_global)

    # Export CRCs via __kcrctab_<sym> offsets (UNVERIFIED pairing).
    export_crcs = {}
    if "__kcrctab" in by_name and kcrctab_syms:
        raw = sec_bytes(by_name["__kcrctab"], "__kcrctab")
        for sym, off in kcrctab_syms.items():
            if off + 4 <= len(raw):
                export_crcs[sym], = struct.unpack_from("<I", raw, off)

    return {
        "path": str(path),
        "name": norm_modname(name),
        "vermagic": vermagic,
        "depends": sorted(set(depends)),
        "versions": versions,          # imported symbol -> CRC
        "undefined": sorted(undefined),
        "exports": sorted(exports),
        "export_source": export_source,
        "export_crcs": export_crcs,
    }


def _utf8_ok(raw):
    try:
        raw.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


def parse_kernel_symvers(path):
    """Minimal Module.symvers reader (symbol -> CRC); strict like
    kmi-check.py: malformed lines are an input error."""
    p = Path(path)
    if not p.is_file():
        raise InputError("kernel symvers not found: %s" % path)
    symbols = {}
    for lineno, raw in enumerate(
            p.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        fields = line.split()
        if len(fields) not in (4, 5) or not CRC_RE.match(fields[0]) \
                or not SYMBOL_RE.match(fields[1]):
            raise InputError("%s:%d: malformed symvers line"
                             % (path, lineno))
        crc = int(fields[0], 16)
        if fields[1] in symbols and symbols[fields[1]] != crc:
            raise InputError("%s:%d: duplicate %s conflicting CRC"
                             % (path, lineno, fields[1]))
        symbols[fields[1]] = crc
    if not symbols:
        raise InputError("kernel symvers has no symbols: %s" % path)
    return symbols


def collect_modules(input_paths):
    modules, summary = [], []
    for raw_path in input_paths:
        p = Path(raw_path)
        if not p.exists():
            raise InputError("input not found: %s" % raw_path)
        if p.is_dir():
            kos = sorted(p.rglob("*.ko"))
            if not kos:
                raise InputError("no .ko files under directory: %s"
                                 % raw_path)
            for ko in kos:
                modules.append(parse_ko(str(ko)))
            summary.append({"input": raw_path, "kind": "directory",
                            "ko_files": len(kos)})
        elif p.suffix == ".ko":
            modules.append(parse_ko(str(p)))
            summary.append({"input": raw_path, "kind": "ko"})
        else:
            raise InputError("input is neither .ko nor directory: %s"
                             % raw_path)
    seen = {}
    for mod in modules:
        if mod["name"] in seen:
            raise InputError(
                "duplicate module name %s (%s and %s): sample set is "
                "ambiguous, refusing to guess which one loads"
                % (mod["name"], seen[mod["name"]], mod["path"]))
        seen[mod["name"]] = mod["path"]
    if not modules:
        raise InputError("no modules collected")
    return modules, summary


# ----------------------------------------------------------------------
# Graph analysis
# ----------------------------------------------------------------------
def split_vermagic(vermagic):
    parts = vermagic.split()
    return (parts[0], " ".join(parts[1:])) if parts else ("", "")


def analyse(modules, kernel_symvers=None, expect_suffix=None,
            vermagic_policy="warn"):
    kernel_symvers = kernel_symvers or {}
    warnings = []
    by_name = {m["name"]: m for m in modules}

    # symbol -> providing modules (within the set)
    providers = defaultdict(list)
    for mod in modules:
        for sym in mod["exports"]:
            providers[sym].append(mod["name"])
        if mod["export_source"] != "__ksymtab_strings":
            warnings.append(
                "%s: no __ksymtab_strings; exports approximated from "
                "defined globals (may overstate providers)"
                % mod["name"])
        if not mod["versions"]:
            warnings.append("%s: no __versions entries (imports "
                            "nothing versioned, or stripped?)"
                            % mod["name"])
    duplicate_providers = {s: sorted(v) for s, v in providers.items()
                           if len(v) > 1}
    for sym, mods in sorted(duplicate_providers.items()):
        warnings.append("symbol %s exported by multiple modules %s; "
                        "kernel resolves to first loaded"
                        % (sym, mods))

    edges = defaultdict(set)       # importer -> provider modules
    edge_symbols = defaultdict(list)
    missing = []                   # imported, provided by nobody
    kernel_provided = []
    crc_mismatch = []
    crc_unverifiable = 0
    for mod in modules:
        imported = set(mod["undefined"]) | set(mod["versions"])
        # A module never depends on itself for its own exports.
        imported -= set(mod["exports"])
        for sym in sorted(imported):
            provs = [p for p in providers.get(sym, [])
                     if p != mod["name"]]
            if provs:
                for prov in provs:
                    edges[mod["name"]].add(prov)
                    edge_symbols[(mod["name"], prov)].append(sym)
                    want = mod["versions"].get(sym)
                    got = by_name[prov]["export_crcs"].get(sym)
                    if want is not None and got is not None:
                        if want != got:
                            crc_mismatch.append({
                                "symbol": sym, "importer": mod["name"],
                                "provider": prov,
                                "importer_crc": crc_str(want),
                                "provider_crc": crc_str(got)})
                    elif want is not None:
                        crc_unverifiable += 1
            elif sym in kernel_symvers:
                kernel_provided.append({"symbol": sym,
                                        "importer": mod["name"]})
                want = mod["versions"].get(sym)
                if want is not None and want != kernel_symvers[sym]:
                    crc_mismatch.append({
                        "symbol": sym, "importer": mod["name"],
                        "provider": "kernel (symvers)",
                        "importer_crc": crc_str(want),
                        "provider_crc": crc_str(kernel_symvers[sym])})
            else:
                missing.append({
                    "symbol": sym, "importer": mod["name"],
                    "importer_crc": crc_str(mod["versions"][sym])
                    if sym in mod["versions"] else None,
                    "in_versions": sym in mod["versions"],
                    "in_undefined": sym in mod["undefined"]})
        # modinfo depends= edges (declared, may exceed symbol edges)
        for dep in mod["depends"]:
            if dep in by_name and dep != mod["name"]:
                edges[mod["name"]].add(dep)
            elif dep != mod["name"]:
                warnings.append(
                    "%s: modinfo depends on %s, not in module set "
                    "(may be built-in or missing from sample)"
                    % (mod["name"], dep))

    # Cycles via Tarjan SCC on importer->provider edges.
    sccs = _tarjan_scc(sorted(by_name), edges)
    cycles = [sorted(c) for c in sccs if len(c) > 1]

    # Load order: providers before importers (Kahn on reversed need).
    load_order, unordered = _topo_order(sorted(by_name), edges)

    # vermagic: release reported, suffix compared (MODVERSIONS rule).
    vermagic_report, vermagic_fail = [], False
    suffixes = defaultdict(list)
    for mod in modules:
        release, suffix = split_vermagic(mod["vermagic"])
        suffixes[suffix].append(mod["name"])
        status = "unchecked"
        if expect_suffix is not None:
            status = "match" if suffix == expect_suffix else "mismatch"
            if status == "mismatch":
                warnings.append(
                    "vermagic suffix mismatch in %s: got %r expected "
                    "%r" % (mod["name"], suffix, expect_suffix))
                if vermagic_policy == "fail":
                    vermagic_fail = True
        vermagic_report.append({
            "module": mod["name"], "path": mod["path"],
            "vermagic": mod["vermagic"], "release": release,
            "suffix": suffix, "suffix_status": status})
    if len(suffixes) > 1:
        warnings.append("multiple vermagic suffixes in set: %s"
                        % {k: sorted(v) for k, v in suffixes.items()})

    fail_reasons = []
    if missing:
        fail_reasons.append("%d missing symbol(s) provided by "
                            "neither the module set nor the kernel "
                            "symvers" % len(missing))
    if cycles:
        fail_reasons.append("%d dependency cycle(s)" % len(cycles))
    if crc_mismatch:
        fail_reasons.append("%d inter-module/kernel CRC mismatch(es)"
                            % len(crc_mismatch))
    if vermagic_fail:
        fail_reasons.append("vermagic suffix mismatch (policy=fail)")

    return {
        "verdict": "FAIL" if fail_reasons else "PASS",
        "fail_reasons": fail_reasons,
        "counts": {
            "modules": len(modules),
            "exported_symbols": len(providers),
            "dependency_edges": sum(len(v) for v in edges.values()),
            "kernel_provided_imports": len(kernel_provided),
            "missing_symbols": len(missing),
            "cycles": len(cycles),
            "crc_mismatch": len(crc_mismatch),
            "crc_unverifiable_no_kcrctab": crc_unverifiable,
            "duplicate_providers": len(duplicate_providers),
        },
        "dependency_graph": {
            name: sorted(edges.get(name, [])) for name in sorted(by_name)
        },
        "edge_symbols": {
            "%s -> %s" % k: sorted(v)
            for k, v in sorted(edge_symbols.items())},
        "load_order_providers_first": load_order,
        "unordered_due_to_cycle": unordered,
        "cycles": cycles,
        "missing": sorted(missing,
                          key=lambda m: (m["symbol"], m["importer"])),
        "crc_mismatch": crc_mismatch,
        "duplicate_providers": duplicate_providers,
        "vermagic": vermagic_report,
        "vermagic_suffix_groups": {k: sorted(v)
                                   for k, v in suffixes.items()},
        "modules": [{
            "name": m["name"], "path": m["path"],
            "exports": len(m["exports"]),
            "export_source": m["export_source"],
            "imports_undefined": len(m["undefined"]),
            "imports_versioned": len(m["versions"]),
            "depends": m["depends"],
        } for m in sorted(modules, key=lambda m: m["name"])],
        "warnings": warnings,
        "note": ("Graph closure is necessary, not sufficient: "
                 "signing/protected symbols, CFI, DT binding, "
                 "firmware and probe order remain separate gates. "
                 "UNVERIFIED draft; no real onyx vendor .ko sample "
                 "has been analysed (sample source still open, "
                 "KMI plan D2)."),
    }


def _tarjan_scc(nodes, edges):
    index, low, on_stack, stack, result = {}, {}, set(), [], []
    counter = [0]
    sys.setrecursionlimit(max(10000, len(nodes) * 4 + 1000))

    def strongconnect(v):
        index[v] = low[v] = counter[0]
        counter[0] += 1
        stack.append(v)
        on_stack.add(v)
        for w in sorted(edges.get(v, [])):
            if w not in index:
                strongconnect(w)
                low[v] = min(low[v], low[w])
            elif w in on_stack:
                low[v] = min(low[v], index[w])
        if low[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                on_stack.discard(w)
                comp.append(w)
                if w == v:
                    break
            result.append(comp)

    for v in nodes:
        if v not in index:
            strongconnect(v)
    return result


def _topo_order(nodes, edges):
    """Providers first. Returns (order, leftovers_in_cycles)."""
    remaining = {n: set(edges.get(n, [])) for n in nodes}
    order = []
    ready = sorted(n for n in nodes if not remaining[n])
    placed = set()
    while ready:
        n = ready.pop(0)
        if n in placed:
            continue
        placed.add(n)
        order.append(n)
        for m in nodes:
            if n in remaining[m]:
                remaining[m].discard(n)
                if not remaining[m] and m not in placed:
                    ready.append(m)
        ready.sort()
    return order, sorted(set(nodes) - placed)


# ----------------------------------------------------------------------
# Synthetic self-test
# ----------------------------------------------------------------------
def _synthetic_ko(name, vermagic, exports, imports, depends=""):
    """Minimal ELF64-LE ET_REL aarch64 object with .modinfo,
    __versions, __ksymtab_strings, __kcrctab, .symtab/.strtab,
    .shstrtab. exports/imports: list of (symbol, crc)."""
    ver = b"".join(struct.pack("<Q", crc)
                   + sym.encode().ljust(MODVERSION_NAME_SIZE, b"\x00")
                   for sym, crc in imports)
    modinfo = ("name=%s\x00vermagic=%s\x00depends=%s\x00license=GPL\x00"
               % (name, vermagic, depends)).encode()
    ksym_strings = b"".join(sym.encode() + b"\x00"
                            for sym, _ in exports)
    kcrctab = b"".join(struct.pack("<I", crc) for _, crc in exports)

    # Symbol table entries: NULL, undefined imports, defined exports,
    # __kcrctab_<sym> markers (st_value = offset into __kcrctab).
    strtab = bytearray(b"\x00")
    str_off = {}

    def intern(s):
        if s not in str_off:
            str_off[s] = len(strtab)
            strtab.extend(s.encode() + b"\x00")
        return str_off[s]

    # Section indices: 0 NULL, 1 .modinfo, 2 __versions,
    # 3 __ksymtab_strings, 4 __kcrctab, 5 .text, 6 .symtab,
    # 7 .strtab, 8 .shstrtab
    sym_entries = [(0, 0, 0, 0, 0)]
    for sym, _ in imports:
        sym_entries.append((intern(sym), (STB_GLOBAL << 4) | STT_NOTYPE,
                            0, SHN_UNDEF, 0))
    for sym, _ in exports:
        sym_entries.append((intern(sym), (STB_GLOBAL << 4) | STT_FUNC,
                            0, 5, 0))
    for i, (sym, _) in enumerate(exports):
        sym_entries.append((intern("__kcrctab_" + sym),
                            (STB_GLOBAL << 4) | STT_OBJECT, 0, 4, i * 4))
    symtab = b"".join(struct.pack("<IBBHQQ", n, info, other, shndx,
                                  value, 0)
                      for n, info, other, shndx, value in sym_entries)
    shstr = (b"\x00.modinfo\x00__versions\x00__ksymtab_strings\x00"
             b"__kcrctab\x00.text\x00.symtab\x00.strtab\x00.shstrtab\x00")
    # name offsets in shstr:
    # .modinfo=1 __versions=10 __ksymtab_strings=21 __kcrctab=39
    # .text=49 .symtab=55 .strtab=63 .shstrtab=71
    blobs = [(1, 1, modinfo, 0, 0, 1), (10, 1, ver, 0, 0, 8),
             (21, 1, ksym_strings, 0, 0, 1), (39, 1, kcrctab, 0, 0, 4),
             (49, 1, b"\xc0\x03\x5f\xd6", 0, 0, 4),
             (55, SHT_SYMTAB, symtab, 7, 1, 8),
             (63, SHT_STRTAB, bytes(strtab), 0, 0, 1),
             (71, SHT_STRTAB, shstr, 0, 0, 1)]
    offset = 64
    laid_out = []
    for name_off, typ, blob, link, info, align in blobs:
        if offset % align:
            offset += align - offset % align
        laid_out.append((name_off, typ, offset, len(blob), link, info,
                         align, 24 if typ == SHT_SYMTAB else 0))
        offset += len(blob)
    shdr_off = offset
    ehdr = bytearray(64)
    ehdr[:4] = ELF_MAGIC
    ehdr[4], ehdr[5], ehdr[6] = ELFCLASS64, ELFDATA2LSB, 1
    struct.pack_into("<HHIQQQIHHHHHH", ehdr, 16, ET_REL, EM_AARCH64, 1,
                     0, 0, shdr_off, 0, 64, 0, 0, 64, 9, 8)
    body = bytearray()
    for (_, _, off, _, _, _, _, _), (_, _, blob, _, _, _) in \
            zip(laid_out, blobs):
        body.extend(b"\x00" * (off - 64 - len(body)))
        body.extend(blob)
    shdrs = [struct.pack("<IIQQQQIIQQ", 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)]
    for name_off, typ, off, size, link, info, align, entsize in laid_out:
        shdrs.append(struct.pack("<IIQQQQIIQQ", name_off, typ, 0, 0,
                                 off, size, link, info, align, entsize))
    return bytes(ehdr) + bytes(body) + b"".join(shdrs)


def run_self_test():
    suffix = "SMP preempt mod_unload modversions aarch64"
    vm = "6.6.57-android15-8-4k " + suffix
    cases = []

    def record(case, ok, detail):
        cases.append({"case": case, "ok": bool(ok), "detail": detail})

    with tempfile.TemporaryDirectory(prefix="vendor-deps-selftest-") as td:
        td = Path(td)

        def write(fname, *args, **kw):
            path = td / fname
            path.write_bytes(_synthetic_ko(*args, **kw))
            return str(path)

        # Chain: app_mod -> mid_mod -> base_mod; base also uses a
        # kernel symbol supplied via symvers.
        base = write("base_mod.ko", "base_mod", vm,
                     exports=[("base_export", 0xAAAA0001)],
                     imports=[("_printk", 0x11111111)])
        mid = write("mid_mod.ko", "mid-mod", vm,
                    exports=[("mid_export", 0xBBBB0002)],
                    imports=[("base_export", 0xAAAA0001)],
                    depends="base_mod")
        app = write("app_mod.ko", "app_mod", vm,
                    exports=[],
                    imports=[("mid_export", 0xBBBB0002),
                             ("base_export", 0xAAAA0001)])
        symvers = td / "Module.symvers"
        symvers.write_text("0x11111111\t_printk\tvmlinux\t"
                           "EXPORT_SYMBOL\n", encoding="utf-8")
        kernel = parse_kernel_symvers(str(symvers))
        modules, _ = collect_modules([base, mid, app])
        r = analyse(modules, kernel, expect_suffix=suffix,
                    vermagic_policy="fail")
        record("chain_graph_and_load_order",
               r["verdict"] == "PASS"
               and r["dependency_graph"]["app_mod"] ==
               ["base_mod", "mid_mod"]
               and r["dependency_graph"]["mid_mod"] == ["base_mod"]
               and r["load_order_providers_first"] ==
               ["base_mod", "mid_mod", "app_mod"]
               and r["counts"]["missing_symbols"] == 0
               and r["counts"]["kernel_provided_imports"] == 1,
               "verdict=%s graph=%s order=%s"
               % (r["verdict"], r["dependency_graph"],
                  r["load_order_providers_first"]))

        # Missing symbol: nobody provides it, kernel symvers lacks it.
        needy = write("needy_mod.ko", "needy_mod", vm, exports=[],
                      imports=[("ghost_export", 0xCCCC0003)])
        modules, _ = collect_modules([base, needy])
        r = analyse(modules, kernel)
        record("missing_symbol_reported",
               r["verdict"] == "FAIL"
               and [m["symbol"] for m in r["missing"]] ==
               ["ghost_export"]
               and r["missing"][0]["importer"] == "needy_mod",
               "verdict=%s missing=%s" % (r["verdict"], r["missing"]))

        # Without kernel symvers, _printk is (correctly) missing too:
        # demonstrates why the kernel reference must be supplied.
        modules, _ = collect_modules([base])
        r = analyse(modules, {})
        record("kernel_symbol_missing_without_symvers",
               [m["symbol"] for m in r["missing"]] == ["_printk"],
               "missing=%s" % (r["missing"],))

        # Inter-module CRC mismatch via __kcrctab pairing.
        bad_mid = write("bad_mid.ko", "bad_mid", vm, exports=[],
                        imports=[("base_export", 0xDEADBEEF)])
        modules, _ = collect_modules([base, bad_mid])
        r = analyse(modules, kernel)
        record("intermodule_crc_mismatch",
               r["verdict"] == "FAIL"
               and len(r["crc_mismatch"]) == 1
               and r["crc_mismatch"][0]["provider"] == "base_mod",
               "mismatch=%s" % (r["crc_mismatch"],))

        # Cycle: a <-> b.
        cyc_a = write("cyc_a.ko", "cyc_a", vm,
                      exports=[("a_export", 0x1)],
                      imports=[("b_export", 0x2)])
        cyc_b = write("cyc_b.ko", "cyc_b", vm,
                      exports=[("b_export", 0x2)],
                      imports=[("a_export", 0x1)])
        modules, _ = collect_modules([cyc_a, cyc_b])
        r = analyse(modules, kernel)
        record("dependency_cycle_detected",
               r["verdict"] == "FAIL"
               and r["cycles"] == [["cyc_a", "cyc_b"]]
               and r["unordered_due_to_cycle"] == ["cyc_a", "cyc_b"],
               "cycles=%s" % (r["cycles"],))

        # vermagic suffix outlier: warn vs fail policy.
        odd = write("odd_mod.ko", "odd_mod",
                    "6.6.57-android15-8-4k SMP modversions aarch64",
                    exports=[], imports=[])
        modules, _ = collect_modules([base, odd])
        r = analyse(modules, kernel, expect_suffix=suffix)
        record("vermagic_outlier_warns",
               r["verdict"] == "PASS"
               and len(r["vermagic_suffix_groups"]) == 2,
               "groups=%s" % (r["vermagic_suffix_groups"],))
        r = analyse(modules, kernel, expect_suffix=suffix,
                    vermagic_policy="fail")
        record("vermagic_outlier_fails_under_policy",
               r["verdict"] == "FAIL",
               "reasons=%s" % (r["fail_reasons"],))

        # Duplicate provider + duplicate module name handling.
        dup = write("dup_mod.ko", "dup_mod", vm,
                    exports=[("base_export", 0xAAAA0001)], imports=[])
        modules, _ = collect_modules([base, dup])
        r = analyse(modules, kernel)
        record("duplicate_provider_warned",
               r["duplicate_providers"].get("base_export") ==
               ["base_mod", "dup_mod"],
               "dup=%s" % (r["duplicate_providers"],))
        try:
            collect_modules([base, base])
            record("duplicate_module_name_rejected", False,
                   "no InputError")
        except InputError as exc:
            record("duplicate_module_name_rejected", True, str(exc))

        # Default-reject malformed inputs.
        junk = td / "junk.ko"
        junk.write_bytes(b"not an elf")
        for case, fn in (
                ("malformed_ko_rejected",
                 lambda: parse_ko(str(junk))),
                ("missing_input_rejected",
                 lambda: collect_modules([str(td / "nope.ko")])),
                ("empty_dir_rejected",
                 lambda: collect_modules([str(td / "empty")]))):
            if case == "empty_dir_rejected":
                (td / "empty").mkdir(exist_ok=True)
            try:
                fn()
                record(case, False, "no InputError raised")
            except InputError as exc:
                record(case, True, "InputError: %s" % exc)

    ok = all(c["ok"] for c in cases)
    print(json.dumps({
        "self_test": "PASS" if ok else "FAIL",
        "synthetic_only": True,
        "note": ("Synthetic ELF64 .ko files in a temporary directory. "
                 "NOT validation against real onyx vendor modules; "
                 "no real sample obtained, no firmware downloaded."),
        "passed": sum(1 for c in cases if c["ok"]),
        "total": len(cases),
        "cases": cases,
    }, indent=2, ensure_ascii=False))
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Offline vendor-module dependency graph analysis "
                    "(UNVERIFIED draft, read-only, stdlib only; "
                    "never touches a device)")
    ap.add_argument("--input", action="append", default=[],
                    help=".ko file or directory of .ko files; "
                         "repeatable")
    ap.add_argument("--kernel-symvers",
                    help="candidate kernel Module.symvers; imports "
                         "found here are kernel-provided, the rest "
                         "must be provided by the module set. Without "
                         "it, kernel imports are reported missing.")
    ap.add_argument("--expect-vermagic-suffix",
                    help='expected vermagic flag suffix, e.g. "SMP '
                         'preempt mod_unload modversions aarch64"')
    ap.add_argument("--vermagic-policy", choices=("warn", "fail"),
                    default="warn")
    ap.add_argument("--self-test", action="store_true",
                    help="run synthetic-data self-test and exit")
    args = ap.parse_args(argv)
    if args.self_test:
        return run_self_test()
    if not args.input:
        print(json.dumps({"verdict": "ERROR",
                          "error": "at least one --input required "
                                   "(or --self-test); default-reject"},
                         indent=2))
        return 2
    try:
        modules, summary = collect_modules(args.input)
        kernel = parse_kernel_symvers(args.kernel_symvers) \
            if args.kernel_symvers else {}
    except InputError as exc:
        print(json.dumps({"verdict": "ERROR", "error": str(exc)},
                         indent=2, ensure_ascii=False))
        return 2
    result = analyse(modules, kernel,
                     expect_suffix=args.expect_vermagic_suffix,
                     vermagic_policy=args.vermagic_policy)
    result["inputs"] = summary
    result["kernel_symvers"] = args.kernel_symvers
    if not args.kernel_symvers:
        result["warnings"].append(
            "no --kernel-symvers supplied: kernel-provided imports "
            "are reported as missing; supply the candidate kernel "
            "Module.symvers for a meaningful missing list")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
