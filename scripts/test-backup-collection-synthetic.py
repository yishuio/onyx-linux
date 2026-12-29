#!/usr/bin/env python3
# UNVERIFIED SYNTHETIC HOST-SIDE DRILL ONLY -- ONYX-LINUX parallel KM.
# Exercises the *logic* of docs/risk/BACKUP_COLLECTION_RUNBOOK.md and
# docs/risk/RECOVERY_BACKUP_CHECKLIST.md section 2/3/4 (star minimum
# set, manifest format 3.1, copy verification, encrypted sensitive
# items, missing-item NO-GO) on a fully synthetic backup set built
# inside a TemporaryDirectory.  It closes the "no real backup set to
# drill branch S6 on" gap noted in
# docs/recovery/RECOVERY_DRILL_2026-12-24.md with synthetic material
# only.
#
# Hard limits, enforced in code:
#   * No device contact, no adb/fastboot, no subprocess, no network.
#   * Writes only inside tempfile.TemporaryDirectory(); nothing is
#     written into the project tree by this script.
#   * Every payload is deterministic synthetic bytes labelled
#     SYNTHETIC; no real partition, persist/modemst, userdata or
#     credential material is read or produced.
#   * The "encryption" here is a labelled placeholder envelope used
#     to test placement/key-separation/decrypt-sample logic.  It is
#     NOT real encryption and must never protect real sensitive data;
#     a real set needs a real encrypted medium with the key kept
#     separate (runbook 2.3 / checklist 3.5).
#   * The "offsite" copy is a second temporary directory on the same
#     volume: it simulates copy+hash verification only and does NOT
#     satisfy the offsite gate (same-volume snapshots never do).
#   * Verdict ceiling: even a perfect synthetic set yields
#     drill=PASS_SYNTHETIC_ONLY and real_probe_gate=NO_GO.  A PASS
#     here never means the star backup gate is met.
import argparse
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

VERSION_BINDING = "OS3.0.303.0.WOLCNXM"   # runbook/checklist baseline
BACKUP_SET_NAME = "onyx-20261224-99-" + VERSION_BINDING  # 99 = drill
CURRENT_SLOT = "_a"
SOURCE_SYNTHETIC = "synthetic_placeholder"
ALLOWED_SOURCES = {
    "device_readonly_export",      # checklist 3.1 source categories
    "official_package_offline",
    "app_level_backup",
    "host_snapshot",
    SOURCE_SYNTHETIC,              # drill only; forces real NO-GO
}
MANIFEST_NAME = "MANIFEST.sha256"
ENC_MAGIC = b"ONYX-SYNTH-ENC-PLACEHOLDER-v1\n"
# Synthetic drill key: lives only in memory / outside the set in the
# drill layout.  Never a real key; real keys stay separate (runbook).
SYNTHETIC_KEY = b"synthetic-drill-key-not-a-real-secret"

# Star minimum set (runbook section 2 / checklist section 2), as
# (category, relative path, slot, sensitive_encrypted_placeholder).
STAR_ITEMS = [
    # 2.1 partition table / dynamic-partition metadata
    ("2.1", "metadata/gpt-partitions.txt", "shared", False),
    ("2.1", "metadata/lpdump.txt", "shared", False),
    ("2.1", "metadata/slot-state.txt", "shared", False),
    # 2.2 boot-chain small partitions, current slot
    ("2.2", "partitions/boot_a.img", "_a", False),
    ("2.2", "partitions/init_boot_a.img", "_a", False),
    ("2.2", "partitions/vendor_boot_a.img", "_a", False),
    ("2.2", "partitions/dtbo_a.img", "_a", False),
    ("2.2", "partitions/vbmeta_a.img", "_a", False),
    ("2.2", "partitions/vbmeta_system_a.img", "_a", False),
    ("2.2", "partitions/recovery_a.img", "_a", False),
    # 2.3 calibration / baseband NV, highest sensitivity
    ("2.3", "partitions/persist.img.enc", "shared", True),
    ("2.3", "partitions/modemst1.img.enc", "shared", True),
    ("2.3", "partitions/modemst2.img.enc", "shared", True),
    ("2.3", "partitions/fsg.img.enc", "shared", True),
    ("2.3", "partitions/fsc.img.enc", "shared", True),
    # 2.4 userdata irreplaceable data, file/app level only (no bare
    # userdata image: FBE, checklist 0.4 / 2.5)
    ("2.4", "userdata/photo-sample.txt", "n/a", False),
    ("2.4", "userdata/document-sample.txt", "n/a", False),
    ("2.4", "userdata/account-recovery-checklist.txt", "n/a", False),
    # 2.5 KSU config and version record
    ("2.5", "ksu/ksu-version-record.txt", "n/a", False),
    ("2.5", "ksu/module-list.txt", "n/a", False),
    # 2.6 research snapshot + probe input registration
    ("2.6", "research/research-snapshot-note.txt", "n/a", False),
    ("2.6", "research/probe-image-hash-record.txt", "n/a", False),
    # H1-H5 host preparation record (runbook section 1)
    ("H", "metadata/host-prep-record.txt", "n/a", False),
]
STAR_CATEGORIES = ["2.1", "2.2", "2.3", "2.4", "2.5", "2.6", "H"]
FORBIDDEN_BASENAMES = {"userdata.img", "super.img"}  # bare-image rules
KEY_MARKERS = ("keyfile", ".key", "passphrase")


def synth_bytes(relpath, size=512):
    """Deterministic labelled synthetic payload for one item."""
    seed = hashlib.sha256(("KM-SYNTHETIC:" + relpath).encode()).digest()
    body = (seed * ((size // len(seed)) + 1))[:size]
    return b"SYNTHETIC-DRILL-ONLY " + relpath.encode() + b"\n" + body


def enc_placeholder_wrap(plaintext, key=SYNTHETIC_KEY):
    """Labelled placeholder envelope: magic + auth tag + keystream XOR.

    Logic-testing only (placement, key separation, decrypt sample,
    wrong-key rejection).  NOT cryptography for real data.
    """
    tag = hashlib.sha256(key + plaintext).digest()
    stream = b""
    counter = 0
    while len(stream) < len(plaintext):
        stream += hashlib.sha256(key + counter.to_bytes(4, "big")).digest()
        counter += 1
    cipher = bytes(p ^ s for p, s in zip(plaintext, stream))
    return ENC_MAGIC + tag + cipher


def enc_placeholder_unwrap(blob, key=SYNTHETIC_KEY):
    if not blob.startswith(ENC_MAGIC):
        raise ValueError("missing placeholder envelope magic")
    rest = blob[len(ENC_MAGIC):]
    tag, cipher = rest[:32], rest[32:]
    stream = b""
    counter = 0
    while len(stream) < len(cipher):
        stream += hashlib.sha256(key + counter.to_bytes(4, "big")).digest()
        counter += 1
    plain = bytes(c ^ s for c, s in zip(cipher, stream))
    if hashlib.sha256(key + plain).digest() != tag:
        raise ValueError("placeholder auth tag mismatch (wrong key/corrupt)")
    return plain


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def build_synthetic_set(root):
    """Create local set + simulated offsite copy + separate manifest
    hash record under root (a TemporaryDirectory).  Returns paths."""
    local = root / BACKUP_SET_NAME
    offsite = root / "simulated-offsite-same-volume" / BACKUP_SET_NAME
    separate = root / "separate-manifest-hash-record"
    for d in (local, separate):
        d.mkdir(parents=True)
    entries = []
    for _cat, rel, slot, sensitive in STAR_ITEMS:
        payload = synth_bytes(rel)
        if sensitive:
            payload = enc_placeholder_wrap(payload)
        path = local / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
        entries.append((sha256_hex(payload), len(payload),
                        SOURCE_SYNTHETIC, slot, rel))
    header = ("# backup_set: %s  device: onyx/25053RT47C  slot: %s  "
              "version: %s  SYNTHETIC DRILL ONLY\n"
              % (BACKUP_SET_NAME, CURRENT_SLOT, VERSION_BINDING))
    manifest = header + "".join(
        "%s  %d  %s  %s  %s\n" % e for e in sorted(entries, key=lambda e: e[4]))
    (local / MANIFEST_NAME).write_text(manifest, encoding="utf-8")
    # Manifest hash stored separately from the set (checklist 3.1).
    (separate / "MANIFEST.sha256.sha256").write_text(
        sha256_hex(manifest.encode()) + "  " + MANIFEST_NAME + "\n",
        encoding="utf-8")
    # Simulated offsite copy (same volume: verification logic only).
    shutil.copytree(local, offsite)
    return local, offsite, separate


def parse_manifest(text):
    header, entries, errors = {}, [], []
    for line in text.splitlines():
        if line.startswith("#"):
            tokens = line[1:].split()
            for i, token in enumerate(tokens):
                if token.endswith(":") and i + 1 < len(tokens):
                    header[token[:-1]] = tokens[i + 1]
                elif ":" in token:
                    k, v = token.split(":", 1)
                    if v:
                        header[k] = v
            continue
        if not line.strip():
            continue
        parts = line.split()
        if len(parts) != 5:
            errors.append("malformed manifest line: %r" % line)
            continue
        digest, size, source, slot, rel = parts
        if len(digest) != 64 or any(c not in "0123456789abcdef"
                                     for c in digest):
            errors.append("bad sha256 in manifest: %s" % rel)
        if not size.isdigit():
            errors.append("bad byte count in manifest: %s" % rel)
        if source not in ALLOWED_SOURCES:
            errors.append("unknown source category %r: %s" % (source, rel))
        entries.append({"sha256": digest, "bytes": int(size) if size.isdigit()
                        else -1, "source": source, "slot": slot, "rel": rel})
    return header, entries, errors


def evaluate(local, offsite, separate, decrypt_key=SYNTHETIC_KEY):
    """Gate evaluation.  Returns dict with per-category results,
    drill verdict and the (always capped) real probe gate."""
    problems = []
    category_ok = {c: True for c in STAR_CATEGORIES}
    manifest_path = local / MANIFEST_NAME
    if not manifest_path.is_file():
        return {"problems": ["manifest missing"], "category_ok": category_ok,
                "drill": "FAIL", "real_probe_gate": "NO_GO"}
    manifest_bytes = manifest_path.read_bytes()
    header, entries, errors = parse_manifest(manifest_bytes.decode("utf-8"))
    problems += errors
    if header.get("version") != VERSION_BINDING:
        problems.append("version binding mismatch: %r" % header.get("version"))
    if header.get("slot") != CURRENT_SLOT:
        problems.append("current-slot binding mismatch: %r"
                        % header.get("slot"))
    # Manifest hash must match the separately stored record.
    record = separate / "MANIFEST.sha256.sha256"
    if not record.is_file():
        problems.append("separate manifest-hash record missing")
    elif record.read_text(encoding="utf-8").split()[0] != sha256_hex(
            manifest_bytes):
        problems.append("manifest hash != separate record (tamper/drift)")
    by_rel = {e["rel"]: e for e in entries}
    if len(by_rel) != len(entries):
        problems.append("duplicate manifest entries")
    # Star completeness + per-item verification (local and offsite).
    for cat, rel, slot, sensitive in STAR_ITEMS:
        entry = by_rel.get(rel)
        if entry is None:
            problems.append("star item missing from manifest: %s (%s)"
                            % (rel, cat))
            category_ok[cat] = False
            continue
        if entry["slot"] != slot:
            problems.append("slot annotation mismatch: %s" % rel)
            category_ok[cat] = False
        for label, base in (("local", local), ("offsite", offsite)):
            path = base / rel
            if not path.is_file():
                problems.append("%s copy missing: %s" % (label, rel))
                category_ok[cat] = False
                continue
            data = path.read_bytes()
            if len(data) != entry["bytes"] or sha256_hex(data) != entry["sha256"]:
                problems.append("%s hash/size mismatch: %s" % (label, rel))
                category_ok[cat] = False
            if sensitive:
                if not data.startswith(ENC_MAGIC):
                    problems.append("sensitive item not in encrypted "
                                    "placeholder envelope: %s" % rel)
                    category_ok[cat] = False
                elif b"SYNTHETIC-DRILL-ONLY" in data:
                    problems.append("sensitive plaintext marker visible "
                                    "outside envelope: %s" % rel)
                    category_ok[cat] = False
    # Decrypt-sample one sensitive item (runbook 2.3: sample decrypt).
    sample = local / "partitions/persist.img.enc"
    if sample.is_file():
        try:
            plain = enc_placeholder_unwrap(sample.read_bytes(), decrypt_key)
            if not plain.startswith(b"SYNTHETIC-DRILL-ONLY"):
                problems.append("decrypt sample content unexpected")
                category_ok["2.3"] = False
        except ValueError as exc:
            problems.append("decrypt sample failed: %s" % exc)
            category_ok["2.3"] = False
    # No unlisted files, no bare userdata/super image, no key material
    # inside either copy of the set.
    for label, base in (("local", local), ("offsite", offsite)):
        for path in sorted(base.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(base).as_posix()
            if rel == MANIFEST_NAME:
                continue
            if rel not in by_rel:
                problems.append("unlisted file in %s set: %s" % (label, rel))
            if path.name in FORBIDDEN_BASENAMES:
                problems.append("bare image forbidden as backup: %s" % rel)
            if any(m in path.name.lower() for m in KEY_MARKERS):
                problems.append("key material inside %s set: %s"
                                % (label, rel))
    drill = "PASS_SYNTHETIC_ONLY" if not problems else "FAIL"
    # Real gate ceiling: synthetic sources / simulated same-volume
    # offsite can never satisfy the star gate, however clean the drill.
    synthetic = any(e["source"] == SOURCE_SYNTHETIC for e in entries)
    real_gate = "NO_GO"
    real_reasons = []
    if problems:
        real_reasons.append("drill problems present")
    if synthetic:
        real_reasons.append("synthetic placeholder sources, no real "
                            "device collection")
    real_reasons.append("offsite copy simulated on same volume, "
                        "real offsite snapshot absent")
    real_reasons.append("probe still needs separate authorization")
    return {"problems": problems, "category_ok": category_ok,
            "drill": drill, "real_probe_gate": real_gate,
            "real_gate_reasons": real_reasons,
            "entries": len(entries)}


def run_drill():
    results = []

    def check(name, condition, detail=""):
        results.append({"name": name, "pass": bool(condition),
                        "detail": detail})

    def fresh():
        tmp = tempfile.TemporaryDirectory(prefix="onyx-km-drill-")
        root = Path(tmp.name)
        local, offsite, separate = build_synthetic_set(root)
        return tmp, local, offsite, separate

    # Positive: complete synthetic set passes the drill, real gate
    # stays NO-GO by construction.
    tmp, local, offsite, separate = fresh()
    with tmp:
        r = evaluate(local, offsite, separate)
        check("complete synthetic set: drill PASS_SYNTHETIC_ONLY",
              r["drill"] == "PASS_SYNTHETIC_ONLY", "; ".join(r["problems"]))
        check("complete synthetic set: all star categories ok",
              all(r["category_ok"].values()), str(r["category_ok"]))
        check("complete synthetic set: real probe gate still NO-GO",
              r["real_probe_gate"] == "NO_GO"
              and any("synthetic" in x for x in r["real_gate_reasons"]))
        check("manifest entry count equals star item count",
              r["entries"] == len(STAR_ITEMS), str(r["entries"]))

    # Missing-item NO-GO: removing any one star category's item must
    # fail the drill and flag that category (runbook section 0.5).
    for cat in STAR_CATEGORIES:
        rel = next(rel for c, rel, _s, _e in STAR_ITEMS if c == cat)
        tmp, local, offsite, separate = fresh()
        with tmp:
            (local / rel).unlink()
            (offsite / rel).unlink()
            r = evaluate(local, offsite, separate)
            check("missing %s item (%s): drill FAIL + category flagged"
                  % (cat, rel),
                  r["drill"] == "FAIL" and not r["category_ok"][cat]
                  and r["real_probe_gate"] == "NO_GO")

    # Corruption / tamper / placement negatives.
    def mutated(name, mutate, expect_substr):
        tmp, local, offsite, separate = fresh()
        with tmp:
            mutate(local, offsite, separate)
            r = evaluate(local, offsite, separate)
            check(name, r["drill"] == "FAIL" and any(
                expect_substr in p for p in r["problems"]),
                "; ".join(r["problems"]))

    def corrupt_local(local, offsite, separate):
        p = local / "partitions/boot_a.img"
        p.write_bytes(p.read_bytes() + b"x")
    mutated("corrupted local boot_a detected", corrupt_local,
            "local hash/size mismatch")

    def corrupt_offsite(local, offsite, separate):
        p = offsite / "partitions/boot_a.img"
        p.write_bytes(p.read_bytes() + b"x")
    mutated("corrupted offsite copy detected", corrupt_offsite,
            "offsite hash/size mismatch")

    def tamper_manifest(local, offsite, separate):
        p = local / MANIFEST_NAME
        p.write_text(p.read_text(encoding="utf-8").replace(
            VERSION_BINDING, "OS0.0.0.0.FAKE"), encoding="utf-8")
    mutated("manifest tamper detected via separate hash record",
            tamper_manifest, "manifest hash != separate record")

    def drop_separate(local, offsite, separate):
        (separate / "MANIFEST.sha256.sha256").unlink()
    mutated("missing separate manifest-hash record detected",
            drop_separate, "separate manifest-hash record missing")

    def plaintext_sensitive(local, offsite, separate):
        # Replace envelope with plaintext and fix manifest+record so
        # only the encryption-placement rule can catch it.
        rel = "partitions/persist.img.enc"
        plain = synth_bytes(rel)
        for base in (local, offsite):
            (base / rel).write_bytes(plain)
        _rewrite_manifest(local, offsite, separate, rel, plain)
    mutated("unencrypted sensitive item rejected", plaintext_sensitive,
            "not in encrypted placeholder envelope")

    def key_inside(local, offsite, separate):
        (local / "metadata/backup.keyfile").write_bytes(b"SYNTHETIC")
    mutated("key material inside set rejected", key_inside,
            "key material inside")

    def bare_userdata(local, offsite, separate):
        (local / "userdata/userdata.img").write_bytes(b"SYNTHETIC")
    mutated("bare userdata image rejected (FBE rule)", bare_userdata,
            "bare image forbidden")

    def unlisted(local, offsite, separate):
        (local / "metadata/stray.txt").write_bytes(b"SYNTHETIC")
    mutated("unlisted extra file rejected (whole-set isolation)",
            unlisted, "unlisted file")

    # Wrong-key decrypt sample must fail closed.
    tmp, local, offsite, separate = fresh()
    with tmp:
        r = evaluate(local, offsite, separate,
                     decrypt_key=b"wrong-synthetic-key")
        check("wrong-key decrypt sample fails closed",
              r["drill"] == "FAIL" and not r["category_ok"]["2.3"],
              "; ".join(r["problems"]))

    # Envelope roundtrip unit check.
    blob = enc_placeholder_wrap(b"SYNTHETIC-DRILL-ONLY unit")
    check("placeholder envelope roundtrip",
          enc_placeholder_unwrap(blob) == b"SYNTHETIC-DRILL-ONLY unit"
          and b"SYNTHETIC-DRILL-ONLY unit" not in blob)
    return results


def _rewrite_manifest(local, offsite, separate, rel, new_data):
    """Test helper: make manifest/record consistent with new_data so a
    single targeted rule is what fails."""
    for base in (local, offsite):
        path = base / MANIFEST_NAME
        lines = []
        for line in path.read_text(encoding="utf-8").splitlines():
            parts = line.split()
            if len(parts) == 5 and parts[4] == rel:
                line = "%s  %d  %s  %s  %s" % (
                    sha256_hex(new_data), len(new_data), parts[2],
                    parts[3], rel)
            lines.append(line)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    manifest = (local / MANIFEST_NAME).read_bytes()
    (separate / "MANIFEST.sha256.sha256").write_text(
        sha256_hex(manifest) + "  " + MANIFEST_NAME + "\n",
        encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="ONYX star-backup synthetic drill (host-side only)")
    parser.add_argument("--json", action="store_true",
                        help="emit JSON summary")
    args = parser.parse_args(argv)
    results = run_drill()
    passed = sum(1 for r in results if r["pass"])
    summary = {
        "drill": "PASS_SYNTHETIC_ONLY" if passed == len(results) else "FAIL",
        "real_probe_gate": "NO_GO",
        "passed": passed, "total": len(results),
        "results": results,
        "note": "Synthetic logic drill only; no device collection, "
                "no real offsite snapshot, star gate unmet.",
    }
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print("%s %s%s" % ("PASS" if r["pass"] else "FAIL", r["name"],
                               (" -- " + r["detail"])
                               if r["detail"] and not r["pass"] else ""))
        print("drill=%s real_probe_gate=NO_GO (%d/%d)"
              % (summary["drill"], passed, len(results)))
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
