#!/usr/bin/env python3
# ONYX-LINUX stage-1 busybox applet / PATH audit (LG, 2026-12-24;
# LK fix verification appended same day).
# Host-side synthetic only: parses the two stage-1 scripts, checks the
# external-command inventory against the wiring design, and runs the
# extracted KX + LK function blocks under restricted PATHs / stub
# tools to prove missing-tool degradation behaviour (explicit PATH,
# od UNAVAILABLE, S1-NOSSH / S2-NOIP markers, address read-back).
# Never executes the init script itself; never touches a device.
import os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INIT = (ROOT / "nixos/stage1/onyx-stage1-init.sh").read_text()
GADGET = (ROOT / "nixos/stage1/onyx-usb-gadget.sh").read_text()
WIRING = (ROOT / "docs/nixos/STAGE1_WIRING_2026-12-24.md").read_text()
fails = []
def chk(name, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" :: {detail}" if detail else ""))
    if not cond:
        fails.append(name)

def strip_comments(s):
    return "\n".join(l for l in s.splitlines() if not l.strip().startswith("#"))

init_code, gadget_code = strip_comments(INIT), strip_comments(GADGET)

# --- inventory: external commands actually invoked (manual audit table,
# each entry must still be present in the scripts; a new command added
# to a script without updating this table is caught by the token scan) ---
APPLETS_INIT = ["mkdir", "od", "tr", "wc", "sha256sum", "cut", "cp",
                "cat", "ls", "grep", "head", "dmesg", "mount", "sleep"]
APPLETS_GADGET = ["mount", "mkdir", "ln", "cat"]
NON_BUSYBOX = ["dropbearkey", "dropbear", "ip"]  # pkgs.dropbear / ip route
BUILTINS = ["echo", "printf", "test", "command", "set", "read", "true",
            "exec", "export"]  # ash builtins (echo/printf/test also applets)

for cmd in APPLETS_INIT + NON_BUSYBOX:
    chk(f"inventory:init-uses-{cmd}",
        re.search(rf"(?<![\w/-]){re.escape(cmd)}(?![\w-])", init_code) is not None)
for cmd in APPLETS_GADGET:
    chk(f"inventory:gadget-uses-{cmd}",
        re.search(rf"(?<![\w/-]){re.escape(cmd)}(?![\w-])", gadget_code) is not None)

# token scan for unlisted command-position words
KNOWN = set(APPLETS_INIT + APPLETS_GADGET + NON_BUSYBOX + BUILTINS + [
    "if", "then", "else", "fi", "for", "do", "done", "while", "case",
    "esac", "break", "continue", "return", "log", "mark", "pmsg_mark",
    "harvest_pstore", "collect_pstore_evidence", "emergency_shell",
    "_kx_read_first", "_kx_hex",
    "start_dropbear", "start_ssh_channel", "configure_ncm_address",
    "channel_marker",
    # non-command tokens the naive scan picks up: case-pattern stems
    # (efi_pstore/pstore), inline function-header comments
    # (copies/rc1/rc0/marks), arithmetic assignment (i), marker
    # strings (onyx)
    "efi_pstore", "pstore", "copies", "rc1", "rc0", "marks", "i",
    "onyx"])
unknown = set()
for code in (init_code, gadget_code):
    code = re.sub(r'"[^"]*"', '""', code)      # drop string literals
    code = re.sub(r"'[^']*'", "''", code)
    for tok in re.findall(r"(?:^|[;|&]\s*|\$\(\s*|!\s+)([a-z_][a-z0-9_-]*)", code, re.M):
        if tok not in KNOWN and not tok.startswith(("_kx_", "_lk_")):
            unknown.add(tok)
chk("inventory:no-unlisted-command-tokens", not unknown, f"unknown={sorted(unknown)}")

# --- PATH discipline (LK fix: asserted as fixed-state facts) ---
_PATH_LINE = "PATH=/bin:/usr/bin:/sbin:/usr/sbin"
chk("path:init-sets-explicit-PATH",
    _PATH_LINE in init_code and "export PATH" in init_code
    and init_code.index(_PATH_LINE) < init_code.index('mkdir -p "$STATE"'))
chk("path:gadget-sets-explicit-PATH",
    _PATH_LINE in gadget_code and "export PATH" in gadget_code
    and gadget_code.index(_PATH_LINE) < gadget_code.index("mount -t configfs"))
chk("path:dropbear-invoked-bare",
    re.search(r"^\s+dropbear -p 2222", init_code, re.M) is not None
    and "/usr/sbin/dropbear" not in init_code)
chk("path:dropbearkey-invoked-bare",
    re.search(r"^\s+dropbearkey -t", init_code, re.M) is not None)
chk("path:ip-invoked-bare", re.search(r"^\s+ip addr add", init_code, re.M) is not None)
chk("wiring:dropbear-staged-usr-sbin", "/usr/sbin/dropbear" in WIRING)
chk("wiring:ip-in-staging-table",
    "| `/bin/ip`" in WIRING.split("### 4.1")[1].split("### 4.2")[0])
chk("shebang:bin-sh", INIT.startswith("#!/bin/sh") and GADGET.startswith("#!/bin/sh"))
chk("gadget:invoked-by-absolute-path", "/etc/onyx/onyx-usb-gadget.sh" in init_code)

# --- synthetic missing-tool degradation ---
_begin = INIT.index("# === KX pstore evidence functions")
_end = INIT.index("# === end KX pstore evidence functions ===")
FUNCS = INIT[_begin:_end]

def stub_path(td, omit):
    """PATH dir with host tools symlinked except `omit`."""
    bindir = td / ("bin-" + "-".join(sorted(omit)) if omit else "bin-full")
    bindir.mkdir(parents=True, exist_ok=True)
    for tool in ["mkdir", "cp", "wc", "tr", "cut", "cat", "ls", "grep",
                 "head", "dmesg", "od", "sha256sum", "sleep", "mount", "ln"]:
        if tool in omit:
            continue
        src = shutil.which(tool)
        if src and not (bindir / tool).exists():
            (bindir / tool).symlink_to(src)
    return str(bindir)

def run_harness(td, body, omit):
    h = td / "harness.sh"
    h.write_text("#!/bin/sh\nset -u\n" + FUNCS + body)
    env = {"PATH": stub_path(td, omit), "HOME": str(td)}
    r = subprocess.run(["/bin/sh", str(h)], capture_output=True, text=True, env=env)
    return r.returncode, r.stdout + r.stderr

with tempfile.TemporaryDirectory() as _td:
    td = Path(_td)
    src, state = td / "src", td / "state"
    src.mkdir(); state.mkdir()
    (src / "console-ramoops-0").write_bytes(b"console-bytes")
    (td / "reg").write_bytes(bytes.fromhex("00000000a3500000"))

    body = f'''
harvest_pstore "{src}" "{state}/pstore" "{state}/manifest.tsv"; echo "harvest_rc=$?"
echo "hex=$(_kx_hex "{td}/reg")"
'''
    # full tools: hash present, hex present
    rc, out = run_harness(td, body, omit=set())
    man = (state / "manifest.tsv").read_text()
    chk("degrade:full-tools-hash-and-hex",
        rc == 0 and "UNAVAILABLE" not in man and "hex=00000000a3500000" in out, out.strip()[-120:])

    # sha256sum missing: UNAVAILABLE, copy still ok, rc 0 (explicit degrade)
    rc, out = run_harness(td, body, omit={"sha256sum"})
    man = (state / "manifest.tsv").read_text()
    chk("degrade:no-sha256sum-UNAVAILABLE-copy-ok",
        rc == 0 and "\tUNAVAILABLE\tyes" in man and "harvest_rc=0" in out)

    # LK: od missing -> UNAVAILABLE (never empty string); present
    # empty file -> EMPTY; absent file -> MISSING. Three-way distinct.
    rc, out = run_harness(td, body, omit={"od"})
    chk("degrade:no-od-hex-UNAVAILABLE",
        rc == 0 and "hex=UNAVAILABLE" in out
        and re.search(r"^hex=$", out, re.M) is None, out.strip()[-120:])
    (td / "empty-prop").write_bytes(b"")
    body_hex = f'''
echo "hex_empty=$(_kx_hex "{td}/empty-prop")"
echo "hex_missing=$(_kx_hex "{td}/no-such-prop")"
'''
    rc, out = run_harness(td, body_hex, omit=set())
    chk("degrade:hex-empty-vs-missing",
        rc == 0 and "hex_empty=EMPTY" in out and "hex_missing=MISSING" in out)

    # --- LK channel degradation: extract LK function block, stub tools ---
    _lk_begin = INIT.index("# === LK channel degradation functions")
    _lk_end = INIT.index("# === end LK channel degradation functions ===")
    LK_FUNCS = INIT[_lk_begin:_lk_end]
    chk("lk:marker-literals-in-init",
        all(s in init_code for s in
            ["mark S1-NOSSH", '"S2-NOIP"', '"S2-NOSSH"', '"S2-NOSSH-NOIP"',
             "channel-status.txt"]))
    chk("lk:address-verify-before-final-mark",
        init_code.index("configure_ncm_address /sys/class/net")
        < init_code.index('mark "$(channel_marker'))
    chk("lk:ramonly-marker-keeps-degradation",
        'mark "$(channel_marker "$SSH_OK" "$IP_OK")-RAMONLY"' in init_code)

    def run_lk(body, path, extra_env=None):
        h = td / "lk-harness.sh"
        h.write_text("#!/bin/sh\nset -u\n"
                     'log() { echo "log: $*"; }\n'
                     'mark() { echo "mark $1"; }\n'
                     + LK_FUNCS + body)
        env = {"PATH": path, "HOME": str(td)}
        if extra_env:
            env.update(extra_env)
        r = subprocess.run(["/bin/sh", str(h)], capture_output=True,
                           text=True, env=env)
        return r.returncode, r.stdout + r.stderr

    def stub_bin(name, scripts):
        d = td / name
        d.mkdir(parents=True, exist_ok=True)
        for fname, text in scripts.items():
            p = d / fname
            p.write_text(text)
            p.chmod(0o755)
        return str(d)

    _key_stub = ("#!/bin/sh\n"
                 'while [ $# -gt 0 ]; do\n'
                 '  if [ "$1" = -f ]; then printf "stub-host-key\\n" > "$2"; fi\n'
                 "  shift\ndone\nexit 0\n")
    ssh_body = f'''
start_ssh_channel "{td}/hostkey" "{td}"; echo "ssh_rc=$?"
echo "continued=yes"
'''
    # dropbear/dropbearkey missing: rc1 + S1-NOSSH mark, flow continues
    rc, out = run_lk(ssh_body, stub_path(td, {"od"}))
    chk("degrade:no-dropbear-S1-NOSSH",
        rc == 0 and "ssh_rc=1" in out and "mark S1-NOSSH" in out
        and "continued=yes" in out, out.strip()[-160:])
    # dropbear present and starts: rc0, no NOSSH mark
    good_ssh = stub_bin("bin-ssh-good", {
        "dropbearkey": _key_stub, "dropbear": "#!/bin/sh\nexit 0\n"})
    rc, out = run_lk(ssh_body, good_ssh + ":" + stub_path(td, set()))
    chk("degrade:dropbear-good-rc0-no-marker",
        rc == 0 and "ssh_rc=0" in out and "S1-NOSSH" not in out)
    # dropbear present but fails to start: rc1 + S1-NOSSH
    bad_ssh = stub_bin("bin-ssh-bad", {
        "dropbearkey": _key_stub, "dropbear": "#!/bin/sh\nexit 1\n"})
    rc, out = run_lk(ssh_body, bad_ssh + ":" + stub_path(td, set()))
    chk("degrade:dropbear-start-fail-S1-NOSSH",
        rc == 0 and "ssh_rc=1" in out and "mark S1-NOSSH" in out)

    net = td / "net"
    (net / "usb0").mkdir(parents=True)
    ip_body = f'''
configure_ncm_address "{net}" 172.16.42.1/24; echo "ip_rc=$?"
echo "marker11=$(channel_marker 1 1)"
echo "marker10=$(channel_marker 1 0)"
echo "marker01=$(channel_marker 0 1)"
echo "marker00=$(channel_marker 0 0)"
'''
    # ip missing: configure fails; marker table degraded forms exact
    rc, out = run_lk(ip_body, stub_path(td, {"od"}))
    chk("degrade:no-ip-configure-fails",
        rc == 0 and "ip_rc=1" in out, out.strip()[-160:])
    chk("lk:channel-marker-table",
        all(s in out for s in ["marker11=S2", "marker10=S2-NOIP",
                               "marker01=S2-NOSSH",
                               "marker00=S2-NOSSH-NOIP"]))

    def ip_stub(mode):
        return stub_bin(f"bin-ip-{mode}", {"ip": f'''#!/bin/sh
case "$1 $2" in
  "addr add")
    [ "{mode}" = eexist ] && exit 2
    [ "{mode}" = noaddr ] || printf '%s\\n' "$3" > "$STUB_STATE/$5.addr"
    exit 0 ;;
  "link set") exit 0 ;;
  "addr show")
    if [ -f "$STUB_STATE/$4.addr" ]; then
      echo "    inet $(cat "$STUB_STATE/$4.addr") scope global $4"
    elif [ "{mode}" = eexist ]; then
      echo "    inet 172.16.42.1/24 scope global $4"
    fi
    exit 0 ;;
esac
exit 1
'''})

    for mode, want in [("good", "ip_rc=0"), ("noaddr", "ip_rc=1"),
                       ("eexist", "ip_rc=0")]:
        state_dir = td / f"ip-state-{mode}"
        state_dir.mkdir()
        rc, out = run_lk(ip_body,
                         ip_stub(mode) + ":" + stub_path(td, set()),
                         {"STUB_STATE": str(state_dir)})
        chk(f"degrade:ip-{mode}-readback", rc == 0 and want in out,
            out.strip()[-160:])
    # no usb interface at all: fails even with a working ip
    empty_net = td / "net-empty"
    empty_net.mkdir()
    state_dir = td / "ip-state-nousb"
    state_dir.mkdir()
    rc, out = run_lk(
        f'configure_ncm_address "{empty_net}" 172.16.42.1/24; '
        'echo "ip_rc=$?"\n',
        ip_stub("good") + ":" + stub_path(td, set()),
        {"STUB_STATE": str(state_dir)})
    chk("degrade:no-usb-interface-configure-fails",
        rc == 0 and "ip_rc=1" in out)

print(f"stage1 applets audit: {'PASS' if not fails else 'FAIL ' + str(fails)}")
sys.exit(1 if fails else 0)
