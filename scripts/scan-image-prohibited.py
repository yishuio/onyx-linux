#!/usr/bin/env python3
# UNVERIFIED / HOST-SIDE READ-ONLY. Scans onyx probe/boot images for
# prohibited items (EFI_VARS_SURFACE H-1, probe checklist P-05,
# PROBE_IMAGE_PACKAGING rules). Never calls fastboot/adb, never writes
# any device/partition. Default-reject: any FAIL => exit nonzero.
#
# IMPORTANT LIMIT: an FD's FVMAIN is typically compressed
# (FVMAIN_COMPACT), so string ABSENCE in a raw .fd/.img does NOT prove
# a module is absent from the FV. For a meaningful module scan, pass
# the uncompressed .efi files (build tree) or a decompressed FV.
# The scanner reports this limit whenever it scans a raw FD/img.
#
# Checks:
#   FAIL  stock DtPlatformDxe / DtAcpiPref markers (ascii or UTF-16LE)
#         -- stock driver rejected: NV variable write breaks RAM-only
#   FAIL  UKI .dtb/.dtbauto section (DT only via configuration table)
#   FAIL  UKI/EFI certificate table non-empty (signed stub rejected)
#   FAIL  UKI .cmdline non-ASCII / dtb= / androidboot.* tokens
#   FAIL  UKI .cmdline pstore exact tokens (KI-2/KI-3, option-1 form):
#         must contain BOTH whole whitespace-separated tokens
#         efi_pstore.pstore_disable=1 and pstore.backend=ramoops,
#         with no conflicting occurrence of either parameter.
#         Missing/wrong-name/wrong-value/embedded/after-`--` = FAIL,
#         never WARN. This scanner verdict therefore only covers the
#         KI option-1 cmdline form; it does not choose that option for
#         the user, and options 2/3 must not be passed by weakening it.
#   FAIL  Android boot img: gzip payload, text_offset != 0
#   WARN  SecureBoot/MokList strings (presence != enabled; attribute)
#   WARN  ACPI table protocol strings (dual-publication attribution)
#   WARN  write-intent strings in text-like files (flash/set_active/…)
import argparse, hashlib, json, struct, sys
from pathlib import Path

FAIL_MARKERS = [b"DtPlatformDxe", b"DtAcpiPref"]
WARN_MARKERS = {
    b"SecureBoot": "secureboot_string",
    b"MokList": "moklist_string",
    b"AcpiTable": "acpi_table_string",
}
# KI option-1 exact tokens (ACK r15: efi-pstore.c module_param_named
# pstore_disable; fs/pstore/platform.c backend name check). Whole-token
# equality only: substrings, spelling variants and other values FAIL.
PSTORE_EXACT_TOKENS = {
    "cmdline_efi_pstore_disable_exact": "efi_pstore.pstore_disable=1",
    "cmdline_pstore_backend_ramoops_exact": "pstore.backend=ramoops",
}
PSTORE_PARAM_NAMES = ("efi_pstore.pstore_disable", "pstore.backend")
WRITE_INTENT = [b"fastboot flash", b"set_active", b"flash_all",
                b"erase ", b"oem unlock", b"flashing unlock"]


def find_all(data, needle):
    out, i = [], data.find(needle)
    while i != -1:
        out.append(i)
        i = data.find(needle, i + 1)
    return out


def utf16(s):
    return b"".join(bytes([c, 0]) for c in s)


def pstore_token_verdicts(cmd):
    """Exact-token KI-2/KI-3 verdicts for a UKI .cmdline section.

    Returns {check_name: (ok, detail)}. Tokens are whitespace-separated
    whole tokens before any `--` separator (tokens after `--` go to
    init, not the kernel, so they cannot satisfy the gate). A trailing
    NUL terminator is stripped for tokenisation. Any occurrence of
    either parameter with a non-exact value (e.g. =0, =efi_pstore, a
    bare name with no value) is a conflict and FAILs even if the exact
    token also appears, because parameter precedence must not be
    guessed. Duplicate exact tokens are harmless and allowed.
    """
    text = cmd.rstrip(b"\0").decode("ascii", "replace")
    tokens = []
    for tok in text.split():
        if tok == "--":
            break
        tokens.append(tok)
    verdicts = {}
    for check_name, exact in PSTORE_EXACT_TOKENS.items():
        param = exact.split("=", 1)[0]
        occurrences = [t for t in tokens
                       if t == param or t.startswith(param + "=")]
        conflicts = [t for t in occurrences if t != exact]
        ok = exact in tokens and not conflicts
        if ok:
            detail = f"exact token {exact} present x{tokens.count(exact)}"
        elif conflicts:
            detail = (f"conflicting occurrence(s) {conflicts}; "
                      f"required exact token {exact}")
        else:
            detail = (f"exact token {exact} missing "
                      f"(whole-token match required; KI option-1 form)")
        verdicts[check_name] = (ok, detail)
    return verdicts


def scan_bytes(name, data, checks):
    def check(n, ok, detail, warn=False):
        checks.append({"file": name, "name": n,
                       "status": "PASS" if ok else ("WARN" if warn else "FAIL"),
                       "detail": detail})
    for m in FAIL_MARKERS:
        hits = find_all(data, m) + find_all(data, utf16(m))
        check(f"prohibited_marker:{m.decode()}", not hits,
              f"hits={len(hits)} offsets={hits[:5]}")
    for m, label in WARN_MARKERS.items():
        hits = find_all(data, m) + find_all(data, utf16(m))
        if hits:
            check(label, False,
                  f"hits={len(hits)} offsets={hits[:5]}; presence != enabled, attribute before probe",
                  warn=True)
    # Android boot image
    if data[:8] == b"ANDROID!" and len(data) > 4096:
        kernel_size, = struct.unpack_from("<I", data, 8)
        kernel = data[4096:4096 + kernel_size]
        check("boot_payload_not_gzip", kernel[:2] != b"\x1f\x8b",
              f"payload_magic={kernel[:4].hex()}")
        if len(kernel) >= 16:
            text_offset, = struct.unpack_from("<Q", kernel, 8)
            check("boot_text_offset_zero", text_offset == 0,
                  f"text_offset={text_offset:#x}")
        check("fd_compression_limit", True,
              "raw img/FD FV likely compressed: marker absence does NOT prove module absence; scan uncompressed .efi for module verdict",
              warn=True)
    # PE/UKI
    if data[:2] == b"MZ" and len(data) > 0x40:
        pe_off, = struct.unpack_from("<I", data, 0x3c)
        if data[pe_off:pe_off + 4] == b"PE\0\0":
            nsec, = struct.unpack_from("<H", data, pe_off + 6)
            opt_size, = struct.unpack_from("<H", data, pe_off + 20)
            opt = pe_off + 24
            magic, = struct.unpack_from("<H", data, opt)
            dd = opt + (112 if magic == 0x20b else 96)
            cert_off, cert_size = struct.unpack_from("<II", data, dd + 4 * 8)
            check("pe_unsigned", cert_size == 0,
                  f"cert_table off={cert_off} size={cert_size}")
            sec_off = opt + opt_size
            sections = {}
            for i in range(nsec):
                off = sec_off + i * 40
                sname = data[off:off + 8].split(b"\0")[0].decode("ascii", "replace")
                vsize, _, raw_size, raw_ptr = struct.unpack_from("<IIII", data, off + 8)
                sections[sname] = data[raw_ptr:raw_ptr + min(vsize or raw_size, raw_size)]
            for bad in (".dtb", ".dtbauto"):
                check(f"uki_no_{bad}_section", bad not in sections,
                      f"sections={sorted(sections)}")
            if ".cmdline" in sections:
                cmd = sections[".cmdline"]
                # Printable ASCII plus an optional trailing NUL
                # terminator; embedded NULs/control chars still FAIL.
                body = cmd.rstrip(b"\0")
                check("cmdline_ascii_only",
                      all(0x20 <= c <= 0x7e for c in body),
                      f"cmdline={cmd[:80]!r}")
                for tok in (b"dtb=", b"androidboot."):
                    check(f"cmdline_no_{tok.decode()}", tok not in cmd,
                          f"token={tok.decode()}")
                # KI-2/KI-3 fail-closed: no warn= path. A UKI whose
                # .cmdline lacks either exact token is REJECTed; the
                # scanner must not be cited as passing options 2/3.
                for check_name, (ok, detail) in \
                        pstore_token_verdicts(cmd).items():
                    check(check_name, ok, detail)
    # write-intent strings: only meaningful in text-like files
    if Path(name).suffix in (".sh", ".txt", ".md", ".py", ".cfg", ".ini", ""):
        for m in WRITE_INTENT:
            if m in data:
                check(f"write_intent:{m.decode().strip()}", False,
                      "text file contains write-intent string; attribute", warn=True)


def self_test():
    cases = []

    def run(name, data):
        checks = []
        scan_bytes(name, data, checks)
        return checks

    def has(checks, status, substr):
        return any(c["status"] == status and substr in c["name"] for c in checks)

    c = run("clean.efi", b"MZ" + b"\0" * 200)
    cases.append(("clean_no_fail", not has(c, "FAIL", "")))
    c = run("bad.fd", b"xxDtPlatformDxe yy")
    cases.append(("dtplatform_ascii_fail", has(c, "FAIL", "DtPlatformDxe")))
    c = run("bad2.fd", b"xx" + utf16(b"DtAcpiPref"))
    cases.append(("dtacpipref_utf16_fail", has(c, "FAIL", "DtAcpiPref")))
    c = run("warn.efi", b"SecureBoot enabled?")
    cases.append(("secureboot_warn_not_fail",
                  has(c, "WARN", "secureboot") and not has(c, "FAIL", "")))
    # synthetic UKI with .dtb section + non-ascii cmdline + cert table
    uki = make_uki({".cmdline": "console=tty0 \xe6\x8e\xa2".encode("latin1"),
                    ".dtb": b"\xd0\x0d\xfe\xed"}, cert_size=16)
    c = run("bad.efi", uki)
    cases.append(("uki_dtb_fail", has(c, "FAIL", ".dtb")))
    cases.append(("uki_cmdline_nonascii_fail", has(c, "FAIL", "cmdline_ascii")))
    cases.append(("uki_signed_fail", has(c, "FAIL", "pe_unsigned")))
    good_cmd = (b"console=tty0 loglevel=7 "
                b"efi_pstore.pstore_disable=1 pstore.backend=ramoops")
    uki = make_uki({".cmdline": good_cmd})
    c = run("ok.efi", uki)
    cases.append(("uki_clean_no_fail", not has(c, "FAIL", "")))
    cases.append(("uki_pstore_exact_pass",
                  has(c, "PASS", "efi_pstore_disable_exact") and
                  has(c, "PASS", "pstore_backend_ramoops_exact")))
    # Trailing NUL terminator still tokenises; duplicate exact ok.
    uki = make_uki({".cmdline": good_cmd + b" pstore.backend=ramoops\0"})
    c = run("oknul.efi", uki)
    cases.append(("uki_pstore_nul_dup_pass", not has(c, "FAIL", "")))
    # KI-3 negative matrix: every variant must FAIL (never WARN-pass).
    pstore_negatives = {
        "missing_both": b"console=tty0 loglevel=7",
        "missing_backend": b"efi_pstore.pstore_disable=1",
        "missing_disable": b"pstore.backend=ramoops",
        "wrong_name": b"efi_pstore.disable=1 pstore.backend=ramoops",
        "bare_backend": b"efi_pstore.pstore_disable=1 pstore.backend",
        "backend_efi": (b"efi_pstore.pstore_disable=1 "
                        b"pstore.backend=efi_pstore"),
        "disable_zero": b"efi_pstore.pstore_disable=0 pstore.backend=ramoops",
        "disable_yes": b"efi_pstore.pstore_disable=yes pstore.backend=ramoops",
        "embedded_prefix": (b"xefi_pstore.pstore_disable=1 "
                            b"pstore.backend=ramoops"),
        "embedded_suffix": (b"efi_pstore.pstore_disable=1x "
                            b"pstore.backend=ramoops2"),
        "after_dashdash": (b"console=tty0 -- efi_pstore.pstore_disable=1 "
                           b"pstore.backend=ramoops"),
        "conflict_duplicate": (good_cmd + b" pstore.backend=efi_pstore"),
        "conflict_disable_zero": (good_cmd +
                                  b" efi_pstore.pstore_disable=0"),
        "quoted_token": (b'"efi_pstore.pstore_disable=1" '
                         b"pstore.backend=ramoops"),
        "weak_candidates_only": b"efi-pstore disable_efivars pstore.backend",
    }
    for label, cmdline in pstore_negatives.items():
        c = run(f"neg-{label}.efi", make_uki({".cmdline": cmdline}))
        cases.append((f"uki_pstore_neg_{label}",
                      has(c, "FAIL", "pstore") and
                      not has(c, "WARN", "pstore")))
    # android boot img gzip + text_offset
    img = b"ANDROID!" + struct.pack("<I", 64) + b"\0" * (4096 - 12) + \
        b"\x1f\x8b" + b"\0" * 6 + struct.pack("<Q", 0xA7100000) + b"\0" * 48
    c = run("bad.img", img)
    cases.append(("boot_gzip_fail", has(c, "FAIL", "gzip")))
    cases.append(("boot_text_offset_fail", has(c, "FAIL", "text_offset")))
    passed = sum(1 for _, ok in cases if ok)
    print(json.dumps({"self_test": f"{passed}/{len(cases)}",
                      "cases": [{"name": n, "ok": ok} for n, ok in cases]}, indent=2))
    return 0 if passed == len(cases) else 1


def make_uki(sections, cert_size=0):
    # minimal PE32+ with given sections (synthetic, for self-test only)
    names = list(sections)
    pe_off, opt_size = 0x80, 240
    sec_off = pe_off + 24 + opt_size
    raw_ptr = sec_off + 40 * len(names)
    raw_ptr = (raw_ptr + 0x1ff) & ~0x1ff
    buf = bytearray(raw_ptr + sum((len(v) + 0x1ff) & ~0x1ff for v in sections.values()))
    buf[0:2] = b"MZ"
    struct.pack_into("<I", buf, 0x3c, pe_off)
    buf[pe_off:pe_off + 4] = b"PE\0\0"
    struct.pack_into("<H", buf, pe_off + 6, len(names))
    struct.pack_into("<H", buf, pe_off + 20, opt_size)
    opt = pe_off + 24
    struct.pack_into("<H", buf, opt, 0x20b)
    if cert_size:
        struct.pack_into("<II", buf, opt + 112 + 32, len(buf), cert_size)
    ptr = raw_ptr
    for i, n in enumerate(names):
        off = sec_off + i * 40
        buf[off:off + len(n)] = n.encode()
        v = sections[n]
        struct.pack_into("<IIII", buf, off + 8, len(v), ptr, (len(v) + 0x1ff) & ~0x1ff, ptr)
        buf[ptr:ptr + len(v)] = v
        ptr += (len(v) + 0x1ff) & ~0x1ff
    return bytes(buf)


def main():
    ap = argparse.ArgumentParser(description="onyx image prohibited-item scan (UNVERIFIED, read-only)")
    ap.add_argument("files", nargs="*", help="image/EFI/text files to scan (read-only)")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if not a.files:
        print(json.dumps({"verdict": "REJECT", "error": "no files given"}, indent=2))
        return 2
    checks, files_meta = [], []
    for f in a.files:
        p = Path(f)
        if not p.is_file():
            checks.append({"file": f, "name": "exists", "status": "FAIL",
                           "detail": "not found"})
            continue
        data = p.read_bytes()
        files_meta.append({"file": f, "size": len(data),
                           "sha256": hashlib.sha256(data).hexdigest()})
        scan_bytes(f, data, checks)
    fails = [c for c in checks if c["status"] == "FAIL"]
    warns = [c for c in checks if c["status"] == "WARN"]
    verdict = "REJECT" if fails else "PASS_STATIC_ONLY"
    print(json.dumps({"verdict": verdict, "files": files_meta,
                      "fail": len(fails), "warn": len(warns),
                      "checks": checks,
                      "limit": "marker absence in compressed FD does not prove module absence; PASS is static only, not boot/probe evidence"},
                     indent=2))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
