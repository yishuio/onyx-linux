#!/usr/bin/env python3
# Host-side read-only: per-module CRC + protected check for the L0 closure
# (l0-module-closure.py defaults) against fragment-r510928 symvers and the
# r510928 build's protected/unprotected tables. Signing assumption (a):
# keep protected table; closure modules are vendor unsigned, so exports
# intersecting protected, or kernel imports absent from unprotected,
# would be -EACCES at load. CRC provider union = candidate symvers +
# closure modules' own exports. UNVERIFIED; no device, no load.
import hashlib, importlib.util, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m

def main():
    closure_mod = load("l0c", "scripts/l0-module-closure.py")
    elf_mod = load("kmi_real", "scripts/kmi-real-analysis.py")
    roots = list(closure_mod.DEFAULT_ROOTS)
    if "--with-suppliers" in sys.argv:
        roots = list(closure_mod.SUPPLIER_ROOTS) + roots
    r = closure_mod.build(closure_mod.DEFAULT_EDGES,
                          closure_mod.DEFAULT_MANIFEST, roots)
    if r["verdict"] == "REJECT":
        print(json.dumps(r, ensure_ascii=False)); return 2
    cand = {}
    for line in (ROOT / "artifacts/kmi-candidate-2026-12-24/"
                 "Module.symvers.fragment-r510928").read_text().splitlines():
        f = line.split("\t")
        if len(f) >= 3:
            cand[f[1]] = int(f[0], 16)
    gen = ROOT / "research/ack-kmi/build-fragment-r510928/include/generated"
    def table(name):
        return set(re.findall(r'^\t"([^"]+)",$',
                              (gen / name).read_text(), re.M))
    protected = table("gki_module_protected_exports.h")
    unprotected = table("gki_module_unprotected.h")
    src = {"vendor_boot": "firmware/modules/vendor_boot/lib/modules",
           "vendor_dlkm": "firmware/modules/vendor_dlkm/lib/modules",
           "system_dlkm": "firmware/modules/system_dlkm/flatten/lib/modules"}
    infos = {}
    for m in r["modules"]:
        p = ROOT / src[m["source"]] / m["file"]
        data = p.read_bytes()
        assert hashlib.sha256(data).hexdigest() == m["sha256"], p
        infos[m["module"]] = (m, data, elf_mod.parse_elf(data, p))
    providers = dict(cand)
    for mod, (m, data, info) in infos.items():
        for sym, crc in info["exports"].items():
            if crc is not None:
                providers.setdefault(sym, crc)
    rows, bad = [], []
    for mod in r["load_order"]:
        m, data, info = infos[mod]
        signed = data.endswith(b"~Module signature appended~\n")
        mism = sorted(s for s, c in info["versions"].items()
                      if s in providers and providers[s] != c)
        missing = sorted(s for s in info["versions"] if s not in providers)
        prot_exp = sorted(set(info["exports"]) & protected)
        # kernel imports = versions symbols provided by candidate vmlinux/
        # modules; import-side check applies to symbols absent from
        # unprotected that are not provided by a closure module.
        closure_exports = set()
        for _, _, i2 in infos.values():
            closure_exports |= set(i2["exports"])
        prot_imp = sorted(s for s in info["versions"]
                          if s not in unprotected
                          and s not in closure_exports)
        vermagic = info["modinfo"].get("vermagic", "")
        if isinstance(vermagic, list):
            vermagic = vermagic[0] if vermagic else ""
        suffix_ok = vermagic.split(" ", 1)[1:] == \
            ["SMP preempt mod_unload modversions aarch64"]
        row = {"module": mod, "file": m["file"], "source": m["source"],
               "size": m["size"], "sha256": m["sha256"], "signed": signed,
               "imports": len(info["versions"]),
               "exports": len(info["exports"]),
               "crc_mismatch": mism, "crc_missing_provider": missing,
               "protected_exports": prot_exp,
               "protected_imports": prot_imp,
               "vermagic": vermagic, "vermagic_suffix_ok": suffix_ok,
               "direct_deps": m["direct_deps"]}
        rows.append(row)
        if mism or missing or prot_exp or prot_imp or signed \
                or not suffix_ok:
            bad.append(mod)
    out = {"verdict": "PASS_STATIC_ONLY" if not bad else "FAIL",
           "closure_size": r["closure_size"],
           "total_bytes": r["total_bytes"], "roots": r["roots"],
           "load_order": r["load_order"], "watch_incidental":
           r["watch_incidental"], "out_incidental": r["out_incidental"],
           "protected_table_size": len(protected),
           "unprotected_table_size": len(unprotected),
           "bad_modules": bad, "modules": rows,
           "note": "CRC/protected static only; CFI, DT probe, firmware, "
                   "runtime load unproven. UNVERIFIED, do not flash."}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0 if not bad else 1

if __name__ == "__main__":
    sys.exit(main())
