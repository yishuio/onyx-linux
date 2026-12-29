#!/usr/bin/env python3
# UNVERIFIED / NOT FLASHABLE / HOST-SIDE ONLY.
# ONYX-LINUX probe-image packaging draft: deterministic initrd (newc cpio)
# assembly, UKI (PE/COFF section) assembly onto a supplied aarch64 EFI stub,
# systemd-boot entry draft generation, and static acceptance of all three.
#
# Hard boundaries:
#   - Never calls adb/fastboot, never touches a device/partition, no network.
#   - Never overwrites an existing output; output names must contain
#     "UNVERIFIED" (fail-closed naming discipline).
#   - No .dtb/.dtbauto section is ever emitted or accepted: onyx DT must come
#     only from the firmware EFI_DTB_TABLE_GUID configuration table
#     (docs/boot-chain/HANDOFF_DESIGN.md SS0/SS12.4; EFI_ARMSTUB_DTB_LOADER off).
#   - initrd compression whitelist: none/gzip only in this draft. The GKI
#     baseline also allows lz4/zstd, but XZ/bzip2/LZMA/LZO are explicitly off
#     (HANDOFF_DESIGN SS12.3 note) and are rejected here by name and by magic.
#   - A signed stub (Authenticode certificate table present) is rejected:
#     appending sections would invalidate the signature; re-signing is a
#     separate decision, not done silently here.
#   - Passing acceptance proves host-side format/logic invariants only.
#     It does NOT prove the stub runs on onyx, DT is published, LoadFile2 /
#     UKI .initrd is consumed, or ExitBootServices succeeds. RAM-only probe
#     still needs backup gates + explicit user authorisation bound to hashes.
#
# UKI format basis: UAPI.5 Unified Kernel Images (PE/COFF, Subsystem 0x0A,
# .linux required, canonical section order .linux/.osrel/.cmdline/.initrd).
# .cmdline is ASCII-only in this draft (printable ASCII 0x20-0x7E plus the
# space separator; enforced on assembly and on acceptance, byte-level).
# That removes non-ASCII encoding variance (UTF-8 multibyte, fullwidth /
# homoglyph punctuation, UTF-16-with-NULs) from the probe cmdline, but it
# does NOT by itself prove which encoding the chosen systemd-stub version
# expects for the section; that MUST still be cross-checked against that
# stub before any real assembly is trusted (recorded in manifest).
#
# Authorized-keys single-source injection (KEY_INJECTION_2026-12-24.md
# SS3 transition period + SS4 L3 + SS5 manifest, BD section 8 item 4):
# --authorized-keys <path> points at the sole source of truth
# (proposed nixos/hosts/onyx-minimal/authorized-keys.txt). The source
# is L1-validated by the sibling check-authorized-keys.py (imported,
# never re-implemented here; missing validator = fail-closed),
# injected byte-equal as /etc/onyx/authorized_keys (0644) by
# assemble-initrd -- a staging tree already carrying any
# authorized_keys file is REJECTED as a second, hand-copied source --
# and rechecked byte-equal (L3) in the finished initrd / UKI .initrd
# section by assemble-initrd, assemble-uki and accept-uki. Source
# SHA256 + per-key fingerprints go into the JSON manifest. Key
# login is required BY DEFAULT (line MV, closing the MT section
# 0.2/D residual where omitting both flags silently assembled a
# keyless probe image, rc=0): assemble-initrd, assemble-uki and
# accept-uki all refuse to run without --authorized-keys, and
# --require-authorized-keys alone does not supply a key (a
# hand-copied authorized_keys already in staging / the initrd
# does not satisfy the sole-source rule either). The flag is
# retained as an explicit, redundant spelling for existing call
# sites; there is deliberately no no-key opt-out. No key is ever
# generated, defaulted, placeholdered or shared here; an
# empty/invalid source refuses assembly.
#
# Directory-mode + login-prerequisite assertions (DROPBEAR_KEYS
# SS3/SS5/SS6, line CH gap): dropbear checkpubkeyperms walks
# /etc/onyx/authorized_keys, /etc/onyx and /etc and refuses login
# if any is group/other-writable or not owned by root/login user
# -- a staging tree pre-carrying etc/ or etc/onyx/ at 0775 would
# assemble green and then refuse every key at probe time. So a
# pre-existing parent dir must be exactly 0755 at injection, and
# L3 re-asserts both dirs (present, directory, exactly 0755,
# uid/gid 0 when owners are known -- foreign initrds included)
# on the finished product. Key login also needs more than the
# key file (CH SS5): whenever keys are injected (or key login is
# required), staging must explicitly carry /etc/passwd with a
# single locked-password root entry (uid/gid 0, home /root,
# shell /bin/sh), /root as a directory, /bin/sh present, and
# /etc/shells either absent (default table) or listing /bin/sh.
# This script never synthesises passwd/shells/home -- a missing
# item refuses assembly so the staging checklist is completed
# deliberately, not assumed from busybox. Static assertions only:
# they do not prove dropbear starts or accepts the key (CH SS6
# host smoke still pending).
import argparse
import base64
import gzip
import importlib.util
import hashlib
import io
import json
import os
import shlex
import stat
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

MACHINE_AA64 = 0xAA64
SUBSYSTEM_EFI_APPLICATION = 0x0A
CANONICAL_ORDER = [".linux", ".osrel", ".cmdline", ".initrd", ".uname"]
FORBIDDEN_SECTIONS = {".dtb", ".dtbauto", ".efifw", ".ucode", ".splash"}
# cmdline tokens that must never be baked into a probe UKI/entry: Android
# session state, DT/initrd/ACPI/memory overrides (HANDOFF_DESIGN SS3.3/SS12).
FORBIDDEN_CMDLINE_PREFIXES = (
    "androidboot.", "android.", "verity", "dm=", "skip_initramfs",
    "initrd=", "dtb=", "acpi=", "mem=", "memmap=", "reserved_mem=", "efi=",
    "root=",  # rootfs location is stage-1 policy, not a baked ABL residual
)
ALLOWED_COMPRESSION = ("none", "gzip")
# BD SS3: the one installed location stage1 reads (dropbear -D semantics
# still unverified -- BD SS1/SS9; this fixes the file location only).
AUTHORIZED_KEYS_PATH = "etc/onyx/authorized_keys"
# CH SS3: parent dirs dropbear permission-checks; exact 0755 is
# stricter than dropbear's not-group/other-writable rule, chosen
# for deterministic packaging (a 0700 etc/onyx is refused here
# even though root login might survive it -- fix staging).
AUTHORIZED_KEYS_DIRS = ("etc", "etc/onyx")
AUTHORIZED_KEYS_DIR_MODE = 0o755
# CH SS5 login prerequisites (stage1 root key login, -s -g, no -w).
PASSWD_PATH = "etc/passwd"
SHELLS_PATH = "etc/shells"
ROOT_HOME_PATH = "root"
ROOT_HOME = "/root"
ROOT_SHELL = "/bin/sh"
ROOT_SHELL_PATH = "bin/sh"
# Locked-password placeholders only: empty means passwordless,
# a real hash would contradict the key-only design (BD SS2).
PASSWD_LOCKED_FIELDS = {"x", "!", "*"}
# Magic-based rejection even if the caller mislabels the format.
BAD_INITRD_MAGICS = {
    b"\xfd7zXZ\x00": "xz (explicitly off in GKI baseline)",
    b"BZh": "bzip2 (explicitly off in GKI baseline)",
    b"\x5d\x00\x00": "lzma-alone (explicitly off in GKI baseline)",
    b"\x89LZO": "lzo (explicitly off in GKI baseline)",
}


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def fail(msg: str) -> int:
    print(json.dumps({"verdict": "REJECT", "unverified": True, "error": msg},
                     indent=2, ensure_ascii=False))
    return 2


# MV: key login is the default, not an opt-in. Every probe-image
# entry point (assemble-initrd / assemble-uki / accept-uki) must
# be handed the sole authorized-keys source; there is no flag
# that waives this, so a keyless probe image cannot be produced
# (or accepted) by merely forgetting the flags (MT D residual).
KEY_SOURCE_REQUIRED = (
    "authorized-keys source required by default: pass "
    "--authorized-keys <sole source> (key login is not optional "
    "for a probe image; --require-authorized-keys alone supplies "
    "no key, a pre-existing hand-copied authorized_keys does not "
    "satisfy the sole-source rule, and there is no no-key opt-out)")

# 2026-12-25 single-source wiring: the canonical sole source now
# exists in-tree; omitting --authorized-keys resolves to it instead
# of failing, so stage1/probe packaging reads the same txt the
# flake reads. An explicit path still wins (synthetic tests, key
# rotation staging) and is recorded in the manifest; if the
# canonical file is absent the old fail-closed refusal stands.
CANONICAL_AUTHORIZED_KEYS = (
    Path(__file__).resolve().parent.parent
    / "nixos/hosts/onyx-minimal/authorized-keys.txt")


def resolve_authorized_keys(a) -> bool:
    """Fill a.authorized_keys from the canonical txt when omitted."""
    if a.authorized_keys:
        return True
    if CANONICAL_AUTHORIZED_KEYS.is_file() \
            and not CANONICAL_AUTHORIZED_KEYS.is_symlink():
        a.authorized_keys = str(CANONICAL_AUTHORIZED_KEYS)
        return True
    return False


def align_up(x: int, a: int) -> int:
    return (x + a - 1) // a * a


def check_output_path(p: Path) -> str | None:
    if "UNVERIFIED" not in p.name:
        return f"output name must contain UNVERIFIED: {p.name}"
    if p.exists():
        return f"refusing to overwrite existing output: {p}"
    if not p.parent.is_dir():
        return f"output directory does not exist: {p.parent}"
    return None


# ------------------------------------------------------------------ cmdline
def validate_cmdline(cmdline: str) -> list[str]:
    """Return list of problems; empty means acceptable for a probe draft.

    Rules (HANDOFF_DESIGN SS12.2): loader/UKI cmdline, when non-empty,
    wholly overrides firmware bootargs, so it must be self-contained:
    non-empty and carrying its own console=. Forbidden prefixes above.
    Quoted tokens containing whitespace are rejected (smuggling guard,
    SS3.3): a token that re-splits into extra parameters is not allowed.
    ASCII-only: every character must be printable ASCII (0x20-0x7E, space
    included as the token separator). Non-ASCII (CJK, accented, emoji,
    fullwidth/homoglyph punctuation), DEL (0x7F) and control characters
    (incl. tab/newline/NUL, e.g. a UTF-16-encoded cmdline pasted as text)
    are rejected, so the baked .cmdline bytes carry no encoding variance.
    """
    problems = []
    if not cmdline.strip():
        return ["cmdline empty: firmware bootargs would silently take over"]
    non_ascii = [(i, c) for i, c in enumerate(cmdline)
                 if not 0x20 <= ord(c) <= 0x7E]
    if non_ascii:
        shown = ", ".join(f"U+{ord(c):04X} at {i}" for i, c in non_ascii[:8])
        problems.append(
            f"cmdline is not ASCII-only (printable 0x20-0x7E required): {shown}"
            + (" ..." if len(non_ascii) > 8 else ""))
    try:
        tokens = shlex.split(cmdline)
    except ValueError as e:
        return [f"cmdline unparseable ({e}): fail-closed"]
    if not tokens:
        problems.append("cmdline has no tokens")
    for tok in tokens:
        if any(c.isspace() for c in tok):
            problems.append(f"token contains whitespace (smuggling risk): {tok!r}")
        low = tok.lower()
        for pre in FORBIDDEN_CMDLINE_PREFIXES:
            if low.startswith(pre):
                problems.append(f"forbidden cmdline token: {tok!r}")
    if not any(t.startswith("console=") for t in tokens):
        problems.append("cmdline lacks console= (must be self-contained; "
                        "built-in console=ttynull cannot be deleted, SS12.3)")
    return problems


# ------------------------------------------------------------------ initrd
def build_newc(entries: list[tuple[str, int, bytes]]) -> bytes:
    """Deterministic newc cpio. entries: (name, mode, data), pre-sorted.

    uid/gid 0, mtime 0, inode assigned sequentially, no hardlink games.
    Directories are explicit entries with empty data.
    """
    out = io.BytesIO()
    for i, (name, mode, data) in enumerate(entries, start=1):
        name_b = name.encode() + b"\x00"
        fields = [i, mode, 0, 0, 1, 0, len(data), 0, 0, 0, 0, len(name_b), 0]
        hdr = b"070701" + b"".join(b"%08x" % (f & 0xFFFFFFFF) for f in fields)
        out.write(hdr)
        out.write(name_b)
        out.write(b"\x00" * ((4 - (len(hdr) + len(name_b)) % 4) % 4))
        out.write(data)
        out.write(b"\x00" * ((4 - len(data) % 4) % 4))
    # Trailer
    name_b = b"TRAILER!!!\x00"
    fields = [0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, len(name_b), 0]
    hdr = b"070701" + b"".join(b"%08x" % f for f in fields)
    out.write(hdr + name_b)
    out.write(b"\x00" * ((4 - (len(hdr) + len(name_b)) % 4) % 4))
    # Pad to 512B block like conventional initramfs images.
    out.write(b"\x00" * ((512 - out.tell() % 512) % 512))
    return out.getvalue()


def parse_newc_detailed(data: bytes) -> list[tuple[str, int, bytes, int, int]]:
    """parse_newc plus (uid, gid) per entry (CH SS3 owner check:
    our own newc is uid/gid 0 by construction, a foreign initrd
    must be measured, not assumed)."""
    entries, off = [], 0
    while True:
        if off + 110 > len(data) or data[off:off + 6] != b"070701":
            raise ValueError(f"bad newc header at offset {off}")
        fields = [int(data[off + 6 + 8 * i:off + 14 + 8 * i], 16) for i in range(13)]
        _ino, mode, uid, gid, _nlink, _mtime, size = fields[:7]
        namesize = fields[11]
        name = data[off + 110:off + 110 + namesize - 1].decode()
        body = off + 110 + namesize
        body += (4 - (110 + namesize) % 4) % 4
        payload = data[body:body + size]
        if len(payload) != size:
            raise ValueError("truncated newc payload")
        off = body + size + ((4 - size % 4) % 4)
        if name == "TRAILER!!!":
            return entries
        entries.append((name, mode, payload, uid, gid))


def parse_newc(data: bytes) -> list[tuple[str, int, bytes]]:
    return [(n, m, d) for n, m, d, _u, _g in parse_newc_detailed(data)]


def collect_staging(root: Path) -> tuple[list[tuple[str, int, bytes]], list[str]]:
    """Collect a staging tree deterministically; reject unsafe entries."""
    entries: list[tuple[str, int, bytes]] = []
    problems: list[str] = []
    for p in sorted(root.rglob("*"), key=lambda q: q.relative_to(root).as_posix()):
        rel = p.relative_to(root).as_posix()
        if rel.startswith("/") or ".." in Path(rel).parts:
            problems.append(f"unsafe path: {rel}")
            continue
        st = p.lstat()
        mode = stat.S_IMODE(st.st_mode)
        if mode & 0o6000:
            problems.append(f"setuid/setgid not allowed in probe initrd: {rel}")
        if p.is_symlink():
            target = os.readlink(p)
            if os.path.isabs(target):
                problems.append(f"absolute symlink target rejected: {rel} -> {target}")
            entries.append((rel, stat.S_IFLNK | 0o777, target.encode()))
        elif p.is_dir():
            entries.append((rel, stat.S_IFDIR | (mode & 0o777), b""))
        elif p.is_file():
            entries.append((rel, stat.S_IFREG | (mode & 0o777), p.read_bytes()))
        else:
            problems.append(f"special file rejected (device/fifo/socket): {rel}")
    entries.sort(key=lambda e: e[0])
    return entries, problems


def check_initrd_entries(entries, require_marker: str | None,
                         require_authorized_keys: bool) -> list[str]:
    problems = []
    names = [n for n, _m, _d in entries]
    if len(names) != len(set(names)):
        problems.append("duplicate initrd entry names")
    by_name = {n: (m, d) for n, m, d in entries}
    if "init" not in by_name:
        problems.append("initrd lacks /init")
    elif not (by_name["init"][0] & 0o111):
        problems.append("/init is not executable")
    if require_marker is not None:
        got = by_name.get("onyx-probe-marker", (0, b""))[1].decode(errors="replace").strip()
        if got != require_marker:
            problems.append(f"probe marker mismatch: want {require_marker!r} got {got!r} "
                            "(content-marker probe identity, HANDOFF_DESIGN SS4.2)")
    if require_authorized_keys:
        # Any authorized_keys file present must be non-empty; absence is a
        # problem only when the caller requires key login (stage-1 parks
        # fail-closed on empty keys, so an empty file is a packaging bug).
        found = [(n, d) for n, _m, d in entries if n.endswith("authorized_keys")]
        if not found:
            problems.append("no authorized_keys in initrd but key login required")
        elif all(not d.strip() for _n, d in found):
            problems.append("authorized_keys present but empty (stage-1 would park)")
    return problems


# ------------------------------------------- authorized-keys (BD L1+L3)
def load_authorized_keys_source(path: str):
    """L1-validate the single key source via the sibling validator.

    Returns (source_bytes, manifest_dict, problems). Fail-closed on
    every path: missing validator, missing/symlink source, or any L1
    error refuses assembly -- the packaging script never weakens or
    re-implements L1 (BD SS4).
    """
    validator_path = Path(__file__).resolve().parent / "check-authorized-keys.py"
    if not validator_path.is_file():
        return b"", {}, [f"L1 validator not found beside this script: "
                         f"{validator_path} (fail-closed, BD SS4)"]
    try:
        spec = importlib.util.spec_from_file_location(
            "onyx_check_authorized_keys", validator_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        result = mod.validate_path(path)
    except Exception as e:  # broken validator must not wave keys through
        return b"", {}, [f"L1 validator failed to run ({e}); fail-closed"]
    if result.get("status") != "PASS":
        detail = "; ".join(
            f"line {e['line']} [{e['code']}] {e['message']}"
            for e in result.get("errors", [])) or "unknown L1 failure"
        return b"", {}, [f"authorized-keys source rejected by L1: {detail}"]
    data = Path(path).read_bytes()
    if sha256(data) != result.get("source_sha256"):
        return b"", {}, ["authorized-keys source changed during L1 "
                         "validation (hash mismatch); fail-closed"]
    manifest = {
        "source": str(path),
        "source_sha256": result["source_sha256"],
        "derivation": "byte-equal",
        "installed_path": "/" + AUTHORIZED_KEYS_PATH,
        "installed_mode": "0644",
        "key_count": result["key_count"],
        "keys": [{"type": k["type"], "bits": k["bits"],
                  "comment": k["comment"],
                  "fingerprint": k["fingerprint"]}
                 for k in result["keys"]],
        "l1_warnings": result.get("warnings", []),
        # BD SS5 design constants, recorded for the probe log; this
        # script does not verify sudo mode or that dropbear reads
        # the installed path (BD SS1/SS9 unverified items).
        "sudo_mode_design": "key-only (unverified by this script)",
        "ssh_ports_design": {"stage1_dropbear": 2222, "stage2_openssh": 22},
    }
    return data, manifest, []


def check_authorized_keys_dirs(entries, owners=None,
                               require_present: bool = True) -> list[str]:
    """CH SS3 directory-mode assertion for /etc and /etc/onyx.

    require_present=False is the injection-time form: absent dirs
    will be created 0755, but a pre-existing dir must already be
    exactly 0755 (0775 would make dropbear refuse every key).
    owners, when given, maps name -> (uid, gid) from the product
    archive; both dirs must be root-owned. Without owners (input
    entry list) ownership is uid/gid 0 by newc construction.
    """
    problems = []
    by_name = {n: m for n, m, _d in entries}
    for d in AUTHORIZED_KEYS_DIRS:
        if d not in by_name:
            if require_present:
                problems.append(f"L3: /{d} missing from product "
                                "(dropbear -D /etc/onyx needs both dirs)")
            continue
        mode = by_name[d]
        if not stat.S_ISDIR(mode):
            problems.append(f"/{d} exists but is not a directory")
            continue
        if stat.S_IMODE(mode) != AUTHORIZED_KEYS_DIR_MODE:
            problems.append(
                f"/{d} mode {oct(stat.S_IMODE(mode))} != 0o755: "
                "dropbear checkpubkeyperms refuses group/other-"
                "writable key-path dirs, and packaging requires "
                "exact 0755 -- fix staging, do not relax (CH SS3)")
        if owners is not None and d in owners and owners[d] != (0, 0):
            problems.append(f"/{d} owned by uid/gid {owners[d]} != (0, 0) "
                            "(dropbear requires root/login-user owner)")
    return problems


def check_login_prerequisites(entries, owners=None) -> list[str]:
    """CH SS5 staging checklist, enforced whenever key login is
    packaged: /etc/passwd root entry, /etc/shells choice, /root
    home, /bin/sh. Nothing is synthesised here; absence refuses
    assembly. Does not prove dropbear accepts the login."""
    problems = []
    by_name = {n: (m, d) for n, m, d in entries}

    def regular_not_writable(path):
        mode, data = by_name[path]
        if not stat.S_ISREG(mode):
            problems.append(f"/{path} is not a regular file "
                            "(symlink/etc. not accepted in probe staging)")
            return None
        if stat.S_IMODE(mode) & 0o022:
            problems.append(f"/{path} mode {oct(stat.S_IMODE(mode))} is "
                            "group/other-writable")
        if not stat.S_IMODE(mode) & 0o444:
            problems.append(f"/{path} mode {oct(stat.S_IMODE(mode))} is "
                            "not readable (dropbear seteuids to login user)")
        if owners is not None and path in owners and owners[path] != (0, 0):
            problems.append(f"/{path} owned by uid/gid {owners[path]} != (0, 0)")
        return data

    if PASSWD_PATH not in by_name:
        problems.append(
            "no /etc/passwd in initrd but key login packaged: root "
            "entry (uid/gid 0, home /root, shell /bin/sh) must be "
            "explicit in staging, not assumed from busybox (CH SS5.1)")
    else:
        data = regular_not_writable(PASSWD_PATH)
        if data is not None:
            try:
                text = data.decode("ascii")
            except UnicodeDecodeError:
                problems.append("/etc/passwd is not ASCII text")
                text = ""
            roots, seen_names, seen_uid0 = [], set(), []
            for lineno, line in enumerate(text.splitlines(), 1):
                if not line.strip() or line.startswith("#"):
                    continue
                fields = line.split(":")
                if len(fields) != 7:
                    problems.append(f"/etc/passwd line {lineno}: "
                                    f"{len(fields)} fields, want 7")
                    continue
                name, pw, uid, gid, _gecos, home, shell = fields
                if name in seen_names:
                    problems.append(f"/etc/passwd line {lineno}: "
                                    f"duplicate user {name!r}")
                seen_names.add(name)
                if not (uid.isdigit() and gid.isdigit()):
                    problems.append(f"/etc/passwd line {lineno}: "
                                    "non-numeric uid/gid")
                    continue
                if int(uid) == 0 and name != "root":
                    seen_uid0.append(name)
                if name == "root":
                    roots.append((lineno, pw, int(uid), int(gid), home, shell))
            if seen_uid0:
                problems.append(f"/etc/passwd: non-root uid-0 user(s) "
                                f"{seen_uid0} refused in probe image")
            if len(roots) != 1:
                problems.append(f"/etc/passwd: {len(roots)} root entries, "
                                "want exactly 1")
            else:
                _ln, pw, uid, gid, home, shell = roots[0]
                if pw not in PASSWD_LOCKED_FIELDS:
                    problems.append(
                        "/etc/passwd root password field must be a locked "
                        "placeholder (x/!/*): empty is passwordless and a "
                        "hash contradicts key-only login (CH SS5.1/BD SS2)")
                if (uid, gid) != (0, 0):
                    problems.append(f"/etc/passwd root uid/gid {(uid, gid)} "
                                    "!= (0, 0)")
                if home != ROOT_HOME:
                    problems.append(f"/etc/passwd root home {home!r} != "
                                    f"{ROOT_HOME!r} (CH SS5.4)")
                if shell != ROOT_SHELL:
                    problems.append(f"/etc/passwd root shell {shell!r} != "
                                    f"{ROOT_SHELL!r} (CH SS5.1/SS5.2)")
    if SHELLS_PATH in by_name:
        data = regular_not_writable(SHELLS_PATH)
        if data is not None:
            lines = [l.strip() for l in
                     data.decode(errors="replace").splitlines()]
            if ROOT_SHELL not in lines:
                problems.append(f"/etc/shells present but lacks {ROOT_SHELL} "
                                "line: dropbear would reject the shell; "
                                "add it or omit /etc/shells (CH SS5.2)")
    # Absent /etc/shells is the registered alternative (default
    # table); login_prerequisites_manifest records which choice.
    if ROOT_HOME_PATH not in by_name:
        problems.append("no /root home directory in initrd "
                        "(passwd home must exist, CH SS5.4)")
    else:
        mode = by_name[ROOT_HOME_PATH][0]
        if not stat.S_ISDIR(mode):
            problems.append("/root exists but is not a directory")
        elif stat.S_IMODE(mode) & 0o022:
            problems.append(f"/root mode {oct(stat.S_IMODE(mode))} is "
                            "group/other-writable")
        if owners is not None and ROOT_HOME_PATH in owners \
                and owners[ROOT_HOME_PATH] != (0, 0):
            problems.append(f"/root owned by uid/gid "
                            f"{owners[ROOT_HOME_PATH]} != (0, 0)")
    if ROOT_SHELL_PATH not in by_name:
        problems.append(f"no /{ROOT_SHELL_PATH} in initrd but passwd "
                        "root shell points there (CH SS5.1)")
    else:
        mode = by_name[ROOT_SHELL_PATH][0]
        if stat.S_ISREG(mode) and not mode & 0o111:
            problems.append(f"/{ROOT_SHELL_PATH} is not executable")
        elif not (stat.S_ISREG(mode) or stat.S_ISLNK(mode)):
            problems.append(f"/{ROOT_SHELL_PATH} is neither file nor symlink")
    return problems


def login_prerequisites_manifest(entries) -> dict:
    """Record the CH SS5 choices actually packaged (probe log)."""
    by_name = {n: (m, d) for n, m, d in entries}
    out = {"passwd": None, "shells": "absent (default table)",
           "root_home_mode": None, "root_shell": ROOT_SHELL,
           "key_dirs": {d: (oct(stat.S_IMODE(by_name[d][0]))
                             if d in by_name else None)
                        for d in AUTHORIZED_KEYS_DIRS}}
    if PASSWD_PATH in by_name:
        mode, data = by_name[PASSWD_PATH]
        out["passwd"] = {"path": "/" + PASSWD_PATH,
                         "mode": oct(stat.S_IMODE(mode)),
                         "sha256": sha256(data)}
    if SHELLS_PATH in by_name:
        mode, data = by_name[SHELLS_PATH]
        out["shells"] = {"path": "/" + SHELLS_PATH,
                         "mode": oct(stat.S_IMODE(mode)),
                         "sha256": sha256(data)}
    if ROOT_HOME_PATH in by_name:
        out["root_home_mode"] = oct(stat.S_IMODE(by_name[ROOT_HOME_PATH][0]))
    return out


def inject_authorized_keys(entries, source: bytes):
    """Insert source byte-equal at AUTHORIZED_KEYS_PATH.

    Any pre-existing authorized_keys entry anywhere in staging is a
    hand-copied second source and is rejected (BD SS3 transition
    rule), even if its bytes happen to match. Parent dirs are added
    0755 when absent; a pre-existing parent dir must already be a
    directory at exactly 0755 (CH SS3), anything else is rejected
    rather than silently chmodded.
    """
    problems = []
    for name, _mode, _data in entries:
        if name == "authorized_keys" or name.endswith("/authorized_keys"):
            problems.append(
                f"staging already carries {name}: second key source "
                "forbidden -- remove it and inject via "
                "--authorized-keys only (BD SS3)")
    by_name = {n: m for n, m, _d in entries}
    problems += check_authorized_keys_dirs(entries, require_present=False)
    if problems:
        return entries, problems
    out = list(entries)
    for d in AUTHORIZED_KEYS_DIRS:
        if d not in by_name:
            out.append((d, stat.S_IFDIR | AUTHORIZED_KEYS_DIR_MODE, b""))
    out.append((AUTHORIZED_KEYS_PATH, stat.S_IFREG | 0o644, source))
    out.sort(key=lambda e: e[0])
    return out, []


def check_authorized_keys_l3(entries, source: bytes, owners=None) -> list[str]:
    """L3 post-assembly recheck (BD SS4): product, not input.

    The finished initrd must carry exactly one authorized_keys --
    at AUTHORIZED_KEYS_PATH, a regular 0644 file, byte-equal to
    the L1-validated source -- under /etc and /etc/onyx dirs at
    exactly 0755 (CH SS3). owners (name -> (uid, gid) measured
    from the product archive) additionally asserts root ownership
    of the file and both dirs, foreign initrds included; without
    it, ownership is uid/gid 0 by this script's newc construction.
    """
    problems = check_authorized_keys_dirs(entries, owners=owners)
    found = [(n, m, d) for n, m, d in entries
             if n == "authorized_keys" or n.endswith("/authorized_keys")]
    if not found:
        return problems + [f"L3: no authorized_keys in product; expected "
                           f"/{AUTHORIZED_KEYS_PATH} byte-equal to source"]
    for name, _m, _d in found:
        if name != AUTHORIZED_KEYS_PATH:
            problems.append(f"L3: stray authorized_keys at {name} "
                            "(only /etc/onyx/authorized_keys is derived)")
    exact = [(m, d) for n, m, d in found if n == AUTHORIZED_KEYS_PATH]
    if len(exact) != 1:
        problems.append(f"L3: {len(exact)} entries at "
                        f"/{AUTHORIZED_KEYS_PATH}, want exactly 1")
        return problems
    mode, data = exact[0]
    if not stat.S_ISREG(mode):
        problems.append("L3: /etc/onyx/authorized_keys is not a regular file")
    if stat.S_IMODE(mode) != 0o644:
        problems.append(f"L3: /etc/onyx/authorized_keys mode "
                        f"{oct(stat.S_IMODE(mode))} != 0o644 (BD SS3)")
    if data != source:
        problems.append(
            f"L3: /etc/onyx/authorized_keys bytes differ from source "
            f"(product sha256={sha256(data)} source sha256={sha256(source)}); "
            "stale or hand-copied keys refuse assembly (BD SS4/SS5)")
    if owners is not None and AUTHORIZED_KEYS_PATH in owners \
            and owners[AUTHORIZED_KEYS_PATH] != (0, 0):
        problems.append(f"L3: /{AUTHORIZED_KEYS_PATH} owned by uid/gid "
                        f"{owners[AUTHORIZED_KEYS_PATH]} != (0, 0)")
    return problems


def sniff_initrd(data: bytes) -> tuple[str, list[str]]:
    for magic, label in BAD_INITRD_MAGICS.items():
        if data.startswith(magic):
            return "forbidden", [f"initrd compression forbidden: {label}"]
    if data[:2] == b"\x1f\x8b":
        return "gzip", []
    if data[:6] == b"070701":
        return "none", []
    if data[:4] == b"\x28\xb5\x2f\xfd":
        return "zstd", ["zstd is GKI-allowed but not assembled/accepted by this "
                        "draft (whitelist none/gzip); extend deliberately"]
    if data[:4] == b"\x04\x22\x4d\x18":
        return "lz4", ["lz4 is GKI-allowed but not assembled/accepted by this "
                       "draft (whitelist none/gzip); extend deliberately"]
    return "unknown", ["unrecognised initrd format magic"]


def unpack_initrd(data: bytes) -> tuple[list, str, list[str]]:
    entries, _owners, fmt, problems = unpack_initrd_full(data)
    return entries, fmt, problems


def unpack_initrd_full(data: bytes):
    """unpack_initrd plus measured owners {name: (uid, gid)}."""
    fmt, problems = sniff_initrd(data)
    if problems:
        return [], {}, fmt, problems
    try:
        raw = gzip.decompress(data) if fmt == "gzip" else data
        detailed = parse_newc_detailed(raw)
        entries = [(n, m, d) for n, m, d, _u, _g in detailed]
        owners = {n: (u, g) for n, _m, _d, u, g in detailed}
        return entries, owners, fmt, []
    except Exception as e:  # corrupt archive: fail-closed, never partial
        return [], {}, fmt, [f"initrd unpack failed: {e}"]


def cmd_assemble_initrd(a) -> int:
    if not resolve_authorized_keys(a):
        return fail(KEY_SOURCE_REQUIRED)
    out = Path(a.out)
    if (err := check_output_path(out)):
        return fail(err)
    if a.compression not in ALLOWED_COMPRESSION:
        return fail(f"compression {a.compression!r} not in whitelist {ALLOWED_COMPRESSION}")
    root = Path(a.staging)
    if not root.is_dir():
        return fail(f"staging dir not found: {root}")
    entries, problems = collect_staging(root)
    key_manifest = None
    key_source = b""
    if a.authorized_keys:
        key_source, key_manifest, kprobs = \
            load_authorized_keys_source(a.authorized_keys)
        problems += kprobs
        if not kprobs:
            entries, iprobs = inject_authorized_keys(entries, key_source)
            problems += iprobs
    # Key login is required by default (MV); the source check at
    # entry guarantees a.authorized_keys is set here.
    key_login = True
    problems += check_initrd_entries(entries, a.marker, key_login)
    if key_login:
        # CH SS5: passwd/shells/home/shell checklist on staging;
        # dirs already asserted at injection.
        problems += check_login_prerequisites(entries)
    if problems:
        return fail("; ".join(problems))
    raw = build_newc(entries)
    if a.compression == "gzip":
        buf = io.BytesIO()
        with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0,
                           compresslevel=9) as gz:
            gz.write(raw)
        blob = buf.getvalue()
    else:
        blob = raw
    # Round-trip acceptance before anything is written.
    back, owners, fmt, probs = unpack_initrd_full(blob)
    if probs or [(n, m) for n, m, _ in back] != [(n, m) for n, m, _ in entries]:
        return fail(f"initrd round-trip failed: {probs}")
    if key_login:
        # L3 + CH SS5 on the finished product bytes, not inputs.
        l3 = check_login_prerequisites(back, owners)
        l3 += check_authorized_keys_l3(back, key_source, owners)
        if l3:
            return fail("; ".join(l3))
    out.write_bytes(blob)
    print(json.dumps({
        "verdict": "ASSEMBLED_UNVERIFIED", "unverified": True,
        "note": "Host-side draft only; not boot-tested; not flashable.",
        "initrd": str(out), "size_bytes": len(blob), "sha256": sha256(blob),
        "compression": fmt, "entries": len(entries),
        "entry_names": [n for n, _m, _d in entries],
        "marker": a.marker,
        "authorized_keys": key_manifest,
        "login_prerequisites": (login_prerequisites_manifest(entries)
                                if key_login else None),
    }, indent=2, ensure_ascii=False))
    return 0


# ------------------------------------------------------------------ PE/UKI
class PEError(ValueError):
    pass


def parse_pe(data: bytes) -> dict:
    if len(data) < 0x40 or data[:2] != b"MZ":
        raise PEError("missing MZ signature")
    e_lfanew, = struct.unpack_from("<I", data, 0x3C)
    if e_lfanew + 24 > len(data) or data[e_lfanew:e_lfanew + 4] != b"PE\x00\x00":
        raise PEError("missing PE signature")
    coff = e_lfanew + 4
    machine, nsec, _ts, _symptr, _nsym, opt_size, _chars = \
        struct.unpack_from("<HHIIIHH", data, coff)
    opt = coff + 20
    if opt + opt_size > len(data):
        raise PEError("optional header out of bounds")
    opt_magic, = struct.unpack_from("<H", data, opt)
    if opt_magic != 0x20B:
        raise PEError(f"not PE32+ (optional magic 0x{opt_magic:x})")
    sect_align, file_align = struct.unpack_from("<II", data, opt + 32)
    size_of_image, size_of_headers = struct.unpack_from("<II", data, opt + 56)
    subsystem, = struct.unpack_from("<H", data, opt + 68)
    num_dirs, = struct.unpack_from("<I", data, opt + 108)
    cert = (0, 0)
    if num_dirs > 4 and opt_size >= 112 + 5 * 8:
        cert = struct.unpack_from("<II", data, opt + 112 + 4 * 8)
    sec_table = opt + opt_size
    sections = []
    for i in range(nsec):
        off = sec_table + 40 * i
        if off + 40 > len(data):
            raise PEError("section table out of bounds")
        name = data[off:off + 8].split(b"\x00")[0].decode(errors="replace")
        vsize, vaddr, raw_size, raw_ptr = struct.unpack_from("<IIII", data, off + 8)
        sections.append({"name": name, "virtual_size": vsize, "virtual_address": vaddr,
                         "raw_size": raw_size, "raw_ptr": raw_ptr, "header_off": off})
    return {"e_lfanew": e_lfanew, "coff": coff, "opt": opt, "opt_size": opt_size,
            "machine": machine, "nsec": nsec, "section_alignment": sect_align,
            "file_alignment": file_align, "size_of_image": size_of_image,
            "size_of_headers": size_of_headers, "subsystem": subsystem,
            "cert_table": cert, "sec_table": sec_table, "sections": sections}


def section_bytes(data: bytes, sec: dict) -> bytes:
    return data[sec["raw_ptr"]:sec["raw_ptr"] + sec["virtual_size"]]


def check_kernel_image(kernel: bytes) -> list[str]:
    """arm64 Image header checks for the .linux payload (EFI stub kernel)."""
    problems = []
    if len(kernel) < 64:
        return ["kernel payload too small for arm64 Image header"]
    if kernel[56:60] != b"ARM\x64":
        problems.append("kernel lacks ARM\\x64 magic at offset 56")
    # PE/COFF header inside arm64 Image: MZ at 0, PE offset at 0x3c.
    if kernel[:2] != b"MZ":
        problems.append("kernel lacks MZ (EFI stub PE header) at offset 0")
    else:
        pe_off, = struct.unpack_from("<I", kernel, 0x3C)
        if pe_off + 6 > len(kernel) or kernel[pe_off:pe_off + 4] != b"PE\x00\x00":
            problems.append("kernel EFI stub PE signature missing")
        else:
            machine, = struct.unpack_from("<H", kernel, pe_off + 4)
            if machine != MACHINE_AA64:
                problems.append(f"kernel stub machine 0x{machine:x} != AA64")
    if kernel[:2] == b"\x1f\x8b":
        problems.append("kernel payload gzip-compressed (must be raw Image)")
    return problems


def assemble_uki(stub: bytes, payloads: list[tuple[str, bytes]]) -> bytes:
    """Append payload sections to a stub PE. Raises PEError fail-closed."""
    pe = parse_pe(stub)
    if pe["machine"] != MACHINE_AA64:
        raise PEError(f"stub machine 0x{pe['machine']:x} != AA64 (0xAA64)")
    if pe["subsystem"] != SUBSYSTEM_EFI_APPLICATION:
        raise PEError(f"stub subsystem {pe['subsystem']} != EFI application (0x0A)")
    if pe["cert_table"] != (0, 0):
        raise PEError("stub is signed (certificate table present); appending "
                      "sections would invalidate Authenticode -- rejected")
    existing = {s["name"] for s in pe["sections"]}
    bad = existing & FORBIDDEN_SECTIONS
    if bad:
        raise PEError(f"stub already carries forbidden section(s): {sorted(bad)}")
    names = [n for n, _ in payloads]
    if len(names) != len(set(names)):
        raise PEError("duplicate payload section names")
    for n in names:
        if n in FORBIDDEN_SECTIONS:
            raise PEError(f"forbidden section refused: {n} (DT only via config table)")
        if n in existing:
            raise PEError(f"section already present in stub: {n}")
        if len(n.encode()) > 8:
            raise PEError(f"section name too long: {n}")
    if names != sorted(names, key=lambda n: CANONICAL_ORDER.index(n)
                       if n in CANONICAL_ORDER else 99):
        raise PEError(f"payload sections not in canonical order: {names}")
    # Header slack: new section headers must fit before first raw data.
    first_raw = min([s["raw_ptr"] for s in pe["sections"] if s["raw_ptr"]] +
                    [pe["size_of_headers"] or len(stub)])
    table_end = pe["sec_table"] + 40 * pe["nsec"]
    if table_end + 40 * len(payloads) > first_raw:
        raise PEError(f"insufficient PE header slack for {len(payloads)} new "
                      f"section(s) (need {table_end + 40 * len(payloads)}, "
                      f"first raw data at {first_raw}); use ukify/objcopy "
                      "rebuild path instead -- not faked here")
    sect_align, file_align = pe["section_alignment"], pe["file_alignment"]
    if sect_align == 0 or file_align == 0 or sect_align & (sect_align - 1) \
            or file_align & (file_align - 1):
        raise PEError("stub alignments not powers of two")
    out = bytearray(stub)
    next_va = align_up(max([s["virtual_address"] + s["virtual_size"]
                            for s in pe["sections"]] + [sect_align]), sect_align)
    added_raw = 0
    for i, (name, blob) in enumerate(payloads):
        raw_ptr = align_up(len(out), file_align)
        out.extend(b"\x00" * (raw_ptr - len(out)))
        raw_size = align_up(len(blob), file_align)
        out.extend(blob)
        out.extend(b"\x00" * (raw_size - len(blob)))
        hdr = bytearray(40)
        hdr[:len(name)] = name.encode()
        struct.pack_into("<IIII", hdr, 8, len(blob), next_va, raw_size, raw_ptr)
        # IMAGE_SCN_CNT_INITIALIZED_DATA | IMAGE_SCN_MEM_READ
        struct.pack_into("<I", hdr, 36, 0x40000040)
        out[table_end + 40 * i:table_end + 40 * (i + 1)] = hdr
        added_raw += raw_size
        next_va = align_up(next_va + len(blob), sect_align)
    struct.pack_into("<H", out, pe["coff"] + 2, pe["nsec"] + len(payloads))
    struct.pack_into("<I", out, pe["opt"] + 56, next_va)          # SizeOfImage
    init_size, = struct.unpack_from("<I", out, pe["opt"] + 8)
    struct.pack_into("<I", out, pe["opt"] + 8, init_size + added_raw)
    struct.pack_into("<I", out, pe["opt"] + 64, 0)               # CheckSum
    return bytes(out)


def accept_uki(data: bytes, expect: dict[str, str] | None = None,
               authorized_keys: bytes | None = None) -> tuple[list, dict]:
    """Static UKI acceptance. authorized_keys, when given, is the
    L1-validated source bytes and adds the BD SS4 L3 byte-equal
    recheck of the .initrd section as its own named check."""
    checks = []

    def check(name, ok, detail):
        checks.append({"name": name, "status": "PASS" if ok else "FAIL",
                       "detail": detail})

    try:
        pe = parse_pe(data)
    except PEError as e:
        check("pe_parse", False, str(e))
        return checks, {}
    check("machine_aa64", pe["machine"] == MACHINE_AA64, f"0x{pe['machine']:x}")
    check("subsystem_efi_application",
          pe["subsystem"] == SUBSYSTEM_EFI_APPLICATION, str(pe["subsystem"]))
    check("unsigned_no_cert_table", pe["cert_table"] == (0, 0),
          f"cert_table={pe['cert_table']} (signed UKI is a separate decision)")
    secs = pe["sections"]
    names = [s["name"] for s in secs]
    check("no_forbidden_sections", not (set(names) & FORBIDDEN_SECTIONS),
          f"sections={names}")
    check("linux_section_present", names.count(".linux") == 1,
          f".linux count={names.count('.linux')}")
    for n in (".osrel", ".cmdline", ".initrd", ".uname"):
        check(f"singleton_{n}", names.count(n) <= 1, f"count={names.count(n)}")
    present = [n for n in names if n in CANONICAL_ORDER]
    check("canonical_order",
          present == sorted(present, key=CANONICAL_ORDER.index), str(present))
    # Section raw ranges in-bounds and non-overlapping.
    spans = sorted((s["raw_ptr"], s["raw_ptr"] + s["raw_size"], s["name"])
                   for s in secs if s["raw_size"])
    overlap = any(spans[i][1] > spans[i + 1][0] for i in range(len(spans) - 1))
    check("section_raw_ranges_sane",
          not overlap and all(hi <= len(data) for _lo, hi, _n in spans),
          f"spans={spans}")
    by_name = {s["name"]: s for s in secs}
    info = {"sections": {s["name"]: {"size": s["virtual_size"],
                                     "sha256": sha256(section_bytes(data, s))}
                         for s in secs if s["name"] in CANONICAL_ORDER}}
    if ".linux" in by_name:
        probs = check_kernel_image(section_bytes(data, by_name[".linux"]))
        check("linux_payload_arm64_efi_image", not probs, "; ".join(probs) or "ok")
    if ".cmdline" in by_name:
        # Byte-level ASCII-only gate first: a UTF-8 multibyte or UTF-16
        # .cmdline section must fail here even though it might decode as
        # valid UTF-8 text. Trailing NUL padding is not stripped -- a
        # section that needs stripping is not the section we assembled.
        raw_cmdline = section_bytes(data, by_name[".cmdline"])
        try:
            cmdline = raw_cmdline.decode("ascii")
            probs = validate_cmdline(cmdline)
            info["cmdline"] = cmdline
        except UnicodeDecodeError as e:
            probs = [f"cmdline section is not ASCII-only text "
                     f"(byte 0x{raw_cmdline[e.start]:02x} at offset {e.start}; "
                     "UTF-8/UTF-16 cmdline sections are rejected)"]
        check("cmdline_self_contained", not probs, "; ".join(probs) or "ok")
    else:
        check("cmdline_self_contained", False,
              "no .cmdline section: probe UKI must bake a self-contained cmdline")
    if ".initrd" in by_name:
        entries, owners, fmt, probs = unpack_initrd_full(
            section_bytes(data, by_name[".initrd"]))
        check("initrd_format_and_unpack", not probs,
              f"format={fmt} entries={len(entries)} " + "; ".join(probs))
        if not probs:
            probs2 = check_initrd_entries(entries, None, False)
            check("initrd_has_executable_init", not probs2, "; ".join(probs2) or "ok")
        if authorized_keys is not None:
            l3 = check_authorized_keys_l3(entries, authorized_keys, owners) \
                if not probs else ["L3: .initrd did not unpack"]
            check("authorized_keys_l3_byte_equal", not l3,
                  "; ".join(l3) or
                  f"/{AUTHORIZED_KEYS_PATH} byte-equal to source "
                  f"sha256={sha256(authorized_keys)}; dirs 0755 root-owned")
            lp = check_login_prerequisites(entries, owners) \
                if not probs else ["login prerequisites: .initrd did not unpack"]
            check("login_prerequisites_passwd_shells_home", not lp,
                  "; ".join(lp) or "passwd root entry, shells choice, "
                  "/root and /bin/sh present (CH SS5)")
            if not probs:
                info["login_prerequisites"] = \
                    login_prerequisites_manifest(entries)
    else:
        check("initrd_format_and_unpack", False, "no .initrd section in probe UKI")
        if authorized_keys is not None:
            check("authorized_keys_l3_byte_equal", False,
                  "L3: no .initrd section to recheck")
            check("login_prerequisites_passwd_shells_home", False,
                  "no .initrd section to recheck")
    if expect:
        for name, want in expect.items():
            got = info["sections"].get(name, {}).get("sha256")
            check(f"expect_hash_{name}", got == want, f"got={got} want={want}")
    return checks, info


def cmd_assemble_uki(a) -> int:
    if not resolve_authorized_keys(a):
        return fail(KEY_SOURCE_REQUIRED)
    out = Path(a.out)
    if (err := check_output_path(out)):
        return fail(err)
    probs = validate_cmdline(a.cmdline)
    if probs:
        return fail("; ".join(probs))
    files = {}
    for label, path in (("stub", a.stub), ("kernel", a.kernel), ("initrd", a.initrd)):
        p = Path(path)
        if not p.is_file():
            return fail(f"{label} not found: {path}")
        files[label] = p.read_bytes()
    kprobs = check_kernel_image(files["kernel"])
    if kprobs:
        return fail("; ".join(kprobs))
    entries, owners, fmt, probs = unpack_initrd_full(files["initrd"])
    if probs:
        return fail("; ".join(probs))
    # Key login required by default (MV); source guaranteed above.
    key_login = True
    key_source, key_manifest, kprobs = \
        load_authorized_keys_source(a.authorized_keys)
    if kprobs:
        return fail("; ".join(kprobs))
    # L3 pre-check on the supplied initrd: a UKI must not bake
    # stale/hand-copied keys (BD SS4) or 0775 key dirs (CH SS3);
    # post-assembly recheck runs again inside accept_uki below.
    l3 = check_authorized_keys_l3(entries, key_source, owners)
    if l3:
        return fail("; ".join(l3))
    probs = check_initrd_entries(entries, a.marker, key_login)
    probs += check_login_prerequisites(entries, owners)
    if probs:
        return fail("; ".join(probs))
    osrel = a.osrel.encode() if a.osrel else \
        b'ID=onyx-linux\nNAME="ONYX-LINUX probe (UNVERIFIED)"\n'
    payloads = [(".linux", files["kernel"]), (".osrel", osrel),
                # validate_cmdline above already enforced ASCII-only;
                # encode("ascii") keeps that a hard invariant, not a hope.
                (".cmdline", a.cmdline.encode("ascii")), (".initrd", files["initrd"])]
    if a.uname:
        payloads.append((".uname", a.uname.encode()))
    try:
        blob = assemble_uki(files["stub"], payloads)
    except PEError as e:
        return fail(str(e))
    expect = {n: sha256(b) for n, b in payloads}
    checks, _info = accept_uki(blob, expect, authorized_keys=key_source)
    failed = [c for c in checks if c["status"] == "FAIL"]
    if failed:
        return fail(f"assembled UKI failed own acceptance: {failed}")
    out.write_bytes(blob)
    print(json.dumps({
        "verdict": "ASSEMBLED_UNVERIFIED", "unverified": True,
        "note": "Host-side draft only; stub not run on onyx; not flashable. "
                ".cmdline enforced ASCII-only -- still cross-check the "
                "section encoding against the chosen stub version before "
                "trusting a real assembly.",
        "uki": str(out), "size_bytes": len(blob), "sha256": sha256(blob),
        "stub_sha256": sha256(files["stub"]),
        "kernel_sha256": sha256(files["kernel"]),
        "initrd_sha256": sha256(files["initrd"]), "initrd_format": fmt,
        "cmdline": a.cmdline, "authorized_keys": key_manifest,
        "login_prerequisites": (login_prerequisites_manifest(entries)
                                if key_login else None),
        "checks": checks,
    }, indent=2, ensure_ascii=False))
    return 0


def cmd_accept_uki(a) -> int:
    # Acceptance is probe acceptance: a keyless UKI (or one whose
    # keys cannot be tied to the sole source) is not acceptable,
    # so the source is required here too (MV).
    if not resolve_authorized_keys(a):
        return fail(KEY_SOURCE_REQUIRED)
    p = Path(a.uki)
    if not p.is_file():
        return fail(f"uki not found: {a.uki}")
    data = p.read_bytes()
    key_source, key_manifest, kprobs = \
        load_authorized_keys_source(a.authorized_keys)
    if kprobs:
        return fail("; ".join(kprobs))
    checks, info = accept_uki(data, authorized_keys=key_source)
    failed = [c for c in checks if c["status"] == "FAIL"]
    print(json.dumps({
        "verdict": "ACCEPT_STATIC_ONLY" if not failed else "REJECT",
        "unverified": True,
        "note": "Static host-side check only; not boot-tested; not flashable.",
        "uki": str(p), "size_bytes": len(data), "sha256": sha256(data),
        "authorized_keys": key_manifest,
        "info": info, "checks": checks,
    }, indent=2, ensure_ascii=False))
    return 0 if not failed else 1


# ------------------------------------------------------- boot entry draft
def render_entry(title: str, uki_path: str) -> str:
    # Type #2 (UKI) entry: no initrd/devicetree lines by construction --
    # initrd is embedded, DT must come from the firmware config table.
    return (f"title {title}\n"
            f"efi {uki_path}\n")


def validate_entry(text: str) -> list[str]:
    problems = []
    for line in text.splitlines():
        key = line.split(None, 1)[0].lower() if line.split() else ""
        if key in ("devicetree", "dtb", "initrd", "linux"):
            problems.append(f"entry key forbidden for UKI probe draft: {key} "
                            "(initrd embedded; DT only via config table)")
        if key == "options":
            problems.append("options line would fight the baked .cmdline "
                            "(SS12.2 whole-override); keep cmdline in UKI only")
    if not any(l.startswith("efi ") for l in text.splitlines()):
        problems.append("entry lacks efi line")
    return problems


def cmd_render_entry(a) -> int:
    out = Path(a.out)
    if (err := check_output_path(out)):
        return fail(err)
    if not a.uki_path.startswith("/EFI/"):
        return fail("uki path must be an ESP path under /EFI/ (draft layout)")
    text = render_entry(a.title, a.uki_path)
    probs = validate_entry(text)
    if probs:
        return fail("; ".join(probs))
    out.write_text(text)
    print(json.dumps({"verdict": "RENDERED_UNVERIFIED", "unverified": True,
                      "entry": str(out), "sha256": sha256(text.encode()),
                      "text": text}, indent=2, ensure_ascii=False))
    return 0


# ---------------------------------------------------------------- self-test
def synth_stub(machine=MACHINE_AA64, subsystem=SUBSYSTEM_EFI_APPLICATION,
               cert=False, slack_sections=8) -> bytes:
    """Minimal synthetic aarch64 EFI PE with header slack (NOT a real stub)."""
    sect_align, file_align = 0x1000, 0x200
    e_lfanew = 0x80
    opt_size = 240
    sec_table = e_lfanew + 4 + 20 + opt_size
    headers_end = align_up(sec_table + 40 * (1 + slack_sections), file_align)
    text = b"\x00" * 0x200
    data = bytearray(headers_end + len(text))
    data[:2] = b"MZ"
    struct.pack_into("<I", data, 0x3C, e_lfanew)
    data[e_lfanew:e_lfanew + 4] = b"PE\x00\x00"
    coff = e_lfanew + 4
    struct.pack_into("<HHIIIHH", data, coff, machine, 1, 0, 0, 0, opt_size, 0x2022)
    opt = coff + 20
    struct.pack_into("<H", data, opt, 0x20B)
    struct.pack_into("<I", data, opt + 8, len(text))       # SizeOfInitializedData
    struct.pack_into("<I", data, opt + 32, sect_align)
    struct.pack_into("<I", data, opt + 36, file_align)
    struct.pack_into("<I", data, opt + 56, 0x2000)         # SizeOfImage
    struct.pack_into("<I", data, opt + 60, headers_end)    # SizeOfHeaders
    struct.pack_into("<H", data, opt + 68, subsystem)
    struct.pack_into("<I", data, opt + 108, 16)            # NumberOfRvaAndSizes
    if cert:
        struct.pack_into("<II", data, opt + 112 + 4 * 8, len(data), 8)
    hdr = bytearray(40)
    hdr[:5] = b".text"
    struct.pack_into("<IIII", hdr, 8, len(text), 0x1000, len(text), headers_end)
    struct.pack_into("<I", hdr, 36, 0x60000020)
    data[sec_table:sec_table + 40] = hdr
    data[headers_end:headers_end + len(text)] = text
    return bytes(data)


def synth_kernel() -> bytes:
    k = bytearray(0x10000)
    k[:2] = b"MZ"
    struct.pack_into("<I", k, 0x3C, 0x40)
    k[0x40:0x44] = b"PE\x00\x00"
    struct.pack_into("<H", k, 0x44, MACHINE_AA64)
    k[56:60] = b"ARM\x64"
    return bytes(k)


def self_test() -> int:
    results = []

    def case(name, fn):
        try:
            ok, detail = fn()
        except Exception as e:
            ok, detail = False, f"exception: {e}"
        results.append((name, ok, detail))

    def raises(fn):
        try:
            fn()
            return False, "did not raise"
        except (PEError, ValueError) as e:
            return True, str(e)

    good_cmd = "console=tty0 console=ttyAMA0,115200 loglevel=7 rdinit=/init"
    entries = [("init", stat.S_IFREG | 0o755, b"#!/bin/sh\nexec sh\n"),
               ("onyx-probe-marker", stat.S_IFREG | 0o644, b"onyx-probe-1\n")]
    raw = build_newc(entries)
    gz_buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=gz_buf, mtime=0) as g:
        g.write(raw)
    initrd_gz = gz_buf.getvalue()

    case("newc-roundtrip", lambda: (
        [(n, m, d) for n, m, d in parse_newc(raw)] == entries, "entries equal"))
    case("newc-deterministic", lambda: (build_newc(entries) == raw, "same bytes"))
    case("gzip-initrd-accepted", lambda: (
        unpack_initrd(initrd_gz)[1] == "gzip" and not unpack_initrd(initrd_gz)[2], "gzip"))
    case("xz-initrd-rejected", lambda: (
        bool(sniff_initrd(b"\xfd7zXZ\x00rest")[1]), "xz rejected by magic"))
    case("cmdline-good", lambda: (not validate_cmdline(good_cmd), "ok"))
    case("cmdline-empty-rejected", lambda: (bool(validate_cmdline("  ")), "empty"))
    case("cmdline-no-console-rejected", lambda: (
        bool(validate_cmdline("loglevel=7")), "no console="))
    case("cmdline-dtb-rejected", lambda: (
        bool(validate_cmdline("console=tty0 dtb=/x.dtb")), "dtb="))
    case("cmdline-androidboot-rejected", lambda: (
        bool(validate_cmdline("console=tty0 androidboot.slot_suffix=_a")), "androidboot"))
    case("cmdline-root-rejected", lambda: (
        bool(validate_cmdline("console=tty0 root=/dev/sda1")), "root="))
    case("cmdline-quote-smuggle-rejected", lambda: (
        bool(validate_cmdline('console="tty0 loglevel=0"')), "quoted whitespace"))

    def ascii_rejected(cmd):
        probs = validate_cmdline(cmd)
        return (any("ASCII-only" in p for p in probs), "; ".join(probs))

    case("cmdline-ascii-printable-boundary-ok", lambda: (
        not validate_cmdline("console=tty0 onyx_probe=~test-1_2.3:4,5"),
        "0x20 space and 0x7E ~ allowed"))
    case("cmdline-non-ascii-cjk-rejected", lambda: ascii_rejected(
        "console=tty0 onyx=\u63a2\u9488"))
    case("cmdline-non-ascii-emoji-rejected", lambda: ascii_rejected(
        "console=tty0 onyx=\U0001f600"))
    case("cmdline-fullwidth-equals-rejected", lambda: ascii_rejected(
        "console\uff1dtty0 loglevel=7"))
    case("cmdline-nbsp-separator-rejected", lambda: ascii_rejected(
        "console=tty0\u00a0loglevel=7"))
    case("cmdline-del-rejected", lambda: ascii_rejected(
        "console=tty0 loglevel=7\x7f"))
    case("cmdline-tab-separator-rejected", lambda: ascii_rejected(
        "console=tty0\tloglevel=7"))
    case("cmdline-utf16-nul-text-rejected", lambda: ascii_rejected(
        "\x00".join(good_cmd)))
    case("marker-mismatch-rejected", lambda: (
        bool(check_initrd_entries(entries, "other", False)), "marker"))
    case("empty-authorized-keys-rejected", lambda: (bool(check_initrd_entries(
        entries + [("root/.ssh/authorized_keys", stat.S_IFREG | 0o600, b"")],
        None, True)), "empty keys"))

    # --- authorized-keys single-source injection + L3 (BD SS3/SS4/SS5)
    def _ssh_str(b):
        return struct.pack(">I", len(b)) + b

    def synth_key_source(seed=1, comment="synthetic@host"):
        blob = _ssh_str(b"ssh-ed25519") + _ssh_str(
            bytes((seed + i) % 251 + 1 for i in range(32)))
        return (f"ssh-ed25519 {base64.b64encode(blob).decode()} "
                f"{comment}\n").encode()

    key_src = synth_key_source()
    # CH SS5 staging checklist fixture: passwd/shells/home/shell.
    login_entries = [
        ("bin/sh", stat.S_IFLNK | 0o777, b"busybox"),
        ("etc/passwd", stat.S_IFREG | 0o644,
         b"root:x:0:0:root:/root:/bin/sh\n"),
        ("etc/shells", stat.S_IFREG | 0o644, b"/bin/sh\n"),
        ("root", stat.S_IFDIR | 0o700, b""),
    ]
    keyed_base = entries + login_entries
    injected, iprobs = inject_authorized_keys(keyed_base, key_src)
    case("keys-inject-byte-equal", lambda: (
        not iprobs
        and dict((n, d) for n, _m, d in injected)[AUTHORIZED_KEYS_PATH] == key_src
        and not check_authorized_keys_l3(injected, key_src),
        "etc/onyx/authorized_keys byte-equal, L3 clean"))
    case("keys-inject-creates-parent-dirs", lambda: (
        {"etc", "etc/onyx"} <= {n for n, _m, _d in injected}, "dirs added"))
    case("keys-inject-second-source-rejected", lambda: (
        bool(inject_authorized_keys(
            entries + [("root/.ssh/authorized_keys",
                        stat.S_IFREG | 0o600, key_src)], key_src)[1]),
        "hand-copied staging keys refused even when bytes match"))
    case("keys-inject-etc-file-in-way-rejected", lambda: (
        bool(inject_authorized_keys(
            entries + [("etc", stat.S_IFREG | 0o644, b"x")], key_src)[1]),
        "etc as file refused"))
    case("keys-l3-mismatch-detected", lambda: (
        bool(check_authorized_keys_l3(injected, synth_key_source(9))),
        "stale/different source detected"))
    case("keys-l3-missing-detected", lambda: (
        bool(check_authorized_keys_l3(entries, key_src)), "no keys in product"))
    case("keys-l3-stray-copy-detected", lambda: (
        bool(check_authorized_keys_l3(
            injected + [("root/.ssh/authorized_keys",
                         stat.S_IFREG | 0o600, key_src)], key_src)),
        "extra authorized_keys refused"))
    case("keys-l3-wrong-mode-detected", lambda: (
        bool(check_authorized_keys_l3(
            [(n, stat.S_IFREG | 0o600 if n == AUTHORIZED_KEYS_PATH else m, d)
             for n, m, d in injected], key_src)),
        "mode != 0644 refused"))

    # --- directory modes (CH SS3) + login prerequisites (CH SS5)
    def with_mode(base, name, mode):
        return [(n, mode if n == name else m, d) for n, m, d in base]

    def without(base, name):
        return [(n, m, d) for n, m, d in base if n != name]

    def with_data(base, name, data):
        return [(n, m, data if n == name else d) for n, m, d in base]

    case("keys-inject-preexisting-etc-0775-rejected", lambda: (
        bool(inject_authorized_keys(
            keyed_base + [("etc", stat.S_IFDIR | 0o775, b"")], key_src)[1]),
        "staging etc 0775 refused at injection (CH SS3)"))
    case("keys-inject-preexisting-onyx-0777-rejected", lambda: (
        bool(inject_authorized_keys(
            keyed_base + [("etc", stat.S_IFDIR | 0o755, b""),
                          ("etc/onyx", stat.S_IFDIR | 0o777, b"")],
            key_src)[1]),
        "staging etc/onyx 0777 refused at injection"))
    case("keys-inject-preexisting-onyx-0700-rejected", lambda: (
        bool(inject_authorized_keys(
            keyed_base + [("etc", stat.S_IFDIR | 0o755, b""),
                          ("etc/onyx", stat.S_IFDIR | 0o700, b"")],
            key_src)[1]),
        "exact 0755 required, 0700 refused (stricter than dropbear)"))
    case("keys-inject-preexisting-dirs-0755-ok", lambda: (
        not inject_authorized_keys(
            keyed_base + [("etc", stat.S_IFDIR | 0o755, b""),
                          ("etc/onyx", stat.S_IFDIR | 0o755, b"")],
            key_src)[1],
        "pre-existing 0755 dirs accepted, not duplicated"))
    case("keys-l3-dir-0775-detected", lambda: (
        bool(check_authorized_keys_l3(
            with_mode(injected, "etc/onyx", stat.S_IFDIR | 0o775), key_src)),
        "product etc/onyx 0775 refused at L3"))
    case("keys-l3-dir-missing-detected", lambda: (
        bool(check_authorized_keys_l3(without(injected, "etc"), key_src)),
        "product without /etc dir refused at L3"))
    case("keys-l3-dir-owner-detected", lambda: (
        bool(check_authorized_keys_l3(
            injected, key_src,
            owners={"etc": (0, 0), "etc/onyx": (1000, 1000),
                    AUTHORIZED_KEYS_PATH: (0, 0)})),
        "foreign initrd non-root dir owner refused"))
    case("keys-l3-file-owner-detected", lambda: (
        bool(check_authorized_keys_l3(
            injected, key_src,
            owners={"etc": (0, 0), "etc/onyx": (0, 0),
                    AUTHORIZED_KEYS_PATH: (1000, 0)})),
        "foreign initrd non-root key-file owner refused"))
    case("login-prereqs-clean", lambda: (
        not check_login_prerequisites(injected)
        and login_prerequisites_manifest(injected)["passwd"]["sha256"]
        == sha256(b"root:x:0:0:root:/root:/bin/sh\n"),
        "passwd/shells/root/bin-sh fixture passes, manifest hashed"))
    case("login-passwd-missing-rejected", lambda: (
        bool(check_login_prerequisites(without(injected, "etc/passwd"))),
        "no passwd refused (CH SS5.1)"))
    case("login-passwd-empty-password-rejected", lambda: (
        bool(check_login_prerequisites(with_data(
            injected, "etc/passwd", b"root::0:0:root:/root:/bin/sh\n"))),
        "passwordless root refused"))
    case("login-passwd-hash-password-rejected", lambda: (
        bool(check_login_prerequisites(with_data(
            injected, "etc/passwd",
            b"root:$6$synthetic:0:0:root:/root:/bin/sh\n"))),
        "real hash contradicts key-only, refused"))
    case("login-passwd-wrong-shell-rejected", lambda: (
        bool(check_login_prerequisites(with_data(
            injected, "etc/passwd", b"root:x:0:0:root:/root:/bin/bash\n"))),
        "shell != /bin/sh refused"))
    case("login-passwd-wrong-home-rejected", lambda: (
        bool(check_login_prerequisites(with_data(
            injected, "etc/passwd", b"root:x:0:0:root:/home/root:/bin/sh\n"))),
        "home != /root refused"))
    case("login-passwd-duplicate-root-rejected", lambda: (
        bool(check_login_prerequisites(with_data(
            injected, "etc/passwd",
            b"root:x:0:0:root:/root:/bin/sh\n"
            b"root:x:0:0:root:/root:/bin/sh\n"))),
        "duplicate root refused"))
    case("login-passwd-uid0-alias-rejected", lambda: (
        bool(check_login_prerequisites(with_data(
            injected, "etc/passwd",
            b"root:x:0:0:root:/root:/bin/sh\n"
            b"toor:x:0:0:root:/root:/bin/sh\n"))),
        "non-root uid-0 alias refused"))
    case("login-passwd-malformed-rejected", lambda: (
        bool(check_login_prerequisites(with_data(
            injected, "etc/passwd", b"root:x:0:0:/root:/bin/sh\n"))),
        "6-field passwd line refused"))
    case("login-passwd-writable-rejected", lambda: (
        bool(check_login_prerequisites(
            with_mode(injected, "etc/passwd", stat.S_IFREG | 0o664))),
        "group-writable passwd refused"))
    case("login-shells-without-bin-sh-rejected", lambda: (
        bool(check_login_prerequisites(with_data(
            injected, "etc/shells", b"/bin/bash\n"))),
        "/etc/shells without /bin/sh refused (CH SS5.2)"))
    case("login-shells-absent-ok", lambda: (
        not check_login_prerequisites(without(injected, "etc/shells"))
        and login_prerequisites_manifest(
            without(injected, "etc/shells"))["shells"]
        == "absent (default table)",
        "absent shells is the registered alternative"))
    case("login-root-home-missing-rejected", lambda: (
        bool(check_login_prerequisites(without(injected, "root"))),
        "no /root refused (CH SS5.4)"))
    case("login-bin-sh-missing-rejected", lambda: (
        bool(check_login_prerequisites(without(injected, "bin/sh"))),
        "no /bin/sh refused"))
    with tempfile.TemporaryDirectory(prefix="onyx-keys-") as td:
        good = Path(td) / "authorized-keys.txt"
        good.write_bytes(key_src)
        data, manifest, probs = load_authorized_keys_source(str(good))
        case("keys-l1-load-manifest-fingerprint", lambda: (
            not probs and data == key_src
            and manifest["source_sha256"] == sha256(key_src)
            and manifest["keys"][0]["fingerprint"].startswith("SHA256:")
            and manifest["derivation"] == "byte-equal",
            f"fingerprint={manifest.get('keys', [{}])[0].get('fingerprint')}"))
        empty = Path(td) / "empty.txt"
        empty.write_bytes(b"# no keys yet\n")
        case("keys-l1-empty-source-rejected", lambda: (
            bool(load_authorized_keys_source(str(empty))[2]),
            "empty source fail-closed via L1"))
        bad = Path(td) / "bad.txt"
        bad.write_bytes(b"ssh-rsa AAAA synthetic@host\n")
        case("keys-l1-rsa-source-rejected", lambda: (
            bool(load_authorized_keys_source(str(bad))[2]),
            "rsa source fail-closed via L1"))
        case("keys-l1-missing-source-rejected", lambda: (
            bool(load_authorized_keys_source(str(Path(td) / "nope.txt"))[2]),
            "missing source fail-closed"))

    payloads = [(".linux", synth_kernel()), (".osrel", b"ID=onyx-linux\n"),
                (".cmdline", good_cmd.encode()), (".initrd", initrd_gz)]
    blob = assemble_uki(synth_stub(), payloads)
    checks, info = accept_uki(blob, {n: sha256(b) for n, b in payloads})
    case("uki-assemble-accept", lambda: (
        all(c["status"] == "PASS" for c in checks),
        f"{sum(c['status'] == 'PASS' for c in checks)}/{len(checks)} checks"))
    case("uki-deterministic", lambda: (
        assemble_uki(synth_stub(), payloads) == blob, "same bytes"))
    keyed_buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=keyed_buf, mtime=0) as g:
        g.write(build_newc(injected))
    keyed_payloads = [(n, keyed_buf.getvalue() if n == ".initrd" else b)
                      for n, b in payloads]
    keyed_blob = assemble_uki(synth_stub(), keyed_payloads)
    kchecks, _ = accept_uki(keyed_blob, authorized_keys=key_src)
    case("uki-keys-l3-accept", lambda: (
        all(c["status"] == "PASS" for c in kchecks)
        and any(c["name"] == "authorized_keys_l3_byte_equal"
                for c in kchecks),
        "L3 check present and passing"))
    wchecks, _ = accept_uki(keyed_blob, authorized_keys=synth_key_source(9))
    case("uki-keys-l3-wrong-source-rejected", lambda: (
        any(c["name"] == "authorized_keys_l3_byte_equal"
            and c["status"] == "FAIL" for c in wchecks),
        "baked keys != source refused"))
    nchecks, _ = accept_uki(blob, authorized_keys=key_src)
    case("uki-keys-l3-absent-rejected", lambda: (
        any(c["name"] == "authorized_keys_l3_byte_equal"
            and c["status"] == "FAIL" for c in nchecks),
        "keyless UKI refused when source given"))
    case("uki-dtb-section-refused", lambda: raises(
        lambda: assemble_uki(synth_stub(), payloads + [(".dtb", b"\xd0\x0d\xfe\xed")])))
    case("uki-signed-stub-refused", lambda: raises(
        lambda: assemble_uki(synth_stub(cert=True), payloads)))
    case("uki-wrong-machine-refused", lambda: raises(
        lambda: assemble_uki(synth_stub(machine=0x8664), payloads)))
    case("uki-no-header-slack-refused", lambda: raises(
        lambda: assemble_uki(synth_stub(slack_sections=0), payloads)))
    case("uki-out-of-order-refused", lambda: raises(
        lambda: assemble_uki(synth_stub(), list(reversed(payloads)))))
    # Tamper: flip a byte inside .initrd payload -> expect-hash must fail.
    tampered = bytearray(blob)
    initrd_at = blob.find(initrd_gz[:16])
    assert initrd_at > 0
    tampered[initrd_at + 20] ^= 0xFF  # inside .initrd VirtualSize, not padding
    tchecks, _ = accept_uki(bytes(tampered), {".initrd": sha256(initrd_gz)})
    case("uki-tamper-detected", lambda: (
        any(c["name"] == "expect_hash_.initrd" and c["status"] == "FAIL"
            for c in tchecks), "hash mismatch caught"))
    # Byte-level .cmdline negatives: assemble_uki is the low-level PE
    # appender (cmd_assemble_uki validates before calling it), so feed it
    # non-ASCII sections directly and require accept_uki to reject them.
    def uki_cmdline_rejected(raw_cmdline):
        bad = [(n, raw_cmdline if n == ".cmdline" else b) for n, b in payloads]
        bchecks, _ = accept_uki(assemble_uki(synth_stub(), bad))
        hit = [c for c in bchecks if c["name"] == "cmdline_self_contained"]
        return (bool(hit) and hit[0]["status"] == "FAIL"
                and "ASCII-only" in hit[0]["detail"],
                hit[0]["detail"] if hit else "check missing")

    case("uki-cmdline-utf8-section-rejected", lambda: uki_cmdline_rejected(
        "console=tty0 onyx=\u63a2\u9488".encode("utf-8")))
    case("uki-cmdline-utf16le-section-rejected", lambda: uki_cmdline_rejected(
        good_cmd.encode("utf-16-le")))
    case("uki-cmdline-trailing-nul-rejected", lambda: uki_cmdline_rejected(
        good_cmd.encode("ascii") + b"\x00"))
    case("entry-render-valid", lambda: (
        not validate_entry(render_entry("onyx probe", "/EFI/Linux/onyx-UNVERIFIED.efi")),
        "ok"))
    case("entry-devicetree-rejected", lambda: (
        bool(validate_entry("title x\nefi /EFI/x.efi\ndevicetree /x.dtb\n")), "devicetree"))
    case("output-name-must-say-unverified", lambda: (
        check_output_path(Path("/tmp/onyx.efi")) is not None, "naming discipline"))
    with tempfile.TemporaryDirectory(prefix="onyx-pkg-") as td:
        stage = Path(td) / "stage"
        (stage / "bin").mkdir(parents=True)
        (stage / "init").write_bytes(b"#!/bin/sh\n")
        (stage / "init").chmod(0o755)
        (stage / "onyx-probe-marker").write_text("onyx-probe-1\n")
        (stage / "bin" / "sh").symlink_to("/bin/sh")  # absolute: must reject
        _e, probs = collect_staging(stage)
        case("staging-absolute-symlink-rejected", lambda: (bool(probs), "; ".join(probs)))

    # CLI end-to-end (CH SS6.2): complete staging assembles with
    # manifest; 0775 etc/onyx staging refuses and writes nothing.
    with tempfile.TemporaryDirectory(prefix="onyx-cli-") as td:
        def make_stage(name, onyx_mode):
            stage = Path(td) / name
            (stage / "bin").mkdir(parents=True)
            (stage / "etc" / "onyx").mkdir(parents=True)
            (stage / "root").mkdir()
            (stage / "init").write_bytes(b"#!/bin/sh\n")
            (stage / "init").chmod(0o755)
            (stage / "bin" / "busybox").write_bytes(b"synthetic\n")
            (stage / "bin" / "busybox").chmod(0o755)
            (stage / "bin" / "sh").symlink_to("busybox")
            (stage / "etc" / "passwd").write_bytes(
                b"root:x:0:0:root:/root:/bin/sh\n")
            (stage / "etc" / "passwd").chmod(0o644)  # umask-proof
            (stage / "etc" / "shells").write_bytes(b"/bin/sh\n")
            (stage / "etc" / "shells").chmod(0o644)
            (stage / "root").chmod(0o700)
            (stage / "etc").chmod(0o755)
            (stage / "etc" / "onyx").chmod(onyx_mode)
            return stage

        keys_file = Path(td) / "authorized-keys.txt"
        keys_file.write_bytes(key_src)

        def run_cli(stage, out_name):
            out = Path(td) / out_name
            proc = subprocess.run(
                [sys.executable, str(Path(__file__).resolve()),
                 "assemble-initrd", "--staging", str(stage),
                 "--out", str(out), "--authorized-keys", str(keys_file)],
                capture_output=True, text=True, timeout=60)
            return proc, out

        proc, out = run_cli(make_stage("good", 0o755),
                            "initrd-UNVERIFIED.gz")
        manifest = {}
        try:
            manifest = json.loads(proc.stdout)
        except ValueError:
            pass
        case("cli-assemble-initrd-login-manifest", lambda: (
            proc.returncode == 0 and out.is_file()
            and manifest.get("login_prerequisites", {})
            .get("key_dirs") == {"etc": "0o755", "etc/onyx": "0o755"}
            and manifest.get("login_prerequisites", {})
            .get("passwd", {}).get("sha256")
            == sha256(b"root:x:0:0:root:/root:/bin/sh\n"),
            f"rc={proc.returncode} {proc.stdout[-200:]} {proc.stderr[-200:]}"))
        proc2, out2 = run_cli(make_stage("bad", 0o775),
                              "initrd-bad-UNVERIFIED.gz")
        case("cli-assemble-initrd-0775-dir-refused", lambda: (
            proc2.returncode == 2 and not out2.exists()
            and "0o775" in proc2.stdout,
            f"rc={proc2.returncode} out_exists={out2.exists()}"))

        # MV + 2026-12-25 single-source wiring: forgetting the
        # flags must never assemble keyless -- it now resolves to
        # the canonical in-tree txt when present, else refuses.
        def run_raw(argv, out_name):
            out = Path(td) / out_name
            proc = subprocess.run(
                [sys.executable, str(Path(__file__).resolve())] + argv,
                capture_output=True, text=True, timeout=60)
            return proc, out

        def refused(proc, out):
            return (proc.returncode == 2 and not out.exists()
                    and "required by default" in proc.stdout)

        stage_nk = make_stage("nokey", 0o755)
        proc3, out3 = run_raw(
            ["assemble-initrd", "--staging", str(stage_nk),
             "--out", str(Path(td) / "initrd-nokey-UNVERIFIED.gz")],
            "initrd-nokey-UNVERIFIED.gz")
        man3 = {}
        try:
            man3 = json.loads(proc3.stdout)
        except ValueError:
            pass
        case("cli-assemble-initrd-no-flags-canonical-txt", lambda: (
            (proc3.returncode == 0 and out3.is_file()
             and str(man3.get("authorized_keys", {}).get("source", ""))
                 .endswith("nixos/hosts/onyx-minimal/authorized-keys.txt"))
            if CANONICAL_AUTHORIZED_KEYS.is_file()
            else refused(proc3, out3),
            f"rc={proc3.returncode} out_exists={out3.exists()} "
            f"{proc3.stdout[-200:]}"))
        # --require alone supplies no key, and a hand-copied
        # authorized_keys pre-placed in staging does not satisfy
        # the sole-source rule.
        stage_hc = make_stage("handcopy", 0o755)
        (stage_hc / "etc" / "onyx" / "authorized_keys").write_bytes(key_src)
        (stage_hc / "etc" / "onyx" / "authorized_keys").chmod(0o644)
        proc4, out4 = run_raw(
            ["assemble-initrd", "--staging", str(stage_hc),
             "--out", str(Path(td) / "initrd-handcopy-UNVERIFIED.gz"),
             "--require-authorized-keys"],
            "initrd-handcopy-UNVERIFIED.gz")
        case("cli-assemble-initrd-require-alone-handcopy-refused",
             lambda: (proc4.returncode == 2 and not out4.exists(),
                      f"rc={proc4.returncode} "
                      f"out_exists={out4.exists()} "
                      f"{proc4.stdout[-200:]}"))
        proc5, out5 = run_raw(
            ["assemble-uki", "--stub", str(Path(td) / "stub.efi"),
             "--kernel", str(Path(td) / "Image"),
             "--initrd", str(out), "--cmdline", "console=tty0",
             "--out", str(Path(td) / "uki-nokey-UNVERIFIED.efi")],
            "uki-nokey-UNVERIFIED.efi")
        case("cli-assemble-uki-no-flag-canonical-then-stub-refused",
             lambda: (proc5.returncode == 2 and not out5.exists()
                      and "required by default" not in proc5.stdout,
            f"rc={proc5.returncode} out_exists={out5.exists()} "
            f"{proc5.stdout[-200:]}"))
        dummy_uki = Path(td) / "dummy-UNVERIFIED.efi"
        dummy_uki.write_bytes(b"MZ synthetic")
        proc6, _out6 = run_raw(["accept-uki", str(dummy_uki)],
                               "unused-UNVERIFIED.efi")
        case("cli-accept-uki-no-flag-canonical-then-parse-refused",
             lambda: (proc6.returncode != 0
                      and "required by default" not in proc6.stdout,
            f"rc={proc6.returncode} {proc6.stdout[-200:]}"))

    passed = sum(1 for _n, ok, _d in results if ok)
    for name, ok, detail in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name} -- {detail}")
    print(json.dumps({"self_test": "PASS" if passed == len(results) else "FAIL",
                      "passed": passed, "total": len(results),
                      "note": "synthetic stub/kernel/initrd only; no real stub, "
                              "no device, no boot evidence"}))
    return 0 if passed == len(results) else 1


def main() -> int:
    ap = argparse.ArgumentParser(
        description="onyx probe image packaging draft (UNVERIFIED, host-side only)")
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("assemble-initrd")
    p.add_argument("--staging", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--compression", default="gzip", choices=ALLOWED_COMPRESSION)
    p.add_argument("--marker", default=None)
    p.add_argument("--require-authorized-keys", action="store_true",
                   help="explicit spelling of the default (MV): key "
                        "login is always required; this flag alone "
                        "supplies no key -- --authorized-keys is "
                        "mandatory and there is no no-key opt-out")
    p.add_argument("--authorized-keys", default=None, metavar="PATH",
                   help="REQUIRED sole key source (BD SS3): L1-validate "
                        "and inject byte-equal as "
                        "/etc/onyx/authorized_keys, then L3-recheck "
                        "the product")
    p = sub.add_parser("assemble-uki")
    p.add_argument("--stub", required=True, help="aarch64 linuxaa64.efi.stub (unsigned)")
    p.add_argument("--kernel", required=True, help="arm64 Image with EFI stub header")
    p.add_argument("--initrd", required=True)
    p.add_argument("--cmdline", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--osrel", default=None)
    p.add_argument("--uname", default=None)
    p.add_argument("--marker", default=None)
    p.add_argument("--require-authorized-keys", action="store_true",
                   help="explicit spelling of the default (MV): key "
                        "login is always required; this flag alone "
                        "supplies no key -- --authorized-keys is "
                        "mandatory and there is no no-key opt-out")
    p.add_argument("--authorized-keys", default=None, metavar="PATH",
                   help="REQUIRED sole key source (BD SS3): L1-validate "
                        "and L3-recheck the initrd keys byte-equal "
                        "before and after UKI assembly")
    p = sub.add_parser("accept-uki")
    p.add_argument("uki")
    p.add_argument("--require-authorized-keys", action="store_true",
                   help="explicit spelling of the default (MV): key "
                        "login is always required; this flag alone "
                        "supplies no key -- --authorized-keys is "
                        "mandatory and there is no no-key opt-out")
    p.add_argument("--authorized-keys", default=None, metavar="PATH",
                   help="REQUIRED sole key source: BD SS4 L3 "
                        "byte-equal recheck of the UKI .initrd keys; "
                        "a keyless UKI is not acceptable")
    p = sub.add_parser("render-entry")
    p.add_argument("--title", required=True)
    p.add_argument("--uki-path", required=True)
    p.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.cmd == "assemble-initrd":
        return cmd_assemble_initrd(a)
    if a.cmd == "assemble-uki":
        return cmd_assemble_uki(a)
    if a.cmd == "accept-uki":
        return cmd_accept_uki(a)
    if a.cmd == "render-entry":
        return cmd_render_entry(a)
    ap.print_help()
    return 2  # default-reject: no subcommand, no action


if __name__ == "__main__":
    sys.exit(main())
