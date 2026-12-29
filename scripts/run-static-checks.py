#!/usr/bin/env python3
# ONYX-LINUX host-side static checks / regression runner (UNVERIFIED).
# Non-destructive: never touches a device, never calls adb/fastboot,
# no network. Synthetic tests use temp files only. Passing proves
# host-side logic/text invariants only -- not bootability, not KMI
# compatibility, not recovery. nix/QEMU absence is reported as SKIP,
# never as PASS.
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = []  # (status, name, detail)  status in PASS/FAIL/SKIP


def record(status, name, detail=""):
    RESULTS.append((status, name, detail))
    print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))


def run(cmd, timeout=120):
    # Timeout returns rc=None (callers record FAIL) instead of raising
    # and losing every other result -- observed 2026-12-24 under
    # parallel load in check-patches-hob-docs.py.
    try:
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                           timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, f"timeout after {timeout}s: {' '.join(map(str, cmd))}"
    return p.returncode, p.stdout + p.stderr


def iter_md_files():
    """Yield project .md files without descending into excluded trees.

    ROOT.rglob('*.md') traverses firmware/research/backups (26 GB,
    extracted modules + clone trees) before the exclusion filter can
    apply; under parallel load that alone exceeded the 120 s
    subprocess timeout. Prune at the top level instead."""
    exclude = {"backups", "research", "firmware"}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        if Path(dirpath) == ROOT:
            dirnames[:] = [d for d in dirnames if d not in exclude]
        if Path(dirpath) == ROOT / "tools":
            # Extracted third-party toolchain trees (tools/nix-kv:
            # nix binary tarball extraction, 2026-12-24) are not
            # project docs; their internal upstream links are not
            # this project's to fix. Narrow prune, tools/ itself
            # stays scanned.
            dirnames[:] = [d for d in dirnames if d != "nix-kv"]
        if Path(dirpath) == ROOT / "artifacts" / \
                "dropbear-pin-2026-12-24-UNVERIFIED":
            # Extracted upstream dropbear source tree (KV route-A
            # acquisition, 2026-12-24) is not project docs; its
            # internal upstream links (DEVELOPING.md ->
            # ./localoptions.h) are not this project's to fix.
            # Narrow prune, artifacts/ itself stays scanned.
            dirnames[:] = [d for d in dirnames if d != "src-tree"]
        if Path(dirpath) == ROOT / "artifacts" / \
                "rootfs-closure-UNVERIFIED":
            # Imported Nix store tree (2026-12-26 closure): .md
            # symlinks resolve in rootfs namespace, not host.
            # Narrow prune, artifacts/ itself stays scanned.
            dirnames[:] = [d for d in dirnames if d != "rootfs"]
        dirnames.sort()
        for name in sorted(filenames):
            if name.endswith(".md"):
                yield Path(dirpath) / name


# ---------------------------------------------------------------- env
def check_env():
    nix = shutil.which("nix")
    if nix:
        rc, out = run([nix, "--version"], timeout=30)
        record("PASS" if rc == 0 else "FAIL", "env:nix-present", out.strip().splitlines()[0] if out.strip() else nix)
        for f in sorted((ROOT / "nixos").rglob("*.nix")):
            inst = shutil.which("nix-instantiate")
            if not inst:
                record("SKIP", f"env:nix-parse:{f.relative_to(ROOT)}", "nix-instantiate absent")
                continue
            rc, out = run([inst, "--parse", str(f)], timeout=60)
            record("PASS" if rc == 0 else "FAIL", f"env:nix-parse:{f.relative_to(ROOT)}",
                   "parse only, not evaluation" if rc == 0 else out.strip()[-300:])
    else:
        record("SKIP", "env:nix", "which nix: not found; flake NOT evaluated (no fabricated eval)")
    qemu = shutil.which("qemu-system-aarch64")
    if qemu:
        rc, out = run([qemu, "--version"], timeout=30)
        record("PASS" if rc == 0 else "FAIL", "env:qemu-system-aarch64-present",
               (out.strip().splitlines()[0] if out.strip() else qemu)
               + "; version probe only, no image booted")
    else:
        record("SKIP", "env:qemu-system-aarch64",
               "which qemu-system-aarch64: not found; generic aarch64 VM test NOT run. "
               "Even if present it could only test generic kernel/initrd/configfs-dummy-UDC "
               "logic, never onyx DT/vendor modules/UDC/ADSP behaviour.")


# ------------------------------------------------------- accept script
def synth_image(path, text_offset=0, gzip=False):
    shim, fd = 112, 0x300000
    kernel = bytearray(shim + fd)
    if gzip:
        kernel[:2] = b"\x1f\x8b"
    struct.pack_into("<QQQ", kernel, 8, text_offset, shim + fd, 0)
    kernel[56:60] = b"ARM\x64"
    kernel[112:116] = b"\xd0\x0d\xfe\xed"  # appended DTB magic (synthetic)
    hdr = bytearray(4096)
    hdr[:8] = b"ANDROID!"
    struct.pack_into("<IIII", hdr, 8, len(kernel), 0, 0, 1584)
    struct.pack_into("<I", hdr, 40, 4)
    path.write_bytes(bytes(hdr) + bytes(kernel))


def check_accept():
    script = ROOT / "scripts/accept-onyx-image.py"
    cases = [("good", {}, "ACCEPT_STATIC_ONLY", 0),
             ("nonzero-text-offset", {"text_offset": 0x80000}, "REJECT", 1),
             ("gzip-payload", {"gzip": True}, "REJECT", 1)]
    with tempfile.TemporaryDirectory(prefix="onyx-accept-") as td:
        for name, kw, want, want_rc in cases:
            img = Path(td) / f"{name}.img"
            synth_image(img, **kw)
            rc, out = run([sys.executable, str(script), str(img)])
            try:
                verdict = json.loads(out)["verdict"]
            except Exception:
                verdict = f"<unparseable: {out[:120]}>"
            record("PASS" if (verdict == want and rc == want_rc) else "FAIL",
                   f"accept:synthetic-{name}", f"verdict={verdict} rc={rc} want={want}/{want_rc}")
        rc, out = run([sys.executable, str(script), str(Path(td) / "missing.img")])
        record("PASS" if rc != 0 and "REJECT" in out else "FAIL",
               "accept:synthetic-missing-file", f"rc={rc}")


# -------------------------------------------------- kmi / fragment
def check_selftest(script_name, label):
    rc, out = run([sys.executable, str(ROOT / "scripts" / script_name), "--self-test"])
    ok = rc == 0 and '"self_test": "PASS"' in out
    m = re.search(r'"passed":\s*(\d+)', out)
    detail = f"rc={rc}" + (f" passed={m.group(1)}" if m else "") + " (synthetic samples only)"
    record("PASS" if ok else "FAIL", label, detail)
    if not ok:
        print(out[-2000:])


# ------------------------------------------- handoff synthetic logic
def handoff_ok(fdt_magic=b"\xd0\x0d\xfe\xed", fdt_size=0x10000,
               reserved=((0x80000000, 0x90000000),),
               initrd=(0x81000000, 0x82000000), publish=("DT",),
               memory_nonzero=True, ramoops=(0x8F000000, 0x8F200000),
               splash=(0x8E000000, 0x8E100000)):
    """Synthetic model of DT_ACPI_PUBLICATION + INITRAMFS handoff rules:
    fail-closed on bad FDT, missing/misaligned/out-of-reserved initrd,
    DT+ACPI dual publish, zero-memory static DTB, ramoops overlap."""
    if fdt_magic != b"\xd0\x0d\xfe\xed":
        return False, "bad FDT magic"
    if publish != ("DT",):
        return False, "DT single-publish only (no ACPI/dual)"
    if not memory_nonzero:
        return False, "static DTB zero memory rejected as runtime DT"
    if initrd is None:
        return False, "missing initrd range: fail-closed"
    lo, hi = initrd
    if hi % 512 or lo % 512:
        return False, "initrd range not 512B aligned"
    if not any(a <= lo and hi <= b for a, b in reserved):
        return False, "initrd outside reserved region"
    if not any(a <= 0x80000000 and 0x80000000 + fdt_size <= b for a, b in reserved):
        return False, "FDT outside reserved region"
    if ramoops and splash and ramoops[0] < splash[1] and splash[0] < ramoops[1]:
        return False, "ramoops overlaps splash/reserved"
    return True, "ok"


def check_handoff():
    cases = [
        ("valid", {}, True),
        ("missing-initrd", {"initrd": None}, False),
        ("misaligned-initrd-end", {"initrd": (0x81000000, 0x82000001)}, False),
        ("initrd-outside-reserved", {"initrd": (0xA1000000, 0xA2000000)}, False),
        ("bad-fdt-magic", {"fdt_magic": b"NOPE"}, False),
        ("dual-publish-dt-acpi", {"publish": ("DT", "ACPI")}, False),
        ("static-dtb-zero-memory", {"memory_nonzero": False}, False),
        ("ramoops-overlap", {"ramoops": (0x8E080000, 0x8E280000)}, False),
    ]
    for name, kw, want in cases:
        ok, why = handoff_ok(**kw)
        record("PASS" if ok == want else "FAIL", f"handoff:synthetic-{name}",
               f"accept={ok} want={want} ({why}); logic model only, not firmware")


# --------------------------------------------- gadget generic logic
def gadget_plan(bound=False, udc=True, functions=("acm", "ncm"), fail=()):
    """Synthetic model of INITRAMFS §2 configfs assembly rules."""
    if bound:
        return ["adopt-existing"]  # switch_root: never rebuild
    steps = ["mount-configfs", "create-gadget", "write-ids-strings"]
    live = []
    for fn in functions:  # ACM first, NCM second: host-facing order
        if fn in fail:
            steps.append(f"degrade-without-{fn}")  # single-channel degrade
        else:
            steps.append(f"link-{fn}")
            live.append(fn)
    if not live:
        return steps + ["fail-visible-no-function"]
    if not udc:
        return steps + ["fail-visible-no-udc"]
    return steps + ["bind-udc-last"]


def check_gadget_logic():
    cases = [
        ("normal-bind-last", {}, lambda s: s[-1] == "bind-udc-last" and s.index("link-acm") < s.index("link-ncm")),
        ("adopt-bound", {"bound": True}, lambda s: s == ["adopt-existing"]),
        ("ncm-fail-acm-survives", {"fail": ("ncm",)}, lambda s: "link-acm" in s and s[-1] == "bind-udc-last"),
        ("no-udc-fail-visible", {"udc": False}, lambda s: s[-1] == "fail-visible-no-udc"),
        ("all-functions-fail", {"fail": ("acm", "ncm")}, lambda s: s[-1] == "fail-visible-no-function"),
    ]
    for name, kw, pred in cases:
        steps = gadget_plan(**kw)
        record("PASS" if pred(steps) else "FAIL", f"gadget-logic:synthetic-{name}",
               ",".join(steps) + " (generic logic only; dummy-UDC VM test needs QEMU/host VM)")


# ------------------------------------------------------- flake static
def strip_nix(text):
    """Remove comments and string literals, preserving newlines/length-ish."""
    out, i, n = [], 0, len(text)
    while i < n:
        if text.startswith("''", i):  # indented string
            j = text.find("''", i + 2)
            j = n if j < 0 else j + 2
            out.append("\n" * text.count("\n", i, j))
            i = j
        elif text[i] == '"':
            j = i + 1
            while j < n and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            out.append(" ")
            i = j + 1
        elif text[i] == "#":
            j = text.find("\n", i)
            i = n if j < 0 else j
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def balanced(text):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in strip_nix(text):
        if ch in "([{":
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
    return not stack


def check_flake():
    nix_files = sorted((ROOT / "nixos").rglob("*.nix"))
    texts = {f: f.read_text() for f in nix_files}
    for f, t in texts.items():
        record("PASS" if balanced(t) else "FAIL",
               f"flake:balance:{f.relative_to(ROOT)}", "text-level only, not nix parse")
        record("PASS" if "UNVERIFIED" in t else "FAIL",
               f"flake:unverified-label:{f.relative_to(ROOT)}")
    # imports / path references exist
    for f, t in texts.items():
        for ref in re.findall(r"(?<![\w./-])(\.{1,2}/[\w./-]+\.nix)", strip_nix(t)):
            target = (f.parent / ref).resolve()
            record("PASS" if target.is_file() else "FAIL",
                   f"flake:ref:{f.relative_to(ROOT)}->{ref}")
    all_text = "\n".join(texts.values())
    flake = (ROOT / "nixos/flake.nix").read_text()
    conf = (ROOT / "nixos/hosts/onyx-minimal/configuration.nix").read_text()
    keys = (ROOT / "nixos/hosts/onyx-minimal/authorized-keys.nix").read_text()
    invariants = [
        ("nixpkgs-pinned-rev", bool(re.search(r"github:NixOS/nixpkgs/[0-9a-f]{40}", flake))),
        ("no-dead-mobile-nixos-input", "mobile-nixos.url" not in flake),
        ("no-system-arg-double-write", not re.search(r'^\s*system\s*=\s*"aarch64', flake, re.M)),
        ("hostplatform-once", all_text.count("nixpkgs.hostPlatform") == 1),
        ("login-fail-closed-assertion", "authorizedKeys != [ ]" in conf and "assertions" in conf),
        ("authorized-keys-empty-in-draft", not re.search(r'^\s*"ssh-', keys, re.M)),
        ("sudo-key-only-closed", "security.sudo.wheelNeedsPassword = false" in conf),
        ("ssh-password-auth-off", "PasswordAuthentication = false" in conf),
        ("ssh-root-login-no", 'PermitRootLogin = "no"' in conf),
        ("generic-kernel-warning", "generic aarch64 kernel" in all_text),
        ("placeholder-rootfs-warning", "placeholder" in conf and "warnings" in conf),
        ("gadget-ncm-acm-service", "functions/ncm.usb0" in all_text and "functions/acm.usb0" in all_text),
        ("gadget-no-rndis-function", "functions/rndis" not in all_text),
        ("gadget-adopt-not-rebuild", "adopting existing bound gadget" in all_text),
        ("stateversion-semantics", "FIRST INSTALL" in conf),
    ]
    for name, ok in invariants:
        record("PASS" if ok else "FAIL", f"flake:invariant-{name}")
    # Embedded gadget shell must at least parse as bash (not a run).
    gadget = (ROOT / "nixos/modules/usb-gadget.nix").read_text()
    m = re.search(r"script = ''\n(.*?)\n    '';", gadget, re.S)
    bash = shutil.which("bash")
    if m and bash:
        p = subprocess.run([bash, "-n"], input=m.group(1), capture_output=True, text=True)
        record("PASS" if p.returncode == 0 else "FAIL", "flake:gadget-shell-syntax",
               "bash -n only, not executed" if p.returncode == 0 else p.stderr.strip()[-300:])
    else:
        record("SKIP", "flake:gadget-shell-syntax", "bash or script block not found")


# --------------------------------------------------------- doc links
def check_doc_links():
    bad, total = [], 0
    for p in iter_md_files():
        for m in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", p.read_text(errors="ignore")):
            u = m.group(1).strip().strip("<>").split()[0]
            if re.match(r"^[a-z][a-z0-9+.-]*://|^mailto:|^#", u):
                continue
            u = urllib.parse.unquote(u.split("#")[0])
            if not u:
                continue
            total += 1
            if not (p.parent / u).exists():
                bad.append(f"{p.relative_to(ROOT)} -> {u}")
    record("PASS" if not bad else "FAIL", "docs:relative-links",
           f"{total} links checked, {len(bad)} broken" + ("; " + "; ".join(bad[:10]) if bad else ""))
    record("PASS" if (ROOT / "RECOVERY_STATUS.md").is_file() else "FAIL",
           "docs:recovery-status-exists")


# --------------------------------------- new checkers (AU integration)
def _run_json_summary(argv, key, timeout=120):
    """Run a checker, return (rc, parsed summary dict or None, raw out).

    Summary is either the whole stdout JSON (battery-guard) or the
    single-line JSON object containing `key` (evidence/l0). A timeout
    is reported as rc=None instead of crashing the whole regression
    (observed under parallel load: one slow subprocess must not lose
    every other result)."""
    try:
        rc, out = run(argv, timeout=timeout)
    except subprocess.TimeoutExpired:
        return None, None, f"timeout after {timeout}s: {' '.join(argv)}"
    try:
        return rc, json.loads(out), out
    except Exception:
        pass
    for line in reversed(out.splitlines()):
        line = line.strip()
        if line.startswith("{") and f'"{key}"' in line:
            try:
                return rc, json.loads(line), out
            except Exception:
                break
    return rc, None, out


def check_new_checkers():
    # Evidence hashes: real EVIDENCE_INDEX citations + SHA256SUMS +
    # synthetic self-test. SKIP-LARGE (10.78 GB firmware package) is
    # surfaced as its own SKIP record, never folded into the PASS.
    rc, s, out = _run_json_summary(
        [sys.executable, str(ROOT / "scripts/check-evidence-hashes.py")],
        "evidence_hash_check")
    ok = rc == 0 and s is not None and s.get("evidence_hash_check") == "PASS" \
        and s.get("FAIL") == 0
    record("PASS" if ok else "FAIL", "evidence-hashes:index-and-sums",
           f"rc={rc} summary={s} (hash-match only; not build/boot/KMI/recovery)")
    if not ok:
        print(out[-2000:])
    if s is not None and s.get("SKIP"):
        record("SKIP", "evidence-hashes:large-file-not-rehashed",
               f"skip={s['SKIP']} file(s) over 256 MiB not rehashed "
               "(firmware package; use --include-large manually); "
               "SKIP-LARGE is not a pass")
    # Battery guard: synthetic state machine only, thresholds are
    # policy placeholders pending G-C2/G-C3 calibration.
    rc, s, out = _run_json_summary(
        [sys.executable, str(ROOT / "scripts/test-battery-guard-synthetic.py")],
        "self_test")
    ok = rc == 0 and s is not None and s.get("self_test") == "PASS"
    record("PASS" if ok else "FAIL", "battery-guard:synthetic",
           f"rc={rc} passed={s.get('passed') if s else '?'}/"
           f"{s.get('total') if s else '?'} "
           "(synthetic logic only; not onyx hardware evidence)")
    if not ok:
        print(out[-2000:])
    # L0 module closure: synthetic self-test always; real offline
    # closure only when its inputs are present (firmware/ is excluded
    # from the research package, so absence is SKIP, not FAIL).
    rc, s, out = _run_json_summary(
        [sys.executable, str(ROOT / "scripts/l0-module-closure.py"),
         "--self-test"], "self_test")
    ok = rc == 0 and s is not None and s.get("self_test") == "PASS"
    record("PASS" if ok else "FAIL", "l0-closure:self-test",
           f"rc={rc} passed={s.get('passed') if s else '?'}/"
           f"{s.get('total') if s else '?'} (synthetic samples only)")
    if not ok:
        print(out[-2000:])
    edges = ROOT / "artifacts/kmi-2026-12-24/depends-edges.tsv"
    manifest = ROOT / "firmware/ko-manifest.tsv"
    if edges.is_file() and manifest.is_file():
        rc, s, out = _run_json_summary(
            [sys.executable, str(ROOT / "scripts/l0-module-closure.py")],
            "verdict")
        ok = rc == 0 and s is not None \
            and s.get("verdict") == "DRAFT_UNVERIFIED" \
            and not s.get("problems") and not s.get("missing_targets") \
            and not s.get("out_incidental") \
            and not s.get("variant_modules")
        record("PASS" if ok else "FAIL", "l0-closure:real-offline-inputs",
               f"rc={rc} verdict={s.get('verdict') if s else '?'} "
               f"modules={s.get('closure_size') if s else '?'} "
               f"watch={s.get('watch_incidental') if s else '?'} "
               f"bytes={s.get('total_bytes') if s else '?'} "
               "(offline sample closure; DRAFT_UNVERIFIED, not probe/KMI proof)")
        if not ok:
            print(out[-2000:])
    else:
        record("SKIP", "l0-closure:real-offline-inputs",
               "depends-edges.tsv or firmware/ko-manifest.tsv absent; "
               "real closure NOT run (self-test above still ran)")


# --------------------------- new checkers batch 2 (BT integration)
def _record_json_selftest(argv, label, note):
    rc, s, out = _run_json_summary(argv, "self_test")
    ok = rc == 0 and s is not None and s.get("self_test") == "PASS" \
        and s.get("passed") == s.get("total")
    record("PASS" if ok else "FAIL", label,
           f"rc={rc} passed={s.get('passed') if s else '?'}/"
           f"{s.get('total') if s else '?'} ({note})")
    if not ok:
        print(out[-2000:])


def _record_text_selftest(argv, label, note, pass_re):
    rc, out = run(argv)
    m = re.search(pass_re, out)
    ok = rc == 0 and m is not None and "[FAIL]" not in out \
        and not re.search(r"^FAIL\b", out, re.M)
    detail = f"rc={rc}" + (f" {m.group(0)}" if m else " no PASS summary found")
    record("PASS" if ok else "FAIL", label, f"{detail} ({note})")
    if not ok:
        print(out[-2000:])


def check_new_checkers_batch2():
    # Touch event synthesis: synthetic MT event model only; slot
    # count / stall timeout are placeholders pending G3.
    _record_json_selftest(
        [sys.executable, str(ROOT / "scripts/test-touch-events-synthetic.py")],
        "touch-events:synthetic",
        "synthetic event logic only; not onyx touch/device evidence")
    # Authorized-keys L1 validator: structural parse only; PASS does
    # not prove a private key exists or login works. Real key
    # injection is a user action; no source file is read here.
    _record_json_selftest(
        [sys.executable, str(ROOT / "scripts/check-authorized-keys.py"),
         "--self-test"],
        "authorized-keys:self-test",
        "synthetic structural tests only; not login/device evidence")
    # Turnip chip-id matcher: self-test only. The real Mesa pin
    # re-run (--fetch-mesa-ref / local pin files) needs network or
    # pin sources and is deliberately NOT run by the regression.
    _record_text_selftest(
        [sys.executable, str(ROOT / "scripts/check-turnip-id.py"),
         "--self-test"],
        "turnip-id:self-test",
        "synthetic table/logic only; real Mesa pin re-run not in regression",
        r"self-test: (\d+)/\1 PASS")
    # THP decoder: synthetic frames only; frame format/thresholds
    # are placeholders pending real-frame calibration.
    _record_text_selftest(
        [sys.executable, str(ROOT / "scripts/thp-decoder-synthetic.py"),
         "--self-test"],
        "thp-decoder:synthetic",
        "synthetic frames only; not device evidence",
        r"(\d+)/\1 PASS")
    # Probe evidence pack: synthetic pack/verify only; hash match
    # proves archived bytes did not drift, not UEFI execution.
    rc, s, out = _run_json_summary(
        [sys.executable, str(ROOT / "scripts/probe-evidence-pack.py"),
         "self-test"], "status")
    ok = rc == 0 and s is not None and s.get("status") == "SELF_TEST" \
        and s.get("passed") == s.get("total")
    record("PASS" if ok else "FAIL", "probe-evidence-pack:self-test",
           f"rc={rc} passed={s.get('passed') if s else '?'}/"
           f"{s.get('total') if s else '?'} "
           "(synthetic pack/verify only; probe NO-GO unchanged)")
    if not ok:
        print(out[-2000:])
    # Stage-1 shell/order invariants: text checks on the draft
    # scripts only, nothing executed on a device.
    rc, out = run([sys.executable,
                   str(ROOT / "scripts/test-stage1-synthetic.py")])
    n_pass = out.count("[PASS]")
    ok = rc == 0 and "stage1 synthetic: PASS" in out and "[FAIL]" not in out
    record("PASS" if ok else "FAIL", "stage1:synthetic",
           f"rc={rc} passed={n_pass} "
           "(draft script text/order checks only; UNVERIFIED, not run on device)")
    if not ok:
        print(out[-2000:])
    # Handoff decision-logic model (separate from the inline
    # handoff:synthetic-* model above): invented descriptors only.
    _record_json_selftest(
        [sys.executable, str(ROOT / "scripts/test-handoff-synthetic.py")],
        "handoff-model:synthetic",
        "synthetic logic model only; not firmware/hardware evidence")
    # Vendor module dependency graph: synthetic ELF .ko only; the
    # real-sample export-count defect is registered separately and
    # real KMI conclusions do not use this script.
    _record_json_selftest(
        [sys.executable, str(ROOT / "scripts/vendor-deps.py"),
         "--self-test"],
        "vendor-deps:self-test",
        "synthetic .ko only; not real vendor-module validation")


# --------------------------- new checkers batch 3 (BY integration)
def check_new_checkers_batch3():
    # Prohibited-item image scan (EFI_VARS_SURFACE H-1 / P-05):
    # self-test output is {"self_test": "N/N", "cases": [...]}, not
    # the PASS/passed/total shape, so it needs its own predicate:
    # rc=0, N==N, and every case ok (a partial pass must FAIL).
    rc, s, out = _run_json_summary(
        [sys.executable, str(ROOT / "scripts/scan-image-prohibited.py"),
         "--self-test"], "self_test")
    m = re.fullmatch(r"(\d+)/(\d+)", s.get("self_test", "")) if s else None
    cases = s.get("cases") if s else None
    ok = rc == 0 and m is not None and m.group(1) == m.group(2) \
        and int(m.group(2)) > 0 and isinstance(cases, list) \
        and len(cases) == int(m.group(2)) \
        and all(c.get("ok") is True for c in cases)
    record("PASS" if ok else "FAIL", "prohibited-scan:self-test",
           f"rc={rc} self_test={s.get('self_test') if s else '?'} "
           "(synthetic markers/UKI/boot-img only; scanner default-reject, "
           "never calls fastboot/adb)")
    if not ok:
        print(out[-2000:])
    # Real candidate artifacts, when present: sec-hob img+fd must
    # scan PASS_STATIC_ONLY with zero FAIL. WARNs are reported in
    # the detail, never folded silently into the PASS. Marker
    # absence in a compressed FD does NOT prove module absence
    # (scan uncompressed .efi/FV for a module verdict; BN negative
    # control on stock DtPlatformDxe.efi is not re-run here as the
    # build tree is excluded from the research package). Absence
    # of the artifacts is SKIP, not FAIL.
    artifacts = [
        ROOT / "artifacts/onyx-fd-sec-hob-UNVERIFIED/"
               "Mu-onyx-sec-hob-UNVERIFIED.img",
        ROOT / "artifacts/onyx-fd-sec-hob-UNVERIFIED/"
               "SILICIUM_UEFI-sec-hob-UNVERIFIED.fd",
    ]
    if all(p.is_file() for p in artifacts):
        rc, s, out = _run_json_summary(
            [sys.executable, str(ROOT / "scripts/scan-image-prohibited.py")]
            + [str(p) for p in artifacts], "verdict")
        ok = rc == 0 and s is not None \
            and s.get("verdict") == "PASS_STATIC_ONLY" \
            and s.get("fail") == 0
        record("PASS" if ok else "FAIL", "prohibited-scan:sec-hob-artifacts",
               f"rc={rc} verdict={s.get('verdict') if s else '?'} "
               f"fail={s.get('fail') if s else '?'} "
               f"warn={s.get('warn') if s else '?'} "
               "(UNVERIFIED artifacts; compressed-FD marker absence is "
               "not module-absence proof, not boot/probe evidence)")
        if not ok:
            print(out[-2000:])
    else:
        record("SKIP", "prohibited-scan:sec-hob-artifacts",
               "sec-hob img/fd absent; real-artifact scan NOT run "
               "(self-test above still ran)")


# --------------------------- new checkers batch 4 (CB integration)
def check_new_checkers_batch4():
    # MDT segment reconciliation (BV contract): synthetic fixtures
    # only. Self-test JSON is {passed,total,verdict}, not the
    # self_test=PASS shape; require rc=0, passed==total>0,
    # verdict=PASS and no [FAIL] case lines (partial pass FAILs).
    rc, s, out = _run_json_summary(
        [sys.executable, str(ROOT / "scripts/check-mdt-segments.py"),
         "--self-test"], "verdict")
    ok = rc == 0 and s is not None and s.get("verdict") == "PASS" \
        and s.get("passed") == s.get("total") \
        and isinstance(s.get("total"), int) and s["total"] > 0 \
        and "[FAIL]" not in out
    record("PASS" if ok else "FAIL", "mdt-segments:self-test",
           f"rc={rc} passed={s.get('passed') if s else '?'}/"
           f"{s.get('total') if s else '?'} "
           "(synthetic ELF fixtures only; segment presence/size "
           "consistency, not PAS authentication/load/device evidence)")
    if not ok:
        print(out[-2000:])
    # Real supply reconciliation needs the W-line vendor/odm
    # manifest plus a finalized --manifest-root mapping; without
    # roots the checker is INCOMPLETE fail-closed by design, so
    # the regression must not auto-run it and must not claim the
    # segment closure satisfied. Absence/unfinalized is SKIP.
    manifest = ROOT / "firmware/vendor-odm-manifest.tsv"
    record("SKIP", "mdt-segments:real-supply",
           ("vendor-odm-manifest.tsv present but --manifest-root "
            "mapping not finalized; real reconciliation NOT run"
            if manifest.is_file() else
            "firmware/vendor-odm-manifest.tsv absent (W line); "
            "real segment reconciliation NOT run")
           + " (self-test above still ran; closure not claimed)")
    # THP frame replay container (BR/BW): synthetic container
    # only. Self-test JSON is {"self_test": "N/N"} like the
    # prohibited scanner; require rc=0, N==N>0 and no FAIL lines.
    # Real frame format (64 B header/column-major) is still a
    # third-party clue; PASS proves container logic, not that
    # onyx THP frames fit it or that touch works.
    rc, s, out = _run_json_summary(
        [sys.executable, str(ROOT / "scripts/thp-frame-replay.py"),
         "--self-test"], "self_test")
    m = re.fullmatch(r"(\d+)/(\d+)", s.get("self_test", "")) if s else None
    ok = rc == 0 and m is not None and m.group(1) == m.group(2) \
        and int(m.group(2)) > 0 \
        and not re.search(r"^FAIL\b", out, re.M)
    record("PASS" if ok else "FAIL", "thp-frame-replay:self-test",
           f"rc={rc} self_test={s.get('self_test') if s else '?'} "
           "(synthetic .othp container only; not real-frame/device "
           "evidence, L0 touch OUT and G3 gate unchanged)")
    if not ok:
        print(out[-2000:])


# --------------------------- new checkers batch 5 (DF integration)
def check_new_checkers_batch5():
    # Super hashtree checker (CJ design / CQ implementation): only
    # --self-test enters the regression (CJ section 4). Self-test
    # JSON is {"self_test": "N/N", "cases": [...],
    # "verdict": "PASS_STATIC_ONLY"}; require rc=0, N==N>0, every
    # case ok and verdict PASS_STATIC_ONLY (partial pass FAILs).
    # Synthetic sparse super/LP/vbmeta fixtures only: PASS proves
    # hashtree arithmetic/rebuild logic, not that the real six
    # super partitions verify, not FEC (hash-only by design),
    # not signature/ARB/U1, and does not close G-D5.
    rc, s, out = _run_json_summary(
        [sys.executable, str(ROOT / "scripts/check-hashtree-super.py"),
         "--self-test"], "self_test")
    m = re.fullmatch(r"(\d+)/(\d+)", s.get("self_test", "")) if s else None
    cases = s.get("cases") if s else None
    ok = rc == 0 and m is not None and m.group(1) == m.group(2) \
        and int(m.group(2)) > 0 and isinstance(cases, list) \
        and len(cases) == int(m.group(2)) \
        and all(c.get("ok") is True for c in cases) \
        and s.get("verdict") == "PASS_STATIC_ONLY"
    record("PASS" if ok else "FAIL", "hashtree-super:self-test",
           f"rc={rc} self_test={s.get('self_test') if s else '?'} "
           "(synthetic fixtures only; real six-partition recomputation "
           "NOT run, FEC/signature unverified, G-D5 not closed)")
    if not ok:
        print(out[-2000:])
    # Real six partitions: EC executed them once host-side
    # (six + two regression partitions all PASS,
    # PASS_STATIC_ONLY, sample-internal hashtree 8/8, G-D5
    # hashtree part closed; see
    # docs/recovery/HASHTREE_EXEC_RESULT_2026-12-24.md). The
    # regression still does not re-run the multi-GB streaming
    # recomputation, so this record stays SKIP -- SKIP here
    # means "not re-run by regression", not "never executed".
    # FEC remains unverified (fec_verified=false).
    record("SKIP", "hashtree-super:real-six-partitions",
           "real six-partition recomputation not re-run by "
           "regression (EC one-off execution PASS_STATIC_ONLY, "
           "sample-internal 8/8 registered; FEC unverified) "
           "(self-test above still ran)")


# --------------------------- media scan (DK integration)
def check_media_scan():
    # Probe-media manifest/scan/diff (CU checklist / DD script,
    # P-05M sub-gate): only the synthetic self-test enters the
    # regression. Output is text lines "PASS <name>" plus a final
    # "self-test: N/N PASS" summary; require rc=0, summary N==N>0,
    # exactly N PASS lines and zero FAIL lines (partial pass or a
    # summary/line-count mismatch FAILs). Name/path rules only:
    # PASS proves manifest/scan/diff logic on synthetic media, not
    # content safety (renamed payloads are not sniffed, archives
    # are refused unopened), not M-X6/M-P1/M-P2/M-P5 operator
    # gates, and grants no probe authorization (NO-GO unchanged).
    # Real media manifests are probe-day host-log evidence and are
    # deliberately NOT scanned by the regression.
    rc, out = run([sys.executable, str(ROOT / "scripts/scan-probe-media.py"),
                   "self-test"])
    m = re.search(r"^self-test: (\d+)/(\d+) PASS$", out, re.M)
    n_pass = len(re.findall(r"^PASS ", out, re.M))
    n_fail = len(re.findall(r"^FAIL ", out, re.M))
    ok = rc == 0 and m is not None and m.group(1) == m.group(2) \
        and int(m.group(2)) > 0 and n_pass == int(m.group(2)) \
        and n_fail == 0
    record("PASS" if ok else "FAIL", "media-scan:self-test",
           f"rc={rc} self_test={m.group(0) if m else '?'} "
           f"pass_lines={n_pass} fail_lines={n_fail} "
           "(synthetic media only; name/path rules, not content "
           "sniffing or probe authorization, P-05M/NO-GO unchanged)")
    if not ok:
        print(out[-2000:])


# --------------------------- FAT SFN scan (MK integration)
# Pure predicate, factored out so negative examples can prove it
# can truly FAIL (partial pass / summary forgery / gutted cases).
_FAT_SFN_ANCHORS = (
    "clean ESP passes",
    "standard Windows combo fails",
    "concealed SFN leaf fails SFN-1+SFN-3",
    "SFN-only leaves fail",
    "corrupt LFN checksum falls back to SFN, still fails",
    "MICROS~1-only path does not trigger (warn)",
    "off-path concealed SFN fails SFN-3",
    "duplicate policy entries fail SFN-4",
    "exFAT incomplete",
    "cluster loop incomplete",
)


def _fat_sfn_selftest_ok(rc, out):
    m = re.search(r"^self-test: (\d+)/(\d+) PASS$", out, re.M)
    if rc != 0 or m is None or m.group(1) != m.group(2) \
            or int(m.group(2)) < 20:
        return False, m
    n_pass = len(re.findall(r"^PASS  self-test:", out, re.M))
    n_fail = len(re.findall(r"^FAIL  self-test:", out, re.M))
    anchors_ok = all(
        f"PASS  self-test: {a}" in out for a in _FAT_SFN_ANCHORS)
    return n_pass == int(m.group(2)) and n_fail == 0 \
        and anchors_ok, m


def check_fat_sfn_scan():
    # Raw FAT SFN hard-rule scanner (LC semantics / MA script):
    # only the synthetic --self-test enters the regression
    # (in-memory FAT16/FAT32 fixtures; ~2.5 s standalone).
    # Require rc=0, summary N==N>=20, exactly N PASS lines,
    # zero FAIL lines and the critical case anchors (concealed
    # SFN, SFN-only, LFN-corruption fallback, ~N non-trigger,
    # INCOMPLETE forms) so a gutted self-test FAILs here.
    # PASS proves directory-entry parsing + SFN-1..4 logic on
    # synthetic images under EnhancedFatDxe semantics only --
    # not closed vendor SFS behaviour, not that any real
    # internal/ESP volume is clean, and grants no probe
    # authorization (P-05M/NO-GO unchanged). Real image scans
    # are probe-day host-log evidence, deliberately NOT
    # auto-run here (no registered real FAT image exists).
    rc, out = run([sys.executable, str(ROOT / "scripts/scan-fat-sfn.py"),
                   "--self-test"])
    ok, m = _fat_sfn_selftest_ok(rc, out)
    record("PASS" if ok else "FAIL", "fat-sfn-scan:self-test",
           f"rc={rc} self_test={m.group(0) if m else '?'} "
           "(synthetic FAT16/32 images only; EnhancedFatDxe "
           "semantics, not vendor SFS/device evidence, "
           "P-05M/NO-GO unchanged)")
    if not ok:
        print(out[-2000:])
    record("SKIP", "fat-sfn-scan:real-image",
           "no registered real FAT/ESP image to scan; real "
           "scan is probe-day host-log evidence, internal UFS "
           "FAT volumes not host-checkable "
           "(self-test above still ran)")


# --------------------------- calibration fit (DJ integration)
def check_calibration_fit():
    # Touch calibration fitting (BZ design / CC implementation):
    # only --self-test enters the regression. Self-test JSON is
    # {"self_test": "PASS", "passed": N, "total": N,
    # "evidence_grade": "synthetic_only", "cases": [...]};
    # require rc=0, passed==total>0, every case ok and the
    # synthetic_only grade (partial pass or a grade upgrade
    # FAILs). Synthetic frames/targets only: PASS proves
    # fitting/gate logic (M1 recovery, axis-flip and outlier
    # rejection, M3 NOT_LANDABLE_YET), not real THP frame
    # format, panel/touch identity, calibration accuracy on
    # device, or G3; L0 touch OUT and probe NO-GO unchanged.
    # Bootstrap-heavy: ~14 s CPU standalone, ~69 s wall observed
    # under parallel load (2026-12-24), so allow 300 s before
    # recording FAIL instead of the 120 s default.
    rc, s, out = _run_json_summary(
        [sys.executable, str(ROOT / "scripts/calibration-fit.py"),
         "--self-test"], "self_test", timeout=300)
    cases = s.get("cases") if s else None
    ok = rc == 0 and s is not None and s.get("self_test") == "PASS" \
        and s.get("passed") == s.get("total") \
        and isinstance(s.get("total"), int) and s["total"] > 0 \
        and s.get("evidence_grade") == "synthetic_only" \
        and isinstance(cases, list) \
        and len(cases) == s["total"] \
        and all(c.get("ok") is True for c in cases)
    record("PASS" if ok else "FAIL", "calibration-fit:self-test",
           f"rc={rc} passed={s.get('passed') if s else '?'}/"
           f"{s.get('total') if s else '?'} "
           "(synthetic frames/targets only; not real-frame, "
           "touch or G3 evidence, L0 touch OUT/NO-GO unchanged)")
    if not ok:
        print(out[-2000:])
    # Real fitting needs recorded .othp frames plus target
    # annotations bound to panel/identity (synthetic/truncated
    # recordings are rejected by the tool itself); no such
    # recording exists yet, so the regression must not auto-run
    # a fit and must not claim calibration parameters. SKIP.
    record("SKIP", "calibration-fit:real-frames",
           "no recorded real .othp calibration session; real fit "
           "NOT run, no parameters proposed/landed "
           "(self-test above still ran)")


# --------------------------- OTA payload parser (DR integration)
def check_ota_payload():
    # OTA payload write-set parser (DC design / DI implementation):
    # only --self-test enters the regression (DC section 7). Output
    # is text lines "PASS <name>" plus a final
    # "self-test: N/N PASS" summary; require rc=0, summary N==N>0,
    # exactly N PASS lines and zero FAIL lines (partial pass or a
    # summary/line-count mismatch FAILs). Synthetic payload/zip
    # fixtures only: PASS proves manifest decoding, sample
    # qualification, W1-W4 classification and reference-diff
    # logic, not the onyx OTA write set, firmware-partition OTA
    # behaviour, signature validity (never verified by design)
    # or runtime isolation; L-006/PL-04 stay unclosed.
    rc, out = run([sys.executable,
                   str(ROOT / "scripts/parse-ota-payload.py"),
                   "--self-test"])
    m = re.search(r"^self-test: (\d+)/(\d+) PASS$", out, re.M)
    n_pass = len(re.findall(r"^PASS ", out, re.M))
    n_fail = len(re.findall(r"^FAIL ", out, re.M))
    ok = rc == 0 and m is not None and m.group(1) == m.group(2) \
        and int(m.group(2)) > 0 and n_pass == int(m.group(2)) \
        and n_fail == 0
    record("PASS" if ok else "FAIL", "ota-payload:self-test",
           f"rc={rc} self_test={m.group(0) if m else '?'} "
           f"pass_lines={n_pass} fail_lines={n_fail} "
           "(synthetic fixtures only; no OTA sample parsed, "
           "signature unverified, L-006/PL-04 unclosed)")
    if not ok:
        print(out[-2000:])
    # Reference lists for the DC section 4 diffs, derived host-side
    # from the same-version official sample (see
    # docs/recovery/ota-reference/README.md for provenance and
    # reading rules: fastboot stems are NOT partition names).
    # They ship in the research package, so absence/drift is FAIL,
    # not SKIP. Checks: exact counts, sorted unique bare names,
    # super subset of vbmeta, super disjoint from fastboot stems
    # (logical partitions live inside super.img), the seven-name
    # negative control absent from vbmeta/super lists and the
    # linux trio absent everywhere.
    ref_dir = ROOT / "docs/recovery/ota-reference"
    expected = {
        "fastboot-image-stems-os3.0.303.0-wolcnxm.txt": 98,
        "vbmeta-chain-os3.0.303.0-wolcnxm.txt": 15,
        "super-logical-os3.0.303.0-wolcnxm.txt": 8,
    }
    lists, problems = {}, []
    for fname, want in expected.items():
        path = ref_dir / fname
        if not path.is_file():
            problems.append(f"{fname} missing")
            continue
        names = path.read_text(encoding="utf-8").splitlines()
        lists[fname] = names
        if len(names) != want:
            problems.append(f"{fname} count {len(names)} != {want}")
        if names != sorted(set(names)):
            problems.append(f"{fname} not sorted-unique")
        if any(not n or n != n.strip() or n.startswith("#")
               or any(c.isspace() for c in n) for n in names):
            problems.append(f"{fname} has blank/comment/space name")
    if len(lists) == 3:
        fastboot = set(lists["fastboot-image-stems-os3.0.303.0-wolcnxm.txt"])
        vbmeta = set(lists["vbmeta-chain-os3.0.303.0-wolcnxm.txt"])
        super_logical = set(lists["super-logical-os3.0.303.0-wolcnxm.txt"])
        negative = {"linux", "linux-boot", "esp", "userdata",
                    "persist", "metadata", "misc"}
        if not super_logical <= vbmeta:
            problems.append("super not subset of vbmeta")
        if super_logical & fastboot:
            problems.append("super intersects fastboot stems")
        if vbmeta & fastboot != {"boot", "countrycode", "dtbo",
                                  "init_boot", "pvmfw", "recovery",
                                  "vendor_boot"}:
            problems.append("vbmeta/fastboot intersection drift")
        if negative & (vbmeta | super_logical):
            problems.append("negative-control name in vbmeta/super")
        if {"linux", "linux-boot", "esp"} & fastboot:
            problems.append("linux name in fastboot stems")
    record("PASS" if not problems else "FAIL",
           "ota-payload:reference-lists",
           ("fastboot-stems=98 vbmeta=15 super=8 sorted-unique, "
            "intersection/negative-control rules ok "
            "(names only; stems are not partition names, "
            "sample-bound, U1 unproven)"
            if not problems else "; ".join(problems)))
    # Real sample parsing needs an official China ota_full package
    # (tier A range segment or tier B full download, DC section 1);
    # none has been downloaded, and samples never enter the
    # research package/regression. Always SKIP here; execution
    # invocation with the three --reference lists is recorded in
    # docs/recovery/ota-reference/README.md.
    record("SKIP", "ota-payload:real-sample",
           "no official OTA full-package sample downloaded/parsed; "
           "onyx write set and firmware-partition OTA behaviour "
           "unknown, L-006/PL-04 unclosed "
           "(self-test and reference lists above still ran)")


# --------------------------- staging materializer (ED integration)
def check_materializer():
    # Staging-login materializer (DL design / DS template / DW
    # implementation): only --self-test and --check-only enter
    # the regression (DL section 3.3); real staging assembly
    # needs a destination tree and stays out. Self-test output
    # is text lines "PASS <name>" plus a final
    # "self-test: N/N PASS" summary; require rc=0, summary
    # N==N>0, exactly N PASS lines and zero FAIL lines
    # (partial pass or summary/line mismatch FAILs). Synthetic
    # templates only: PASS proves mode-exact creation,
    # fail-closed manifest/source/destination checks and
    # rollback logic, not dropbear login usability, real-key
    # injection (user action) or probe readiness.
    rc, out = run([sys.executable,
                   str(ROOT / "scripts/materialize-staging-login.py"),
                   "--self-test"])
    m = re.search(r"^self-test: (\d+)/(\d+) PASS$", out, re.M)
    n_pass = len(re.findall(r"^PASS ", out, re.M))
    n_fail = len(re.findall(r"^FAIL ", out, re.M))
    ok = rc == 0 and m is not None and m.group(1) == m.group(2) \
        and int(m.group(2)) > 0 and n_pass == int(m.group(2)) \
        and n_fail == 0
    record("PASS" if ok else "FAIL", "materializer:self-test",
           f"rc={rc} self_test={m.group(0) if m else '?'} "
           f"pass_lines={n_pass} fail_lines={n_fail} "
           "(synthetic templates only; not dropbear login, "
           "real key or probe evidence, NO-GO unchanged)")
    if not ok:
        print(out[-2000:])
    # --check-only against the in-tree T1 template
    # (nixos/stage1/staging-login/): zero writes, JSON verdict
    # CHECK_PASS. Require rc=0, the exact six contract entries
    # with contract modes, file hashes present and a manifest
    # hash; template/MANIFEST drift or a red-list entry
    # (authorized_keys/shadow) FAILs here, not silently.
    rc, out = run([sys.executable,
                   str(ROOT / "scripts/materialize-staging-login.py"),
                   "--check-only"])
    try:
        s = json.loads(out)
    except Exception:
        s = None
    entries = s.get("entries") if isinstance(s, dict) else None
    want = [("etc", "dir", "0755"), ("etc/onyx", "dir", "0755"),
            ("etc/passwd", "file", "0644"),
            ("etc/shells", "file", "0644"),
            ("etc/group", "file", "0644"),
            ("root", "dir", "0700")]
    got = [(e.get("path"), e.get("type"), e.get("mode"))
           for e in entries] if isinstance(entries, list) else None
    ok = rc == 0 and isinstance(s, dict) \
        and s.get("verdict") == "CHECK_PASS" and got == want \
        and all(e.get("action") == "checked" for e in entries) \
        and all(re.fullmatch(r"[0-9a-f]{64}", e.get("sha256") or "")
                for e in entries if e.get("type") == "file") \
        and all(e.get("sha256") is None
                for e in entries if e.get("type") == "dir") \
        and re.fullmatch(r"[0-9a-f]{64}",
                         s.get("manifest_sha256") or "") is not None
    record("PASS" if ok else "FAIL", "materializer:check-only",
           f"rc={rc} verdict={s.get('verdict') if isinstance(s, dict) else '?'} "
           f"entries={len(entries) if isinstance(entries, list) else '?'} "
           f"manifest_sha256={(s.get('manifest_sha256') or '?')[:8] if isinstance(s, dict) else '?'}... "
           "(in-tree T1 template self-consistency, zero writes; "
           "no key/shadow/bin-sh, not login or probe evidence)")
    if not ok:
        print(out[-2000:])


# --------------------------- reserved dtbo criteria (EG integration)
def check_reserved_dtbo():
    # dtbo reserved-memory scan + CY criteria (BF base table /
    # CY dtbo supplement): only --self-test enters the regression.
    # Output is text lines "PASS <name>" plus a final
    # "self-test: N/N PASS" summary; require rc=0, summary N==N>0,
    # exactly N PASS lines and zero FAIL lines (partial pass or a
    # summary/line-count mismatch FAILs). Synthetic 142-fragment
    # dtbo fixture only: PASS proves fragment-target resolution,
    # reserved-node extraction and the section 6 criteria logic
    # (fragment@31 qseecom 200 MiB, @34 oem_vm 56 MiB + shm,
    # @111 splash, @110 rdump-is-soc, no ramoops, layout chain)
    # including mutation rejection, not that the real sample
    # still matches, not runtime FDT/overlay-merge behaviour,
    # and not probe readiness (NO-GO unchanged).
    rc, out = run([sys.executable,
                   str(ROOT / "scripts/parse-dtbo-reserved.py"),
                   "--self-test"])
    m = re.search(r"^self-test: (\d+)/(\d+) PASS$", out, re.M)
    n_pass = len(re.findall(r"^PASS ", out, re.M))
    n_fail = len(re.findall(r"^FAIL ", out, re.M))
    ok = rc == 0 and m is not None and m.group(1) == m.group(2) \
        and int(m.group(2)) > 0 and n_pass == int(m.group(2)) \
        and n_fail == 0
    record("PASS" if ok else "FAIL", "reserved-dtbo:self-test",
           f"rc={rc} self_test={m.group(0) if m else '?'} "
           f"pass_lines={n_pass} fail_lines={n_fail} "
           "(synthetic dtbo fixture only; criteria logic, not "
           "real-sample/runtime-FDT/device evidence, NO-GO unchanged)")
    if not ok:
        print(out[-2000:])
    # Real criteria check needs the proprietary dtbo.img from the
    # verified official package (identity-bound: 18,874,368 B,
    # SHA256 d46764e4...); it is excluded from the research
    # package, so the regression must not auto-run it and must
    # not claim the CY layout re-verified. Always SKIP here; the
    # execution invocation is recorded in CI_STATIC_CHECKS.
    record("SKIP", "reserved-dtbo:real-sample-criteria",
           "proprietary dtbo.img not in research package; "
           "--check-criteria NOT run, CY layout not re-verified "
           "here (self-test above still ran)")


# --------------------------- thermal dtbo + guard thresholds (EH)
def check_thermal_dtbo():
    # dtbo thermal-zone parser (AP base inventory / CV dtbo
    # supplement): only --self-test enters the regression.
    # Output is text lines "PASS <name>" plus a final
    # "self-test: N/N PASS" summary; require rc=0, summary
    # N==N>0, exactly N PASS lines and zero FAIL lines
    # (partial pass or summary/line mismatch FAILs). Synthetic
    # FDT/dtbo/vendor_boot fixtures only: PASS proves fixup /
    # local-phandle resolution and zone/trip/cooling extraction
    # logic, not that any zone is readable on onyx, not
    # batt_therm calibration, not cooling effectiveness; the
    # 125 C board-NTC trips stay placeholders with no cooling
    # action under pure Linux (THERMAL_DTBO section 2).
    rc, out = run([sys.executable,
                   str(ROOT / "scripts/parse-dtbo-thermal.py"),
                   "--self-test"])
    m = re.search(r"^self-test: (\d+)/(\d+) PASS$", out, re.M)
    n_pass = len(re.findall(r"^PASS ", out, re.M))
    n_fail = len(re.findall(r"^FAIL ", out, re.M))
    ok = rc == 0 and m is not None and m.group(1) == m.group(2) \
        and int(m.group(2)) > 0 and n_pass == int(m.group(2)) \
        and n_fail == 0
    record("PASS" if ok else "FAIL", "thermal-dtbo:self-test",
           f"rc={rc} self_test={m.group(0) if m else '?'} "
           f"pass_lines={n_pass} fail_lines={n_fail} "
           "(synthetic fixtures only; not zone readability, "
           "batt_therm calibration or cooling evidence)")
    if not ok:
        print(out[-2000:])
    # Real-sample parsing needs the proprietary dtbo.img /
    # vendor_boot.img from the official package; firmware/ is
    # excluded from the research package and the regression
    # must not depend on it. CV's offline run (23 new zones,
    # 12 board NTC at 125 C placeholder) is the registered
    # result; re-running it is a manual host-side step.
    record("SKIP", "thermal-dtbo:real-sample",
           "proprietary dtbo/vendor_boot sample not parsed by "
           "regression (firmware/ excluded); CV offline result "
           "stands, U1 equivalence unproven "
           "(self-test above still ran)")
    # Battery-guard threshold registry (EH): the registry doc
    # and the synthetic model must agree on anchors vs policy
    # placeholders, so a threshold edited in one place only
    # FAILs here. Checks script constants/defaults against
    # the registered values and the doc's anchor/placeholder/
    # do-not-mix classification markers. Agreement proves
    # registration consistency only, not calibration: 45/50 C
    # and 3450/3600 mV stay placeholders pending G-C2/G-C3,
    # 3350 mV / JEITA 48/55 C are factory anchors, and the
    # 125 C charger_therm trip must never become a battery
    # threshold.
    script = (ROOT / "scripts/test-battery-guard-synthetic.py") \
        .read_text(encoding="utf-8")
    doc_path = ROOT / "docs/hardware/BATTERY_GUARD_THRESHOLDS_2026-12-24.md"
    doc = doc_path.read_text(encoding="utf-8") if doc_path.is_file() else ""
    problems = []
    for token in ("FACTORY_SHUTDOWN_MV = 3350", "JEITA_STOP_C = 55.0",
                  "CHARGER_THERM_TRIP_C = 125.0",
                  "DESIGN_CAPACITY_MAH = 7550",
                  "warn_mv=3600, shutdown_mv=3450, warn_capacity=15",
                  "temp_warn_c=45.0, temp_shutdown_c=50.0"):
        if token not in script:
            problems.append(f"script token missing: {token}")
    for token in ("3350 mV", "3450 mV", "3600 mV", "45 °C", "50 °C",
                  "48 °C", "55 °C", "125 °C", "1860", "1865",
                  "策略占位", "原厂锚点", "禁止混用", "禁止标定",
                  "G-C2", "G-C3"):
        if token not in doc:
            problems.append(f"registry token missing: {token}")
    record("PASS" if not problems else "FAIL",
           "battery-guard:threshold-registry",
           ("anchors 3350mV/JEITA48-55C, placeholders "
            "45/50C+3450/3600mV, 125C do-not-mix registered "
            "and script/doc agree (registration only; "
            "G-C2/G-C3 calibration pending, NO-GO unchanged)"
            if not problems else "; ".join(problems)))


# --------------------------- new checkers batch 6 (KT integration)
# Pure predicates, factored out so negative examples can prove each
# one can truly FAIL (partial pass / grade upgrade / new warn code).
def _backup_drill_ok(rc, s):
    results = s.get("results") if isinstance(s, dict) else None
    return rc == 0 and isinstance(s, dict) \
        and s.get("drill") == "PASS_SYNTHETIC_ONLY" \
        and s.get("real_probe_gate") == "NO_GO" \
        and s.get("passed") == s.get("total") \
        and isinstance(s.get("total"), int) and s["total"] > 0 \
        and isinstance(results, list) and len(results) == s["total"] \
        and all(r.get("pass") is True for r in results)


# Placeholder WARN codes expected in the mainline DTS drafts until
# M0 FDT values land (KK audit / KR fix: 9 WARN). A WARN with any
# other code FAILs; count drift inside these codes is reported in
# the detail, not folded silently into the PASS.
_DTS_KNOWN_WARN_CODES = {"undefined-reference",
                         "duplicate-unit-address",
                         "unit-vs-reg", "stdout-alias"}


def _dts_audit_ok(rc, s):
    if rc != 0 or not isinstance(s, dict):
        return False
    summary, findings, files = s.get("summary"), s.get("findings"), \
        s.get("files")
    if not isinstance(summary, dict) or not isinstance(findings, list) \
            or not isinstance(files, list) or len(files) != 3:
        return False
    warn_codes = {f.get("code") for f in findings
                  if f.get("level") == "WARN"}
    return summary.get("errors") == 0 \
        and summary.get("warnings") == sum(
            1 for f in findings if f.get("level") == "WARN") \
        and warn_codes <= _DTS_KNOWN_WARN_CODES \
        and not any(f.get("level") == "ERROR" for f in findings)


def _text_nn_ok(rc, out, summary_re):
    """Text self-test: summary N/N, exactly N PASS lines, 0 FAIL."""
    m = re.search(summary_re, out, re.M)
    if rc != 0 or m is None or m.group(1) != m.group(2) \
            or int(m.group(2)) == 0:
        return False, m
    n_pass = len(re.findall(r"^PASS ", out, re.M))
    n_fail = len(re.findall(r"^FAIL ", out, re.M))
    return n_pass == int(m.group(2)) and n_fail == 0, m


def check_new_checkers_batch6():
    # Star-backup synthetic drill (KM): synthetic set only, in a
    # temp dir. Require the grade caps verbatim -- drill
    # PASS_SYNTHETIC_ONLY and real_probe_gate NO_GO -- so a future
    # edit upgrading the synthetic verdict FAILs here. PASS proves
    # checklist/hash/offsite-copy/placement decision logic
    # (including its own missing-item/tamper/wrong-key negatives),
    # not that any real backup exists or is restorable; star
    # gate, offsite snapshot and probe NO-GO unchanged.
    rc, out = run([sys.executable, str(
        ROOT / "scripts/test-backup-collection-synthetic.py"), "--json"])
    try:
        s = json.loads(out)
    except Exception:
        s = None
    ok = _backup_drill_ok(rc, s)
    record("PASS" if ok else "FAIL", "backup-collection:synthetic",
           f"rc={rc} passed={s.get('passed') if isinstance(s, dict) else '?'}/"
           f"{s.get('total') if isinstance(s, dict) else '?'} "
           f"drill={s.get('drill') if isinstance(s, dict) else '?'} "
           f"real_probe_gate={s.get('real_probe_gate') if isinstance(s, dict) else '?'} "
           "(synthetic set only; no real collection/offsite, "
           "star gate unmet, probe NO-GO unchanged)")
    if not ok:
        print(out[-2000:])
    # Mainline DTS draft audit (KK checker / KR fixes): self-test
    # first (synthetic good/bad drafts; bad codes must be caught),
    # then the three in-tree drafts. The checker is NOT dtc and
    # validates no bindings/drivers/registers/bootability; WARNs
    # are placeholder debt reported in the detail. Drafts ship in
    # the research package, so absence/drift is FAIL, not SKIP.
    rc, out = run([sys.executable, str(
        ROOT / "scripts/check-mainline-dts-draft.py"), "--self-test"])
    ok = rc == 0 and out.strip().endswith("-> PASS") \
        and "good_errors=0" in out and "FAIL" not in out
    record("PASS" if ok else "FAIL", "mainline-dts-draft:self-test",
           f"rc={rc} {out.strip()[-120:]} "
           "(synthetic drafts only; not dtc/binding validation)")
    if not ok:
        print(out[-2000:])
    rc, out = run([sys.executable, str(
        ROOT / "scripts/check-mainline-dts-draft.py"), "--json"])
    try:
        s = json.loads(out)
    except Exception:
        s = None
    ok = _dts_audit_ok(rc, s)
    summ = s.get("summary") if isinstance(s, dict) else None
    record("PASS" if ok else "FAIL", "mainline-dts-draft:drafts-audit",
           f"rc={rc} errors={summ.get('errors') if summ else '?'} "
           f"warnings={summ.get('warnings') if summ else '?'} "
           f"info={summ.get('info') if summ else '?'} "
           "(placeholder WARN codes only; uncompiled, no dtc, "
           "not driver/boot evidence)")
    if not ok:
        print(out[-2000:])
    # RTP waveform mapping (KD): self-test always (synthetic
    # manifest/intersection). The real run reads only metadata
    # TSVs under firmware/ (excluded from the research package)
    # and asserts its own 168-token regression anchors; run it
    # when both inputs are present, SKIP otherwise. A name match
    # is a RENAMED-CANDIDATE, never proven supply: who prepends
    # the numeric prefix at runtime is unproven, R-070 unclosed.
    rc, out = run([sys.executable, str(
        ROOT / "scripts/map-rtp-waveforms.py"), "--self-test"])
    ok = rc == 0 and "self-test PASS" in out and "FAIL" not in out
    record("PASS" if ok else "FAIL", "rtp-mapping:self-test",
           f"rc={rc} {out.strip()[-100:]} "
           "(synthetic tiers only; candidate != proven supply)")
    if not ok:
        print(out[-2000:])
    rtp_inputs = [ROOT / "firmware/firmware-intersection.tsv",
                  ROOT / "firmware/vendor-odm-manifest.tsv"]
    if all(p.is_file() for p in rtp_inputs):
        rc, out = run([sys.executable, str(
            ROOT / "scripts/map-rtp-waveforms.py")])
        ok = rc == 0 and "demand haptic RTP tokens: 168" in out \
            and "RENAMED-CANDIDATE: 53" in out
        tiers = re.search(r"^tiers: .*$", out, re.M)
        record("PASS" if ok else "FAIL", "rtp-mapping:real-metadata",
               f"rc={rc} {tiers.group(0) if tiers else '?'} "
               "(metadata TSVs only, no firmware content read; "
               "anchors asserted by the script, runtime prefix "
               "mechanism unproven, R-070 unclosed)")
        if not ok:
            print(out[-2000:])
    else:
        record("SKIP", "rtp-mapping:real-metadata",
               "firmware/ intersection/manifest TSVs absent "
               "(excluded from research package); real mapping "
               "NOT run (self-test above still ran)")
    # SiPolicy callback draft review (KG): static baseline checks
    # plus host-mock synthetic compile of original/patched bodies
    # and mutation negatives. Needs the Mu-Silicium build tree
    # under research/ (excluded from the research package) and a
    # host compiler; absence is SKIP, never PASS. The draft stays
    # unapplied/unbuilt: PASS is not an EDK2 build, not device
    # evidence, and P-05M media discipline / probe NO-GO stand.
    sipolicy_inputs = [
        ROOT / "research/Mu-Silicium-build/Silicon/Silicium/"
               "SiliciumPkg/Library/SecureBootHandlerLib/"
               "SecureBootHandler.c",
        ROOT / "patches-draft/sipolicy-callback.md",
    ]
    if all(p.is_file() for p in sipolicy_inputs) \
            and shutil.which(os.environ.get("CC", "gcc")):
        rc, out = run([sys.executable, str(
            ROOT / "scripts/check-sipolicy-callback-draft.py"),
            "--self-test"], timeout=300)
        ok, m = _text_nn_ok(
            rc, out,
            r"^PASS_STATIC_SYNTHETIC_ONLY (\d+)/(\d+) ")
        record("PASS" if ok else "FAIL", "sipolicy-callback:self-test",
               f"rc={rc} {m.group(0).strip() if m else '?'} "
               "(baseline text + host-mock synthetic + mutations; "
               "draft unapplied/unbuilt, not EDK2/device evidence)")
        if not ok:
            print(out[-2000:])
    else:
        record("SKIP", "sipolicy-callback:self-test",
               "research/ Mu-Silicium tree, draft or host compiler "
               "absent; SiPolicy draft check NOT run "
               "(P-05M/NO-GO unchanged)")
    # Dropbear route-A pin manifest validator (KF): self-test
    # (synthetic good/mutation manifests) plus, since MO/ND,
    # the real pinned manifest when present (artifacts/ is
    # excluded from the research package; absence is SKIP).
    # The validator itself never claims SMOKE_PASS_T5 (that
    # adjudication is ND's, by EK criteria); identity/runtime
    # assertion is not device validation.
    rc, out = run([sys.executable, str(
        ROOT / "scripts/check-dropbear-pin-manifest.py"), "--self-test"])
    ok, m = _text_nn_ok(rc, out, r"^(\d+)/(\d+) self-test cases passed$")
    record("PASS" if ok else "FAIL", "dropbear-pin:self-test",
           f"rc={rc} {m.group(0) if m else '?'} "
           "(synthetic manifests only; not aarch64 binary, "
           "login or T5 evidence)")
    if not ok:
        print(out[-2000:])
    manifest = ROOT / "artifacts/dropbear-pin-2026-12-24-UNVERIFIED" \
                      "/manifest.json"
    if manifest.is_file():
        rc, out = run([sys.executable, str(
            ROOT / "scripts/check-dropbear-pin-manifest.py"),
            str(manifest)])
        lines = out.strip().splitlines()
        ok = rc == 0 and lines[:1] == [
            "SC_IDENTITY_READY_RUNTIME_ASSERTED"] \
            and "not SMOKE_PASS_T5" in out
        record("PASS" if ok else "FAIL", "dropbear-pin:real-manifest",
               f"rc={rc} verdict={lines[0] if lines else '?'} "
               "(MO identity + MX qemu runtime assertion; "
               "validator alone is not T5/device evidence)")
        if not ok:
            print(out[-2000:])
    else:
        record("SKIP", "dropbear-pin:real-manifest",
               "route-A pinned dropbear manifest absent "
               "(artifacts/ excluded from research package); "
               "real manifest validation NOT run "
               "(self-test above still ran)")


# --------------------------- new checkers batch 7 (LV integration)
# Pure predicates, factored out so negative examples can prove each
# one can truly FAIL (partial pass / grade upgrade / count drift).
def _efi_selftest_ok(rc, out):
    m = re.search(r"^self-test: (\d+)/(\d+) PASS$", out, re.M)
    if rc != 0 or m is None or m.group(1) != m.group(2) \
            or int(m.group(2)) == 0:
        return False, m
    n_pass = len(re.findall(r"^PASS  self-test:", out, re.M))
    n_fail = len(re.findall(r"^FAIL  self-test:", out, re.M))
    return n_pass == int(m.group(2)) and n_fail == 0, m


def _efi_real_ok(rc, s):
    checks = s.get("checks") if isinstance(s, dict) else None
    if rc != 0 or not isinstance(s, dict) \
            or s.get("verdict") != "PASS_STATIC_ONLY" \
            or not isinstance(checks, list) or not checks:
        return False
    statuses = [c.get("status") for c in checks]
    assertions = {c.get("assertion") for c in checks}
    return "FAIL" not in statuses and "INCOMPLETE" not in statuses \
        and {"A1", "A2", "A3", "A4"} <= assertions


def _stage1_applets_ok(rc, out):
    n_pass = out.count("[PASS]")
    n_fail = out.count("[FAIL]")
    return rc == 0 and n_pass > 0 and n_fail == 0 \
        and out.rstrip().endswith("stage1 applets audit: PASS"), n_pass


def _btqca_selftest_ok(rc, out):
    n_pass = len(re.findall(r"^self-test [\w-]+: PASS$", out, re.M))
    n_fail = len(re.findall(r"^self-test [\w-]+: FAIL$", out, re.M))
    return rc == 0 and n_pass > 0 and n_fail == 0 \
        and out.rstrip().endswith("SELF-TEST PASS"), n_pass


def _merged_intersect_ok(rc, s, transitions):
    if rc != 0 or not isinstance(s, dict) \
            or s.get("verdict") != \
            "MERGED_INTERSECTION_DONE_SUPPLY_UNCLOSED" \
            or s.get("demand_total") != 369 or transitions != 27:
        return False
    counts, onyx = s.get("class_counts"), s.get("onyx_subset_counts")
    return isinstance(counts, dict) and sum(counts.values()) == 369 \
        and counts.get("SUPPLIED") == 48 \
        and counts.get("SUPPLIED-AMBIG") == 2 \
        and counts.get("MISSING") == 296 \
        and isinstance(onyx, dict) and sum(onyx.values()) == 49 \
        and onyx.get("SUPPLIED") == 27 and onyx.get("MISSING") == 19


def _fec_selftest_ok(rc, s):
    cases = s.get("cases") if isinstance(s, dict) else None
    return rc == 0 and isinstance(s, dict) \
        and s.get("verdict") == "PASS_SYNTHETIC_ONLY" \
        and s.get("fec_verified") is False \
        and s.get("cases_passed") == s.get("cases_total") \
        and isinstance(s.get("cases_total"), int) \
        and s["cases_total"] > 0 and isinstance(cases, list) \
        and len(cases) == s["cases_total"] \
        and all(c.get("pass") is True for c in cases)


def _mdt_lq_selftest_ok(rc, s, out):
    return rc == 0 and isinstance(s, dict) \
        and s.get("mode") == "self-test" \
        and s.get("evidence_grade") == "synthetic" \
        and s.get("verdict") == "PASS" \
        and s.get("passed") == s.get("total") \
        and isinstance(s.get("total"), int) and s["total"] > 0 \
        and out.count("[PASS]") == s["total"] \
        and "[FAIL]" not in out


def _acf_selftest_ok(rc, out):
    n_pass = len(re.findall(r"^PASS ", out, re.M))
    n_fail = len(re.findall(r"^FAIL ", out, re.M))
    return rc == 0 and n_pass > 0 and n_fail == 0 \
        and out.rstrip().endswith("SELF-TEST PASS"), n_pass


def check_new_checkers_batch7():
    # EFI variable backend assertions (KH audit / KY checker):
    # self-test always (synthetic report/FV fixtures incl.
    # INCOMPLETE/SKIP negatives). The real run reads only the
    # build report + FV listing + FD hashes under research/
    # (excluded from the research package); absence is SKIP.
    # PASS proves the standard backend config is RAM-emulated
    # as registered, not closed-vendor-DXE bypass behaviour,
    # not whole-device zero-write, not probe evidence.
    rc, out = run([sys.executable, str(
        ROOT / "scripts/check-efi-var-backend.py"), "--self-test"])
    ok, m = _efi_selftest_ok(rc, out)
    record("PASS" if ok else "FAIL", "efi-var-backend:self-test",
           f"rc={rc} {m.group(0) if m else '?'} "
           "(synthetic fixtures only; INCOMPLETE/SKIP negatives "
           "included, not device evidence)")
    if not ok:
        print(out[-2000:])
    efi_inputs = [
        ROOT / "research/Mu-Silicium-build/Build/onyxPkg/"
               "RELEASE_CLANGPDB/BUILD_REPORT.TXT",
        ROOT / "research/Mu-Silicium-build/Build/onyxPkg/"
               "RELEASE_CLANGPDB/FV/FVMAIN.Fv.txt",
    ]
    if all(p.is_file() for p in efi_inputs):
        rc, s, out = _run_json_summary(
            [sys.executable, str(
                ROOT / "scripts/check-efi-var-backend.py"), "--json"],
            "verdict")
        ok = _efi_real_ok(rc, s)
        checks = s.get("checks") if isinstance(s, dict) else []
        n_skip = sum(1 for c in checks if c.get("status") == "SKIP")
        record("PASS" if ok else "FAIL",
               "efi-var-backend:real-build-report",
               f"rc={rc} verdict={s.get('verdict') if isinstance(s, dict) else '?'} "
               f"checks={len(checks)} skip={n_skip} "
               "(build report/FV listing/FD hash only; closed-DXE "
               "bypass and real-device behaviour unproven, "
               "zero-write not claimed)")
        if not ok:
            print(out[-2000:])
    else:
        record("SKIP", "efi-var-backend:real-build-report",
               "research/ build report or FV listing absent "
               "(excluded from research package); real assertion "
               "run NOT run (self-test above still ran)")
    # Stage-1 applet/PATH/degrade audit (LG audit / LK fixes):
    # in-tree draft scripts, so absence/drift is FAIL not SKIP.
    # Synthetic restricted-PATH runs with fake dropbear/ip
    # stubs; PASS proves script logic/markers, not pin busybox
    # applet set, ip syntax, dropbear aarch64 or login (T5 open).
    rc, out = run([sys.executable, str(
        ROOT / "scripts/check-stage1-applets.py")])
    ok, n_pass = _stage1_applets_ok(rc, out)
    record("PASS" if ok else "FAIL", "stage1-applets:audit",
           f"rc={rc} passed={n_pass} "
           "(draft script audit + synthetic degrade stubs; "
           "pin busybox/ip/dropbear unevaluated, T5 unclosed)")
    if not ok:
        print(out[-2000:])
    # btqca WCN7750/orn scheme-C draft (KU mapping / LL draft):
    # needs the ACK baseline under research/ (excluded from the
    # research package); absence is SKIP for both records. The
    # draft stays unapplied/unbuilt and the vreg TODO must stay
    # (checker asserts it); PASS is not Bluetooth/device proof,
    # hmt*20 prohibition and L2 judgement unchanged.
    btqca_inputs = [
        ROOT / "research/ack-kmi/kernel-common/drivers/bluetooth/"
               "btqca.c",
        ROOT / "research/ack-kmi/kernel-common/drivers/bluetooth/"
               "btqca.h",
        ROOT / "research/ack-kmi/kernel-common/drivers/bluetooth/"
               "hci_qca.c",
        ROOT / "patches-draft/btqca-wcn7750-orn.md",
    ]
    if all(p.is_file() for p in btqca_inputs):
        rc, out = run([sys.executable, str(
            ROOT / "scripts/check-btqca-wcn7750-draft.py"),
            "--self-test"])
        ok, n_pass = _btqca_selftest_ok(rc, out)
        record("PASS" if ok else "FAIL", "btqca-draft:self-test",
               f"rc={rc} passed={n_pass} "
               "(mutation negatives incl. scheme-A/mbn/TODO-drop; "
               "draft unapplied/unbuilt)")
        if not ok:
            print(out[-2000:])
        rc, out = run([sys.executable, str(
            ROOT / "scripts/check-btqca-wcn7750-draft.py")])
        ok = rc == 0 and out.strip() == "PASS_STATIC_ONLY"
        record("PASS" if ok else "FAIL", "btqca-draft:static",
               f"rc={rc} {out.strip()[-80:]} "
               "(baseline gap + draft tokens + vreg TODO; "
               "voltage rails unmeasured, not BT/device evidence)")
        if not ok:
            print(out[-2000:])
    else:
        for label in ("btqca-draft:self-test", "btqca-draft:static"):
            record("SKIP", label,
                   "research/ ACK baseline or draft absent "
                   "(excluded from research package); check NOT "
                   "run (hmt*20 prohibition unchanged)")
    # Firmware demand/supply intersection (IC) and merged
    # six-source rerun (LM): self-tests always (synthetic
    # fixtures). The merged real run uses --no-write over
    # metadata TSVs under firmware/ (excluded from the
    # research package); absence is SKIP. Anchors are the LM
    # registered counts; supply existence is not runtime
    # loading and R-070 stays unclosed either way.
    rc, out = run([sys.executable, str(
        ROOT / "scripts/intersect-firmware-manifest.py"),
        "--self-test"])
    ok = rc == 0 and out.startswith("self-test PASS") \
        and "FAIL" not in out
    record("PASS" if ok else "FAIL", "firmware-intersect:self-test",
           f"rc={rc} {out.strip()[-100:]} "
           "(synthetic fixtures only; candidate != proven supply)")
    if not ok:
        print(out[-2000:])
    rc, out = run([sys.executable, str(
        ROOT / "scripts/intersect-firmware-merged.py"),
        "--self-test"])
    ok = rc == 0 and out.startswith("self-test PASS") \
        and "FAIL" not in out
    record("PASS" if ok else "FAIL",
           "firmware-intersect-merged:self-test",
           f"rc={rc} {out.strip()[-100:]} "
           "(synthetic ambig/judgment/mdt fixtures only)")
    if not ok:
        print(out[-2000:])
    merged_inputs = [
        ROOT / "docs/hardware/FIRMWARE_CLOSURE_2026-12-24.md",
        ROOT / "firmware/vendor-odm-manifest.tsv",
        ROOT / "firmware/independent-images-manifest.tsv",
        ROOT / "firmware/firmware-intersection.tsv",
    ]
    if all(p.is_file() for p in merged_inputs):
        rc, out = run([sys.executable, str(
            ROOT / "scripts/intersect-firmware-merged.py"),
            "--no-write"], timeout=300)
        s, transitions = None, None
        m = re.search(r"^transitions_vs_ic=(\d+)$", out, re.M)
        if m:
            transitions = int(m.group(1))
            try:
                s = json.loads(out[:m.start()])
            except Exception:
                s = None
        ok = _merged_intersect_ok(rc, s, transitions)
        counts = s.get("class_counts") if isinstance(s, dict) else None
        record("PASS" if ok else "FAIL",
               "firmware-intersect-merged:real-no-write",
               f"rc={rc} verdict={s.get('verdict') if isinstance(s, dict) else '?'} "
               f"counts={counts} transitions={transitions} "
               "(metadata TSVs only, --no-write; LM anchors, "
               "supply != runtime loading, R-070 unclosed)")
        if not ok:
            print(out[-2000:])
    else:
        record("SKIP", "firmware-intersect-merged:real-no-write",
               "firmware/ manifest/intersection TSVs absent "
               "(excluded from research package); merged rerun "
               "NOT run (self-tests above still ran)")
    # AVB FEC synthetic checker (LJ): only --self-test enters
    # the regression. Require the grade caps verbatim --
    # PASS_SYNTHETIC_ONLY and fec_verified=false -- so a future
    # edit upgrading sampled/synthetic parity to FEC-verified
    # FAILs here. Real partition FEC bytes are not read.
    rc, s, out = _run_json_summary(
        [sys.executable, str(
            ROOT / "scripts/check-avb-fec-synthetic.py"),
         "--self-test"], "verdict", timeout=300)
    ok = _fec_selftest_ok(rc, s)
    record("PASS" if ok else "FAIL", "avb-fec:self-test",
           f"rc={rc} passed={s.get('cases_passed') if isinstance(s, dict) else '?'}/"
           f"{s.get('cases_total') if isinstance(s, dict) else '?'} "
           f"fec_verified={s.get('fec_verified') if isinstance(s, dict) else '?'} "
           "(synthetic RS/format only; no real FEC bytes read, "
           "FEC validity not claimed)")
    if not ok:
        print(out[-2000:])
    record("SKIP", "avb-fec:real-sample",
           "sampled real-partition FEC parity recompute not run "
           "by regression; fec_verified stays false "
           "(self-test above still ran)")
    # MDT completeness checker (LQ): only --self-test enters
    # the regression (synthetic manifests/ELF fixtures). The
    # real run selectively extracts from the proprietary tgz
    # and is a one-off host step, never auto-run here; segment
    # presence is not PAS authentication or load proof.
    rc, out = run([sys.executable, str(
        ROOT / "scripts/check-mdt-completeness-lq.py"),
        "--self-test"])
    s = None
    for line in reversed(out.splitlines()):
        if line.strip().startswith("{"):
            try:
                s = json.loads(line)
            except Exception:
                s = None
            break
    ok = _mdt_lq_selftest_ok(rc, s, out)
    record("PASS" if ok else "FAIL", "mdt-completeness:self-test",
           f"rc={rc} passed={s.get('passed') if isinstance(s, dict) else '?'}/"
           f"{s.get('total') if isinstance(s, dict) else '?'} "
           "(synthetic fixtures only; not PAS/load/device "
           "evidence, R-070 unclosed)")
    if not ok:
        print(out[-2000:])
    record("SKIP", "mdt-completeness:real",
           "real mdt completeness run (proprietary tgz selective "
           "extraction) not auto-run by regression "
           "(self-test above still ran)")
    # aw882xx ACF entry-metadata parser (KO): only --self-test
    # enters the regression (synthetic ACF fixtures incl. bad
    # magic/short file). Real acf content is proprietary
    # sample material under firmware/; entry metadata alone
    # does not prove monitor data is usable or HAL triggers it.
    rc, out = run([sys.executable, str(
        ROOT / "scripts/parse-aw882xx-acf.py"), "--self-test"])
    ok, n_pass = _acf_selftest_ok(rc, out)
    record("PASS" if ok else "FAIL", "aw882xx-acf:self-test",
           f"rc={rc} passed={n_pass} "
           "(synthetic ACF fixtures only; PID/HAL trigger "
           "unproven, speaker protection L1/L2 blocked)")
    if not ok:
        print(out[-2000:])
    record("SKIP", "aw882xx-acf:real",
           "proprietary sample acf not parsed by regression "
           "(firmware/ excluded); KO metadata result stands "
           "(self-test above still ran)")


# --------------------------- new checkers batch 8 (NG integration)
def _batch8_selftest(script, label, detail, anchors=()):
    rc, out = run([sys.executable, str(ROOT / "scripts" / script),
                   "--self-test"], timeout=300)
    ok, m = _text_nn_ok(rc, out, r"^self-test (\d+)/(\d+) PASS$")
    ok = ok and all(a in out for a in anchors)
    record("PASS" if ok else "FAIL", label,
           f"rc={rc} {m.group(0) if m else '?'} ({detail})")
    if not ok:
        print(out[-2000:])


def check_new_checkers_batch8():
    # Official-package in-package CRC/MD5 lists (LU): synthetic
    # tar.gz self-test only. The real run streams the ~10.8 GB
    # proprietary tgz once; never auto-run by regression and
    # package scripts are never executed either way.
    _batch8_selftest(
        "check-package-crc-md5.py", "package-crc-md5:self-test",
        "synthetic tar.gz + list parsers + mismatch negative; "
        "not package/G-D5 evidence",
        anchors=("PASS negative-mismatch", "PASS sparse-parse"))
    record("SKIP", "package-crc-md5:real-package",
           "real ~10.8 GB proprietary tgz streaming pass not "
           "auto-run by regression (firmware/ excluded); "
           "LU result stands by its own report "
           "(self-test above still ran)")
    # Bluetooth voltage-rail DT parser (LR): synthetic FDT
    # self-test only (NG). Real vendor_boot/dtbo are
    # proprietary sample images; LR rail values stand by
    # docs/hardware/BT_VREG_DT_LR_2026-12-24.md, and filling
    # the LL btqca TODO is a separate decision/edit.
    _batch8_selftest(
        "parse-bt-vreg-dt.py", "bt-vreg-dt:self-test",
        "synthetic FDT node/props/cells + bad-magic negative; "
        "not sample-DT or Bluetooth evidence",
        anchors=("PASS synth-compatible", "PASS bad-magic-rejected"))
    record("SKIP", "bt-vreg-dt:real-sample",
           "proprietary vendor_boot/dtbo not parsed by "
           "regression (firmware/ excluded); LR result stands "
           "(self-test above still ran)")
    # Sampled real-partition FEC recompute (LX): synthetic
    # in-memory partition self-test only (NG), incl. tamper
    # negative and fec_verified=false ceiling. The real run
    # reads multi-GB scratch super + dlkm images; sampled
    # parity is never full FEC verification.
    _batch8_selftest(
        "check-avb-fec-sampled-lx.py", "avb-fec-sampled:self-test",
        "synthetic sampled parity + tamper negative; "
        "fec_verified stays false, not real-FEC evidence",
        anchors=("PASS synth-tamper-fail",
                 "PASS synth-fec-not-verified"))
    record("SKIP", "avb-fec-sampled:real",
           "real sampled FEC recompute over scratch super/dlkm "
           "not auto-run by regression; fec_verified stays "
           "false (self-test above still ran)")


# --------------------------- SBOM generation (2026-12-25 wiring)
def check_sbom():
    # generate-sbom.py synthetic self-test + real declared-input
    # generation from nixos/flake.lock + docs/ci/sbom-manifest.json
    # (SBOM.md entries converted 2026-12-25). PASS proves the
    # generator is deterministic and the manifest parses with its
    # anchors intact; an SBOM records declared inputs only -- not
    # provenance, license compliance, reproducibility, or that
    # unlisted material does not exist. Licenses absent in the
    # manifest stay absent (never invented). Official CycloneDX
    # schema validation is SKIP (no offline validator), not PASS.
    rc, out = run([sys.executable, str(ROOT / "scripts/generate-sbom.py"),
                   "--self-test"])
    m = re.search(r"^(\d+)/(\d+) PASS$", out, re.M)
    n_pass = len(re.findall(r"^PASS ", out, re.M))
    ok = rc == 0 and m is not None and m.group(1) == m.group(2) \
        and int(m.group(2)) >= 13 and n_pass == int(m.group(2)) \
        and not re.search(r"^FAIL ", out, re.M)
    record("PASS" if ok else "FAIL", "sbom:self-test",
           f"rc={rc} self_test={m.group(0) if m else '?'} "
           f"pass_lines={n_pass} (synthetic flake/manifest only; "
           "declared-input recording, not provenance/license proof)")
    if not ok:
        print(out[-2000:])
    manifest = ROOT / "docs/ci/sbom-manifest.json"
    flake_lock = ROOT / "nixos/flake.lock"
    if not (manifest.is_file() and flake_lock.is_file()):
        record("SKIP", "sbom:declared-inputs",
               "sbom-manifest.json or nixos/flake.lock absent; "
               "real generation NOT run (self-test above still ran)")
        return
    try:
        entries = json.loads(manifest.read_text())
    except Exception:
        entries = None
    with tempfile.TemporaryDirectory(prefix="onyx-sbom-") as td:
        outs = []
        for i in (1, 2):
            p = Path(td) / f"sbom{i}.cdx.json"
            rc, out = run([sys.executable,
                           str(ROOT / "scripts/generate-sbom.py"),
                           "--flake-lock", str(flake_lock),
                           "--manifest", str(manifest),
                           "-o", str(p)])
            outs.append(p.read_bytes() if rc == 0 and p.is_file() else None)
        doc = None
        if outs[0]:
            try:
                doc = json.loads(outs[0])
            except Exception:
                doc = None
        comps = doc.get("components", []) if isinstance(doc, dict) else []
        by_name = {c.get("name"): c for c in comps}
        anchors = (
            isinstance(entries, list) and len(entries) >= 60
            and len(comps) == len(entries) + 1  # + nixpkgs flake node
            and "nixpkgs" in by_name
            and "licenses" not in by_name.get("Device-Binaries", {})
            and bool(by_name.get("Mu-Basetools", {}).get("hashes"))
            and bool(by_name.get("mu_basecore", {}).get("licenses"))
            and all(any(p.get("name") == "onyx:declared-in"
                        for p in c.get("properties", []))
                    for c in comps if c.get("name") != "nixpkgs"))
        ok = (outs[0] is not None and outs[0] == outs[1]
              and isinstance(doc, dict)
              and doc.get("bomFormat") == "CycloneDX"
              and doc.get("specVersion") == "1.5"
              and "timestamp" not in doc.get("metadata", {})
              and [c.get("bom-ref") for c in comps]
                  == sorted(c.get("bom-ref") for c in comps)
              and anchors)
        record("PASS" if ok else "FAIL", "sbom:declared-inputs",
               f"manifest_entries={len(entries) if isinstance(entries, list) else '?'} "
               f"components={len(comps)} deterministic={outs[0] == outs[1] and outs[0] is not None} "
               f"anchors={anchors} (CycloneDX 1.5 shape hand-checked; "
               "declared inputs only, UNVERIFIED)")
        if not ok:
            print(out[-2000:])
    record("SKIP", "sbom:cyclonedx-schema",
           "no offline CycloneDX schema validator; structure is "
           "hand-written to 1.5 fields, schema conformance NOT "
           "verified (self-test/generation above still ran)")


def main():
    print("ONYX-LINUX static checks (UNVERIFIED, host-side, non-destructive)")
    print(f"root={ROOT} python={sys.version.split()[0]} "
          f"run_at={datetime.now(timezone.utc).isoformat(timespec='seconds')}")
    check_env()
    check_accept()
    check_selftest("kmi-check.py", "kmi:self-test")
    check_selftest("check-fragment.py", "fragment:self-test")
    check_handoff()
    rc, out = run([sys.executable, str(ROOT / "scripts/test-sec-guard-synthetic.py")])
    m = re.search(r'"passed":\s*(\d+)', out)
    record("PASS" if rc == 0 and '"self_test": "PASS"' in out else "FAIL",
           "sec-guard:synthetic-negative",
           f"rc={rc} passed={m.group(1) if m else '?'} (synthetic model of OnyxHandoff.c only)")
    rc, out = run([sys.executable, str(ROOT / "scripts/check-patches-hob-docs.py")])
    m = re.search(r'"passed":\s*(\d+)', out)
    record("PASS" if rc == 0 and '"self_test": "PASS"' in out else "FAIL",
           "patches-hob-docs:enhanced",
           f"rc={rc} passed={m.group(1) if m else '?'} "
           "(patch format/HOB consistency/doc links+anchors; text only)")
    if rc != 0:
        print(out[-2000:])
    rc, out = run([sys.executable, str(ROOT / "scripts/package-probe-image.py"),
                   "--self-test"])
    m = re.search(r'"passed":\s*(\d+)', out)
    record("PASS" if rc == 0 and '"self_test": "PASS"' in out else "FAIL",
           "probe-packaging:synthetic",
           f"rc={rc} passed={m.group(1) if m else '?'} "
           "(synthetic stub/kernel/initrd; UKI/initrd assembly draft only)")
    if rc != 0:
        print(out[-2000:])
    check_new_checkers()
    check_new_checkers_batch2()
    check_new_checkers_batch3()
    check_new_checkers_batch4()
    check_new_checkers_batch5()
    check_media_scan()
    check_fat_sfn_scan()
    check_calibration_fit()
    check_ota_payload()
    check_materializer()
    check_thermal_dtbo()
    check_reserved_dtbo()
    check_new_checkers_batch6()
    check_new_checkers_batch7()
    check_new_checkers_batch8()
    check_sbom()
    check_gadget_logic()
    check_flake()
    check_doc_links()
    counts = {s: sum(1 for r in RESULTS if r[0] == s) for s in ("PASS", "FAIL", "SKIP")}
    print(f"SUMMARY pass={counts['PASS']} fail={counts['FAIL']} skip={counts['SKIP']} "
          f"total={len(RESULTS)}")
    print("NOTE: synthetic/static PASS is not device, KMI, boot or recovery verification.")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
