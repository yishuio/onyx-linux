#!/usr/bin/env python3
# UNVERIFIED / HOST-SIDE READ-ONLY. Probe-media manifest + prohibited
# scan + before/after diff, implementing PROBE_MEDIA_2026-12-24.md
# (parallel CU) M-P3 / M-P4 / M-A1 and the P-05M sub-gate (CZ).
# Never touches a device, never calls adb/fastboot, never writes to
# the scanned medium: the root is only walked and read (streaming
# SHA256), symlinks are recorded but never followed, and --out
# inside the scanned root (or overwriting an existing file) is
# refused so manifest generation cannot contaminate the medium.
#
# Subcommands:
#   manifest ROOT [--label NAME] [--out FILE]
#       Recursive metadata-only manifest (relative path / type /
#       size / SHA256 / link target), deterministic ordering, no
#       timestamps, no absolute host paths, no file contents.
#       The manifest itself may contain sensitive *filenames*;
#       treat it as a host-log evidence item, do not distribute.
#   scan (ROOT | --manifest FILE) [--profile probe|esp]
#        [--allow-efi RELPATH ...] [--allow-archive RELPATH ...]
#       M-X1..M-X5 prohibited-content scan, FAT case-insensitive.
#       Default-reject: any hit => verdict FAIL, exit 2.
#       M-X6 (unknown/unregistered medium) is a topology/operator
#       judgement and cannot be decided from content; a PASS here
#       never substitutes for M-P1/M-P2/M-P5 registration.
#   diff BEFORE.json AFTER.json [--profile ...] [--allow-efi ...]
#       M-A1 entry diff (path set / type / size / SHA256); FAT
#       timestamps are neither recorded nor judged. Also re-scans
#       AFTER. Non-empty diff or scan hit => exit 2.
#   self-test
#       Synthetic tests in a temp dir; no real medium is read.
#
# Limits (honest): name/path-based rules only. Archive *contents*
# are not inspected, so unregistered archives FAIL closed
# (M-X4-archive-uninspected) unless explicitly allowed by exact
# relative path. Content sniffing (renamed payloads) is out of
# scope; the whitelist/zero-external-media principle (CU SS0)
# remains the primary defence, this scanner is the M-P4 check.
# KP negative-case hardening (2026-12-24): FAT alias forms of the
# prohibited names (8.3 short names such as SIPOLI~1.P7B, trailing
# dot/space components, non-canonical ./ and // path spellings)
# are normalised before rule matching and fail closed, because
# EDK2 FatDxe alias-matching semantics are unverified (unknown);
# manifest integrity fields (entry_count / total_file_bytes /
# entries_sha256) are recomputed on load so a tampered manifest
# cannot silently re-scope a scan or an M-A1 diff.
import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path

FORMAT = "onyx-probe-media-manifest/1"
CHUNK = 1024 * 1024

# M-X5 sensitive backup stems (aligned with probe-evidence-pack.py).
SENSITIVE_STEMS = ("persist", "modemst", "fsg", "fsc", "userdata",
                   "metadata")
# M-X4 payload markers (name-based; see Limits above).
PAYLOAD_SUFFIXES = (".ffu", ".cap")
PAYLOAD_NAMES = ("payload.bin",)
PAYLOAD_PREFIXES = ("flash_all",)
ARCHIVE_SUFFIXES = (".zip", ".tgz", ".tar.gz", ".tar", ".7z", ".rar",
                    ".xz", ".gz", ".bz2", ".zst")
# ESP profile whitelist prefixes (CU SS6), case-insensitive.
ESP_PREFIXES = ("efi/systemd/", "efi/linux/", "loader/")


# 8.3 short-name aliases of the prohibited long names. A FAT
# volume stores an SFN for every LFN; whether EDK2 FatDxe matches
# \EFI\Microsoft\Boot\SiPolicy.p7b against an SFN-only entry
# (SIPOLI~1.P7B) is unverified, so alias spellings fail closed.
_SFN_ALIASES = (
    (re.compile(r"^micros~\d+$"), "microsoft"),
    (re.compile(r"^bootmg~\d+\.efi$"), "bootmgfw.efi"),
    (re.compile(r"^sipoli~\d+\.p7b$"), "sipolicy.p7b"),
)


def _norm_component(comp):
    comp = comp.casefold().rstrip(". ")
    for pat, canonical in _SFN_ALIASES:
        if pat.match(comp):
            return canonical
    return comp


def norm(rel):
    """FAT-style normalisation for rule matching: forward slashes,
    case-folded, empty/"." components dropped (so ./, // and /./
    spellings cannot evade root-anchored rules), trailing dot/space
    stripped per component (Win32/FAT alias form), and 8.3 aliases
    of the prohibited names folded to their long names."""
    parts = [_norm_component(c)
             for c in rel.replace("\\", "/").split("/")]
    return "/".join(p for p in parts if p and p != ".")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(CHUNK)
            if not chunk:
                return h.hexdigest()
            h.update(chunk)


def build_manifest(root, label):
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"root must be a real directory, not a symlink: {root}")
    entries = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames.sort()
        # Record symlinked dirs, never descend into them.
        real_dirs = []
        for d in dirnames:
            p = Path(dirpath) / d
            rel = p.relative_to(root).as_posix()
            if p.is_symlink():
                entries.append({"path": rel, "type": "symlink",
                                "size": 0, "sha256": None,
                                "link_target": os.readlink(p)})
            else:
                entries.append({"path": rel, "type": "dir",
                                "size": 0, "sha256": None,
                                "link_target": None})
                real_dirs.append(d)
        dirnames[:] = real_dirs
        for name in sorted(filenames):
            p = Path(dirpath) / name
            rel = p.relative_to(root).as_posix()
            st = os.lstat(p)
            if stat.S_ISLNK(st.st_mode):
                entries.append({"path": rel, "type": "symlink",
                                "size": 0, "sha256": None,
                                "link_target": os.readlink(p)})
            elif stat.S_ISREG(st.st_mode):
                digest = sha256_file(p)
                st2 = os.lstat(p)
                if (st2.st_size != st.st_size
                        or st2.st_mtime_ns != st.st_mtime_ns
                        or st2.st_ino != st.st_ino):
                    raise ValueError(
                        f"file changed while hashing, manifest "
                        f"would be internally inconsistent: {rel}")
                entries.append({"path": rel, "type": "file",
                                "size": st.st_size,
                                "sha256": digest,
                                "link_target": None})
            else:
                entries.append({"path": rel, "type": "special",
                                "size": 0, "sha256": None,
                                "link_target": None})
    entries.sort(key=lambda e: e["path"])
    canonical = json.dumps(entries, sort_keys=True,
                           separators=(",", ":")).encode()
    return {
        "format": FORMAT,
        "label": label or root.name,
        "entry_count": len(entries),
        "total_file_bytes": sum(e["size"] for e in entries),
        "entries_sha256": hashlib.sha256(canonical).hexdigest(),
        "entries": entries,
    }


def validate_manifest(m):
    if not isinstance(m, dict) or m.get("format") != FORMAT:
        raise ValueError("not an onyx-probe-media-manifest/1 document")
    entries = m.get("entries")
    if not isinstance(entries, list):
        raise ValueError("manifest entries missing")
    seen = set()
    for e in entries:
        if not isinstance(e, dict):
            raise ValueError("manifest entry not an object")
        p = e.get("path")
        # Canonical relative paths only: build_manifest never emits
        # ./, //, /./, trailing-slash or trailing dot/space forms,
        # and accepting them would let a hand-written manifest
        # spell \EFI\Microsoft\... past root-anchored rules.
        if (not isinstance(p, str) or not p or p.startswith("/")
                or p.endswith("/") or "\\" in p
                or any(c in ("", ".", "..") or c != c.rstrip(". ")
                       for c in p.split("/"))):
            raise ValueError(f"unsafe manifest path: {p!r}")
        if p in seen:
            raise ValueError(f"duplicate manifest path: {p}")
        seen.add(p)
        if e.get("type") not in ("file", "dir", "symlink", "special"):
            raise ValueError(f"bad entry type for {p}: {e.get('type')!r}")
        size = e.get("size")
        if (not isinstance(size, int) or isinstance(size, bool)
                or size < 0):
            raise ValueError(f"bad size for {p}")
        if e["type"] == "file":
            h = e.get("sha256")
            if not (isinstance(h, str) and len(h) == 64
                    and all(c in "0123456789abcdef" for c in h)):
                raise ValueError(f"bad sha256 for {p}")
            if e.get("link_target") is not None:
                raise ValueError(f"file entry with link_target: {p}")
        else:
            if size != 0 or e.get("sha256") is not None:
                raise ValueError(f"non-file entry with size/hash: {p}")
            lt = e.get("link_target")
            if e["type"] == "symlink":
                if not isinstance(lt, str) or not lt:
                    raise ValueError(f"symlink without target: {p}")
            elif lt is not None:
                raise ValueError(f"non-symlink with link_target: {p}")
    # Integrity fields are mandatory and recomputed: a manifest
    # whose entries were edited after generation (re-scoping a
    # scan or faking an M-A1 diff) must fail closed on load.
    if not isinstance(m.get("label"), str):
        raise ValueError("manifest label missing")
    if m.get("entry_count") != len(entries):
        raise ValueError("manifest entry_count mismatch")
    if m.get("total_file_bytes") != sum(e["size"] for e in entries):
        raise ValueError("manifest total_file_bytes mismatch")
    canonical = json.dumps(entries, sort_keys=True,
                           separators=(",", ":")).encode()
    if m.get("entries_sha256") != hashlib.sha256(canonical).hexdigest():
        raise ValueError("manifest entries_sha256 mismatch")
    return entries


def load_manifest(path):
    with open(path, "r", encoding="utf-8") as f:
        m = json.load(f)
    validate_manifest(m)
    return m


def scan_entries(entries, profile="probe", allow_efi=(), allow_archive=()):
    allow_efi = {norm(p) for p in allow_efi}
    allow_archive = {norm(p) for p in allow_archive}
    hits = []

    def hit(rule, path, detail):
        hits.append({"rule": rule, "path": path, "detail": detail})

    normed = {}
    for e in entries:
        n = norm(e["path"])
        if n in normed:
            hit("FAT-CASE-COLLISION", e["path"],
                f"case-insensitive duplicate of {normed[n]}; "
                "FAT volume cannot hold both distinctly")
        normed.setdefault(n, e["path"])

    has_bootmgfw = "efi/microsoft/boot/bootmgfw.efi" in normed
    for e in entries:
        p, n = e["path"], norm(e["path"])
        base = n.rsplit("/", 1)[-1]
        if e["type"] in ("symlink", "special"):
            hit("M-X6-UNRESOLVED-ENTRY", p,
                f"{e['type']} entry cannot be content-verified; "
                "fail closed (target not followed)")
        if n == "efi/microsoft" or n.startswith("efi/microsoft/"):
            hit("M-X2-MICROSOFT-DIR", p,
                "any \\EFI\\Microsoft\\ content is prohibited on "
                "probe media, no per-file negotiation (CU M-X2)")
            if has_bootmgfw and base == "sipolicy.p7b":
                hit("M-X1-SIPOLICY-COMBINATION", p,
                    "bootmgfw.efi + same-directory SiPolicy.p7b: "
                    "F-1 silent-deletion condition T3+T4")
        elif base == "sipolicy.p7b":
            hit("M-X1-SIPOLICY-PRESENT", p,
                "SiPolicy.p7b outside Microsoft dir still fails "
                "closed (=1 overwrite surface, F-2)")
        if base.endswith(".efi"):
            # Any entry type: a directory named BOOTAA64.EFI is
            # not itself executable, but probe media has no
            # legitimate .efi-named non-file; fail closed.
            esp_ok = (profile == "esp"
                      and any(n.startswith(x) for x in ESP_PREFIXES[:2]))
            if n not in allow_efi and not esp_ok:
                hit("M-X3-UNREGISTERED-EFI", p,
                    "unregistered .efi executable (incl. fallback "
                    "BOOTAA64.EFI); register exact path via "
                    "--allow-efi or remove the medium")
        if (base.endswith(PAYLOAD_SUFFIXES) or base in PAYLOAD_NAMES
                or base.startswith(PAYLOAD_PREFIXES)
                or "ufp" in base):
            hit("M-X4-FLASH-PAYLOAD", p,
                "FFU/UFP/capsule/official-package payload marker; "
                "recovery media never shares the probe window")
        elif base.endswith(ARCHIVE_SUFFIXES) and n not in allow_archive:
            hit("M-X4-ARCHIVE-UNINSPECTED", p,
                "archive contents not inspected (ROM/REC/package "
                "could hide inside); fail closed or allow exact "
                "path via --allow-archive after offline review")
        # Sensitive stem as a whole [-_]-separated token anywhere
        # in the stem (backup-userdata, userdata_backup), with an
        # 8.3 ~N suffix folded (persist~1.img); "persistent" and
        # similar longer words do not match.
        stem_tokens = [re.sub(r"~\d+$", "", t)
                       for t in re.split(r"[-_.]", base)]
        if any(t == s or (s == "modemst"
                          and t in ("modemst1", "modemst2"))
               for t in stem_tokens for s in SENSITIVE_STEMS):
            hit("M-X5-SENSITIVE-BACKUP", p,
                "sensitive backup filename stem; such media must "
                "not connect during the probe window")
        if profile == "esp" and e["type"] in ("file", "dir"):
            # Directories too: an empty non-whitelist directory
            # is staging for content the whitelist never saw.
            # Structural parents of the prefixes are allowed.
            esp_dir_ok = n in ("efi", "efi/systemd", "efi/linux",
                               "loader")
            if not esp_dir_ok \
                    and not any(n.startswith(x) for x in ESP_PREFIXES) \
                    and n not in allow_efi:
                hit("ESP-WHITELIST", p,
                    "outside ESP whitelist prefixes "
                    "efi/systemd/, efi/linux/, loader/ (CU SS6)")
    return hits


def scan_report(entries, profile, allow_efi, allow_archive):
    hits = scan_entries(entries, profile, allow_efi, allow_archive)
    return {
        "verdict": "PASS_MEDIA_SCAN_ONLY" if not hits else "FAIL",
        "profile": profile,
        "entry_count": len(entries),
        "hit_count": len(hits),
        "hits": hits,
        "note": ("content scan only (M-P4); M-X6 unknown-medium, "
                 "M-P1 topology, M-P2 registration and M-P5 "
                 "internal-volume assumption remain operator "
                 "gates. PASS does not authorise a probe; "
                 "probe NO-GO unchanged."),
    }


def diff_entries(before, after):
    b = {e["path"]: e for e in before}
    a = {e["path"]: e for e in after}
    added = sorted(set(a) - set(b))
    removed = sorted(set(b) - set(a))
    changed = []
    for p in sorted(set(a) & set(b)):
        keys = ("type", "size", "sha256", "link_target")
        if any(a[p].get(k) != b[p].get(k) for k in keys):
            changed.append({"path": p,
                            "before": {k: b[p].get(k) for k in keys},
                            "after": {k: a[p].get(k) for k in keys}})
    return added, removed, changed


def emit(obj, out=None, root=None):
    text = json.dumps(obj, indent=2, sort_keys=True) + "\n"
    if out is None:
        sys.stdout.write(text)
        return
    out_p = Path(out)
    if root is not None:
        root_r = Path(root).resolve()
        if out_p.resolve().parent == root_r or \
                root_r in out_p.resolve().parents:
            raise ValueError("--out must not be inside the scanned root "
                             "(would contaminate the medium/manifest)")
    if out_p.exists():
        raise ValueError(f"--out already exists, refusing overwrite: {out}")
    out_p.write_text(text, encoding="utf-8")


def cmd_manifest(args):
    m = build_manifest(args.root, args.label)
    emit(m, args.out, root=args.root)
    return 0


def cmd_scan(args):
    if args.manifest:
        entries = load_manifest(args.manifest)["entries"]
    else:
        entries = build_manifest(args.root, None)["entries"]
    report = scan_report(entries, args.profile,
                         args.allow_efi, args.allow_archive)
    emit(report, args.out, root=args.root)
    return 0 if report["hit_count"] == 0 else 2


def cmd_diff(args):
    before = load_manifest(args.before)["entries"]
    after = load_manifest(args.after)["entries"]
    added, removed, changed = diff_entries(before, after)
    report = scan_report(after, args.profile,
                         args.allow_efi, args.allow_archive)
    identical = not (added or removed or changed)
    out = {
        "verdict": "IDENTICAL" if identical and report["hit_count"] == 0
                   else "DIFF_OR_HIT",
        "added": added, "removed": removed, "changed": changed,
        "after_scan": report,
        "note": ("M-A1 content diff; FAT timestamps not judged. "
                 "Empty external diff must not be extrapolated to "
                 "internal volumes (M-A3: unknown)."),
    }
    emit(out, args.out)
    return 0 if out["verdict"] == "IDENTICAL" else 2


def cmd_self_test(_args):
    results = []

    def check(name, cond, detail=""):
        results.append((name, bool(cond), detail))

    def scan_of(files, **kw):
        entries = [{"path": p, "type": t, "size": 1,
                    "sha256": "a" * 64 if t == "file" else None,
                    "link_target": lt}
                   for p, t, lt in files]
        return scan_entries(entries, **kw)

    def rules(hits):
        return {h["rule"] for h in hits}

    F = lambda p: (p, "file", None)  # noqa: E731
    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        media = base / "media"
        (media / "notes").mkdir(parents=True)
        (media / "notes/readme.txt").write_text("hello\n")
        (media / "data.bin").write_bytes(b"\x00\x01")
        m1 = build_manifest(media, "synthetic")
        m2 = build_manifest(media, "synthetic")
        check("manifest-deterministic",
              m1["entries_sha256"] == m2["entries_sha256"]
              and m1["entry_count"] == 3)
        check("manifest-no-abs-path",
              td not in json.dumps(m1))
        check("clean-media-pass",
              scan_entries(m1["entries"]) == [])
        check("empty-media-pass", scan_entries([]) == [])

        # Symlink recorded, never followed, fails closed.
        outside = base / "outside.txt"
        outside.write_text("secret-ish")
        os.symlink(outside, media / "link.txt")
        m3 = build_manifest(media, "synthetic")
        link = [e for e in m3["entries"] if e["path"] == "link.txt"][0]
        check("symlink-not-followed",
              link["type"] == "symlink" and link["sha256"] is None)
        check("symlink-fails-closed",
              "M-X6-UNRESOLVED-ENTRY" in rules(scan_entries(m3["entries"])))

        # --out guards.
        try:
            emit(m1, str(media / "manifest.json"), root=str(media))
            check("out-inside-root-rejected", False)
        except ValueError:
            check("out-inside-root-rejected", True)
        out_file = base / "manifest.json"
        emit(m1, str(out_file), root=str(media))
        try:
            emit(m1, str(out_file), root=str(media))
            check("out-overwrite-rejected", False)
        except ValueError:
            check("out-overwrite-rejected", True)
        check("manifest-roundtrip",
              load_manifest(str(out_file))["entries_sha256"]
              == m1["entries_sha256"])

        # Diff: identical / changed / added / removed.
        a, r, c = diff_entries(m1["entries"], m1["entries"])
        check("diff-identical", not (a or r or c))
        (media / "data.bin").write_bytes(b"\x00\x02\x03")
        (media / "new.txt").write_text("x")
        m4 = build_manifest(media, "synthetic")
        a, r, c = diff_entries(m1["entries"], m4["entries"])
        check("diff-added-changed",
              a == ["link.txt", "new.txt"]
              and [x["path"] for x in c] == ["data.bin"] and r == [])
        a, r, c = diff_entries(m4["entries"], m1["entries"])
        check("diff-removed", r == ["link.txt", "new.txt"])

    # Rule coverage on synthetic entry lists.
    combo = scan_of([F("EFI/Microsoft/Boot/bootmgfw.efi"),
                     F("EFI/Microsoft/Boot/SiPolicy.p7b")])
    check("mx1-combination", "M-X1-SIPOLICY-COMBINATION" in rules(combo))
    check("mx2-microsoft-alone",
          "M-X2-MICROSOFT-DIR" in rules(
              scan_of([F("efi/microsoft/boot/bcd")])))
    check("mx1-sipolicy-alone",
          "M-X1-SIPOLICY-PRESENT" in rules(scan_of([F("SiPolicy.p7b")])))
    check("mx3-bootaa64-case-variant",
          "M-X3-UNREGISTERED-EFI" in rules(
              scan_of([F("EFI/BOOT/BootAa64.EfI")])))
    check("mx3-allow-efi-exact",
          scan_of([F("EFI/BOOT/BOOTAA64.EFI")],
                  allow_efi=["efi/boot/bootaa64.efi"]) == [])
    check("mx3-allow-efi-not-prefix",
          "M-X3-UNREGISTERED-EFI" in rules(
              scan_of([F("EFI/BOOT/other.efi")],
                      allow_efi=["efi/boot/bootaa64.efi"])))
    for name, path in [("ffu", "fw.ffu"), ("capsule", "fw.cap"),
                       ("payload", "payload.bin"),
                       ("flash-all", "flash_all.sh"),
                       ("ufp", "ufpdevicefw.bin")]:
        check(f"mx4-{name}",
              "M-X4-FLASH-PAYLOAD" in rules(scan_of([F(path)])))
    check("mx4-archive-uninspected",
          "M-X4-ARCHIVE-UNINSPECTED" in rules(scan_of([F("rom.zip")])))
    check("mx4-archive-allowed-exact",
          scan_of([F("rom.zip")], allow_archive=["ROM.ZIP"]) == [])
    for name, path in [("persist", "persist.img"),
                       ("modemst1", "modemst1"),
                       ("userdata", "backup/userdata.tar")]:
        check(f"mx5-{name}",
              "M-X5-SENSITIVE-BACKUP" in rules(scan_of([F(path)])))
    check("mx5-no-false-positive",
          scan_of([F("persistent-notes.txt")]) == [])
    check("fat-case-collision",
          "FAT-CASE-COLLISION" in rules(
              scan_of([F("A.txt"), F("a.TXT")])))
    check("special-fails-closed",
          "M-X6-UNRESOLVED-ENTRY" in rules(
              scan_of([("fifo", "special", None)])))
    esp_ok = scan_of([F("EFI/systemd/systemd-bootaa64.efi"),
                      F("EFI/Linux/onyx.efi"),
                      F("loader/entries/onyx.conf")], profile="esp")
    check("esp-whitelist-pass", esp_ok == [], str(esp_ok))
    check("esp-whitelist-reject",
          "ESP-WHITELIST" in rules(
              scan_of([F("random.txt")], profile="esp")))
    check("esp-microsoft-still-fails",
          "M-X2-MICROSOFT-DIR" in rules(
              scan_of([F("EFI/Microsoft/Boot/bootmgfw.efi")],
                      profile="esp")))

    # KP negative variants: alias spellings of the F-1 combination
    # and friends must fail closed (EDK2 FatDxe alias semantics
    # unverified; see PROBE_MEDIA_NEGATIVE_KP_2026-12-24.md).
    combo_variants = [
        ("upper", "EFI/MICROSOFT/BOOT/BOOTMGFW.EFI",
         "EFI/MICROSOFT/BOOT/SIPOLICY.P7B"),
        ("mixed-case", "eFi/MiCrOsOfT/bOoT/BoOtMgFw.EfI",
         "eFi/MiCrOsOfT/bOoT/SiPoLiCy.P7b"),
        ("dot-prefix", "./EFI/Microsoft/Boot/bootmgfw.efi",
         "./EFI/Microsoft/Boot/SiPolicy.p7b"),
        ("double-slash", "EFI//Microsoft/Boot/bootmgfw.efi",
         "EFI//Microsoft/Boot/SiPolicy.p7b"),
        ("dot-mid", "EFI/./Microsoft/Boot/bootmgfw.efi",
         "EFI/./Microsoft/Boot/SiPolicy.p7b"),
        ("backslash", "EFI\\Microsoft\\Boot\\bootmgfw.efi",
         "EFI\\Microsoft\\Boot\\SiPolicy.p7b"),
        ("trailing-dot-dir", "EFI/Microsoft./Boot/bootmgfw.efi",
         "EFI/Microsoft./Boot/SiPolicy.p7b"),
        ("trailing-space-dir", "EFI/Microsoft /Boot/bootmgfw.efi",
         "EFI/Microsoft /Boot/SiPolicy.p7b"),
        ("trailing-dot-file", "EFI/Microsoft/Boot/bootmgfw.efi.",
         "EFI/Microsoft/Boot/SiPolicy.p7b."),
        ("trailing-space-file", "EFI/Microsoft/Boot/bootmgfw.efi ",
         "EFI/Microsoft/Boot/SiPolicy.p7b "),
        ("sfn", "EFI/MICROS~1/BOOT/BOOTMG~1.EFI",
         "EFI/MICROS~1/BOOT/SIPOLI~1.P7B"),
        ("sfn-numbered", "EFI/MICROS~2/BOOT/BOOTMG~3.EFI",
         "EFI/MICROS~2/BOOT/SIPOLI~2.P7B"),
    ]
    for name, boot, policy in combo_variants:
        hits = scan_of([F(boot), F(policy)])
        check(f"kp-combo-{name}",
              {"M-X1-SIPOLICY-COMBINATION", "M-X2-MICROSOFT-DIR"}
              <= rules(hits), str(hits))
    for name, path in [("trailing-dot", "SiPolicy.p7b."),
                       ("trailing-space", "SiPolicy.p7b "),
                       ("sfn", "SIPOLI~1.P7B"),
                       ("nested", "a/b/c/SiPolicy.p7b"),
                       ("dir-entry", None)]:
        files = [(path, "file", None)] if path else \
            [("SiPolicy.p7b", "dir", None)]
        check(f"kp-sipolicy-{name}",
              "M-X1-SIPOLICY-PRESENT" in rules(scan_of(files)))
    # Allow lists never exempt M-X1/M-X2/M-X5.
    check("kp-allow-efi-not-microsoft-exempt",
          "M-X2-MICROSOFT-DIR" in rules(scan_of(
              [F("EFI/Microsoft/Boot/bootmgfw.efi")],
              allow_efi=["efi/microsoft/boot/bootmgfw.efi"])))
    check("kp-allow-archive-not-sensitive-exempt",
          "M-X5-SENSITIVE-BACKUP" in rules(scan_of(
              [F("userdata.zip")], allow_archive=["userdata.zip"])))
    # Symlink forms: recorded, never followed, always unresolved;
    # prohibited names add their own rules on top.
    for name, files, want in [
            ("sipolicy", [("SiPolicy.p7b", "symlink", "/x")],
             {"M-X1-SIPOLICY-PRESENT", "M-X6-UNRESOLVED-ENTRY"}),
            ("microsoft-dir", [("EFI/Microsoft", "symlink", "/win")],
             {"M-X2-MICROSOFT-DIR", "M-X6-UNRESOLVED-ENTRY"}),
            ("innocuous-name", [("link", "symlink",
                                 "EFI/Microsoft/Boot")],
             {"M-X6-UNRESOLVED-ENTRY"}),
            ("bootmgfw", [("EFI/Microsoft/Boot/bootmgfw.efi",
                           "symlink", "/win/bootmgfw.efi")],
             {"M-X2-MICROSOFT-DIR", "M-X6-UNRESOLVED-ENTRY"})]:
        check(f"kp-symlink-{name}",
              want <= rules(scan_of(files)))
    # .efi-named directory and ESP staging directory fail closed;
    # structural ESP directories pass.
    check("kp-efi-dir-entry",
          "M-X3-UNREGISTERED-EFI" in rules(
              scan_of([("EFI/BOOT/BOOTAA64.EFI", "dir", None)])))
    check("kp-esp-random-dir",
          "ESP-WHITELIST" in rules(
              scan_of([("random", "dir", None)], profile="esp")))
    esp_dirs = scan_of(
        [("EFI", "dir", None), ("EFI/systemd", "dir", None),
         ("EFI/Linux", "dir", None), ("loader", "dir", None),
         ("loader/entries", "dir", None),
         F("loader/entries/onyx.conf")], profile="esp")
    check("kp-esp-structural-dirs-pass", esp_dirs == [], str(esp_dirs))
    check("kp-esp-fallback-still-fails",
          {"ESP-WHITELIST", "M-X3-UNREGISTERED-EFI"} <= rules(
              scan_of([F("EFI/BOOT/BOOTAA64.EFI")], profile="esp")))
    # Sensitive-stem token variants.
    for name, path in [("prefix-token", "backup-userdata.img"),
                       ("dot-token", "backup.userdata.img"),
                       ("sfn", "persist~1.img"),
                       ("modemst2-nested", "x/modemst2.bin"),
                       ("metadata", "metadata.img")]:
        check(f"kp-mx5-{name}",
              "M-X5-SENSITIVE-BACKUP" in rules(scan_of([F(path)])))
    # Payload/archive case and nesting variants.
    for name, path, rule in [
            ("flash-all-upper-nested", "rom/FLASH_ALL_LOCK.SH",
             "M-X4-FLASH-PAYLOAD"),
            ("payload-upper-nested", "a/PAYLOAD.BIN",
             "M-X4-FLASH-PAYLOAD"),
            ("archive-tar-gz-upper", "ROM.TAR.GZ",
             "M-X4-ARCHIVE-UNINSPECTED"),
            ("sipolicy-double-ext", "SiPolicy.p7b.efi",
             "M-X3-UNREGISTERED-EFI")]:
        check(f"kp-{name}", rule in rules(scan_of([F(path)])))
    check("kp-trailing-dot-collision",
          "FAT-CASE-COLLISION" in rules(
              scan_of([F("a.txt"), F("a.txt.")])))
    # Inert near-misses stay PASS (name rules only; content
    # sniffing out of scope): .bak/.hidden/fullwidth forms are
    # not the exact name the callback opens on a FAT volume.
    for name, path in [("sipolicy-bak", "SiPolicy.p7b.bak"),
                       ("sipolicy-hidden", ".SiPolicy.p7b"),
                       ("sipolicy-fullwidth", "ＳｉＰｏｌｉｃｙ.p7b"),
                       ("persist2", "persist2.img")]:
        check(f"kp-inert-{name}", scan_of([F(path)]) == [])

    # M-A1 diff sensitivity: case-only rename and type change are
    # diffs, never silently identical.
    def dent(p, t="file", lt=None):
        return {"path": p, "type": t, "size": 1 if t == "file" else 0,
                "sha256": "a" * 64 if t == "file" else None,
                "link_target": lt}
    a, r, c = diff_entries([dent("A.txt")], [dent("a.txt")])
    check("kp-diff-case-rename", a == ["a.txt"] and r == ["A.txt"])
    a, r, c = diff_entries([dent("x")],
                           [dent("x", "symlink", "/elsewhere")])
    check("kp-diff-type-change", [x["path"] for x in c] == ["x"])
    a, r, c = diff_entries(
        [dent("EFI/Microsoft/Boot/SiPolicy.p7b")], [])
    check("kp-diff-sipolicy-removed",
          r == ["EFI/Microsoft/Boot/SiPolicy.p7b"])

    # Malformed/tampered manifests fail closed. The helper builds
    # integrity-consistent manifests so each case exercises its
    # own check, not the integrity recompute.
    def manifest_of(entries, **over):
        m = {"format": FORMAT, "label": "synthetic",
             "entry_count": len(entries),
             "total_file_bytes": sum(e.get("size", 0)
                                     for e in entries
                                     if isinstance(e.get("size"), int)
                                     and not isinstance(e.get("size"),
                                                        bool)),
             "entries": entries}
        canonical = json.dumps(entries, sort_keys=True,
                               separators=(",", ":")).encode()
        m["entries_sha256"] = hashlib.sha256(canonical).hexdigest()
        m.update(over)
        return m

    def ent(p, t="file", size=1, sha="a" * 64, lt=None):
        return {"path": p, "type": t,
                "size": size if t == "file" else 0,
                "sha256": sha if t == "file" else None,
                "link_target": lt}

    check("manifest-helper-valid",
          validate_manifest(manifest_of([ent("a.txt")])) != [])
    bad_manifests = [
        ("bad-format", {"format": "x", "entries": []}),
        ("traversal", manifest_of([ent("../evil")])),
        ("dot-prefix", manifest_of([ent("./a.txt")])),
        ("double-slash", manifest_of([ent("a//b.txt")])),
        ("dot-mid", manifest_of([ent("a/./b.txt")])),
        ("trailing-slash", manifest_of([ent("a.txt/")])),
        ("trailing-dot", manifest_of([ent("a.txt.")])),
        ("trailing-space", manifest_of([ent("a.txt ")])),
        ("backslash", manifest_of([ent("a\\b.txt")])),
        ("duplicate", manifest_of([ent("a", "dir"),
                                   ent("a", "dir")])),
        ("bad-hash", manifest_of([ent("a", sha="zz")])),
        ("bool-size", manifest_of([dict(ent("a"), size=True)])),
        ("dir-with-size", manifest_of([dict(ent("a", "dir"),
                                            size=5)])),
        ("symlink-no-target", manifest_of([ent("a", "symlink")])),
        ("file-with-target", manifest_of([ent("a", lt="/x")])),
        ("tampered-entries-hash",
         manifest_of([ent("EFI/Microsoft/Boot/SiPolicy.p7b")],
                     entries_sha256="0" * 64)),
        ("tampered-entry-count",
         manifest_of([ent("a.txt")], entry_count=99)),
        ("tampered-total-bytes",
         manifest_of([ent("a.txt")], total_file_bytes=0)),
        ("missing-label",
         {k: v for k, v in manifest_of([ent("a.txt")]).items()
          if k != "label"}),
    ]
    for name, bad in bad_manifests:
        try:
            validate_manifest(bad)
            check(f"manifest-{name}-rejected", False)
        except ValueError:
            check(f"manifest-{name}-rejected", True)

    failed = [r for r in results if not r[1]]
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'} {name}"
              + (f" {detail}" if detail and not ok else ""))
    print(f"self-test: {len(results) - len(failed)}/{len(results)} PASS")
    return 0 if not failed else 2


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Probe-media manifest/scan/diff "
                    "(PROBE_MEDIA M-P3/M-P4/M-A1, host read-only)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("manifest", help="M-P3 metadata-only manifest")
    p.add_argument("root")
    p.add_argument("--label")
    p.add_argument("--out")
    p.set_defaults(fn=cmd_manifest)

    p = sub.add_parser("scan", help="M-P4 prohibited-content scan")
    p.add_argument("root", nargs="?")
    p.add_argument("--manifest")
    p.add_argument("--profile", choices=("probe", "esp"), default="probe")
    p.add_argument("--allow-efi", action="append", default=[])
    p.add_argument("--allow-archive", action="append", default=[])
    p.add_argument("--out")
    p.set_defaults(fn=cmd_scan)

    p = sub.add_parser("diff", help="M-A1 before/after manifest diff")
    p.add_argument("before")
    p.add_argument("after")
    p.add_argument("--profile", choices=("probe", "esp"), default="probe")
    p.add_argument("--allow-efi", action="append", default=[])
    p.add_argument("--allow-archive", action="append", default=[])
    p.add_argument("--out")
    p.set_defaults(fn=cmd_diff)

    p = sub.add_parser("self-test", help="synthetic tests in a temp dir")
    p.set_defaults(fn=cmd_self_test)

    args = ap.parse_args(argv)
    if args.cmd == "scan" and bool(args.root) == bool(args.manifest):
        ap.error("scan needs exactly one of ROOT or --manifest")
    try:
        return args.fn(args)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"verdict": "ERROR", "detail": str(exc)}),
              file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
