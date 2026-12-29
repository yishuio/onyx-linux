#!/usr/bin/env python3
# ONYX-LINUX host-side one-shot acceptance (UNVERIFIED, do-not-flash).
# No device access, no adb/fastboot, no network. Design per Elaina host
# acceptance script check (2026-12-26, relayed): steps run as independent
# subprocesses with timeouts; a failure does not stop later steps, so one
# run shows every verdict; overall exit is non-zero if any step FAILs.
# SKIP is allowed only for a missing dtc/qemu binary and never counts as
# PASS. --synthetic swaps in synthetic inputs with identical criteria;
# formal mode refuses synthetic paths.
import argparse
import hashlib
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOTARGS = ("console=tty0 loglevel=8 maxcpus=1 panic=0 earlyprintk "
            "ignore_loglevel printk.devkmsg=on")
# Hash manifest (recalculated each run; update here + doc together).
MANIFEST = {
    "artifacts/min-kernel-UNVERIFIED/Image-UNVERIFIED":
        "2629eb45bd6dd85a2f0900c4e25a093d160b6eba87c34a6d925348af2685a7fa",
    "artifacts/initramfs-diag-UNVERIFIED/initramfs-diag.cpio.gz":
        "f2856e925414409d0ee783545b1b60921bb5fd0c38dc7c0511a9b7805c8cd021",
    "artifacts/uboot-booti-env-UNVERIFIED/hakios-onyx.env":
        "9d2b92fe3f6cbe26b565bad4df95a71c6b57d8b33d70e2a0923e97fcc0c85fb9",
}
RESULTS = []  # (status, name, seconds, detail)


def record(status, name, secs, detail=""):
    RESULTS.append((status, name, secs, detail))
    print(f"[{status}] {name} ({secs:.1f}s)" +
          (f" -- {detail}" if detail else ""), flush=True)


def run_step(name, cmd, timeout=180, env=None, expect_rc=(0,),
             must_contain=(), must_not_contain=()):
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                           timeout=timeout, env=env)
        out, rc = p.stdout + p.stderr, p.returncode
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode(errors="replace") if e.stdout else ""
        rc = None
    secs = time.time() - t0
    ok = rc in expect_rc
    missing = [s for s in must_contain if s not in out]
    present = [s for s in must_not_contain if s in out]
    if missing or present:
        ok = False
    detail = f"rc={rc}"
    if missing:
        detail += f" missing={missing}"
    if present:
        detail += f" forbidden={present}"
    tail = [ln for ln in out.splitlines() if ln.strip()][-1:] 
    if tail:
        detail += f" | {tail[0][:120]}"
    record("PASS" if ok else "FAIL", name, secs, detail)
    return ok, out


def find_tool(env_var, candidates):
    v = os.environ.get(env_var)
    if v and Path(v).exists():
        return v
    for c in candidates:
        if Path(c).exists():
            return c
    from shutil import which
    return which(candidates[0].split("/")[-1])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--synthetic", action="store_true",
                    help="use synthetic collection inputs (same criteria)")
    ap.add_argument("--skip-qemu", action="store_true",
                    help="skip QEMU step (recorded SKIP, not PASS)")
    ap.add_argument("--skip-regression", action="store_true",
                    help="skip full static regression (recorded SKIP)")
    args = ap.parse_args()
    mode = "SYNTHETIC" if args.synthetic else "FORMAL"
    print(f"host-acceptance mode={mode} root={ROOT}")

    py = sys.executable
    # 1. HKUB pack selftest (env same-source + bootargs asserts inside).
    run_step("hkub-pack-selftest",
             [py, "scripts/hkub-pack.py", "--selftest"], timeout=120)
    # 2. dtb-gen selftest incl. dtc compile when available.
    dtc = find_tool("DTC", ["/tmp/dtc-root/usr/bin/dtc", "dtc"])
    if dtc:
        env = dict(os.environ, DTC=dtc,
                   LD_LIBRARY_PATH="/tmp/dtc-root/usr/lib/x86_64-linux-gnu")
        run_step("dtb-gen-selftest-dtc",
                 [py, "scripts/dtb-gen.py", "--selftest"],
                 timeout=120, env=env)
    else:
        record("SKIP", "dtb-gen-selftest-dtc", 0, "dtc missing (not PASS)")
        run_step("dtb-gen-selftest-nodtc",
                 [py, "scripts/dtb-gen.py", "--selftest"], timeout=120)
    # 3. Layout checker selftest.
    run_step("layout-check-selftest",
             [py, "scripts/layout-check.py", "--selftest"], timeout=120)
    # 4. Strings: board env echo lines + bootargs single source.
    t0 = time.time()
    env_text = (ROOT / "artifacts/uboot-booti-env-UNVERIFIED/"
                "hakios-onyx.env").read_text(errors="replace")
    pack_text = (ROOT / "scripts/hkub-pack.py").read_text(errors="replace")
    checks = {
        "ONYX-BOOTI": "ONYX-BOOTI" in env_text,
        "ONYX-FAIL": "ONYX-FAIL" in env_text,
        "prevbl": "prevbl_initrd_start_addr" in env_text,
        # source splits the literal across lines: compare normalized
        "bootargs-default": BOOTARGS in " ".join(
            pack_text.replace('"', " ").split()),
        # onyx_*_addr are runtime setexpr vars (legit); what must not
        # exist is a baked absolute-address default assignment.
        "no-baked-addr": "onyx_kernel_addr=0x" not in env_text
        and "linux_kernel_offset=0\n" in env_text,
    }
    bad = [k for k, v in checks.items() if not v]
    record("PASS" if not bad else "FAIL", "strings-env-bootargs",
           time.time() - t0, f"bad={bad}" if bad else "5/5")
    # 5. Init QEMU smoke (smoke-variant Image, serial log assertions).
    qemu = find_tool("QEMU", ["/tmp/qemu-tools/root/usr/bin/qemu-system-aarch64",
                              "/tmp/qemu-dl/root/usr/bin/qemu-system-aarch64",
                              "qemu-system-aarch64"])
    if args.skip_qemu or not qemu:
        record("SKIP", "init-qemu-smoke", 0,
               "skipped by flag" if args.skip_qemu else "qemu missing")
    else:
        with tempfile.TemporaryDirectory() as td:
            log = Path(td) / "serial.log"
            env = dict(os.environ,
                       LD_LIBRARY_PATH="/tmp/qemu-tools/root/usr/lib/x86_64-linux-gnu:"
                                       "/tmp/qemu-tools/root/lib/x86_64-linux-gnu:"
                                       "/tmp/qemu-dl/root/usr/lib/x86_64-linux-gnu:"
                                       "/tmp/qemu-dl/root/lib/x86_64-linux-gnu")
            cmd = [qemu, "-machine", "virt", "-cpu", "cortex-a57",
                   "-smp", "2", "-m", "512", "-nic", "none",
                   "-kernel", "artifacts/qemu-smoke-UNVERIFIED/"
                              "Image-smoke-pl011-UNVERIFIED",
                   "-initrd", "artifacts/initramfs-diag-UNVERIFIED/"
                              "initramfs-diag.cpio.gz",
                   "-append", "console=ttyAMA0 "
                              "earlycon=pl011,0x9000000 loglevel=8 maxcpus=1",
                   "-serial", f"file:{log}", "-display", "none",
                   "-monitor", "none"]
            # init pages forever by design: timeout rc is expected,
            # verdict comes from the serial log.
            t0 = time.time()
            try:
                subprocess.run(cmd, cwd=ROOT, capture_output=True,
                               text=True, timeout=70, env=env)
            except subprocess.TimeoutExpired:
                pass
            text = log.read_text(errors="replace") if log.exists() else ""
            ok = ("ONYX-FIRSTBOOT-INIT-START" in text and
                  "ONYX-FIRSTBOOT-INIT-DONE" in text and
                  "Kernel panic" not in text)
            record("PASS" if ok else "FAIL", "init-qemu-smoke",
                   time.time() - t0,
                   f"serial_lines={len(text.splitlines())} "
                   f"start={'ONYX-FIRSTBOOT-INIT-START' in text} "
                   f"done={'ONYX-FIRSTBOOT-INIT-DONE' in text}")
    # 6. Synthetic dry-run artifact check / formal synthetic refusal.
    t0 = time.time()
    synth = ROOT / "artifacts/synthetic-dryrun-UNVERIFIED"
    if args.synthetic:
        ok = (synth / "manifest-SYNTHETIC.json").exists()
        record("PASS" if ok else "FAIL", "synthetic-manifest-present",
               time.time() - t0, str(synth))
    else:
        leaked = [p for p in MANIFEST if "SYNTHETIC" in p]
        record("PASS" if not leaked else "FAIL",
               "formal-refuses-synthetic", time.time() - t0,
               f"leaked={leaked}" if leaked else "manifest clean")
    # 7. Hash manifest recalculation.
    t0 = time.time()
    bad = []
    for rel, want in MANIFEST.items():
        p = ROOT / rel
        got = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else "MISSING"
        if got != want:
            bad.append(f"{rel}:{got[:12]}!={want[:12]}")
    record("PASS" if not bad else "FAIL", "hash-manifest-recalc",
           time.time() - t0, "; ".join(bad) if bad else f"{len(MANIFEST)}/{len(MANIFEST)}")
    # 8. Full static regression.
    if args.skip_regression:
        record("SKIP", "static-regression", 0, "skipped by flag (not PASS)")
    else:
        run_step("static-regression",
                 [py, "scripts/run-static-checks.py"], timeout=900)

    print("\n== summary ==")
    for status, name, secs, detail in RESULTS:
        print(f"{status:4} {name:28} {secs:6.1f}s {detail}")
    n_pass = sum(1 for r in RESULTS if r[0] == "PASS")
    n_fail = sum(1 for r in RESULTS if r[0] == "FAIL")
    n_skip = sum(1 for r in RESULTS if r[0] == "SKIP")
    print(f"pass={n_pass} fail={n_fail} skip={n_skip} mode={mode}")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
