#!/usr/bin/env python3
"""Validate / inspect a route-A (pinned nixpkgs) dropbear identity manifest.

Host-side only. This tool never contacts a device, never executes the
aarch64 binaries it inspects, and never injects keys.  A passing manifest
means only that the S-C identity evidence is internally consistent and
complete enough for an integration line to combine with the EQ-2/EQ-3
logic smoke; it is NOT SMOKE_PASS_T5 by itself.

Modes:
  --self-test                     synthetic good/mutation tests
  --print-template                emit the manifest template (will not pass)
  --inspect-output DIR            ELF/hash fragment for dropbear(+key)
  --inspect-flake-lock FILE       rev/narHash/file-hash fragment
  MANIFEST.json                   validate a completed manifest
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

PIN_REV = "b0447f79471269529c92a48bdf402ffc87ed515c"
# KV/MD/MO measured: this pin has no packages.aarch64-linux.dropbear;
# the explicit-system attr is legacyPackages.* (still aarch64-pinned,
# so the host-default x86_64 trap stays closed).
ATTR = "legacyPackages.aarch64-linux.dropbear"
SYSTEM = "aarch64-linux"
MIN_VERSION = (2026, 95)
# EQ-1 verified upstream facts for 2026.95 (DROPBEAR_EQ1_2026-12-24.md).
SRC_2026_95 = {
    "url": "https://matt.ucc.asn.au/dropbear/releases/dropbear-2026.95.tar.bz2",
    "sha256": "931b8ed5e8f5493951af656bf0e52164e7cc49a073f8942fabb580472680ad36",
    "size": 2388379,
    "fingerprint": "F734 7EF2 EE2E 07A2 6762 8CA9 4493 1494 F29C 6773",
}
CACHE_URL = "https://cache.nixos.org"
CACHE_KEY = "cache.nixos.org-1:6NCHdD59X431o0gWypbMrAURkbJ16ZPMQFGspcDShjY="
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
STORE_RE = re.compile(r"^/nix/store/[0-9a-df-np-sv-z]{32}-[A-Za-z0-9._+=-]+$")
SRI_RE = re.compile(r"^sha256-[A-Za-z0-9+/]{43}=$")
NIX32_HASH_RE = re.compile(r"^sha256:[0-9a-df-np-sv-z]{52}$")
PRIVATE_RE = re.compile(r"BEGIN [A-Z ]*PRIVATE KEY|ssh-(?:ed25519|rsa) AAAA|sk-ssh-ed25519@openssh\.com AAAA")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- ELF inspect
def inspect_elf(path: Path) -> dict:
    """Parse ELF64-LE header/program headers: machine, PT_INTERP, DT_NEEDED."""
    data = path.read_bytes()
    if len(data) < 64 or data[:4] != b"\x7fELF":
        raise ValueError(f"{path}: not an ELF file")
    if data[4] != 2 or data[5] != 1:
        raise ValueError(f"{path}: only ELF64 little-endian is supported")
    e_machine = struct.unpack_from("<H", data, 18)[0]
    e_phoff = struct.unpack_from("<Q", data, 32)[0]
    e_phentsize = struct.unpack_from("<H", data, 54)[0]
    e_phnum = struct.unpack_from("<H", data, 56)[0]
    machine = {183: "AArch64", 62: "x86-64", 40: "ARM"}.get(e_machine, f"machine-{e_machine}")
    interp = None
    loads: list[tuple[int, int, int]] = []  # vaddr, offset, filesz
    dynamic: tuple[int, int] | None = None
    for i in range(e_phnum):
        off = e_phoff + i * e_phentsize
        if off + 56 > len(data):
            raise ValueError(f"{path}: truncated program header")
        p_type, _flags = struct.unpack_from("<II", data, off)
        p_offset, p_vaddr, _paddr, p_filesz = struct.unpack_from("<QQQQ", data, off + 8)
        if p_type == 1:  # PT_LOAD
            loads.append((p_vaddr, p_offset, p_filesz))
        elif p_type == 3:  # PT_INTERP
            raw = data[p_offset:p_offset + p_filesz]
            interp = raw.split(b"\0", 1)[0].decode("utf-8", "replace")
        elif p_type == 2:  # PT_DYNAMIC
            dynamic = (p_offset, p_filesz)
    needed: list[str] = []
    if dynamic is not None:
        d_off, d_size = dynamic
        entries = []
        strtab_vaddr = None
        for j in range(d_off, min(d_off + d_size, len(data) - 15), 16):
            tag, val = struct.unpack_from("<qQ", data, j)
            entries.append((tag, val))
            if tag == 5:  # DT_STRTAB
                strtab_vaddr = val
            if tag == 0:
                break
        if strtab_vaddr is not None:
            strtab_off = None
            for vaddr, offset, filesz in loads:
                if vaddr <= strtab_vaddr < vaddr + filesz:
                    strtab_off = offset + (strtab_vaddr - vaddr)
                    break
            if strtab_off is None and strtab_vaddr < len(data):
                strtab_off = strtab_vaddr  # identity-mapped synthetic ELF
            if strtab_off is not None:
                for tag, val in entries:
                    if tag == 1:  # DT_NEEDED
                        start = strtab_off + val
                        end = data.find(b"\0", start)
                        if end > start:
                            needed.append(data[start:end].decode("utf-8", "replace"))
    return {
        "size": len(data),
        "sha256": sha256_bytes(data),
        "elf_machine": machine,
        "interp": interp,
        "needed": sorted(set(needed)),
    }


def inspect_output(root: Path) -> dict:
    out: dict[str, dict] = {}
    for name in ("dropbear", "dropbearkey"):
        found = None
        for rel in (f"bin/{name}", f"sbin/{name}", f"usr/bin/{name}", f"usr/sbin/{name}"):
            cand = root / rel
            if cand.is_file() and not cand.is_symlink():
                found = (rel, cand)
                break
        if found is None:
            raise ValueError(f"{name} not found as a regular file under {root} (bin/sbin)")
        rel, cand = found
        info = inspect_elf(cand)
        out[name] = {"path_in_output": rel, **info}
    return out


def inspect_flake_lock(path: Path) -> dict:
    raw = path.read_bytes()
    doc = json.loads(raw.decode("utf-8"))
    node = doc["nodes"]["nixpkgs"]["locked"]
    return {
        "nixpkgs_rev": node["rev"],
        "flake_lock_nar_hash": node["narHash"],
        "flake_lock_sha256": sha256_bytes(raw),
    }


# ---------------------------------------------------------------- validation
class Reject(Exception):
    pass


def need(cond: bool, msg: str) -> None:
    if not cond:
        raise Reject(msg)


def exact_keys(obj, keys: set[str], where: str) -> None:
    need(isinstance(obj, dict), f"{where}: must be an object")
    need(set(obj) == keys, f"{where}: keys {sorted(set(obj) ^ keys)} unexpected/missing")


def is_sha(v) -> bool:
    return isinstance(v, str) and bool(SHA256_RE.match(v))


def validate(m: dict) -> str:
    blob = json.dumps(m, sort_keys=True)
    need(not PRIVATE_RE.search(blob), "manifest contains key material; hashes/fingerprints only")
    exact_keys(m, {"schema", "acquisition", "pin", "package", "source", "build",
                   "cache", "reproducibility", "binaries", "runtime_assertions",
                   "closure"}, "root")
    need(m["schema"] == "onyx-dropbear-pin-manifest/v1", "schema mismatch")

    acq = m["acquisition"]
    exact_keys(acq, {"mode", "host_system", "builder_system", "nix_version",
                     "command_log_sha256"}, "acquisition")
    need(acq["mode"] in {"substitute", "native-build", "cross-build"}, "acquisition.mode")
    need(isinstance(acq["nix_version"], str) and acq["nix_version"].strip(), "nix_version empty")
    need(is_sha(acq["command_log_sha256"]), "command_log_sha256 not sha256")
    if acq["mode"] == "native-build":
        need(acq["builder_system"] == SYSTEM, "native-build requires an aarch64 builder")
    if acq["mode"] == "cross-build":
        need(acq["builder_system"] != SYSTEM,
             "cross-build must name its real builder; do not relabel a native build")

    pin = m["pin"]
    exact_keys(pin, {"nixpkgs_rev", "flake_lock_nar_hash", "flake_lock_sha256"}, "pin")
    need(pin["nixpkgs_rev"] == PIN_REV, f"nixpkgs_rev != pinned {PIN_REV}")
    need(isinstance(pin["flake_lock_nar_hash"], str)
         and bool(SRI_RE.match(pin["flake_lock_nar_hash"])), "flake_lock_nar_hash not SRI sha256")
    need(is_sha(pin["flake_lock_sha256"]), "flake_lock_sha256 not sha256")

    pkg = m["package"]
    exact_keys(pkg, {"attr", "pname", "version", "system", "drv_path", "out_path"}, "package")
    need(pkg["attr"] == ATTR, f"attr must be {ATTR} (host-default system is a silent x86_64 trap)")
    need(pkg["pname"] == "dropbear", "pname != dropbear")
    need(pkg["system"] == SYSTEM, "package.system != aarch64-linux")
    vm = re.fullmatch(r"(\d+)\.(\d+)", str(pkg["version"]))
    need(vm is not None, "version not YYYY.NN")
    version = (int(vm.group(1)), int(vm.group(2)))
    need(version >= MIN_VERSION, f"version {pkg['version']} below 2026.95 gate")
    for field in ("drv_path", "out_path"):
        need(isinstance(pkg[field], str) and bool(STORE_RE.match(pkg[field])),
             f"package.{field} not a store path")
    need(pkg["drv_path"].endswith(f"-dropbear-{pkg['version']}.drv"), "drv_path name/version mismatch")
    need(pkg["out_path"].endswith(f"-dropbear-{pkg['version']}"), "out_path name/version mismatch")

    src = m["source"]
    exact_keys(src, {"url", "sha256", "size", "upstream_signature"}, "source")
    sig = src["upstream_signature"]
    exact_keys(sig, {"key_fingerprint", "verified", "evidence_sha256"}, "source.upstream_signature")
    need(sig["verified"] is True and is_sha(sig["evidence_sha256"]),
         "upstream signature must be verified with evidence hash")
    if pkg["version"] == "2026.95":
        need(src["url"] == SRC_2026_95["url"], "2026.95 source URL != EQ-1 upstream URL")
        need(src["sha256"] == SRC_2026_95["sha256"], "2026.95 source sha256 != EQ-1 verified hash")
        need(src["size"] == SRC_2026_95["size"], "2026.95 source size != EQ-1 verified size")
        need(sig["key_fingerprint"] == SRC_2026_95["fingerprint"],
             "signing-key fingerprint != independently recorded EQ-1 fingerprint")
    else:
        need(is_sha(src["sha256"]) and isinstance(src["size"], int) and src["size"] > 0,
             "source hash/size malformed")
        need(str(src["url"]).startswith("https://matt.ucc.asn.au/dropbear/releases/"),
             "source must come from the upstream release directory")

    build = m["build"]
    exact_keys(build, {"configure_flags", "bundled_libtom", "system_libtomcrypt",
                       "patches"}, "build")
    need(isinstance(build["configure_flags"], list)
         and all(isinstance(x, str) for x in build["configure_flags"]), "configure_flags")
    need(isinstance(build["bundled_libtom"], bool), "bundled_libtom must be boolean")
    need(isinstance(build["patches"], list), "patches must be a list")
    for p in build["patches"]:
        exact_keys(p, {"name", "sha256"}, "build.patches[]")
        need(is_sha(p["sha256"]), "patch sha256 malformed")

    bins = m["binaries"]
    exact_keys(bins, {"dropbear", "dropbearkey"}, "binaries")
    for name, b in bins.items():
        exact_keys(b, {"path_in_output", "size", "sha256", "elf_machine",
                       "interp", "needed"}, f"binaries.{name}")
        need(b["path_in_output"] in {f"bin/{name}", f"sbin/{name}",
                                      f"usr/bin/{name}", f"usr/sbin/{name}"},
             f"binaries.{name}.path_in_output unexpected")
        need(isinstance(b["size"], int) and b["size"] > 0, f"binaries.{name}.size")
        need(is_sha(b["sha256"]), f"binaries.{name}.sha256")
        need(b["elf_machine"] == "AArch64", f"binaries.{name} is not AArch64 ELF")
        need(isinstance(b["needed"], list) and b["needed"] == sorted(set(b["needed"])),
             f"binaries.{name}.needed must be sorted/unique")
        if b["interp"] is not None:
            need(isinstance(b["interp"], str)
                 and b["interp"].startswith("/nix/store/")
                 and "ld-linux-aarch64" in b["interp"],
                 f"binaries.{name}.interp is not an aarch64 store loader")

    needed_all = set(bins["dropbear"]["needed"]) | set(bins["dropbearkey"]["needed"])
    libtom_needed = {x for x in needed_all if x.startswith(("libtomcrypt", "libtommath"))}
    if build["bundled_libtom"]:
        need(build["system_libtomcrypt"] is None,
             "bundled_libtom=true but system_libtomcrypt also recorded")
        need(not libtom_needed,
             f"bundled_libtom claimed but DT_NEEDED has {sorted(libtom_needed)}")
    else:
        sl = build["system_libtomcrypt"]
        exact_keys(sl, {"store_path", "version", "cve_2026_146431_patched",
                        "evidence_sha256"}, "build.system_libtomcrypt")
        need(sl["cve_2026_146431_patched"] is True and is_sha(sl["evidence_sha256"]),
             "system libtomcrypt without CVE-2026-146431 patch evidence: "
             "2026.95 version string alone does not close the fix")
        need(bool(libtom_needed), "bundled_libtom=false but no libtom DT_NEEDED recorded")
        need(isinstance(sl["store_path"], str) and bool(STORE_RE.match(sl["store_path"])),
             "system_libtomcrypt.store_path malformed")

    closure = m["closure"]
    exact_keys(closure, {"references", "closure_size"}, "closure")
    need(isinstance(closure["references"], list)
         and all(isinstance(x, str) and STORE_RE.match(x) for x in closure["references"]),
         "closure.references must be store paths")
    need(isinstance(closure["closure_size"], int) and closure["closure_size"] > 0,
         "closure_size")
    for name, b in bins.items():
        if b["interp"] is not None:
            need(any(b["interp"].startswith(ref + "/") for ref in closure["references"]),
                 f"binaries.{name}.interp provider missing from closure references "
                 "(stage1 would need the loader+libc closure, not the binary alone)")

    cache = m["cache"]
    if acq["mode"] == "substitute":
        exact_keys(cache, {"substituter", "trusted_public_key", "nar_hash", "nar_size",
                           "signatures", "signature_verified_by_nix"}, "cache")
        need(cache["substituter"] == CACHE_URL, "substituter must be the official cache")
        need(cache["trusted_public_key"] == CACHE_KEY, "trusted_public_key != cache.nixos.org-1")
        need(isinstance(cache["nar_hash"], str)
             and bool(SRI_RE.match(cache["nar_hash"]) or NIX32_HASH_RE.match(cache["nar_hash"])),
             "cache.nar_hash malformed")
        need(isinstance(cache["nar_size"], int) and cache["nar_size"] > 0, "cache.nar_size")
        need(isinstance(cache["signatures"], list) and cache["signatures"]
             and all(str(s).startswith("cache.nixos.org-1:") for s in cache["signatures"]),
             "cache.signatures must carry cache.nixos.org-1 signatures")
        need(cache["signature_verified_by_nix"] is True,
             "signature presence is not verification; record Nix verification")
    else:
        need(cache is None, "non-substitute acquisition must not claim cache evidence")

    repro = m["reproducibility"]
    exact_keys(repro, {"method", "result", "evidence_sha256"}, "reproducibility")
    need(repro["method"] in {"nix-build-rebuild", "independent-rebuild-compare", "not-run"},
         "reproducibility.method")
    if repro["method"] == "not-run":
        need(repro["result"] == "not-run" and repro["evidence_sha256"] is None,
             "not-run reproducibility must not carry a result/evidence")
    else:
        need(repro["result"] in {"bitwise-identical", "differs"}, "reproducibility.result")
        need(is_sha(repro["evidence_sha256"]), "reproducibility evidence hash")
        need(repro["result"] == "bitwise-identical",
             "rebuild differs: stop and triage determinism vs tampering, do not ship")

    rt = m["runtime_assertions"]
    exact_keys(rt, {"execution", "version_output", "help_has_d", "help_flags",
                    "evidence_sha256"}, "runtime_assertions")
    need(rt["execution"] in {"native-aarch64", "qemu-aarch64", "not-run"}, "runtime execution")
    if rt["execution"] == "not-run":
        need(rt["version_output"] is None and rt["help_has_d"] is None
             and rt["help_flags"] == [] and rt["evidence_sha256"] is None,
             "not-run runtime assertions must be empty (strings(1) is not a version assertion)")
        return "SC_IDENTITY_READY_RUNTIME_NOT_RUN"
    need(rt["version_output"] == f"Dropbear v{pkg['version']}",
         "runtime -V output does not match package version")
    need(rt["help_has_d"] is True, "runtime -h lacks -D")
    need({"-D", "-F", "-E", "-s", "-g", "-r", "-p"} <= set(rt["help_flags"]),
         "runtime -h flag set incomplete for stage1 form")
    need(is_sha(rt["evidence_sha256"]), "runtime evidence hash")
    return "SC_IDENTITY_READY_RUNTIME_ASSERTED"


def template() -> dict:
    return {
        "schema": "onyx-dropbear-pin-manifest/v1",
        "acquisition": {"mode": "substitute", "host_system": "x86_64-linux",
                        "builder_system": None, "nix_version": None,
                        "command_log_sha256": None},
        "pin": {"nixpkgs_rev": PIN_REV, "flake_lock_nar_hash": None,
                "flake_lock_sha256": None},
        "package": {"attr": ATTR, "pname": "dropbear", "version": None,
                    "system": SYSTEM, "drv_path": None, "out_path": None},
        "source": {"url": SRC_2026_95["url"], "sha256": SRC_2026_95["sha256"],
                   "size": SRC_2026_95["size"],
                   "upstream_signature": {"key_fingerprint": SRC_2026_95["fingerprint"],
                                          "verified": None, "evidence_sha256": None}},
        "build": {"configure_flags": [], "bundled_libtom": None,
                  "system_libtomcrypt": None, "patches": []},
        "cache": {"substituter": CACHE_URL, "trusted_public_key": CACHE_KEY,
                  "nar_hash": None, "nar_size": None, "signatures": [],
                  "signature_verified_by_nix": None},
        "reproducibility": {"method": "not-run", "result": "not-run",
                            "evidence_sha256": None},
        "binaries": {n: {"path_in_output": f"bin/{n}", "size": None, "sha256": None,
                         "elf_machine": None, "interp": None, "needed": []}
                     for n in ("dropbear", "dropbearkey")},
        "runtime_assertions": {"execution": "not-run", "version_output": None,
                               "help_has_d": None, "help_flags": [],
                               "evidence_sha256": None},
        "closure": {"references": [], "closure_size": None},
    }


def synthetic_good() -> dict:
    m = template()
    h = "a" * 64
    m["acquisition"].update(nix_version="nix (Nix) 2.0-synthetic", command_log_sha256=h)
    m["pin"].update(flake_lock_nar_hash="sha256-" + "A" * 43 + "=", flake_lock_sha256=h)
    m["package"].update(
        version="2026.95",
        drv_path="/nix/store/" + "0" * 32 + "-dropbear-2026.95.drv",
        out_path="/nix/store/" + "1" * 32 + "-dropbear-2026.95")
    m["source"]["upstream_signature"].update(verified=True, evidence_sha256=h)
    m["build"].update(configure_flags=["--enable-bundled-libtom"], bundled_libtom=True)
    m["cache"].update(nar_hash="sha256-" + "B" * 43 + "=", nar_size=123456,
                      signatures=["cache.nixos.org-1:c3ludGhldGlj"],
                      signature_verified_by_nix=True)
    glibc = "/nix/store/" + "2" * 32 + "-glibc-2.0"
    for n in ("dropbear", "dropbearkey"):
        m["binaries"][n].update(
            size=1000, sha256=h, elf_machine="AArch64",
            interp=glibc + "/lib/ld-linux-aarch64.so.1",
            needed=["libc.so.6", "libcrypt.so.1"])
    m["closure"].update(references=[glibc], closure_size=999999)
    return m


def synthetic_elf(machine: int = 183) -> bytes:
    # Minimal ELF64-LE: header + PT_LOAD + PT_INTERP + PT_DYNAMIC + strtab.
    interp = b"/nix/store/x/lib/ld-linux-aarch64.so.1\0"
    strtab = b"\0libc.so.6\0"
    ehsize, phentsize, phnum = 64, 56, 3
    interp_off = ehsize + phentsize * phnum
    dyn_off = interp_off + len(interp)
    strtab_off = dyn_off + 16 * 3
    total = strtab_off + len(strtab)
    buf = bytearray(total)
    buf[:4] = b"\x7fELF"
    buf[4], buf[5], buf[6] = 2, 1, 1
    struct.pack_into("<HHIQQQIHHHHHH", buf, 16, 2, machine, 1, 0, ehsize, 0, 0,
                     ehsize, phentsize, phnum, 0, 0, 0)
    def ph(i, p_type, off, vaddr, filesz):
        struct.pack_into("<IIQQQQQQ", buf, ehsize + i * phentsize,
                         p_type, 5, off, vaddr, vaddr, filesz, filesz, 0x1000)
    ph(0, 1, 0, 0, total)                    # PT_LOAD identity-mapped
    ph(1, 3, interp_off, interp_off, len(interp))
    ph(2, 2, dyn_off, dyn_off, 48)
    buf[interp_off:interp_off + len(interp)] = interp
    struct.pack_into("<qQ", buf, dyn_off, 5, strtab_off)       # DT_STRTAB
    struct.pack_into("<qQ", buf, dyn_off + 16, 1, 1)           # DT_NEEDED libc
    struct.pack_into("<qQ", buf, dyn_off + 32, 0, 0)           # DT_NULL
    buf[strtab_off:strtab_off + len(strtab)] = strtab
    return bytes(buf)


def self_test() -> int:
    import tempfile
    cases: list[tuple[str, bool, object]] = []

    def check(name: str, fn, expect_pass: bool) -> None:
        try:
            fn()
            ok = True
        except Exception:
            ok = False
        cases.append((name, ok == expect_pass, ok))

    good = synthetic_good()
    check("good-manifest", lambda: validate(copy.deepcopy(good)), True)
    check("template-rejected", lambda: validate(template()), False)

    def mut(name, fn):
        m = copy.deepcopy(good)
        fn(m)
        check(name, lambda: validate(m), False)

    mut("wrong-rev", lambda m: m["pin"].update(nixpkgs_rev="0" * 40))
    mut("host-attr-trap", lambda m: m["package"].update(attr="dropbear"))
    mut("old-version", lambda m: m["package"].update(version="2026.94"))
    mut("source-hash", lambda m: m["source"].update(sha256="b" * 64))
    mut("bundled-but-needed", lambda m: m["binaries"]["dropbear"].update(
        needed=["libc.so.6", "libtomcrypt.so.1"]))
    mut("system-libtom-unpatched", lambda m: m["build"].update(
        bundled_libtom=False,
        system_libtomcrypt={"store_path": "/nix/store/" + "3" * 32 + "-libtomcrypt-1.18.2",
                            "version": "1.18.2", "cve_2026_146431_patched": False,
                            "evidence_sha256": "a" * 64}))
    mut("x86-elf", lambda m: m["binaries"]["dropbear"].update(elf_machine="x86-64"))
    mut("interp-not-in-closure", lambda m: m["closure"].update(references=[]))
    mut("cache-sig-unverified", lambda m: m["cache"].update(signature_verified_by_nix=False))
    mut("rebuild-differs", lambda m: m["reproducibility"].update(
        method="nix-build-rebuild", result="differs", evidence_sha256="a" * 64))
    mut("runtime-faked", lambda m: m["runtime_assertions"].update(
        version_output="Dropbear v2026.95"))
    mut("key-material", lambda m: m["acquisition"].update(
        nix_version="ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAI synthetic"))
    mut("unknown-key", lambda m: m.update(extra=1))

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "bin").mkdir()
        for n in ("dropbear", "dropbearkey"):
            (root / "bin" / n).write_bytes(synthetic_elf())
        info = inspect_output(root)
        check("elf-inspect", lambda: (_ for _ in ()).throw(AssertionError())
              if not (info["dropbear"]["elf_machine"] == "AArch64"
                      and info["dropbear"]["needed"] == ["libc.so.6"]
                      and "ld-linux-aarch64" in info["dropbear"]["interp"]) else None, True)
        (root / "bin" / "dropbear").write_bytes(synthetic_elf(machine=62))
        check("elf-x86-detected", lambda: (_ for _ in ()).throw(AssertionError())
              if inspect_output(root)["dropbear"]["elf_machine"] != "x86-64" else None, True)
        lock = root / "flake.lock"
        lock.write_text(json.dumps({"nodes": {"nixpkgs": {"locked": {
            "rev": PIN_REV, "narHash": "sha256-" + "A" * 43 + "="}}}}))
        check("flake-lock-inspect", lambda: (_ for _ in ()).throw(AssertionError())
              if inspect_flake_lock(lock)["nixpkgs_rev"] != PIN_REV else None, True)

    failed = [n for n, ok, _ in cases if not ok]
    for name, ok, _ in cases:
        print(f"{'PASS' if ok else 'FAIL'} {name}")
    print(f"{len(cases) - len(failed)}/{len(cases)} self-test cases passed")
    return 1 if failed else 0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("manifest", nargs="?", type=Path)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--print-template", action="store_true")
    ap.add_argument("--inspect-output", type=Path)
    ap.add_argument("--inspect-flake-lock", type=Path)
    args = ap.parse_args(argv)
    try:
        if args.self_test:
            return self_test()
        if args.print_template:
            print(json.dumps(template(), indent=2, ensure_ascii=False))
            return 0
        if args.inspect_output:
            print(json.dumps(inspect_output(args.inspect_output), indent=2))
            return 0
        if args.inspect_flake_lock:
            print(json.dumps(inspect_flake_lock(args.inspect_flake_lock), indent=2))
            return 0
        if args.manifest:
            verdict = validate(json.loads(args.manifest.read_text(encoding="utf-8")))
            print(verdict)
            print("NOTE: identity evidence only; not SMOKE_PASS_T5, not device validation.")
            return 0
    except (Reject, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"REJECT: {exc}", file=sys.stderr)
        return 2
    ap.print_usage(sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
