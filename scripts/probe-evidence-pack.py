#!/usr/bin/env python3
# ONYX-LINUX probe evidence-pack archiver draft (UNVERIFIED, host-side).
#
# Implements the archiving half of docs/boot-chain/PROBE_LOG_TEMPLATE.md
# section 8 (evidence-pack checklist): collect the day's raw evidence
# into one directory, hash every file, emit MANIFEST.json +
# SHA256SUMS.txt, and verify a pack later (completeness, hashes,
# no extra/missing files, desensitisation scan).
#
# Boundaries: never touches a device, never runs adb/fastboot, never
# networks, never modifies source evidence (copy + hash-compare only).
# Sensitive backups (persist/modemst/fsg/fsc/userdata/...) must NOT
# enter an evidence pack; such filenames are rejected fail-closed.
# A verified pack proves only that the archived bytes match their
# hashes and the checklist categories are present -- it does not
# prove UEFI executed, and it never upgrades a probe verdict.
# Verdict is recorded verbatim from --verdict (default INCONCLUSIVE);
# claiming PASS requires the full profile with every required
# category present, mirroring the template's "missing key evidence
# downgrades to INCONCLUSIVE" rule.
import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

SCHEMA = "onyx-probe-evidence-pack/1"
VERDICTS = ("PASS", "FAIL", "BLOCKED", "INCONCLUSIVE")

# Category -> (required in full profile, description per template S8)
CATEGORIES = {
    "authorization": (True, "authorization verbatim record"),
    "gate-checklist": (True, "P-01..P-22 gate checklist"),
    "host-log": (True, "host log original, unedited"),
    "usb-timeline": (True, "USB enumeration timeline raw record"),
    "screen-media": (True, "screen photo/video originals"),
    "probe-log": (True, "filled probe log (baseline/timeline/review/verdict)"),
    "serial-log": (False, "serial log original, if channel existed"),
    "annotated-media": (False, "annotated copies (never replace originals)"),
}
# BLOCKED probes stop before temporary boot: only these are required.
BLOCKED_REQUIRED = {"authorization", "gate-checklist", "probe-log"}

ALLOWED_EXT = {".md", ".txt", ".log", ".json", ".csv", ".tsv",
               ".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".pdf"}
TEXT_EXT = {".md", ".txt", ".log", ".json", ".csv", ".tsv"}
SENSITIVE_STEMS = ("persist", "modemst", "fsg", "fsc", "userdata",
                   "metadata", "nvram", "efs", "secdata", "keymaster")
PROBE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
MAC_RE = re.compile(r"\b(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b")
LABELLED_ID_RE = re.compile(
    r"(?i)\b(imei|imsi|serial(?:\s*(?:number|no\.?))?|token|password|passwd)"
    r"\s*[:=]\s*\S+")


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def scan_text(path):
    """Return desensitisation findings in a text file (may be empty)."""
    try:
        text = path.read_text(encoding="utf-8", errors="strict")
    except (UnicodeDecodeError, OSError) as e:
        return [f"unreadable as UTF-8 text: {e}"]
    findings = []
    if MAC_RE.search(text):
        findings.append("MAC-address-shaped string present")
    m = LABELLED_ID_RE.search(text)
    if m:
        findings.append(f"labelled identifier present ({m.group(1)}=...)")
    return findings


def check_source_file(path):
    """Fail-closed per-file gate. Returns error string or None."""
    if path.is_symlink():
        return "symlink refused"
    if not path.is_file():
        return "not a regular file"
    stem = path.stem.lower()
    if any(stem == s or stem.startswith(s + "-") or stem.startswith(s + "_")
           or stem.startswith(s + ".") for s in SENSITIVE_STEMS):
        return "sensitive-backup filename refused (never enters evidence pack)"
    if path.suffix.lower() not in ALLOWED_EXT:
        return f"extension {path.suffix!r} not in evidence whitelist"
    if path.suffix.lower() in TEXT_EXT:
        findings = scan_text(path)
        if findings:
            return "desensitisation scan: " + "; ".join(findings)
    return None


def required_categories(profile):
    if profile == "blocked":
        return set(BLOCKED_REQUIRED)
    return {c for c, (req, _d) in CATEGORIES.items() if req}


def collect(adds, from_dir):
    """Return {category: [Path,...]} from --add cat=path and/or a
    directory containing one subdirectory per category."""
    items = {c: [] for c in CATEGORIES}
    errors = []
    for spec in adds or []:
        if "=" not in spec:
            errors.append(f"--add {spec!r}: expected category=path")
            continue
        cat, _, raw = spec.partition("=")
        if cat not in CATEGORIES:
            errors.append(f"--add {spec!r}: unknown category {cat!r}")
            continue
        items[cat].append(Path(raw))
    if from_dir:
        base = Path(from_dir)
        if not base.is_dir():
            errors.append(f"--from-dir {from_dir}: not a directory")
        else:
            for child in sorted(base.iterdir()):
                if child.name not in CATEGORIES:
                    errors.append(f"--from-dir: unknown category dir {child.name!r}")
                    continue
                if not child.is_dir() or child.is_symlink():
                    errors.append(f"--from-dir: {child.name} is not a plain directory")
                    continue
                for f in sorted(child.iterdir()):
                    items[child.name].append(f)
    return items, errors


def cmd_init(args):
    out = Path(args.out)
    if not PROBE_ID_RE.match(args.probe_id):
        print(f"REJECT bad probe-id {args.probe_id!r}", file=sys.stderr)
        return 2
    if out.exists():
        print(f"REJECT output exists, refusing overwrite: {out}", file=sys.stderr)
        return 2
    for cat in CATEGORIES:
        (out / "src" / cat).mkdir(parents=True)
    (out / "README.txt").write_text(
        "Drop raw evidence into src/<category>/ then run:\n"
        f"  probe-evidence-pack.py pack --probe-id {args.probe_id} "
        f"--from-dir {out}/src --out {out}/pack --verdict INCONCLUSIVE\n"
        "Categories: " + ", ".join(CATEGORIES) + "\n"
        "Sensitive backups (persist/modemst/fsg/fsc/userdata) never go here.\n"
        "UNVERIFIED draft; a pack never upgrades a probe verdict.\n",
        encoding="utf-8")
    print(json.dumps({"status": "INIT_UNVERIFIED", "out": str(out),
                      "categories": sorted(CATEGORIES)}, indent=2))
    return 0


def cmd_pack(args):
    if not PROBE_ID_RE.match(args.probe_id):
        print(f"REJECT bad probe-id {args.probe_id!r}", file=sys.stderr)
        return 2
    if args.image_sha256 and not SHA256_RE.match(args.image_sha256):
        print("REJECT --image-sha256 must be 64 lowercase hex", file=sys.stderr)
        return 2
    profile = args.profile
    if args.verdict == "PASS" and profile != "full":
        print("REJECT verdict PASS requires --profile full "
              "(missing evidence downgrades to INCONCLUSIVE)", file=sys.stderr)
        return 2
    if args.verdict == "BLOCKED" and profile == "full":
        profile = "blocked"
    out = Path(args.out)
    if out.exists():
        print(f"REJECT output exists, refusing overwrite: {out}", file=sys.stderr)
        return 2
    items, errors = collect(args.add, args.from_dir)
    present = {c for c, fs in items.items() if fs}
    missing = sorted(required_categories(profile) - present)
    if missing:
        errors.append(f"missing required categories ({profile}): {missing}")
    seen_names = set()
    for cat, files in items.items():
        for f in files:
            err = check_source_file(f)
            if err:
                errors.append(f"{cat}/{f.name}: {err}")
            key = (cat, f.name)
            if key in seen_names:
                errors.append(f"{cat}/{f.name}: duplicate filename in category")
            seen_names.add(key)
    if errors:
        for e in errors:
            print(f"REJECT {e}", file=sys.stderr)
        return 2

    out.mkdir(parents=True)
    entries = []
    for cat in sorted(items):
        for src in sorted(items[cat], key=lambda p: p.name):
            rel = f"{cat}/{src.name}"
            dest = out / cat / src.name
            dest.parent.mkdir(parents=True, exist_ok=True)
            before = sha256_of(src)
            shutil.copyfile(src, dest)
            after = sha256_of(dest)
            if before != after:  # copy corruption: leave pack, fail loud
                print(f"FAIL copy hash mismatch {rel}", file=sys.stderr)
                return 1
            entries.append({"path": rel, "category": cat,
                            "bytes": dest.stat().st_size, "sha256": after})
    entries.sort(key=lambda e: e["path"])
    manifest = {
        "schema": SCHEMA, "probe_id": args.probe_id, "profile": profile,
        "verdict": args.verdict, "image_sha256": args.image_sha256,
        "categories_present": sorted(present),
        "categories_missing_optional": sorted(set(CATEGORIES) - present),
        "files": entries,
        "note": "UNVERIFIED; hashes prove archived bytes only, not UEFI "
                "execution; verdict recorded verbatim, never upgraded.",
    }
    (out / "MANIFEST.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    sums = "".join(f"{e['sha256']}  {e['path']}\n" for e in entries)
    (out / "SHA256SUMS.txt").write_text(sums, encoding="utf-8")
    print(json.dumps({"status": "PACKED_UNVERIFIED", "out": str(out),
                      "probe_id": args.probe_id, "profile": profile,
                      "verdict": args.verdict, "files": len(entries),
                      "bytes": sum(e["bytes"] for e in entries)}, indent=2))
    return 0


def cmd_verify(args):
    pack = Path(args.pack)
    problems = []
    manifest_path = pack / "MANIFEST.json"
    sums_path = pack / "SHA256SUMS.txt"
    if not manifest_path.is_file() or not sums_path.is_file():
        print("FAIL pack lacks MANIFEST.json or SHA256SUMS.txt", file=sys.stderr)
        return 1
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        print(f"FAIL MANIFEST.json unparsable: {e}", file=sys.stderr)
        return 1
    if manifest.get("schema") != SCHEMA:
        problems.append(f"schema mismatch: {manifest.get('schema')!r}")
    verdict = manifest.get("verdict")
    profile = manifest.get("profile")
    if verdict not in VERDICTS:
        problems.append(f"bad verdict {verdict!r}")
    if verdict == "PASS" and profile != "full":
        problems.append("PASS verdict without full profile")
    entries = manifest.get("files", [])
    listed = {}
    for e in entries:
        rel = e.get("path", "")
        if rel.startswith("/") or ".." in Path(rel).parts:
            problems.append(f"unsafe path in manifest: {rel!r}")
            continue
        if e.get("category") not in CATEGORIES or not rel.startswith(e["category"] + "/"):
            problems.append(f"category/path mismatch: {rel!r}")
        listed[rel] = e
    present = {e["category"] for e in entries if e.get("category") in CATEGORIES}
    if profile in ("full", "blocked"):
        missing = sorted(required_categories(profile) - present)
        if missing:
            problems.append(f"missing required categories: {missing}")
    else:
        problems.append(f"bad profile {profile!r}")
    on_disk = set()
    for f in sorted(pack.rglob("*")):
        if f.is_symlink():
            problems.append(f"symlink in pack: {f.relative_to(pack)}")
        elif f.is_file():
            rel = str(f.relative_to(pack))
            if rel not in ("MANIFEST.json", "SHA256SUMS.txt"):
                on_disk.add(rel)
    for rel in sorted(set(listed) - on_disk):
        problems.append(f"listed but missing on disk: {rel}")
    for rel in sorted(on_disk - set(listed)):
        problems.append(f"on disk but not in manifest: {rel}")
    for rel, e in sorted(listed.items()):
        f = pack / rel
        if not f.is_file() or f.is_symlink():
            continue
        if f.stat().st_size != e.get("bytes"):
            problems.append(f"size mismatch {rel}")
        if sha256_of(f) != e.get("sha256"):
            problems.append(f"sha256 mismatch {rel}")
        err = check_source_file(f)
        if err:
            problems.append(f"{rel}: {err}")
    sums = {}
    for line in sums_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        parts = line.split("  ", 1)
        if len(parts) != 2 or not SHA256_RE.match(parts[0]):
            problems.append(f"unparsable SHA256SUMS line: {line!r}")
            continue
        sums[parts[1]] = parts[0]
    if sums != {rel: e["sha256"] for rel, e in listed.items()}:
        problems.append("SHA256SUMS.txt disagrees with MANIFEST.json")
    if problems:
        for p in problems:
            print(f"FAIL {p}", file=sys.stderr)
        print(json.dumps({"status": "VERIFY_FAIL", "problems": len(problems)}))
        return 1
    print(json.dumps({"status": "VERIFY_OK_UNVERIFIED", "pack": str(pack),
                      "probe_id": manifest.get("probe_id"),
                      "verdict": verdict, "files": len(entries)}, indent=2))
    return 0


def _synthetic_tree(base, omit=(), extra=None):
    """Build a fake full-profile source tree under base/src."""
    src = base / "src"
    for cat in CATEGORIES:
        if cat in omit:
            continue
        d = src / cat
        d.mkdir(parents=True)
        if cat == "screen-media":
            (d / "screen-001.png").write_bytes(b"\x89PNG synthetic")
        else:
            (d / f"{cat}.md").write_text(f"# synthetic {cat}\nno identifiers\n",
                                         encoding="utf-8")
    if extra:
        extra(src)
    return src


def cmd_self_test(_args):
    import io
    from contextlib import redirect_stderr, redirect_stdout
    results = []

    def run(fn, ns):
        buf_o, buf_e = io.StringIO(), io.StringIO()
        with redirect_stdout(buf_o), redirect_stderr(buf_e):
            rc = fn(ns)
        return rc, buf_o.getvalue() + buf_e.getvalue()

    def pack_ns(src, out, verdict="INCONCLUSIVE", profile="full"):
        return argparse.Namespace(probe_id="synthetic-01", image_sha256="a" * 64,
                                  verdict=verdict, profile=profile, out=str(out),
                                  add=[], from_dir=str(src))

    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        src = _synthetic_tree(base / "ok")
        rc, _ = run(cmd_pack, pack_ns(src, base / "ok/pack"))
        results.append(("pack full profile", rc == 0))
        rc, out = run(cmd_verify, argparse.Namespace(pack=str(base / "ok/pack")))
        results.append(("verify packed evidence", rc == 0 and "VERIFY_OK" in out))
        rc, _ = run(cmd_pack, pack_ns(src, base / "ok/pack"))
        results.append(("overwrite refused", rc == 2))
        # tamper after packing
        victim = base / "ok/pack/host-log/host-log.md"
        victim.write_text("tampered\n", encoding="utf-8")
        rc, out = run(cmd_verify, argparse.Namespace(pack=str(base / "ok/pack")))
        results.append(("tamper detected", rc == 1 and "sha256 mismatch" in out))

        src = _synthetic_tree(base / "missing", omit=("usb-timeline",))
        rc, out = run(cmd_pack, pack_ns(src, base / "missing/pack"))
        results.append(("missing required category rejected",
                        rc == 2 and "usb-timeline" in out))
        rc, _ = run(cmd_pack, pack_ns(src, base / "missing/pack2",
                                      verdict="PASS", profile="blocked"))
        results.append(("PASS without full profile rejected", rc == 2))

        src = _synthetic_tree(base / "blocked",
                              omit=("host-log", "usb-timeline", "screen-media",
                                    "serial-log", "annotated-media"))
        rc, _ = run(cmd_pack, pack_ns(src, base / "blocked/pack",
                                      verdict="BLOCKED", profile="full"))
        results.append(("BLOCKED profile packs with minimum set", rc == 0))
        rc, _ = run(cmd_verify, argparse.Namespace(pack=str(base / "blocked/pack")))
        results.append(("BLOCKED pack verifies", rc == 0))

        def add_sensitive(s):
            (s / "host-log/persist.img").write_bytes(b"nope")
        src = _synthetic_tree(base / "sens", extra=add_sensitive)
        rc, out = run(cmd_pack, pack_ns(src, base / "sens/pack"))
        results.append(("sensitive partition file rejected",
                        rc == 2 and "sensitive" in out))

        def add_mac(s):
            (s / "usb-timeline/usb.md").write_text(
                "device aa:bb:cc:dd:ee:ff seen\n", encoding="utf-8")
        src = _synthetic_tree(base / "mac", extra=add_mac)
        rc, out = run(cmd_pack, pack_ns(src, base / "mac/pack"))
        results.append(("MAC in log rejected", rc == 2 and "MAC" in out))

        def add_link(s):
            (s / "host-log/link.md").symlink_to(s / "host-log/host-log.md")
        src = _synthetic_tree(base / "link", extra=add_link)
        rc, out = run(cmd_pack, pack_ns(src, base / "link/pack"))
        results.append(("symlink rejected", rc == 2 and "symlink" in out))

        # traversal entry smuggled into a manifest must fail verify
        src = _synthetic_tree(base / "trav")
        run(cmd_pack, pack_ns(src, base / "trav/pack"))
        mp = base / "trav/pack/MANIFEST.json"
        man = json.loads(mp.read_text(encoding="utf-8"))
        man["files"].append({"path": "../escape.md", "category": "host-log",
                             "bytes": 1, "sha256": "b" * 64})
        mp.write_text(json.dumps(man), encoding="utf-8")
        rc, out = run(cmd_verify, argparse.Namespace(pack=str(base / "trav/pack")))
        results.append(("manifest traversal rejected",
                        rc == 1 and "unsafe path" in out))

        rc, _ = run(cmd_init, argparse.Namespace(
            probe_id="synthetic-02", out=str(base / "init")))
        results.append(("init skeleton", rc == 0 and
                        (base / "init/src/probe-log").is_dir()))

    passed = sum(1 for _n, ok in results if ok)
    for name, ok in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    print(json.dumps({"status": "SELF_TEST", "passed": passed,
                      "total": len(results),
                      "evidence_grade": "synthetic only; no device, no probe"}))
    return 0 if passed == len(results) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init", help="create empty src/<category> skeleton")
    p.add_argument("--probe-id", required=True)
    p.add_argument("--out", required=True)
    p.set_defaults(fn=cmd_init)
    p = sub.add_parser("pack", help="collect + hash evidence into a pack")
    p.add_argument("--probe-id", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--from-dir", help="dir with one subdir per category")
    p.add_argument("--add", action="append", metavar="CATEGORY=PATH")
    p.add_argument("--verdict", choices=VERDICTS, default="INCONCLUSIVE")
    p.add_argument("--profile", choices=("full", "blocked"), default="full")
    p.add_argument("--image-sha256", help="frozen probe image hash binding")
    p.set_defaults(fn=cmd_pack)
    p = sub.add_parser("verify", help="verify a pack against its manifest")
    p.add_argument("--pack", required=True)
    p.set_defaults(fn=cmd_verify)
    p = sub.add_parser("self-test", help="synthetic tests in a temp dir")
    p.set_defaults(fn=cmd_self_test)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
