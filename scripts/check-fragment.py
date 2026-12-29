#!/usr/bin/env python3
"""ONYX-LINUX: read-only checker for kernel/onyx-systemd.fragment.

UNVERIFIED DRAFT (2026-12-24). Host-side only: parses a config fragment
and a candidate final .config as plain text and checks, in JSON:

  * every required systemd item is present in the fragment AND in the
    final .config with exactly the required value (=y / =m);
  * no layout-dangerous (KMI CRC breaking) option is enabled by the
    fragment, and none of the verified-stock-off dangerous options is
    enabled in the final .config;
  * the fragment is additive-only and minimal: no "is not set" lines,
    no unknown extra options (allowlist), no duplicates, no conflicts;
  * dependency / route invariants in the final .config (EXPORTFS and
    CRYPTO_USER_API pulled in, MODULES + MODVERSIONS on).

Default-reject: missing files, malformed lines, duplicates, conflicts
and unknown fragment options are errors/failures, never silently
ignored. This script never writes files (except --self-test temp
files), never runs subprocesses, never touches a device, and uses
only the Python standard library.

Exit codes: 0 = PASS, 1 = FAIL (checks ran, something is wrong),
2 = usage / input / parse error (no verdict).

Usage:
  check-fragment.py --fragment kernel/onyx-systemd.fragment \
                    --config path/to/.config
  check-fragment.py --self-test
"""

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

# Required items: name -> exact required value. Groups 1-2 are the
# additions; group 3 pins options already =y on stock onyx.
REQUIRED = {
    "CONFIG_DEVTMPFS": "y",               # systemd hard requirement
    "CONFIG_FHANDLE": "y",                # systemd hard requirement
    "CONFIG_AUTOFS_FS": "m",              # systemd automount (strong rec.)
    "CONFIG_CRYPTO_USER_API_HASH": "m",   # AF_ALG (iwd / homed class)
    "CONFIG_CRYPTO_USER_API_SKCIPHER": "m",
    "CONFIG_TMPFS": "y",                  # pin: stock-verified via XATTR/ACL
    "CONFIG_TMPFS_XATTR": "y",            # pin: stock =y verified
    "CONFIG_TMPFS_POSIX_ACL": "y",        # pin: stock =y verified
}

# Layout-dangerous options verified OFF on stock onyx. Enabling any of
# them (fragment or final .config) is a hard FAIL: it deviates from the
# stock layout the vendor modules were built against.
BLACKLIST_STOCK_OFF = {
    "CONFIG_USER_NS", "CONFIG_PID_NS",       # cred/nsproxy/task layout
    "CONFIG_NF_TABLES",                      # struct net / sk_buff layout
    "CONFIG_VT",                             # console/tty structures
}

# Layout-dangerous or ABI-surface options whose stock state is unknown.
# Enabling via the fragment is a hard FAIL (unproven addition). If the
# final .config already has them, that may be the ACK baseline itself,
# so it is a warning to confirm against the stock config, not a FAIL.
BLACKLIST_UNKNOWN_STOCK = {
    "CONFIG_SYSVIPC", "CONFIG_POSIX_MQUEUE",
    "CONFIG_SECCOMP", "CONFIG_SECCOMP_FILTER",
    "CONFIG_IPV6",
    "CONFIG_NET_NS", "CONFIG_UTS_NS", "CONFIG_IPC_NS",
    "CONFIG_CGROUP_NS", "CONFIG_TIME_NS",
    "CONFIG_AUDIT", "CONFIG_TASK_XACCT", "CONFIG_TASK_IO_ACCOUNTING",
    "CONFIG_VT_CONSOLE", "CONFIG_FRAMEBUFFER_CONSOLE",
    "CONFIG_DEVTMPFS_MOUNT",                 # behavioural, see fragment
    "CONFIG_PREEMPT_RT", "CONFIG_PREEMPT_DYNAMIC",
    "CONFIG_RANDSTRUCT",
    "CONFIG_KASAN", "CONFIG_LOCKDEP", "CONFIG_PROVE_LOCKING",
    "CONFIG_SLUB_DEBUG", "CONFIG_PAGE_OWNER",
}
# Fragment must never touch these either (baseline-owned ABI surface),
# but their presence in a final .config is expected/stock-verified
# (e.g. CFI_CLANG=y, TRIM_UNUSED_KSYMS=y on stock), so no config warning.
BLACKLIST_FRAGMENT_ONLY = {
    "CONFIG_TRIM_UNUSED_KSYMS", "CONFIG_MODVERSIONS", "CONFIG_MODULES",
    "CONFIG_SMP", "CONFIG_MODULE_SIG_FORCE",
}
# Prefix families that must never be flipped by the fragment either:
# scheduler/timer, arm64 page-size/VA, LTO/CFI and debug families.
BLACKLIST_PREFIXES = (
    "CONFIG_HZ_", "CONFIG_ARM64_4K", "CONFIG_ARM64_16K",
    "CONFIG_ARM64_64K", "CONFIG_ARM64_VA_BITS", "CONFIG_LTO",
    "CONFIG_CFI", "CONFIG_DEBUG_", "CONFIG_NFT_",
)

# Final-.config invariants for the (a') route. Value "enabled" means
# y or m. MODVERSIONS/MODULES are route-critical; EXPORTFS and
# CRYPTO_USER_API must have been pulled in by Kconfig select/depends.
CONFIG_INVARIANTS = {
    "CONFIG_MODULES": "y",
    "CONFIG_MODVERSIONS": "y",
    "CONFIG_EXPORTFS": "enabled",
    "CONFIG_CRYPTO_USER_API": "enabled",
}

ASSIGN_RE = re.compile(r"^(CONFIG_[A-Z0-9_]+)=([ymn]|\"[^\"]*\"|[0-9]+)$")
NOTSET_RE = re.compile(r"^# (CONFIG_[A-Z0-9_]+) is not set$")


class InputError(Exception):
    pass


def parse_config_text(text, source):
    """Return (values dict name->value-or-None, errors list).

    None means explicitly "is not set". Malformed non-comment lines,
    duplicates (even identical) and conflicts are all errors:
    a hand-merged config with duplicates is not trustworthy input.
    """
    values = {}
    errors = []
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        m = ASSIGN_RE.match(line)
        if m:
            name, value = m.group(1), m.group(2)
        else:
            m = NOTSET_RE.match(line)
            if m:
                name, value = m.group(1), None
            elif line.startswith("#"):
                continue
            else:
                errors.append(f"{source}:{lineno}: malformed line: {raw!r}")
                continue
        if name in values:
            kind = "conflict" if values[name] != value else "duplicate"
            errors.append(
                f"{source}:{lineno}: {kind} for {name} "
                f"({values[name]!r} then {value!r})")
            continue
        values[name] = value
    return values, errors


def read_parse(path, source):
    p = Path(path)
    if not p.is_file():
        raise InputError(f"{source} file not found: {path}")
    try:
        text = p.read_text(encoding="utf-8", errors="strict")
    except (OSError, UnicodeDecodeError) as exc:
        raise InputError(f"cannot read {source} file {path}: {exc}")
    return parse_config_text(text, source)


def is_blacklisted(name):
    return (name in BLACKLIST_STOCK_OFF
            or name in BLACKLIST_UNKNOWN_STOCK
            or name in BLACKLIST_FRAGMENT_ONLY
            or name.startswith(BLACKLIST_PREFIXES))


def evaluate(fragment_values, config_values):
    """Return report dict. Pure function; used by CLI and self-test."""
    errors, warnings, checks = [], [], []

    def check(name, ok, detail):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})
        if not ok:
            errors.append(f"{name}: {detail}")

    # --- fragment: required items, exact values ---
    for name, want in REQUIRED.items():
        got = fragment_values.get(name, "<absent>")
        check(f"fragment_required:{name}", got == want,
              f"want ={want}, got {got!r}")

    # --- fragment: additive-only, allowlist, blacklist ---
    for name, value in sorted(fragment_values.items()):
        if value is None:
            check(f"fragment_additive_only:{name}", False,
                  "'is not set' line in fragment; fragment must only add")
        elif is_blacklisted(name):
            check(f"fragment_blacklist:{name}", False,
                  f"layout-dangerous option enabled (={value}) by fragment")
        elif name not in REQUIRED:
            check(f"fragment_allowlist:{name}", False,
                  "unknown extra option; every fragment addition needs "
                  "its own layout-neutrality review")

    # --- final .config: required items survived merge+olddefconfig ---
    for name, want in REQUIRED.items():
        got = config_values.get(name, "<absent>")
        check(f"config_required:{name}", got == want,
              f"want ={want}, got {got!r} "
              f"(missing/wrong value means merge_config/olddefconfig "
              f"dropped or changed it -- investigate Kconfig deps)")

    # --- final .config: blacklist ---
    for name in sorted(BLACKLIST_STOCK_OFF):
        got = config_values.get(name)
        if got in ("y", "m"):
            check(f"config_blacklist_stock_off:{name}", False,
                  f"verified off on stock onyx but ={got} in final "
                  f".config; layout deviation, KMI CRC risk")
    for name, value in sorted(config_values.items()):
        if value in ("y", "m") and (
                name in BLACKLIST_UNKNOWN_STOCK
                or name.startswith("CONFIG_NFT_")):
            warnings.append(
                f"{name}={value} in final .config: stock state unknown; "
                f"confirm it matches the ACK baseline / stock config "
                f"exactly (must not be a fragment-induced change)")

    # --- final .config: invariants / dependencies ---
    for name, want in CONFIG_INVARIANTS.items():
        got = config_values.get(name, "<absent>")
        ok = got in ("y", "m") if want == "enabled" else got == want
        check(f"config_invariant:{name}", ok,
              f"want {want}, got {got!r}")

    return {
        "verdict": "PASS" if not errors else "FAIL",
        "required": REQUIRED,
        "checks": checks,
        "errors": errors,
        "warnings": warnings,
        "counts": {
            "fragment_options": len(fragment_values),
            "config_options": len(config_values),
            "checks": len(checks),
            "failed": sum(1 for c in checks if not c["ok"]),
            "warnings": len(warnings),
        },
        "note": "Config-text check only. PASS does not prove KMI CRC "
                "compatibility; see KMI_OFFLINE_CHECK_PLAN.md.",
    }


GOOD_FRAGMENT = """\
# synthetic good fragment
CONFIG_DEVTMPFS=y
CONFIG_FHANDLE=y
CONFIG_AUTOFS_FS=m
CONFIG_CRYPTO_USER_API_HASH=m
CONFIG_CRYPTO_USER_API_SKCIPHER=m
CONFIG_TMPFS=y
CONFIG_TMPFS_XATTR=y
CONFIG_TMPFS_POSIX_ACL=y
"""

GOOD_CONFIG = """\
# synthetic good final .config
CONFIG_ARM64=y
CONFIG_MODULES=y
CONFIG_MODVERSIONS=y
CONFIG_CFI_CLANG=y
CONFIG_DEVTMPFS=y
CONFIG_FHANDLE=y
CONFIG_EXPORTFS=y
CONFIG_AUTOFS_FS=m
CONFIG_CRYPTO_USER_API=m
CONFIG_CRYPTO_USER_API_HASH=m
CONFIG_CRYPTO_USER_API_SKCIPHER=m
CONFIG_TMPFS=y
CONFIG_TMPFS_XATTR=y
CONFIG_TMPFS_POSIX_ACL=y
# CONFIG_USER_NS is not set
# CONFIG_PID_NS is not set
# CONFIG_NF_TABLES is not set
# CONFIG_VT is not set
"""


def run_case(fragment_text, config_text):
    fv, ferr = parse_config_text(fragment_text, "fragment")
    cv, cerr = parse_config_text(config_text, "config")
    if ferr or cerr:
        return {"verdict": "ERROR", "errors": ferr + cerr, "warnings": []}
    return evaluate(fv, cv)


def self_test():
    cases = []

    def case(name, frag, cfg, want_verdict, want_in_errors=None,
             want_warning=False):
        rep = run_case(frag, cfg)
        ok = rep["verdict"] == want_verdict
        if want_in_errors:
            ok = ok and any(want_in_errors in e for e in rep["errors"])
        if want_warning:
            ok = ok and bool(rep["warnings"])
        cases.append({"case": name, "want": want_verdict,
                      "got": rep["verdict"], "ok": bool(ok),
                      "errors": rep["errors"],
                      "warnings": rep["warnings"]})

    case("good_pass", GOOD_FRAGMENT, GOOD_CONFIG, "PASS")
    case("missing_devtmpfs_in_config", GOOD_FRAGMENT,
         GOOD_CONFIG.replace("CONFIG_DEVTMPFS=y\n",
                             "# CONFIG_DEVTMPFS is not set\n"),
         "FAIL", "CONFIG_DEVTMPFS")
    case("fhandle_wrong_value", GOOD_FRAGMENT.replace(
             "CONFIG_FHANDLE=y", "CONFIG_FHANDLE=m"),
         GOOD_CONFIG, "FAIL", "CONFIG_FHANDLE")
    case("autofs_builtin_deviation", GOOD_FRAGMENT,
         GOOD_CONFIG.replace("CONFIG_AUTOFS_FS=m", "CONFIG_AUTOFS_FS=y"),
         "FAIL", "CONFIG_AUTOFS_FS")
    case("blacklist_user_ns_in_fragment",
         GOOD_FRAGMENT + "CONFIG_USER_NS=y\n", GOOD_CONFIG,
         "FAIL", "CONFIG_USER_NS")
    case("blacklist_vt_in_config", GOOD_FRAGMENT,
         GOOD_CONFIG.replace("# CONFIG_VT is not set", "CONFIG_VT=y"),
         "FAIL", "CONFIG_VT")
    case("unknown_stock_seccomp_warns_only", GOOD_FRAGMENT,
         GOOD_CONFIG + "CONFIG_SECCOMP=y\n", "PASS", want_warning=True)
    case("duplicate_in_fragment",
         GOOD_FRAGMENT + "CONFIG_DEVTMPFS=y\n", GOOD_CONFIG,
         "ERROR", "duplicate")
    case("conflict_in_config", GOOD_FRAGMENT,
         GOOD_CONFIG + "CONFIG_TMPFS=m\n", "ERROR", "conflict")
    case("extra_unknown_fragment_option",
         GOOD_FRAGMENT + "CONFIG_SQUASHFS=m\n", GOOD_CONFIG,
         "FAIL", "CONFIG_SQUASHFS")
    case("not_set_line_in_fragment",
         GOOD_FRAGMENT + "# CONFIG_USER_NS is not set\n", GOOD_CONFIG,
         "FAIL", "CONFIG_USER_NS")
    case("malformed_fragment_line",
         GOOD_FRAGMENT + "CONFIG_BROKEN\n", GOOD_CONFIG,
         "ERROR", "malformed")
    case("missing_exportfs_dependency", GOOD_FRAGMENT,
         GOOD_CONFIG.replace("CONFIG_EXPORTFS=y\n", ""),
         "FAIL", "CONFIG_EXPORTFS")
    case("modversions_off", GOOD_FRAGMENT,
         GOOD_CONFIG.replace("CONFIG_MODVERSIONS=y\n",
                             "# CONFIG_MODVERSIONS is not set\n"),
         "FAIL", "CONFIG_MODVERSIONS")

    # Missing-file handling must raise (CLI maps it to exit 2).
    with tempfile.TemporaryDirectory() as td:
        try:
            read_parse(str(Path(td) / "nope.fragment"), "fragment")
            missing_ok = False
        except InputError:
            missing_ok = True
    cases.append({"case": "missing_file_rejected", "want": "ERROR",
                  "got": "ERROR" if missing_ok else "no exception",
                  "ok": missing_ok, "errors": [], "warnings": []})

    passed = sum(1 for c in cases if c["ok"])
    report = {"self_test": "PASS" if passed == len(cases) else "FAIL",
              "passed": passed, "total": len(cases), "cases": cases}
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if passed == len(cases) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Read-only onyx-systemd.fragment checker (JSON out).")
    ap.add_argument("--fragment", help="path to onyx-systemd.fragment")
    ap.add_argument("--config", help="path to candidate final .config")
    ap.add_argument("--self-test", action="store_true",
                    help="run synthetic good/bad sample tests")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()
    if not args.fragment or not args.config:
        print(json.dumps({"verdict": "ERROR",
                          "errors": ["--fragment and --config are both "
                                     "required (default reject)"]},
                         indent=2))
        return 2
    try:
        fv, ferr = read_parse(args.fragment, "fragment")
        cv, cerr = read_parse(args.config, "config")
    except InputError as exc:
        print(json.dumps({"verdict": "ERROR", "errors": [str(exc)]},
                         indent=2))
        return 2
    if ferr or cerr:
        print(json.dumps({"verdict": "ERROR", "errors": ferr + cerr},
                         indent=2))
        return 2
    report = evaluate(fv, cv)
    report["fragment"] = args.fragment
    report["config"] = args.config
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
