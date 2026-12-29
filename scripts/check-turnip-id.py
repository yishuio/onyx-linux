#!/usr/bin/env python3
# ONYX-LINUX Mesa Turnip chip-id pin re-run checker (UNVERIFIED, host-side).
#
# Purpose: the conclusion in docs/hardware/TURNIP_ID_2026-12-24.md
# (parallel AY) -- KGSL bare chip_id 0x44030000 matches Mesa's
# Adreno 825 entry 0xffff44030000 via WILDCARD_FUSE_ID handling in
# freedreno_dev_info.c, so the yupei one-line patch is not required --
# is bound to the Mesa version that was checked (mainline HEAD
# afe4417302913cefee143a390ae54b4f5198ac8c, 2026-12-24). AY section 3.5
# requires re-running the section 2.4 full-table simulation against
# the Mesa version actually pinned at build time. This script is that
# re-run, made repeatable:
#
#   1. Parse every GPUId(...) entry (chip_id / gpu_id / name, in table
#      order with line numbers) from a pinned freedreno_devices.py.
#   2. Verify the pinned freedreno_dev_info.c still contains the
#      WILDCARD_FUSE_ID logic the conclusion depends on. If the
#      markers are gone, FAIL closed: the matching logic changed and
#      a human must re-read it; never silently reuse the old verdict.
#   3. Replicate dev_id_compare (AY section 2.2) and simulate, in
#      table order, for: KGSL bare id, msm form, patch-byte variant
#      (expected NOT to match -- documented residual risk), and the
#      829 bare-id sanity case when present.
#   4. PASS requires: an Adreno 825 entry exists, the bare id's first
#      AND only hit is that entry (no earlier entry shadows it), and
#      the msm form hits the same entry.
#
# Inputs (exactly one source):
#   --devices-py PATH --dev-info-c PATH   local pinned Mesa sources
#   --fetch-mesa-ref REF                  download the two files from
#                                         gitlab.freedesktop.org raw at
#                                         REF (tag/branch/commit) into
#                                         a temp dir; SHA256 recorded.
#                                         This is the only network use,
#                                         and only when explicitly asked.
# Optional: --pin-label TEXT (recorded verbatim, e.g. the nixpkgs rev
# or Mesa version this source came from), --expect-devices-sha256-prefix
# / --expect-dev-info-sha256-prefix to bind fetched bytes to a prior
# record, --json for machine-readable output, --self-test for the
# synthetic fixture suite (proves the checker can fail).
#
# Boundaries: host-side only, never touches a device, never builds or
# runs Mesa/GPU code. PASS proves only that the pinned device table +
# matching logic, as replicated here, identify the bare id as Adreno
# 825. It does not prove Turnip enumerates or renders on onyx, that
# the runtime KGSL chip_id low byte is zero, or anything about GMU
# firmware / zap / GBM. L0 GPU OUT freeze is unchanged.
import argparse
import hashlib
import json
import re
import sys
import tempfile
import urllib.request
from pathlib import Path

WILDCARD_FUSE_ID = 0x0000FFFF00000000
ONYX_BARE_CHIP_ID = 0x44030000
ONYX_MSM_CHIP_ID = 0xFFFF44030000
ONYX_PATCH_CHIP_ID = 0x44030001  # residual-risk probe: must NOT match
ADRENO_829_BARE = 0x44030A20
MESA_RAW = ("https://gitlab.freedesktop.org/mesa/mesa/-/raw/{ref}/"
            "src/freedreno/common/{name}")

RESULTS = []  # (status, name, detail); status in PASS/FAIL/WARN
QUIET = False


def record(status, name, detail=""):
    RESULTS.append((status, name, detail))
    if not QUIET:
        print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))


def derived_gpu_id(chip_id):
    # tu_knl_kgsl.cc derivation recorded in AY section 2.3.
    return (((chip_id >> 24) & 0xFF) * 100
            + ((chip_id >> 16) & 0xFF) * 10
            + ((chip_id >> 8) & 0xFF))


# ---------------------------------------------------------------- parsing

KV_RE = re.compile(r"(\w+)\s*=\s*(\"[^\"]*\"|'[^']*'|0[xX][0-9a-fA-F_]+|\d+)")


def _gpuid_bodies(text):
    """Yield (body, start_offset) for each GPUId(...) call.

    Balanced-paren scan with string awareness: names like
    "Adreno (TM) 825" contain parentheses, so a [^)]* regex would
    truncate the entry and silently lose the name.
    """
    idx = 0
    while True:
        start = text.find("GPUId(", idx)
        if start < 0:
            return
        i = start + len("GPUId(")
        depth, quote = 1, None
        while i < len(text) and depth:
            ch = text[i]
            if quote:
                if ch == quote and text[i - 1] != "\\":
                    quote = None
            elif ch in "\"'":
                quote = ch
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            i += 1
        yield text[start + len("GPUId("):i - 1], start
        idx = i


def parse_devices(text):
    """Return list of dicts {chip_id, gpu_id, name, line} in table order."""
    entries = []
    for body, start in _gpuid_bodies(text):
        fields = {}
        for k, v in KV_RE.findall(body):
            fields[k] = v
        def as_int(key):
            raw = fields.get(key)
            if raw is None:
                return 0
            return int(raw.replace("_", ""), 0)
        name = fields.get("name", "").strip("\"'")
        entries.append({
            "chip_id": as_int("chip_id"),
            "gpu_id": as_int("gpu_id"),
            "name": name,
            "line": text.count("\n", 0, start) + 1,
        })
    return entries


def check_dev_info_markers(text):
    """Fail closed if the matching logic AY relied on is not present."""
    norm = re.sub(r"\s+", "", text).lower()
    markers = {
        "dev_id_compare": "dev_id_compare" in norm,
        "WILDCARD_FUSE_ID": "wildcard_fuse_id" in norm,
        "wildcard value 0x0000ffff00000000":
            "0x0000ffff00000000" in norm,
    }
    return markers


# ------------------------------------------------------- dev_id_compare replica

def _chip_match(entry_chip, dev_chip):
    # (a) exact; (b) entry low byte 0xff wildcards patch_id.
    if entry_chip == dev_chip:
        return True
    if (entry_chip & 0xFF) == 0xFF and \
            (entry_chip & ~0xFF) == (dev_chip & ~0xFF):
        return True
    return False


def dev_id_compare(entry, dev_gpu_id, dev_chip_id):
    # AY section 2.2 order: gpu_id-only when both nonzero; else chip_id
    # exact/patch, then WILDCARD_FUSE_ID re-check with bits or'ed in.
    if entry["gpu_id"] and dev_gpu_id:
        return entry["gpu_id"] == dev_gpu_id
    if _chip_match(entry["chip_id"], dev_chip_id):
        return True
    if (entry["chip_id"] & WILDCARD_FUSE_ID) == WILDCARD_FUSE_ID:
        return _chip_match(entry["chip_id"], dev_chip_id | WILDCARD_FUSE_ID)
    return False


def simulate(entries, dev_chip_id):
    dev_gpu_id = derived_gpu_id(dev_chip_id & 0xFFFFFFFF)
    hits = [e for e in entries
            if dev_id_compare(e, dev_gpu_id, dev_chip_id)]
    return dev_gpu_id, hits


def fmt_chip(v):
    return f"0x{v:08x}" if v <= 0xFFFFFFFF else f"0x{v:012x}"


def is_825(entry):
    return "825" in entry["name"] or entry["chip_id"] in (
        ONYX_BARE_CHIP_ID, ONYX_MSM_CHIP_ID)


# ------------------------------------------------------------------- checks

def run_checks(devices_text, dev_info_text, pin_label):
    """Append to RESULTS; return summary dict."""
    summary = {"pin_label": pin_label}
    markers = check_dev_info_markers(dev_info_text)
    summary["dev_info_markers"] = markers
    for name, ok in markers.items():
        record("PASS" if ok else "FAIL", f"dev_info marker: {name}",
               "" if ok else "matching logic changed; manual re-read required")

    entries = parse_devices(devices_text)
    summary["entry_count"] = len(entries)
    record("PASS" if entries else "FAIL", "device table parsed",
           f"{len(entries)} GPUId entries")
    if not entries:
        return summary

    e825 = [e for e in entries if is_825(e)]
    summary["adreno_825_entries"] = [
        {"chip_id": fmt_chip(e["chip_id"]), "gpu_id": e["gpu_id"],
         "name": e["name"], "line": e["line"]} for e in e825]
    record("PASS" if e825 else "FAIL", "Adreno 825 entry present",
           "; ".join(f"line {e['line']} {fmt_chip(e['chip_id'])} "
                     f"{e['name']!r}" for e in e825)
           or "pinned Mesa predates the 825 entry or table changed")

    cases = {}
    for label, chip in (("kgsl_bare", ONYX_BARE_CHIP_ID),
                        ("msm_form", ONYX_MSM_CHIP_ID),
                        ("patch_byte_probe", ONYX_PATCH_CHIP_ID),
                        ("adreno_829_bare", ADRENO_829_BARE)):
        gpu_id, hits = simulate(entries, chip)
        cases[label] = {
            "chip_id": fmt_chip(chip), "derived_gpu_id": gpu_id,
            "hits": [{"line": h["line"], "chip_id": fmt_chip(h["chip_id"]),
                      "name": h["name"]} for h in hits],
        }
    summary["cases"] = cases

    bare = cases["kgsl_bare"]["hits"]
    bare_ok = len(bare) == 1 and is_825(
        next(e for e in entries if e["line"] == bare[0]["line"])) \
        if bare else False
    record("PASS" if bare_ok else "FAIL",
           "KGSL bare id 0x44030000 first+only hit is Adreno 825",
           f"hits={bare}" if bare else "no hit: yupei patch would be needed")

    msm = cases["msm_form"]["hits"]
    msm_ok = bool(msm) and bool(bare) and msm[0]["line"] == bare[0]["line"]
    record("PASS" if msm_ok else "FAIL",
           "msm form 0xffff44030000 hits same entry",
           f"hits={msm}")

    patch = cases["patch_byte_probe"]["hits"]
    patch_hits_825 = [h for h in patch if "825" in h["name"]]
    # Expected residual (AY 3.1): nonzero patch byte must not match 825.
    # If a future table adds a patch-wildcard/bare row this flips to
    # WARN, not FAIL -- the risk would be gone, but record the change.
    if patch_hits_825:
        record("WARN", "patch-byte probe 0x44030001 now matches 825",
               "table gained patch tolerance; update AY residual note")
    else:
        record("PASS", "patch-byte probe 0x44030001 does not match 825",
               "residual risk as documented: runtime low byte must be 0")

    h829 = cases["adreno_829_bare"]["hits"]
    if h829:
        record("PASS", "829 bare-id sanity",
               f"first hit line {h829[0]['line']} {h829[0]['name']!r}, "
               f"{len(h829)} hit(s)")
    else:
        record("WARN", "829 bare-id sanity", "no 829 hit in pinned table")
    return summary


# ------------------------------------------------------------------ fetching

def fetch_mesa(ref):
    """Download the two pinned source files; return (devices, dev_info, hashes)."""
    out = {}
    hashes = {}
    for name in ("freedreno_devices.py", "freedreno_dev_info.c"):
        url = MESA_RAW.format(ref=ref, name=name)
        req = urllib.request.Request(
            url, headers={"User-Agent": "onyx-linux-check-turnip-id"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read()
        hashes[name] = hashlib.sha256(data).hexdigest()
        out[name] = data.decode("utf-8", errors="strict")
    return out["freedreno_devices.py"], out["freedreno_dev_info.c"], hashes


# ----------------------------------------------------------------- self-test

GOOD_DEV_INFO = """
#define WILDCARD_FUSE_ID 0x0000ffff00000000
static bool dev_id_compare(...) { /* synthetic */ }
"""

GOOD_DEVICES = """
add_gpus([
        GPUId(chip_id=0xffff44050000, name="Adreno (TM) 830"),
        GPUId(chip_id=0x44050001, name="Adreno (TM) 830"),  # KGSL
        GPUId(chip_id=0xffff44030000, name="Adreno (TM) 825"),
        GPUId(chip_id=0xffff44030a20, name="Adreno (TM) 829"),
        GPUId(chip_id=0x44030a20, name="Adreno (TM) 829"),  # KGSL
])
"""


def _run_quiet(devices, dev_info):
    global RESULTS, QUIET
    saved, RESULTS, QUIET = RESULTS, [], True
    try:
        run_checks(devices, dev_info, "self-test")
        return list(RESULTS)
    finally:
        RESULTS, QUIET = saved, False


def self_test():
    cases = []

    def expect(label, devices, dev_info, want_fail):
        res = _run_quiet(devices, dev_info)
        failed = [n for s, n, _ in res if s == "FAIL"]
        ok = bool(failed) == want_fail
        cases.append(ok)
        record("PASS" if ok else "FAIL", f"self-test: {label}",
               f"inner FAILs={failed}")

    expect("good table passes", GOOD_DEVICES, GOOD_DEV_INFO, False)
    expect("missing WILDCARD_FUSE_ID marker fails closed",
           GOOD_DEVICES, "static bool dev_id_compare(...) {}", True)
    expect("missing 825 entry fails",
           GOOD_DEVICES.replace("825", "824").replace(
               "0xffff44030000", "0xffff44020000"),
           GOOD_DEV_INFO, True)
    expect("earlier shadowing entry fails",
           'GPUId(chip_id=0x44030000, name="Adreno (TM) 999")\n'
           + GOOD_DEVICES, GOOD_DEV_INFO, True)
    expect("empty table fails", "# nothing\n", GOOD_DEV_INFO, True)
    expect("patch-wildcard 825 row warns, not fails",
           GOOD_DEVICES.replace("0xffff44030000", "0xffff440300ff"),
           GOOD_DEV_INFO, False)
    # Replica unit checks.
    e = {"chip_id": ONYX_MSM_CHIP_ID, "gpu_id": 0, "name": "825", "line": 1}
    unit = [
        ("bare matches wildcard entry",
         dev_id_compare(e, 6830, ONYX_BARE_CHIP_ID)),
        ("patch byte does not match",
         not dev_id_compare(e, 6830, ONYX_PATCH_CHIP_ID)),
        ("derived gpu_id is 6830", derived_gpu_id(ONYX_BARE_CHIP_ID) == 6830),
        ("gpu_id-only path when both nonzero",
         dev_id_compare({"chip_id": 0, "gpu_id": 830, "name": "", "line": 1},
                        830, 0x1234)
         and not dev_id_compare(
             {"chip_id": ONYX_BARE_CHIP_ID, "gpu_id": 829,
              "name": "", "line": 1}, 830, ONYX_BARE_CHIP_ID)),
    ]
    for label, ok in unit:
        cases.append(ok)
        record("PASS" if ok else "FAIL", f"self-test unit: {label}")
    return all(cases)


# ---------------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Re-run Turnip chip-id simulation against pinned Mesa")
    ap.add_argument("--devices-py", type=Path)
    ap.add_argument("--dev-info-c", type=Path)
    ap.add_argument("--fetch-mesa-ref",
                    help="download pinned Mesa sources at this ref")
    ap.add_argument("--pin-label", default="unspecified",
                    help="verbatim label of what was pinned (Mesa version, "
                         "nixpkgs rev, ...)")
    ap.add_argument("--expect-devices-sha256-prefix")
    ap.add_argument("--expect-dev-info-sha256-prefix")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        ok = self_test()
        fails = [n for s, n, _ in RESULTS if s == "FAIL"]
        print(f"self-test: {len(RESULTS) - len(fails)}/{len(RESULTS)} PASS")
        return 0 if ok and not fails else 1

    hashes = {}
    if args.fetch_mesa_ref:
        if args.devices_py or args.dev_info_c:
            ap.error("--fetch-mesa-ref is exclusive with local paths")
        devices_text, dev_info_text, hashes = fetch_mesa(args.fetch_mesa_ref)
        pin = args.pin_label if args.pin_label != "unspecified" \
            else f"mesa ref {args.fetch_mesa_ref}"
    elif args.devices_py and args.dev_info_c:
        for p in (args.devices_py, args.dev_info_c):
            data = p.read_bytes()
            hashes[p.name] = hashlib.sha256(data).hexdigest()
        devices_text = args.devices_py.read_text()
        dev_info_text = args.dev_info_c.read_text()
        pin = args.pin_label
    else:
        ap.error("give --devices-py + --dev-info-c, --fetch-mesa-ref, "
                 "or --self-test")

    for name, h in hashes.items():
        print(f"source {name} sha256={h}")
    for label, prefix, key in (
            ("devices", args.expect_devices_sha256_prefix,
             "freedreno_devices.py"),
            ("dev_info", args.expect_dev_info_sha256_prefix,
             "freedreno_dev_info.c")):
        if prefix:
            actual = hashes.get(key, "")
            record("PASS" if actual.startswith(prefix.lower()) else "FAIL",
                   f"{label} sha256 prefix matches prior record",
                   f"expected {prefix}..., got {actual[:len(prefix)]}...")

    summary = run_checks(devices_text, dev_info_text, pin)
    summary["source_sha256"] = hashes
    summary["evidence_grade"] = (
        "source-text + logic simulation against pinned Mesa; "
        "not on-device validation")
    fails = [n for s, n, _ in RESULTS if s == "FAIL"]
    summary["verdict"] = "FAIL" if fails else "PASS_STATIC_ONLY"
    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"verdict: {summary['verdict']} "
          f"({sum(1 for s, _, _ in RESULTS if s == 'PASS')} PASS, "
          f"{len(fails)} FAIL, "
          f"{sum(1 for s, _, _ in RESULTS if s == 'WARN')} WARN) "
          f"pin={pin}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
