#!/usr/bin/env python3
# Host-side, read-only (NZ): candidate protected/unprotected table counts and
# intersections (R-064). Parses the generated headers in the ACK candidate
# build dirs (stock/fragment), candidate Module.symvers.{stock,fragment},
# and the stock sample export sets (4189 unsigned / 351 signed-downgraded).
# Optionally parses sample .ko __versions (via kmi-real-analysis parser) to
# identify importers of required kernel symbols absent from the unprotected
# table. Never executes inputs, never touches a device, outputs only symbol
# names/counts/hashes. Evidence level: offline sample + candidate build
# artifacts; runtime rejection still needs a probe.
import argparse, collections, csv, hashlib, importlib.util, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAND = ROOT / "artifacts/kmi-candidate-2026-12-24"
KMI = ROOT / "artifacts/kmi-2026-12-24"
ACK = ROOT / "research/ack-kmi"

def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def parse_header(text):
    """Symbols from a generated gki_module_*.h array literal."""
    return re.findall(r'^\t"([^"]+)",$', text, re.M)

def parse_symvers(text):
    """symbol -> [provider, ...] from Module.symvers-format text."""
    out = collections.defaultdict(list)
    for line in text.splitlines():
        f = line.split("\t")
        if len(f) >= 3 and f[1]:
            out[f[1]].append(f[2])
    return dict(out)

def intersect(a, b):
    return sorted(set(a) & set(b))

def module_importers(root, wanted):
    """canonical sample modules importing any of `wanted` (signed flag incl.)."""
    spec = importlib.util.spec_from_file_location(
        "kmi_real", root / "scripts/kmi-real-analysis.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    src = {
        "vendor_dlkm": root / "firmware/modules/vendor_dlkm/lib/modules",
        "vendor_boot": root / "firmware/modules/vendor_boot/lib/modules",
        "system_dlkm": root / "firmware/modules/system_dlkm/flatten/lib/modules",
    }
    rows = list(csv.DictReader((root / "firmware/ko-manifest.tsv").open(),
                               delimiter="\t"))
    seen, result = set(), {s: [] for s in wanted}
    canonical = signed = 0
    for r in rows:
        p = src[r["source"]] / r["name"]
        data = p.read_bytes()
        key = (r["name"], hashlib.sha256(data).hexdigest())
        if key in seen:
            continue
        seen.add(key); canonical += 1
        is_signed = data.endswith(b"~Module signature appended~\n")
        signed += is_signed
        info = mod.parse_elf(data, p)
        for s in wanted & set(info["versions"]):
            result[s].append({"module": f"{r['source']}/{r['name']}",
                              "signed": is_signed})
    return {"canonical_modules": canonical, "canonical_signed": signed,
            "importers": result}

def self_test():
    hdr = 'static const char x[][9] = {\n\t"alpha",\n\t"beta_sym",\n};\n'
    assert parse_header(hdr) == ["alpha", "beta_sym"]
    sv = parse_symvers("0x1\talpha\tvmlinux\tEXPORT_SYMBOL\t\n"
                       "0x2\tbeta_sym\tsystem_dlkm/bluetooth\tEXPORT_SYMBOL\n"
                       "0x3\tbeta_sym\tvendor_boot/zsmalloc\tEXPORT_SYMBOL\n")
    assert sv == {"alpha": ["vmlinux"],
                  "beta_sym": ["system_dlkm/bluetooth", "vendor_boot/zsmalloc"]}
    assert intersect(["a", "b", "b"], ["b", "c"]) == ["b"]
    assert intersect([], ["x"]) == []
    print("self_test=PASS cases=4")
    return 0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--skip-module-parse", action="store_true",
                    help="skip .ko importer identification (firmware/ absent)")
    ap.add_argument("--out", default=str(CAND / "protected-intersection-nz.json"))
    args = ap.parse_args()
    if args.self_test:
        return self_test()

    inputs = {}
    def record(label, p):
        p = Path(p)
        inputs[label] = {"path": str(p.relative_to(ROOT)),
                         "bytes": p.stat().st_size, "sha256": sha256(p)}
        return p

    # --- generated tables, per candidate variant ---
    tables = {}
    for variant in ("stock", "fragment"):
        gen = ACK / f"build-{variant}" / "include/generated"
        prot_p = record(f"protected_header_{variant}",
                        gen / "gki_module_protected_exports.h")
        unprot_p = record(f"unprotected_header_{variant}",
                          gen / "gki_module_unprotected.h")
        prot = parse_header(prot_p.read_text())
        unprot = parse_header(unprot_p.read_text())
        tables[variant] = {
            "protected_count": len(prot), "protected_unique": len(set(prot)),
            "unprotected_count": len(unprot),
            "unprotected_unique": len(set(unprot)),
            "protected_unprotected_overlap": len(set(prot) & set(unprot)),
            "_prot": set(prot), "_unprot": set(unprot),
        }
    record("protected_source_list",
           ACK / "kernel-common/android/abi_gki_protected_exports_aarch64")
    record("unprotected_union_input_stock",
           ACK / "build-stock/include/config/abi_gki_kmi_symbols")
    record("trim_whitelist", ACK / "onyx-required-3905-whitelist.txt")

    # --- stock sample export sets: 4189 unsigned / 351 signed (downgraded) ---
    ve_p = record("vendor_exports", KMI / "vendor-exports.symvers")
    ve = parse_symvers(ve_p.read_text())
    unsigned = {s for s, ms in ve.items()
                if any(not m.startswith("system_dlkm/") for m in ms)}
    signed = {s for s, ms in ve.items()
              if any(m.startswith("system_dlkm/") for m in ms)}

    # --- required-from-kernel set ---
    req_p = record("required_from_kernel", KMI / "required-from-kernel.symvers")
    required = set(parse_symvers(req_p.read_text()))

    result = {
        "evidence_level": "offline_sample_plus_candidate_build_artifacts",
        "runtime_validated": False,
        "inputs": inputs,
        "export_sets": {
            "unsigned_count": len(unsigned), "signed_downgraded_count": len(signed),
            "signed_unsigned_overlap": intersect(unsigned, signed),
        },
        "variants": {},
    }
    for variant in ("stock", "fragment"):
        prot, unprot = tables[variant]["_prot"], tables[variant]["_unprot"]
        cand_p = record(f"module_symvers_{variant}",
                        CAND / f"Module.symvers.{variant}")
        vm_p = record(f"vmlinux_symvers_{variant}",
                      CAND / f"vmlinux.symvers.{variant}")
        cfg_p = record(f"config_{variant}", CAND / f"config.{variant}")
        cand = parse_symvers(cand_p.read_text())
        vm = parse_symvers(vm_p.read_text())
        cfg = cfg_p.read_text()
        prot_signed_hits = intersect(prot, signed)
        affected = collections.Counter(
            m for s in prot_signed_hits for m in ve[s]
            if m.startswith("system_dlkm/"))
        result["variants"][variant] = {
            "tables": {k: v for k, v in tables[variant].items()
                       if not k.startswith("_")},
            "config": {k: bool(re.search(rf"^CONFIG_{k}=y$", cfg, re.M))
                       for k in ("MODULE_SIG", "MODULE_SIG_PROTECT",
                                 "MODULE_SIG_ALL", "TRIM_UNUSED_KSYMS")},
            "protected_intersect_unsigned": intersect(prot, unsigned),
            "protected_intersect_signed_downgraded": prot_signed_hits,
            "signed_not_protected": sorted(signed - prot),
            "protected_hit_downgraded_modules": [
                {"module": m, "protected_exports": n}
                for m, n in sorted(affected.items(), key=lambda x: (-x[1], x[0]))],
            "unprotected_intersect_unsigned": intersect(unprot, unsigned),
            "unprotected_intersect_signed_downgraded_count":
                len(unprot & signed),
            "required_from_kernel_count": len(required),
            "required_in_unprotected_count": len(required & unprot),
            "required_not_in_unprotected": sorted(required - unprot),
            "required_in_protected": intersect(required, prot),
            "candidate_module_symvers_count": len(cand),
            "candidate_intersect_protected_count": len(set(cand) & prot),
            "candidate_intersect_unprotected_count": len(set(cand) & unprot),
            "candidate_vmlinux_count": len(vm),
            "candidate_vmlinux_intersect_protected": intersect(vm, prot),
            "candidate_vmlinux_not_in_unprotected": sorted(set(vm) - unprot),
        }
    result["inputs"] = inputs
    # stock/fragment table identity
    result["tables_identical_stock_fragment"] = (
        inputs["protected_header_stock"]["sha256"]
        == inputs["protected_header_fragment"]["sha256"]
        and inputs["unprotected_header_stock"]["sha256"]
        == inputs["unprotected_header_fragment"]["sha256"])

    if not args.skip_module_parse:
        missing = set(result["variants"]["stock"]["required_not_in_unprotected"])
        result["required_not_unprotected_importers"] = module_importers(ROOT, missing)

    out = Path(args.out)
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    for variant in ("stock", "fragment"):
        v = result["variants"][variant]
        print(variant,
              "protected", v["tables"]["protected_count"],
              "unprotected", v["tables"]["unprotected_count"],
              "prot∩unsigned", len(v["protected_intersect_unsigned"]),
              "prot∩signed-downgraded",
              len(v["protected_intersect_signed_downgraded"]),
              "affected_modules", len(v["protected_hit_downgraded_modules"]),
              "required_not_unprotected", len(v["required_not_in_unprotected"]))
    print("tables_identical_stock_fragment",
          result["tables_identical_stock_fragment"])
    print("wrote", out, "sha256", sha256(out))
    return 0

if __name__ == "__main__":
    sys.exit(main())
