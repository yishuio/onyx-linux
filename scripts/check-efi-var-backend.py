#!/usr/bin/env python3
# UNVERIFIED / HOST-SIDE STATIC ONLY.
#
# Candidate-FD static assertions for the EFI variable backend
# (parallel KY, implementing the KH audit guardrails in
# docs/boot-chain/EFI_VARIABLE_BACKEND_2026-12-24.md section 6):
#
#   A1  PcdEmuVariableNvModeEnable == 1        (RAM-emulated NV store)
#   A2  PcdEmuVariableNvStoreReserved == 0     (no cross-reset reserve)
#   A3  all nine PcdFlashNvStorage* PCDs == 0  (no flash NV/FTW area)
#   A4  FV listing contains no FTW / FVB / second variable-service
#       module (by FILE_GUID and by module name), and contains
#       VariableRuntimeDxe exactly once.
#
# Supplementary (KH section 1 table, drift = re-audit trigger):
#   S1  PcdVariableStoreSize == 0x10000, PcdMaxVariableSize == 0x2000
#   S2  build-tree FD SHA256 == artifact FD SHA256 == KH-recorded hash
#       (binds the build report to the candidate FD; skipped with a
#       note when the files are absent, never silently passed).
#
# Every occurrence of an asserted PCD in BUILD_REPORT.TXT (platform
# section and per-module sections) must match; a single conflicting
# occurrence fails. A missing PCD or missing input file is
# INCOMPLETE, never PASS.
#
# This checker reads text reports/listings and hashes files only. It
# never runs/builds tree code, never touches a device, and a PASS is
# not proof of on-device behaviour: closed vendor DXE binaries can
# bypass the standard variable service (KH section 5). Probe NO-GO
# and UNVERIFIED/not-flashable are unchanged.
#
# Exit codes: 0 PASS_STATIC_ONLY, 2 FAIL, 3 INCOMPLETE.
import argparse
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD_DIR = ("research/Mu-Silicium-build/Build/onyxPkg/"
             "RELEASE_CLANGPDB")
DEFAULT_REPORT = f"{BUILD_DIR}/BUILD_REPORT.TXT"
DEFAULT_FV_LIST = f"{BUILD_DIR}/FV/FVMAIN.Fv.txt"
DEFAULT_FD = f"{BUILD_DIR}/FV/SILICIUM_UEFI.fd"
DEFAULT_ARTIFACT_FD = ("artifacts/onyx-fd-sec-hob-UNVERIFIED/"
                       "SILICIUM_UEFI-sec-hob-UNVERIFIED.fd")
# KH section 1: candidate FD hash recorded at audit time.
KH_FD_SHA256 = ("c3c51e90ac45e29a42d655ef57da8403963a7e7bf00f1ad63d"
                "7952f526fa7e3f")

# name -> (expected value, assertion id)
PCD_ASSERTIONS = {
    "PcdEmuVariableNvModeEnable": (1, "A1"),
    "PcdEmuVariableNvStoreReserved": (0, "A2"),
    "PcdFlashNvStorageVariableBase": (0, "A3"),
    "PcdFlashNvStorageVariableBase64": (0, "A3"),
    "PcdFlashNvStorageVariableSize": (0, "A3"),
    "PcdFlashNvStorageFtwWorkingBase": (0, "A3"),
    "PcdFlashNvStorageFtwWorkingBase64": (0, "A3"),
    "PcdFlashNvStorageFtwWorkingSize": (0, "A3"),
    "PcdFlashNvStorageFtwSpareBase": (0, "A3"),
    "PcdFlashNvStorageFtwSpareBase64": (0, "A3"),
    "PcdFlashNvStorageFtwSpareSize": (0, "A3"),
    "PcdVariableStoreSize": (0x10000, "S1"),
    "PcdMaxVariableSize": (0x2000, "S1"),
}

# FILE_GUIDs that must not appear in the FV (from the local tree INFs:
# MdeModulePkg/Universal/FaultTolerantWriteDxe/*.inf and
# MdeModulePkg/Universal/Variable/RuntimeDxe/*.inf).
FORBIDDEN_GUIDS = {
    "FE5CEA76-4F72-49E8-986F-2CD899DFFE5D": "FaultTolerantWriteDxe",
    "470CB248-E8AC-473C-BB4F-81069A1FE6FD": "SmmFaultTolerantWriteDxe",
    "98948C4A-70F2-4035-8E9F-5927493CFC07": "FaultTolerantWriteSmmDxe",
    "3AADE4EC-63CC-4A48-A928-5A374DD463EB":
        "FaultTolerantWriteStandaloneMm",
    "23A089B3-EED5-4AC5-B2AB-43E3298C2343": "VariableSmm",
    "9F7DCADE-11EA-448A-A46F-76E003657DD1": "VariableSmmRuntimeDxe",
    "7EE2C0C1-C21A-4113-A53A-66824A95696F": "VariableStandaloneMm",
}
VARIABLE_RUNTIME_GUID = "CBD2E4D5-7068-4FF5-B462-9822B4AD8D60"
# Name fragments that must not appear in FV module listings
# (covers FVB providers, which have no single canonical GUID here).
FORBIDDEN_NAME_RE = re.compile(
    r"faulttolerant|firmwarevolumeblock|fvbservices|emuvariable",
    re.IGNORECASE)

PCD_LINE_RE = re.compile(
    r"^\s*(?:\*[PM]\s+)?(Pcd\w+)\s+:\s+\w+\s+\([\w*]+\)\s*=\s*(\S+)")
GUID_RE = re.compile(
    r"\b[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-"
    r"[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}\b")


class Results:
    def __init__(self):
        self.items = []  # (assertion, name, status, detail)
        # status: PASS / FAIL / INCOMPLETE / SKIP

    def add(self, assertion, name, status, detail=""):
        self.items.append((assertion, name, status, detail))
        return status == "PASS"

    @property
    def verdict(self):
        statuses = {i[2] for i in self.items}
        if "FAIL" in statuses:
            return "FAIL"
        if "INCOMPLETE" in statuses:
            return "INCOMPLETE"
        return "PASS_STATIC_ONLY"


def parse_pcds(text):
    """name -> list of (line_no, int value or None if unparsable)."""
    found = {}
    for lineno, line in enumerate(text.splitlines(), 1):
        m = PCD_LINE_RE.match(line)
        if not m:
            continue
        name, raw = m.group(1), m.group(2)
        try:
            value = int(raw, 0)
        except ValueError:
            value = None
        found.setdefault(name, []).append((lineno, value))
    return found


def check_report(text, res):
    pcds = parse_pcds(text)
    for name, (expected, assertion) in sorted(PCD_ASSERTIONS.items()):
        occurrences = pcds.get(name, [])
        if not occurrences:
            res.add(assertion, name, "INCOMPLETE",
                    "PCD not found in build report")
            continue
        bad = [(ln, v) for ln, v in occurrences if v != expected]
        if bad:
            res.add(assertion, name, "FAIL",
                    f"expected {expected:#x} at every occurrence; "
                    f"conflicting: {bad}")
        else:
            lines = ",".join(str(ln) for ln, _ in occurrences)
            res.add(assertion, name, "PASS",
                    f"= {expected:#x} at {len(occurrences)} "
                    f"occurrence(s), lines {lines}")


def check_fv_listing(text, res, label):
    guids = [g.upper() for g in GUID_RE.findall(text)]
    if not guids:
        res.add("A4", f"{label}: GUID inventory", "INCOMPLETE",
                "no GUIDs parsed from FV listing")
        return
    hits = sorted({FORBIDDEN_GUIDS[g] for g in guids
                   if g in FORBIDDEN_GUIDS})
    if hits:
        res.add("A4", f"{label}: no FTW/second-backend GUID", "FAIL",
                f"forbidden module(s) present: {hits}")
    else:
        res.add("A4", f"{label}: no FTW/second-backend GUID", "PASS",
                f"{len(guids)} GUID entries, 0 forbidden")
    name_hits = sorted(set(FORBIDDEN_NAME_RE.findall(text)))
    if name_hits:
        res.add("A4", f"{label}: no FTW/FVB module name", "FAIL",
                f"forbidden name fragment(s): {name_hits}")
    else:
        res.add("A4", f"{label}: no FTW/FVB module name", "PASS",
                "0 name hits")
    count = guids.count(VARIABLE_RUNTIME_GUID)
    if count == 1:
        res.add("A4", f"{label}: VariableRuntimeDxe exactly once",
                "PASS", f"GUID {VARIABLE_RUNTIME_GUID} x1")
    elif count == 0:
        res.add("A4", f"{label}: VariableRuntimeDxe exactly once",
                "FAIL", "variable service absent from FV")
    else:
        res.add("A4", f"{label}: VariableRuntimeDxe exactly once",
                "FAIL", f"GUID appears {count} times")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_fd_binding(fd_path, artifact_path, res):
    present = [(label, p) for label, p in
               (("build FD", fd_path), ("artifact FD", artifact_path))
               if p is not None and Path(p).is_file()]
    if len(present) < 2:
        missing = [label for label, p in
                   (("build FD", fd_path),
                    ("artifact FD", artifact_path))
                   if p is None or not Path(p).is_file()]
        res.add("S2", "FD hash binding", "SKIP",
                f"not checked, missing: {missing}")
        return
    hashes = {label: sha256_file(p) for label, p in present}
    if len(set(hashes.values())) != 1:
        res.add("S2", "FD hash binding", "FAIL",
                f"build/artifact FD differ: {hashes}")
    elif list(hashes.values())[0] != KH_FD_SHA256:
        res.add("S2", "FD hash binding", "FAIL",
                f"FD hash {list(hashes.values())[0]} != KH-recorded "
                f"{KH_FD_SHA256}; re-audit required")
    else:
        res.add("S2", "FD hash binding", "PASS",
                f"build FD == artifact FD == KH hash "
                f"{KH_FD_SHA256[:12]}...")


def run_checks(report_path, fv_path, fd_path, artifact_path):
    res = Results()
    for label, path in (("build report", report_path),
                        ("FV listing", fv_path)):
        if path is None or not Path(path).is_file():
            res.add("-", label, "INCOMPLETE",
                    f"input missing: {path}")
    if res.verdict == "INCOMPLETE":
        return res
    check_report(Path(report_path).read_text(errors="replace"), res)
    check_fv_listing(Path(fv_path).read_text(errors="replace"), res,
                     "FVMAIN")
    check_fd_binding(fd_path, artifact_path, res)
    return res


# ---------------------------------------------------------------- self-test
def synthetic_report(overrides=None, drop=()):
    values = {name: expected
              for name, (expected, _) in PCD_ASSERTIONS.items()}
    values.update(overrides or {})
    lines = []
    for name in sorted(values):
        if name in drop:
            continue
        v = values[name]
        lines.append(f"    {name:<45} :  FIXED   (UINT32) = "
                     f"{v:#x} ({v})")
    return "\n".join(lines) + "\n"


def synthetic_fv(extra_guids=(), extra_text="", variable_count=1):
    lines = ["EFI_FV_TOTAL_SIZE = 0x681000",
             # benign stand-in module (DxeCore-like entry)
             "0x000005E8 D6A2CB7F-6A18-4E2F-B43B-9920A733700A"]
    lines += [f"0x00062900 {VARIABLE_RUNTIME_GUID}"] * variable_count
    lines += [f"0x00100000 {g}" for g in extra_guids]
    if extra_text:
        lines.append(extra_text)
    return "\n".join(lines) + "\n"


def self_test():
    cases = []

    def verdict(report, fv):
        res = Results()
        check_report(report, res)
        check_fv_listing(fv, res, "synthetic")
        return res.verdict

    good_report, good_fv = synthetic_report(), synthetic_fv()
    cases.append(("synthetic good passes",
                  verdict(good_report, good_fv)
                  == "PASS_STATIC_ONLY"))
    cases.append(("EmuNvMode=0 fails",
                  verdict(synthetic_report(
                      {"PcdEmuVariableNvModeEnable": 0}), good_fv)
                  == "FAIL"))
    cases.append(("Reserved nonzero fails",
                  verdict(synthetic_report(
                      {"PcdEmuVariableNvStoreReserved": 0x10000}),
                      good_fv) == "FAIL"))
    cases.append(("one Flash NV base nonzero fails",
                  verdict(synthetic_report(
                      {"PcdFlashNvStorageVariableBase64":
                       0x8000000}), good_fv) == "FAIL"))
    cases.append(("one FTW spare size nonzero fails",
                  verdict(synthetic_report(
                      {"PcdFlashNvStorageFtwSpareSize": 0x1000}),
                      good_fv) == "FAIL"))
    cases.append(("missing PCD is INCOMPLETE not PASS",
                  verdict(synthetic_report(
                      drop=("PcdEmuVariableNvModeEnable",)), good_fv)
                  == "INCOMPLETE"))
    conflict = good_report + (
        " *M PcdEmuVariableNvModeEnable                  :  FIXED  "
        "(BOOLEAN) = 0\n")
    cases.append(("conflicting module occurrence fails",
                  verdict(conflict, good_fv) == "FAIL"))
    cases.append(("store size drift fails (S1)",
                  verdict(synthetic_report(
                      {"PcdVariableStoreSize": 0x20000}), good_fv)
                  == "FAIL"))
    cases.append(("FTW GUID in FV fails",
                  verdict(good_report, synthetic_fv(
                      extra_guids=[
                          "FE5CEA76-4F72-49e8-986F-2CD899DFFE5D"]))
                  == "FAIL"))
    cases.append(("second variable service GUID fails",
                  verdict(good_report, synthetic_fv(
                      extra_guids=[
                          "9F7DCADE-11EA-448a-A46F-76E003657DD1"]))
                  == "FAIL"))
    cases.append(("FVB module name in FV fails",
                  verdict(good_report, synthetic_fv(
                      extra_text="0x00200000 FvbServicesRuntimeDxe"))
                  == "FAIL"))
    cases.append(("VariableRuntimeDxe absent fails",
                  verdict(good_report,
                          synthetic_fv(variable_count=0)) == "FAIL"))
    cases.append(("VariableRuntimeDxe duplicated fails",
                  verdict(good_report,
                          synthetic_fv(variable_count=2)) == "FAIL"))
    cases.append(("empty FV listing is INCOMPLETE",
                  verdict(good_report, "no guids here\n")
                  == "INCOMPLETE"))

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        res = run_checks(td / "nope.txt", td / "nope2.txt",
                         None, None)
        cases.append(("missing inputs are INCOMPLETE",
                      res.verdict == "INCOMPLETE"))
        a, b = td / "a.fd", td / "b.fd"
        a.write_bytes(b"candidate")
        b.write_bytes(b"different")
        res = Results()
        check_fd_binding(a, b, res)
        cases.append(("FD hash mismatch fails (S2)",
                      res.verdict == "FAIL"))
        res = Results()
        check_fd_binding(a, td / "missing.fd", res)
        cases.append(("missing FD is SKIP not PASS",
                      res.items[0][2] == "SKIP"))

    failed = [name for name, ok in cases if not ok]
    for name, ok in cases:
        print(f"{'PASS' if ok else 'FAIL'}  self-test: {name}")
    print(f"self-test: {len(cases) - len(failed)}/{len(cases)} PASS")
    return 0 if not failed else 2


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Candidate-FD EFI variable backend static "
                    "assertions (KH section 6, parallel KY)")
    ap.add_argument("--build-report",
                    default=str(ROOT / DEFAULT_REPORT))
    ap.add_argument("--fv-list", default=str(ROOT / DEFAULT_FV_LIST))
    ap.add_argument("--fd", default=str(ROOT / DEFAULT_FD))
    ap.add_argument("--artifact-fd",
                    default=str(ROOT / DEFAULT_ARTIFACT_FD))
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()

    res = run_checks(args.build_report, args.fv_list,
                     args.fd, args.artifact_fd)
    if args.json:
        print(json.dumps({
            "verdict": res.verdict,
            "checks": [
                {"assertion": a, "name": n, "status": s,
                 "detail": d}
                for a, n, s, d in res.items],
        }, indent=2))
    else:
        for assertion, name, status, detail in res.items:
            print(f"[{status:<10}] {assertion} {name}: {detail}")
        print(f"verdict: {res.verdict}")
    return {"PASS_STATIC_ONLY": 0, "FAIL": 2,
            "INCOMPLETE": 3}[res.verdict]


if __name__ == "__main__":
    sys.exit(main())
