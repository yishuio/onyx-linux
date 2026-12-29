#!/usr/bin/env python3
# ONYX-LINUX stage-1 draft static/synthetic checks (UNVERIFIED).
# Text invariants + sh -n syntax only; scripts are never executed.
import re, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
INIT = (ROOT/"nixos/stage1/onyx-stage1-init.sh").read_text()
GADGET = (ROOT/"nixos/stage1/onyx-usb-gadget.sh").read_text()
fails = []
def chk(name, cond):
    print(f"[{'PASS' if cond else 'FAIL'}] {name}")
    if not cond: fails.append(name)
for f in ["nixos/stage1/onyx-stage1-init.sh","nixos/stage1/onyx-usb-gadget.sh"]:
    rc = subprocess.run(["sh","-n",str(ROOT/f)]).returncode
    chk(f"sh-n:{f}", rc == 0)
# ordering: key gate < dropbear < gadget bind < S2 < ram-only park
pos = lambda s, t: s.index(t)
chk("order:key-gate-before-dropbear", pos(INIT,"authorized_keys") < pos(INIT,"dropbear -p"))
chk("order:dropbear-before-gadget", pos(INIT,"dropbear -p") < pos(INIT,"onyx-usb-gadget.sh"))
chk("order:gadget-before-S2", pos(INIT,"onyx-usb-gadget.sh") < pos(INIT,'mark "$(channel_marker'))
chk("order:S1-before-key-gate", pos(INIT,"mark S1") < pos(INIT,"FATAL"))
chk("gadget:bind-last", pos(GADGET,'ln -sf "$G/functions/ncm') < pos(GADGET,'echo "$UDC"'))
chk("gadget:acm-before-ncm-link", pos(GADGET,"configs/c.1/acm") < pos(GADGET,"configs/c.1/ncm"))
chk("gadget:adopt-existing", "adopting existing bound gadget" in GADGET)
chk("ssh:port-2222-keyonly", "dropbear -p 2222 -s -g" in INIT)
chk("net:static-ip", "172.16.42.1/24" in INIT)
chk("markers:S1-S2", "mark S1" in INIT and 'echo "S2"' in INIT)
# LK (LG three gaps): explicit PATH in both scripts before first
# external command, od UNAVAILABLE, NOSSH/NOIP degraded markers,
# address read-back before final mark. Behavioural synthetic runs
# live in scripts/check-stage1-applets.py.
_PATH = "PATH=/bin:/usr/bin:/sbin:/usr/sbin"
chk("lk:path-init", _PATH in INIT and "export PATH" in INIT
    and pos(INIT, _PATH) < pos(INIT, 'mkdir -p "$STATE"'))
chk("lk:path-gadget", _PATH in GADGET and "export PATH" in GADGET
    and pos(GADGET, _PATH) < pos(GADGET, "mount -t configfs"))
chk("lk:od-unavailable", 'echo "UNAVAILABLE"' in INIT
    and 'echo "EMPTY"' in INIT and 'echo "MISSING"' in INIT)
chk("lk:nossh-noip-markers", all(s in INIT for s in
    ["mark S1-NOSSH", '"S2-NOIP"', '"S2-NOSSH"', '"S2-NOSSH-NOIP"',
     "channel-status.txt"]))
chk("lk:address-readback", "ip addr show dev" in INIT
    and pos(INIT, "configure_ncm_address /sys/class/net")
    < pos(INIT, 'mark "$(channel_marker'))
chk("lk:no-silent-dropbear-ip",
    "dropbearkey -t ed25519 -f /etc/dropbear" not in INIT
    and "ip addr add 172.16.42.1/24" not in INIT
    and "|| SSH_OK=0" in INIT and "IP_OK=0" in INIT)
chk("emergency:gated", "onyx.stage1.emergency=1" in INIT and "never normal path" in INIT)
chk("ram-only:default", "RAM_ONLY=1" in INIT)
strip = lambda s: "\n".join(l for l in s.splitlines() if not l.strip().startswith("#"))
for bad in ["telnet", "PRIVATE KEY", "passwd", "fastboot", "adb "]:
    chk(f"absent:{bad.strip()}", bad not in strip(INIT) and bad not in strip(GADGET))
chk("no-vendor-impersonation", "0x1d6b" in GADGET and "0x18d1" not in GADGET and "0x2717" not in GADGET)
chk("no-real-serial", "IMEI" in GADGET)  # mentioned only as prohibition
# KX / KI-4..KI-7 text invariants
for needle in ["pmsg_mark /dev/pmsg0", "harvest_pstore /sys/fs/pstore",
               "collect_pstore_evidence /proc /sys",
               "pstore-manifest.tsv", "pstore-evidence.txt",
               "backend_evidence=", "pstore_backend_param_not_proof=1",
               "never deletes originals"]:
    chk(f"kx-present:{needle[:28]}", needle in INIT)
chk("kx:no-pstore-delete", "rm " not in strip(INIT))
chk("kx:harvest-before-S1", pos(INIT, "harvest_pstore /sys/fs/pstore") < pos(INIT, "mark S1"))
chk("kx:evidence-before-S1", pos(INIT, "collect_pstore_evidence /proc /sys") < pos(INIT, "mark S1"))

# KX synthetic execution: extract only the marked function block and run
# it against fake proc/sys/pstore trees in a temp dir. The init script
# itself is never executed; no device paths are touched.
import hashlib, os, tempfile
from pathlib import Path as _P
_begin = INIT.index("# === KX pstore evidence functions")
_end = INIT.index("# === end KX pstore evidence functions ===")
_funcs = INIT[_begin:_end]
with tempfile.TemporaryDirectory() as _td:
    td = _P(_td)
    def w(p, data):
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data if isinstance(data, bytes) else data.encode())
    # good tree: DT node + params + ramoops registration + exact tokens
    proc, sysd, state, src = td/"proc", td/"sys", td/"state", td/"pstore-src"
    w(proc/"cmdline", "console=tty0 efi_pstore.pstore_disable=1 pstore.backend=ramoops\n")
    w(proc/"uptime", "12.34 40.00\n")
    dt = proc/"device-tree/reserved-memory/ramoops_region"
    w(dt/"reg", bytes.fromhex("00000000a35000000000000000400000"))
    w(dt/"console-size", bytes.fromhex("00200000"))
    w(dt/"pmsg-size", bytes.fromhex("00200000"))
    w(dt/"compatible", b"ramoops\0")
    rp = sysd/"module/ramoops/parameters"
    w(rp/"mem_address", "2743078912\n"); w(rp/"mem_size", "4194304\n")
    w(rp/"console_size", "2097152\n"); w(rp/"pmsg_size", "2097152\n")
    w(sysd/"module/pstore/parameters/backend", "ramoops\n")
    w(sysd/"module/efi_pstore/parameters/pstore_disable", "Y\n")
    w(src/"console-ramoops-0", b"console-bytes")
    w(src/"pmsg-ramoops-0", b"pmsg-bytes!")
    w(td/"dmesg-good.txt", "[1.0] pstore: Registered ramoops as persistent store backend\n")
    w(td/"dmesg-efi.txt", "[1.0] pstore: Registered efi_pstore as persistent store backend\n")
    w(td/"dmesg-none.txt", "[1.0] unrelated\n")
    state.mkdir(parents=True)
    (td/"pmsg0").write_bytes(b"")  # node must pre-exist, as /dev/pmsg0 would
    harness = td/"harness.sh"
    harness.write_text(
        "#!/bin/sh\nset -u\n" + _funcs + f'''
harvest_pstore "{src}" "{state}/pstore" "{state}/pstore-manifest.tsv"; echo "harvest_rc=$?"
collect_pstore_evidence "{proc}" "{sysd}" "{state}" "{td}/dmesg-good.txt"
pmsg_mark "{td}/pmsg0" "{state}" "{proc}" S1; echo "pmsg_rc=$?"
pmsg_mark "{td}/no-such-dir/pmsg0" "{state}" "{proc}" S2 || echo "pmsg_fail_rc=$?"
echo "continued_after_pmsg_failure=yes"
collect_pstore_evidence "{proc}" "{sysd}" "{td}/state-efi" "{td}/dmesg-efi.txt"
mkdir -p "{td}/state-efi" "{td}/state-unknown"
collect_pstore_evidence "{proc}" "{sysd}" "{td}/state-efi" "{td}/dmesg-efi.txt"
collect_pstore_evidence "{td}/empty-proc" "{sysd}" "{td}/state-unknown" "{td}/dmesg-none.txt"
harvest_pstore "{td}/empty-src" "{td}/empty-dst" "{td}/empty-manifest.tsv"; echo "empty_harvest_rc=$?"
''')
    r = subprocess.run(["sh", str(harness)], capture_output=True, text=True)
    out = r.stdout + r.stderr
    chk("kx-synth:harness-rc", r.returncode == 0)
    chk("kx-synth:harvest-2-files", "files=2 copy_fail=0" in out and "harvest_rc=0" in out)
    man = (state/"pstore-manifest.tsv").read_text()
    chk("kx-synth:manifest-sha", hashlib.sha256(b"console-bytes").hexdigest() in man
        and hashlib.sha256(b"pmsg-bytes!").hexdigest() in man)
    chk("kx-synth:originals-kept", (src/"console-ramoops-0").read_bytes() == b"console-bytes"
        and (state/"pstore/console-ramoops-0").read_bytes() == b"console-bytes")
    ev = (state/"pstore-evidence.txt").read_text()
    chk("kx-synth:verdict-ramoops", "backend_evidence=RAMOOPS_REGISTERED_EVIDENCED" in ev)
    chk("kx-synth:dt-hex", "dt_reg_hex=00000000a35000000000000000400000" in ev
        and "dt_console_size_hex=00200000" in ev
        and "dt_prop_record-size=absent" in ev)
    chk("kx-synth:exact-counts", "cmdline_efi_pstore_disable_exact_count=1 conflict_count=0" in ev
        and "cmdline_pstore_backend_ramoops_exact_count=1 conflict_count=0" in ev)
    chk("kx-synth:pmsg-ok", "pmsg_rc=0" in out
        and "marker=S1 uptime=12.34" in (td/"pmsg0").read_text())
    chk("kx-synth:pmsg-fail-recorded-nonblocking",
        "pmsg_fail_rc=1" in out and "continued_after_pmsg_failure=yes" in out
        and "FAIL marker=S2" in (state/"pmsg-failures.log").read_text())
    chk("kx-synth:efi-alert", "backend_evidence=EFI_BACKEND_REGISTERED_ALERT" in out)
    # backend param=ramoops alone (no DT, no registration line) != proof
    chk("kx-synth:param-not-proof", "backend_evidence=UNKNOWN_NO_REGISTRATION_LINE" in out)
    chk("kx-synth:empty-harvest", "files=0 copy_fail=0" in out and "empty_harvest_rc=0" in out)
print(f"stage1 synthetic: {'PASS' if not fails else 'FAIL '+str(fails)}")
sys.exit(1 if fails else 0)
