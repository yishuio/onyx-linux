#!/usr/bin/env python3
# Host-side, read-only: GKI protected-symbol surface + module signature audit
# for the stock onyx sample (OS3.0.303.0.WOLCNXM). Parses .ko ELF/modinfo/
# __versions/__ksymtab* and the appended module-signature trailer; cross-
# references artifacts/kmi-2026-12-24/{stock-kernel-exports,required-from-
# kernel}.symvers. Never executes inputs, never touches a device, outputs
# only symbol names/counts/hashes (no proprietary binary content).
import collections, csv, hashlib, importlib.util, json, pathlib, re, struct, sys
from pathlib import Path

MAGIC = b"~Module signature appended~\n"
GPL_OK = {"GPL", "GPL v2", "GPL and additional rights", "Dual BSD/GPL",
          "Dual MIT/GPL", "Dual MPL/GPL"}

def load_parser(root):
    spec = importlib.util.spec_from_file_location(
        "kmi_real", root / "scripts/kmi-real-analysis.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.parse_elf

def main():
    root = Path(__file__).resolve().parent.parent
    parse_elf = load_parser(root)
    src_dirs = {
        "vendor_dlkm": root / "firmware/modules/vendor_dlkm/lib/modules",
        "vendor_boot": root / "firmware/modules/vendor_boot/lib/modules",
        "system_dlkm": root / "firmware/modules/system_dlkm/flatten/lib/modules",
    }
    rows = list(csv.DictReader((root / "firmware/ko-manifest.tsv").open(),
                               delimiter="\t"))
    mods, errors = [], []
    for r in rows:
        p = src_dirs[r["source"]] / r["name"]
        try:
            data = p.read_bytes()
            if hashlib.sha256(data).hexdigest() != r["sha256"]:
                errors.append(f"hash mismatch {r['source']}/{r['name']}")
            info = parse_elf(data, p)
        except Exception as e:  # noqa: BLE001 - record and continue
            errors.append(str(e)); continue
        sig = None
        if data.endswith(MAGIC):
            off = len(data) - len(MAGIC) - 12
            algo, hash_, id_type, signer_len, keyid_len = \
                struct.unpack_from("BBBBB", data, off)
            sig_len, = struct.unpack_from(">I", data, off + 8)
            blob = data[off - signer_len - keyid_len - sig_len:
                        off - signer_len - keyid_len]
            sig = dict(algo=algo, hash=hash_, id_type=id_type,
                       signer_len=signer_len, keyid_len=keyid_len,
                       sig_len=sig_len,
                       blob_sha256=hashlib.sha256(blob).hexdigest(),
                       blob_strings=sorted({s.decode() for s in
                           re.findall(rb"[ -~]{6,}", blob)}))
        mods.append(dict(source=r["source"], name=r["name"],
                         signed=sig is not None, sig=sig, **info))
    # canonical dedupe (identical name+hash), keep variants
    seen, canonical = {}, []
    for m in mods:
        key = (m["name"], hashlib.sha256(
            (src_dirs[m["source"]] / m["name"]).read_bytes()).hexdigest())
        if key in seen:
            continue
        seen[key] = m; canonical.append(m)
    signed = [m for m in canonical if m["signed"]]
    unsigned = [m for m in canonical if not m["signed"]]

    def exports_of(group):
        out = collections.defaultdict(list)
        for m in group:
            for sym, kind in m["export_kind"].items():
                out[sym].append((f"{m['source']}/{m['name']}", kind))
        return out
    exp_signed, exp_unsigned = exports_of(signed), exports_of(unsigned)
    overlap = sorted(set(exp_signed) & set(exp_unsigned))

    # import edges by provider class
    kernel_syms = {}
    for line in (root / "artifacts/kmi-2026-12-24/"
                 "stock-kernel-exports.symvers").read_text().splitlines():
        f = line.split("\t")
        kernel_syms[f[1]] = (f[3], f[4] if len(f) > 4 else "")
    edges = collections.Counter(); edge_syms = collections.defaultdict(set)
    gpl_import_by_license = collections.Counter()
    ns_imports = collections.Counter(); ns_modules = collections.defaultdict(list)
    for m in canonical:
        cls = "signed" if m["signed"] else "unsigned"
        licenses = set(m["modinfo"].get("license", []))
        for ns in m["modinfo"].get("import_ns", []):
            ns_imports[(m["source"], ns)] += 1
            ns_modules[ns].append(f"{m['source']}/{m['name']}")
        for sym in m["versions"]:
            if sym == "module_layout":
                continue
            if sym in exp_signed and sym not in exp_unsigned:
                prov = "signed_module"
            elif sym in exp_unsigned and sym not in exp_signed:
                prov = "unsigned_module"
            elif sym in exp_signed and sym in exp_unsigned:
                prov = "both_module_classes"
            elif sym in kernel_syms:
                prov = "kernel_" + kernel_syms[sym][0]
            else:
                prov = "unresolved"
            edges[(cls, prov)] += 1
            edge_syms[(cls, prov)].add(sym)
            kind = None
            if prov.startswith("kernel_"):
                kind = kernel_syms[sym][0]
            elif prov in ("signed_module", "unsigned_module"):
                kind = (exp_signed if prov == "signed_module"
                        else exp_unsigned)[sym][0][1]
            if kind == "EXPORT_SYMBOL_GPL":
                gpl_import_by_license[
                    (cls, "gpl_ok" if licenses & GPL_OK else
                     "non_gpl:" + ",".join(sorted(licenses)))] += 1
    # signed-module exports actually consumed by unsigned modules (WiFi trap)
    consumed_signed = sorted(edge_syms[("unsigned", "signed_module")])
    consumed_signed_providers = collections.Counter(
        exp_signed[s][0][0] for s in consumed_signed)
    sig_blobs = collections.Counter(m["sig"]["blob_sha256"] for m in signed)
    sig_strings = collections.Counter(
        s for m in signed for s in m["sig"]["blob_strings"])
    summary = dict(
        manifest_rows=len(rows), parsed=len(mods), canonical=len(canonical),
        errors=errors,
        signed_by_source=dict(collections.Counter(
            m["source"] for m in mods if m["signed"])),
        unsigned_by_source=dict(collections.Counter(
            m["source"] for m in mods if not m["signed"])),
        canonical_signed=len(signed), canonical_unsigned=len(unsigned),
        sig_trailer_variants=[dict(zip(
            ["algo", "hash", "id_type", "signer_len", "keyid_len", "sig_len"],
            k), count=v) for k, v in collections.Counter(
            (m["sig"]["algo"], m["sig"]["hash"], m["sig"]["id_type"],
             m["sig"]["signer_len"], m["sig"]["keyid_len"],
             m["sig"]["sig_len"]) for m in signed).items()],
        sig_blob_distinct=len(sig_blobs),
        sig_blob_strings_top=sig_strings.most_common(20),
        licenses_by_source={src: dict(collections.Counter(
            lic for m in mods if m["source"] == src
            for lic in set(m["modinfo"].get("license", ["<none>"]))))
            for src in src_dirs},
        modules_without_gpl_license=[
            f"{m['source']}/{m['name']}" for m in canonical
            if not set(m["modinfo"].get("license", [])) & GPL_OK],
        export_kinds_by_source={src: dict(collections.Counter(
            kind for m in mods if m["source"] == src
            for kind in m["export_kind"].values())) for src in src_dirs},
        signed_export_symbols=len(exp_signed),
        unsigned_export_symbols=len(exp_unsigned),
        signed_unsigned_export_overlap=overlap,
        import_edges={f"{a}->{b}": v for (a, b), v in sorted(edges.items())},
        import_unique_symbols={f"{a}->{b}": len(v)
                               for (a, b), v in sorted(edge_syms.items())},
        gpl_import_edges_by_license={f"{a}/{b}": v for (a, b), v in
                                     sorted(gpl_import_by_license.items())},
        unsigned_consumed_signed_symbols=len(consumed_signed),
        unsigned_consumed_signed_providers=dict(
            consumed_signed_providers.most_common()),
        import_namespaces={f"{a}/{b}": v for (a, b), v in
                           sorted(ns_imports.items())},
        kernel_export_namespaces=dict(collections.Counter(
            ns for _, ns in kernel_syms.values() if ns)),
        kernel_exports=len(kernel_syms),
        kernel_gpl_exports=sum(1 for k, _ in kernel_syms.values()
                               if k == "EXPORT_SYMBOL_GPL"),
    )
    out = root / "artifacts/kmi-2026-12-24/protected-signing-summary.json"
    out.write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps({k: summary[k] for k in [
        "parsed", "canonical", "signed_by_source", "unsigned_by_source",
        "sig_trailer_variants", "sig_blob_distinct",
        "signed_export_symbols", "unsigned_export_symbols",
        "signed_unsigned_export_overlap", "import_edges",
        "import_unique_symbols", "gpl_import_edges_by_license",
        "unsigned_consumed_signed_symbols",
        "unsigned_consumed_signed_providers", "import_namespaces",
        "modules_without_gpl_license"]}, indent=1, ensure_ascii=False))
    print("out", out, hashlib.sha256(out.read_bytes()).hexdigest())
    return 0 if not errors else 1

if __name__ == "__main__":
    sys.exit(main())
