#!/usr/bin/env python3
# UNVERIFIED DRAFT -- HOST-SIDE, READ-ONLY, OFFLINE KMI CRC COMPARISON ONLY.
#
# Purpose (see docs/kernel/KMI_OFFLINE_CHECK_PLAN.md):
#   Compare the symbol CRCs that vendor .ko modules were built against
#   (their ELF "__versions" section, CONFIG_MODVERSIONS) -- or a baseline
#   Module.symvers -- against a candidate kernel's Module.symvers
#   (e.g. ACK android15-6.6-2025-03 + layout-neutral fragment), BEFORE any
#   device is touched. This is the first gate for the (a') route in
#   docs/kernel/KERNEL_REUSE_FEASIBILITY.md.
#
# Hard limits:
#   * Read-only parsing of input files. Never calls fastboot/adb or any
#     device tool; never writes to a device/partition; no subprocess at all.
#   * Python standard library only.
#   * Default-reject: missing input, unknown/malformed format, duplicate
#     symbol with conflicting CRC, or a .ko without __versions => exit 2.
#   * CRC equality is necessary, NOT sufficient: it does not prove a module
#     loads, probes, or works (signing/protected symbols, CFI, DT binding,
#     firmware, module dependency closure are separate gates).
#   * NOT validated on a real device or against real onyx vendor modules.
#     Only synthetic self-test data has been run (see --self-test).
#
# Exit codes: 0 = PASS, 1 = FAIL (CRC mismatch / missing symbol /
#             vermagic failure under --vermagic-policy fail / extra symbol
#             under --strict-extra), 2 = usage / input / format error.
#
# Examples:
#   kmi-check.py --reference candidate/Module.symvers \
#       --input vendor_dlkm/ --input vendor_boot_modules/ \
#       --expect-vermagic-suffix "SMP preempt mod_unload modversions aarch64"
#   kmi-check.py --reference candidate/Module.symvers \
#       --input baseline/Module.symvers
#   kmi-check.py --self-test
import argparse
import json
import re
import struct
import sys
import tempfile
from pathlib import Path

EXPORT_TYPES = {
    "EXPORT_SYMBOL",
    "EXPORT_SYMBOL_GPL",
    "EXPORT_SYMBOL_GPL_FUTURE",
    "EXPORT_SYMBOL_NS",
    "EXPORT_SYMBOL_NS_GPL",
    "EXPORT_SYMBOL_NS_GPL_FUTURE",
}
CRC_RE = re.compile(r"^0x[0-9a-fA-F]{1,8}$")
SYMBOL_RE = re.compile(r"^[A-Za-z_.$][A-Za-z0-9_.$]*$")

# ELF64 little-endian constants (only format this draft accepts).
ELF_MAGIC = b"\x7fELF"
ELFCLASS64 = 2
ELFDATA2LSB = 1
ET_REL = 1
EM_AARCH64 = 183
SHN_UNDEF = 0
SHN_LORESERVE = 0xFF00
SHN_XINDEX = 0xFFFF
PN_XNUM = 0xFFFF
# struct modversion_info on 64-bit: unsigned long crc; char name[56];
# (MODULE_NAME_LEN = 64 - sizeof(unsigned long)); entry size is 64 bytes.
MODVERSION_ENTRY_SIZE = 64
MODVERSION_NAME_SIZE = 56


class InputError(Exception):
    """Missing or malformed input: default-reject, exit 2."""


def crc_str(crc):
    return "0x%08x" % crc


# --------------------------------------------------------------------------
# (a) Module.symvers text parsing
# Format per line (tab separated in real builds; whitespace tolerated):
#   <CRC> <Symbol> <Module> <Export Type> [<Namespace>]
# --------------------------------------------------------------------------
def parse_symvers(path):
    p = Path(path)
    if not p.is_file():
        raise InputError("symvers file not found: %s" % path)
    try:
        text = p.read_text(encoding="utf-8", errors="strict")
    except (OSError, UnicodeDecodeError) as exc:
        raise InputError("cannot read symvers %s: %s" % (path, exc))
    symbols = {}
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        fields = line.split()
        if len(fields) not in (4, 5):
            raise InputError(
                "%s:%d: expected 4 or 5 fields (CRC symbol module export "
                "[namespace]), got %d" % (path, lineno, len(fields)))
        crc_s, symbol, module, export = fields[:4]
        namespace = fields[4] if len(fields) == 5 else ""
        if not CRC_RE.match(crc_s):
            raise InputError("%s:%d: bad CRC %r" % (path, lineno, crc_s))
        if not SYMBOL_RE.match(symbol):
            raise InputError("%s:%d: bad symbol name %r" % (path, lineno, symbol))
        if export not in EXPORT_TYPES:
            raise InputError(
                "%s:%d: unknown export type %r" % (path, lineno, export))
        crc = int(crc_s, 16)
        prev = symbols.get(symbol)
        if prev is not None and prev["crc"] != crc:
            raise InputError(
                "%s:%d: duplicate symbol %s with conflicting CRC "
                "(%s vs %s)" % (path, lineno, symbol,
                                 crc_str(prev["crc"]), crc_str(crc)))
        symbols[symbol] = {"crc": crc, "module": module,
                           "export": export, "namespace": namespace}
    if not symbols:
        raise InputError("symvers file has no symbols: %s" % path)
    return symbols


# --------------------------------------------------------------------------
# (b) .ko ELF64 little-endian parsing: __versions + .modinfo vermagic
# --------------------------------------------------------------------------
def _section_bytes(data, sec, path, name):
    off, size = sec["offset"], sec["size"]
    if off > len(data) or size > len(data) - off:
        raise InputError("%s: section %s out of bounds (off=%d size=%d "
                         "file=%d)" % (path, name, off, size, len(data)))
    return data[off:off + size]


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
    if data[4] != ELFCLASS64:
        raise InputError("%s: not ELF64 (EI_CLASS=%d); draft supports "
                         "ELF64 only" % (path, data[4]))
    if data[5] != ELFDATA2LSB:
        raise InputError("%s: not little-endian (EI_DATA=%d); draft "
                         "supports little-endian only" % (path, data[5]))
    (e_type, e_machine, _e_version, _e_entry, _e_phoff, e_shoff,
     _e_flags, _e_ehsize, _e_phentsize, _e_phnum, e_shentsize,
     e_shnum, e_shstrndx) = struct.unpack_from("<HHIQQQIHHHHHH", data, 16)
    if e_type != ET_REL:
        raise InputError("%s: e_type=%d, expected ET_REL (1) for a .ko"
                         % (path, e_type))
    if e_machine != EM_AARCH64:
        raise InputError("%s: e_machine=%d, expected EM_AARCH64 (183)"
                         % (path, e_machine))
    if e_shoff == 0 or e_shentsize != 64:
        raise InputError("%s: no/invalid section header table "
                         "(e_shoff=%d e_shentsize=%d)"
                         % (path, e_shoff, e_shentsize))

    def read_shdr(index):
        off = e_shoff + index * 64
        if off + 64 > len(data):
            raise InputError("%s: section header %d out of bounds"
                             % (path, index))
        (sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size,
         sh_link, sh_info, sh_align, sh_entsize) = struct.unpack_from(
            "<IIQQQQIIQQ", data, off)
        return {"name_off": sh_name, "type": sh_type, "flags": sh_flags,
                "addr": sh_addr, "offset": sh_offset, "size": sh_size,
                "link": sh_link, "info": sh_info, "align": sh_align,
                "entsize": sh_entsize}

    # Extended section numbering: real counts live in section header 0.
    sh0 = read_shdr(0)
    shnum = sh0["size"] if e_shnum == 0 else e_shnum
    shstrndx = sh0["link"] if e_shstrndx == SHN_XINDEX else e_shstrndx
    if shnum == 0 or shnum > 100000:
        raise InputError("%s: implausible section count %d" % (path, shnum))
    if shstrndx == SHN_UNDEF or shstrndx >= shnum:
        raise InputError("%s: no section-name string table "
                         "(e_shstrndx=%d)" % (path, e_shstrndx))
    sections = [read_shdr(i) for i in range(shnum)]
    shstr = _section_bytes(data, sections[shstrndx], path, ".shstrtab")

    def sec_name(sec):
        start = sec["name_off"]
        if start >= len(shstr):
            raise InputError("%s: section name offset out of bounds" % path)
        end = shstr.find(b"\x00", start)
        if end < 0:
            raise InputError("%s: unterminated section name" % path)
        try:
            return shstr[start:end].decode("utf-8")
        except UnicodeDecodeError:
            raise InputError("%s: non-UTF8 section name" % path)

    by_name = {}
    for sec in sections:
        name = sec_name(sec)
        if name in ("__versions", ".modinfo"):
            if name in by_name:
                raise InputError("%s: duplicate %s section" % (path, name))
            by_name[name] = sec

    if "__versions" not in by_name:
        raise InputError(
            "%s: no __versions section (CONFIG_MODVERSIONS off, stripped, "
            "or not a vendor module built against a GKI) -- default-reject"
            % path)
    raw = _section_bytes(data, by_name["__versions"], path, "__versions")
    if len(raw) == 0 or len(raw) % MODVERSION_ENTRY_SIZE != 0:
        raise InputError("%s: __versions size %d is not a positive "
                         "multiple of %d" % (path, len(raw),
                                             MODVERSION_ENTRY_SIZE))
    versions = {}
    for i in range(0, len(raw), MODVERSION_ENTRY_SIZE):
        crc64, = struct.unpack_from("<Q", raw, i)
        name_raw = raw[i + 8:i + MODVERSION_ENTRY_SIZE]
        nul = name_raw.find(b"\x00")
        if nul <= 0:
            raise InputError("%s: __versions entry %d has empty/"
                             "unterminated name" % (path, i // 64))
        try:
            symbol = name_raw[:nul].decode("utf-8")
        except UnicodeDecodeError:
            raise InputError("%s: __versions entry %d non-UTF8 name"
                             % (path, i // 64))
        if not SYMBOL_RE.match(symbol):
            raise InputError("%s: __versions bad symbol name %r"
                             % (path, symbol))
        if crc64 > 0xFFFFFFFF:
            raise InputError("%s: __versions CRC for %s exceeds 32 bits "
                             "(0x%x); unknown format" % (path, symbol, crc64))
        if symbol in versions and versions[symbol] != crc64:
            raise InputError("%s: duplicate __versions symbol %s with "
                             "conflicting CRC" % (path, symbol))
        versions[symbol] = crc64

    modinfo = {}
    if ".modinfo" in by_name:
        raw_info = _section_bytes(data, by_name[".modinfo"], path, ".modinfo")
        for entry in raw_info.split(b"\x00"):
            if not entry:
                continue
            if b"=" not in entry:
                continue
            key, _, value = entry.partition(b"=")
            try:
                modinfo[key.decode("utf-8")] = value.decode("utf-8")
            except UnicodeDecodeError:
                raise InputError("%s: non-UTF8 .modinfo entry" % path)
    vermagic = modinfo.get("vermagic")
    if not vermagic:
        raise InputError("%s: no vermagic in .modinfo -- default-reject"
                         % path)
    return {"path": str(path), "vermagic": vermagic,
            "name": modinfo.get("name", ""), "versions": versions}


# --------------------------------------------------------------------------
# Comparison
# --------------------------------------------------------------------------
def split_vermagic(vermagic):
    """Return (release, suffix). Under CONFIG_MODVERSIONS the kernel's
    vermagic check skips the release and compares the flag suffix; the
    release difference alone (6.6.57 modules vs 6.6.77 kernel) is the
    known GKI pseudo-contradiction, so it is reported, not failed."""
    parts = vermagic.split()
    if not parts:
        return "", ""
    return parts[0], " ".join(parts[1:])


def compare(reference, required, modules, expect_suffix=None,
            vermagic_policy="warn", strict_extra=False):
    """reference: {symbol: {crc,...}} candidate-kernel exports.
    required: {symbol: {"crc": int, "sources": [str,...]}}
    modules: list of parse_ko results (for vermagic reporting)."""
    matched, mismatch, missing = [], [], []
    warnings = []
    for symbol in sorted(required):
        want = required[symbol]["crc"]
        if want == 0:
            warnings.append("required symbol %s has CRC 0 "
                            "(MODVERSIONS off at build time?)" % symbol)
        ref = reference.get(symbol)
        if ref is None:
            missing.append({"symbol": symbol, "required_crc": crc_str(want),
                            "sources": sorted(required[symbol]["sources"])})
        elif ref["crc"] != want:
            mismatch.append({"symbol": symbol,
                             "required_crc": crc_str(want),
                             "reference_crc": crc_str(ref["crc"]),
                             "reference_module": ref.get("module", ""),
                             "sources": sorted(required[symbol]["sources"])})
        else:
            matched.append(symbol)
    extra = sorted(set(reference) - set(required))

    vermagic_report = []
    vermagic_fail = False
    for mod in modules:
        release, suffix = split_vermagic(mod["vermagic"])
        entry = {"path": mod["path"], "name": mod.get("name", ""),
                 "vermagic": mod["vermagic"], "release": release,
                 "suffix": suffix, "suffix_status": "unchecked"}
        if expect_suffix is not None:
            if suffix == expect_suffix:
                entry["suffix_status"] = "match"
            else:
                entry["suffix_status"] = "mismatch"
                msg = ("vermagic suffix mismatch in %s: got %r, expected "
                       "%r (full vermagic %r)"
                       % (mod["path"], suffix, expect_suffix,
                          mod["vermagic"]))
                warnings.append(msg)
                if vermagic_policy == "fail":
                    vermagic_fail = True
        vermagic_report.append(entry)

    fail_reasons = []
    if mismatch:
        fail_reasons.append("%d CRC mismatch(es)" % len(mismatch))
    if missing:
        fail_reasons.append("%d missing symbol(s)" % len(missing))
    if vermagic_fail:
        fail_reasons.append("vermagic suffix mismatch (policy=fail)")
    if strict_extra and extra:
        fail_reasons.append("%d extra reference symbol(s) "
                            "(--strict-extra)" % len(extra))

    return {
        "verdict": "FAIL" if fail_reasons else "PASS",
        "fail_reasons": fail_reasons,
        "counts": {
            "required_symbols": len(required),
            "reference_symbols": len(reference),
            "matched": len(matched),
            "crc_mismatch": len(mismatch),
            "missing": len(missing),
            "extra_in_reference": len(extra),
            "modules_checked": len(modules),
        },
        "matched": matched,
        "crc_mismatch": mismatch,
        "missing": missing,
        # Extra = exported by candidate kernel, not required by inputs.
        # Normally harmless/additive (kernel exports far more than any
        # module set imports); listed for fragment-diff review, and only
        # a failure under --strict-extra (symvers-vs-symvers audits).
        "extra_in_reference": extra,
        "vermagic": vermagic_report,
        "warnings": warnings,
        "note": ("CRC equality is necessary, not sufficient: load/probe/"
                 "function, signing & protected symbols, CFI, DT binding "
                 "and firmware remain separate gates. UNVERIFIED draft; "
                 "no real-device or real-module validation."),
    }


def collect_required(input_paths):
    """Inputs may be .ko files, Module.symvers files, or directories
    (searched recursively for *.ko, sorted). Returns (required, modules,
    input_summary)."""
    required = {}
    modules = []
    summary = []

    def add(symbol, crc, source):
        prev = required.get(symbol)
        if prev is not None and prev["crc"] != crc:
            raise InputError(
                "symbol %s required with conflicting CRCs: %s (%s) vs "
                "%s (%s)" % (symbol, crc_str(prev["crc"]),
                             ", ".join(sorted(prev["sources"])),
                             crc_str(crc), source))
        if prev is None:
            required[symbol] = {"crc": crc, "sources": {source}}
        else:
            prev["sources"].add(source)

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
                mod = parse_ko(str(ko))
                modules.append(mod)
                for sym, crc in mod["versions"].items():
                    add(sym, crc, str(ko))
            summary.append({"input": raw_path, "kind": "directory",
                            "ko_files": len(kos)})
        elif p.suffix == ".ko":
            mod = parse_ko(str(p))
            modules.append(mod)
            for sym, crc in mod["versions"].items():
                add(sym, crc, str(p))
            summary.append({"input": raw_path, "kind": "ko",
                            "symbols": len(mod["versions"])})
        else:
            # Anything else must parse as Module.symvers or be rejected.
            syms = parse_symvers(str(p))
            for sym, info in syms.items():
                add(sym, info["crc"], str(p))
            summary.append({"input": raw_path, "kind": "symvers",
                            "symbols": len(syms)})
    if not required:
        raise InputError("no required symbols collected from inputs")
    for info in required.values():
        info["sources"] = sorted(info["sources"])
    return required, modules, summary


# --------------------------------------------------------------------------
# Synthetic self-test (temporary files only; NOT real modules/device)
# --------------------------------------------------------------------------
def _synthetic_ko(versions, vermagic, name="synthetic_mod"):
    """Build a minimal ELF64-LE ET_REL aarch64 object with __versions,
    .modinfo and .shstrtab sections. For --self-test only."""
    ver = b"".join(
        struct.pack("<Q", crc) + sym.encode().ljust(MODVERSION_NAME_SIZE,
                                                    b"\x00")
        for sym, crc in versions)
    modinfo = ("name=%s\x00vermagic=%s\x00license=GPL\x00"
               % (name, vermagic)).encode()
    shstr = b"\x00__versions\x00.modinfo\x00.shstrtab\x00"
    # offsets: ehdr 64 | __versions | .modinfo | .shstrtab | shdrs
    off_ver = 64
    off_info = off_ver + len(ver)
    off_shstr = off_info + len(modinfo)
    off_shdr = off_shstr + len(shstr)
    ehdr = bytearray(64)
    ehdr[:4] = ELF_MAGIC
    ehdr[4] = ELFCLASS64
    ehdr[5] = ELFDATA2LSB
    ehdr[6] = 1  # EV_CURRENT
    struct.pack_into("<HHIQQQIHHHHHH", ehdr, 16,
                     ET_REL, EM_AARCH64, 1, 0, 0, off_shdr, 0,
                     64, 0, 0, 64, 4, 3)
    def shdr(name_off, sh_type, offset, size, align=8):
        return struct.pack("<IIQQQQIIQQ", name_off, sh_type, 0, 0,
                           offset, size, 0, 0, align, 0)
    shdrs = b"".join([
        shdr(0, 0, 0, 0),                       # NULL
        shdr(1, 1, off_ver, len(ver)),          # __versions (PROGBITS)
        shdr(12, 1, off_info, len(modinfo), 1),  # .modinfo
        shdr(21, 3, off_shstr, len(shstr), 1),   # .shstrtab (STRTAB)
    ])
    return bytes(ehdr) + ver + modinfo + shstr + shdrs


def run_self_test():
    suffix = "SMP preempt mod_unload modversions aarch64"
    base_versions = [("module_layout", 0x11111111),
                     ("_printk", 0x22222222),
                     ("synthetic_export", 0x33333333)]
    cases = []

    def record(case, ok, detail):
        cases.append({"case": case, "ok": bool(ok), "detail": detail})

    with tempfile.TemporaryDirectory(prefix="kmi-check-selftest-") as td:
        td = Path(td)
        ref = td / "Module.symvers"
        ref.write_text("".join(
            "%s\t%s\tvmlinux\tEXPORT_SYMBOL\n" % (crc_str(crc), sym)
            for sym, crc in base_versions)
            + "0x44444444\textra_new_export\tvmlinux\tEXPORT_SYMBOL\n",
            encoding="utf-8")
        reference = parse_symvers(str(ref))

        def check_ko(fname, versions, vermagic, **kw):
            path = td / fname
            path.write_bytes(_synthetic_ko(versions, vermagic))
            required, modules, _ = collect_required([str(path)])
            return compare(reference, required, modules,
                           expect_suffix=suffix, **kw)

        # 1. Full match (release differs 6.6.57 vs kernel, suffix same):
        #    PASS, extra reference symbol reported but not a failure.
        r = check_ko("good.ko", base_versions,
                     "6.6.57-android15-8-4k " + suffix)
        record("full_match_pass",
               r["verdict"] == "PASS" and r["counts"]["matched"] == 3
               and r["counts"]["extra_in_reference"] == 1
               and r["vermagic"][0]["suffix_status"] == "match",
               "verdict=%s counts=%s" % (r["verdict"], r["counts"]))

        # 2. CRC tampered: FAIL with the symbol named.
        bad = [(s, c ^ 0xFF) if s == "_printk" else (s, c)
               for s, c in base_versions]
        r = check_ko("crc_bad.ko", bad, "6.6.57-android15-8-4k " + suffix)
        record("crc_tamper_fail",
               r["verdict"] == "FAIL"
               and [m["symbol"] for m in r["crc_mismatch"]] == ["_printk"],
               "verdict=%s mismatch=%s" % (r["verdict"], r["crc_mismatch"]))

        # 3. Missing symbol (required by .ko, absent from reference): FAIL.
        r = check_ko("missing.ko",
                     base_versions + [("no_such_export", 0x55555555)],
                     "6.6.57-android15-8-4k " + suffix)
        record("missing_symbol_fail",
               r["verdict"] == "FAIL"
               and [m["symbol"] for m in r["missing"]] == ["no_such_export"],
               "verdict=%s missing=%s" % (r["verdict"], r["missing"]))

        # 4. vermagic suffix mismatch: warning by default (verdict still
        #    decided by CRCs), FAIL under --vermagic-policy fail.
        r = check_ko("vermagic_bad.ko", base_versions,
                     "6.6.57-android15-8-4k SMP modversions aarch64")
        record("vermagic_mismatch_warns",
               r["verdict"] == "PASS"
               and r["vermagic"][0]["suffix_status"] == "mismatch"
               and any("vermagic suffix mismatch" in w
                       for w in r["warnings"]),
               "verdict=%s warnings=%s" % (r["verdict"], r["warnings"]))
        r = check_ko("vermagic_bad2.ko", base_versions,
                     "6.6.57-android15-8-4k SMP modversions aarch64",
                     vermagic_policy="fail")
        record("vermagic_mismatch_fails_under_policy_fail",
               r["verdict"] == "FAIL",
               "verdict=%s reasons=%s" % (r["verdict"], r["fail_reasons"]))

        # 5. Baseline symvers as input vs reference: PASS; strict-extra
        #    turns the additive export into a FAIL (audit mode).
        baseline = td / "baseline.symvers"
        baseline.write_text("".join(
            "%s\t%s\tvmlinux\tEXPORT_SYMBOL\n" % (crc_str(crc), sym)
            for sym, crc in base_versions), encoding="utf-8")
        required, modules, _ = collect_required([str(baseline)])
        r = compare(reference, required, modules)
        record("symvers_vs_symvers_pass",
               r["verdict"] == "PASS"
               and r["counts"]["extra_in_reference"] == 1,
               "verdict=%s counts=%s" % (r["verdict"], r["counts"]))
        r = compare(reference, required, modules, strict_extra=True)
        record("strict_extra_fail", r["verdict"] == "FAIL",
               "verdict=%s reasons=%s" % (r["verdict"], r["fail_reasons"]))

        # 6. Default-reject: missing file and malformed .ko raise
        #    InputError (CLI maps that to exit 2).
        for case, fn in (
                ("missing_input_rejected",
                 lambda: collect_required([str(td / "nope.ko")])),
                ("malformed_ko_rejected",
                 lambda: parse_ko(str(_write(td / "junk.ko",
                                             b"not an elf")))),
                ("malformed_symvers_rejected",
                 lambda: parse_symvers(str(_write(
                     td / "junk.symvers", b"hello world\n"))))):
            try:
                fn()
                record(case, False, "no InputError raised")
            except InputError as exc:
                record(case, True, "InputError: %s" % exc)

    ok = all(c["ok"] for c in cases)
    print(json.dumps({
        "self_test": "PASS" if ok else "FAIL",
        "synthetic_only": True,
        "note": ("Synthetic Module.symvers + synthetic ELF64 .ko in a "
                 "temporary directory. This is NOT validation against "
                 "real onyx vendor modules or a real device."),
        "cases": cases,
    }, indent=2, ensure_ascii=False))
    return 0 if ok else 1


def _write(path, data):
    path.write_bytes(data)
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Offline KMI symbol-CRC comparison (UNVERIFIED draft, "
                    "read-only, stdlib only; never touches a device)")
    ap.add_argument("--reference", action="append", default=[],
                    help="candidate kernel Module.symvers (exports+CRCs); "
                         "repeatable and merged -- vendor modules also "
                         "import symbols exported by OTHER vendor modules, "
                         "so the real reference is the union of the "
                         "candidate kernel symvers and a vendor-modules "
                         "symvers, or inter-module imports will be "
                         "misreported as missing")
    ap.add_argument("--input", action="append", default=[],
                    help=".ko file, baseline Module.symvers, or directory "
                         "of .ko files; repeatable")
    ap.add_argument("--expect-vermagic-suffix",
                    help='expected vermagic flag suffix, e.g. "SMP preempt '
                         'mod_unload modversions aarch64" (release token '
                         'is reported but not compared)')
    ap.add_argument("--vermagic-policy", choices=("warn", "fail"),
                    default="warn",
                    help="warn (default) or fail on vermagic suffix "
                         "mismatch; use fail for the real gate")
    ap.add_argument("--strict-extra", action="store_true",
                    help="fail if the reference exports symbols not in "
                         "the inputs (symvers-vs-symvers audit mode; "
                         "normally extra exports are additive/harmless)")
    ap.add_argument("--self-test", action="store_true",
                    help="run synthetic-data self-test and exit")
    args = ap.parse_args(argv)

    if args.self_test:
        return run_self_test()
    if not args.reference or not args.input:
        print(json.dumps({
            "verdict": "ERROR",
            "error": "--reference and at least one --input are required "
                     "(or use --self-test); default-reject",
        }, indent=2))
        return 2
    try:
        reference = {}
        for ref_path in args.reference:
            for sym, info in parse_symvers(ref_path).items():
                prev = reference.get(sym)
                if prev is not None and prev["crc"] != info["crc"]:
                    raise InputError(
                        "reference symbol %s has conflicting CRCs across "
                        "--reference files (%s vs %s)"
                        % (sym, crc_str(prev["crc"]), crc_str(info["crc"])))
                reference[sym] = info
        required, modules, summary = collect_required(args.input)
    except InputError as exc:
        print(json.dumps({"verdict": "ERROR", "error": str(exc)},
                         indent=2, ensure_ascii=False))
        return 2
    result = compare(reference, required, modules,
                     expect_suffix=args.expect_vermagic_suffix,
                     vermagic_policy=args.vermagic_policy,
                     strict_extra=args.strict_extra)
    result["reference"] = args.reference
    result["inputs"] = summary
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
