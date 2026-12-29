#!/usr/bin/env python3
"""Synthetic rehearsal of probe-day evidence archiving. No device contact:
never invokes adb/fastboot, never networks; all evidence is synthetic text
written under a temp dir. Complements probe-evidence-pack.py (real pack
archiving/verification) by rehearsing, before probe day:
  1. the day-directory layout,
  2. MANIFEST.json + SHA256SUMS.txt generation and re-verification
     (tamper / missing / extra file detection),
  3. verdict-record field consistency (strong/medium/weak signal vs
     PASS/FAIL/INCONCLUSIVE/HARD_STOP, per stage-1 execution package S4),
  4. the retention rule: weak-signal and FAIL/INCONCLUSIVE evidence is
     never deleted (deletion attempts are refused fail-closed).
A synthetic pass proves only that the archiving mechanics work; it does
not prove UEFI executed and never upgrades a probe verdict."""
import hashlib, json, pathlib, sys, tempfile

SCHEMA = "onyx-probe-evidence-archive-synth/1"
# Day-directory layout: probe-evidence/<date>/<stage>/<category>/
CATEGORIES = ["00-authorization", "01-preflight", "02-host-log",
              "03-usb-timeline", "04-screen-media", "05-probe-log",
              "06-verdict"]
SIGNAL_LEVELS = ("strong", "medium", "weak", "none")
VERDICTS = ("PASS", "FAIL", "INCONCLUSIVE", "HARD_STOP")
# Evidence that must be kept: weak signal, or any non-PASS verdict.
KEEP_VERDICTS = ("FAIL", "INCONCLUSIVE", "HARD_STOP")


def day_dir(root, date, stage="stage1-fd"):
    d = pathlib.Path(root) / "probe-evidence" / date / stage
    for c in CATEGORIES:
        (d / c).mkdir(parents=True, exist_ok=True)
    return d


def write_synthetic_evidence(d, verdict_rec):
    """Synthetic stand-ins only; filenames mirror probe-day categories."""
    files = {
        "00-authorization/authorization.txt": "SYNTHETIC authorization record\n",
        "01-preflight/preflight.txt": "SYNTHETIC P-05M/06/07/08 checklist\n",
        "02-host-log/host.log": "SYNTHETIC host log, unedited\n",
        "03-usb-timeline/usb-timeline.txt": "SYNTHETIC USB timeline\n",
        "04-screen-media/screen-note.txt": "SYNTHETIC screen media placeholder\n",
        "05-probe-log/probe-log.md": "SYNTHETIC probe log\n",
        "06-verdict/verdict.json": json.dumps(verdict_rec, indent=2) + "\n",
    }
    for rel, text in files.items():
        (d / rel).write_text(text)
    return sorted(files)


def build_manifest(d):
    entries = []
    for p in sorted(d.rglob("*")):
        if p.is_file() and p.name not in ("MANIFEST.json", "SHA256SUMS.txt"):
            data = p.read_bytes()
            entries.append({"path": p.relative_to(d).as_posix(),
                            "size": len(data),
                            "sha256": hashlib.sha256(data).hexdigest()})
    manifest = {"schema": SCHEMA, "files": entries}
    (d / "MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
    (d / "SHA256SUMS.txt").write_text(
        "".join(f"{e['sha256']}  {e['path']}\n" for e in entries))
    return manifest


def verify_manifest(d):
    """Returns list of problems; empty = pack intact."""
    problems = []
    manifest = json.loads((d / "MANIFEST.json").read_text())
    listed = {e["path"]: e for e in manifest["files"]}
    sums = {}
    for line in (d / "SHA256SUMS.txt").read_text().splitlines():
        h, _, rel = line.partition("  ")
        sums[rel] = h
    if set(sums) != set(listed):
        problems.append("SHA256SUMS/MANIFEST file set mismatch")
    for rel, e in listed.items():
        p = d / rel
        if not p.is_file():
            problems.append(f"missing {rel}"); continue
        data = p.read_bytes()
        if len(data) != e["size"]:
            problems.append(f"size mismatch {rel}")
        if hashlib.sha256(data).hexdigest() != e["sha256"]:
            problems.append(f"hash mismatch {rel}")
        if sums.get(rel) != e["sha256"]:
            problems.append(f"sums mismatch {rel}")
    for p in sorted(d.rglob("*")):
        if p.is_file() and p.name not in ("MANIFEST.json", "SHA256SUMS.txt"):
            if p.relative_to(d).as_posix() not in listed:
                problems.append(f"extra unlisted {p.relative_to(d).as_posix()}")
    return problems


def check_verdict(rec):
    """Verdict-record consistency per execution package S4. Returns problems.
    Fields: signal_level, verdict, screen_bds_text, usb_timeline,
    returned_ok, baseline_recheck_ok, error_receipt, instant_return,
    unregistered_boot_item, hard_stop, retention."""
    p = []
    if rec.get("signal_level") not in SIGNAL_LEVELS:
        p.append("signal_level invalid")
    if rec.get("verdict") not in VERDICTS:
        p.append("verdict invalid")
        return p
    strong = rec.get("screen_bds_text") and rec.get("returned_ok") \
        and rec.get("baseline_recheck_ok")
    medium = rec.get("usb_timeline") and rec.get("returned_ok") \
        and rec.get("baseline_recheck_ok")
    if rec.get("error_receipt") or rec.get("instant_return"):
        if rec["verdict"] != "FAIL":
            p.append("error/instant-return must be FAIL")
    elif rec.get("unregistered_boot_item") or rec.get("hard_stop"):
        if rec["verdict"] != "HARD_STOP":
            p.append("unregistered item/hard stop must be HARD_STOP")
    elif strong:
        if rec["signal_level"] != "strong" or rec["verdict"] != "PASS":
            p.append("strong signal must record strong/PASS")
    elif medium:
        if rec["signal_level"] != "medium":
            p.append("usb+return+recheck must record medium")
        if rec["verdict"] == "FAIL":
            p.append("medium signal cannot be FAIL without error")
    else:  # weak only: Booting OKAY / solid colour / duration
        if rec["verdict"] != "INCONCLUSIVE":
            p.append("weak signal must be INCONCLUSIVE, never PASS/FAIL")
        if rec["signal_level"] not in ("weak", "none"):
            p.append("weak-only observation cannot claim strong/medium")
    if rec["verdict"] == "PASS" and not strong:
        p.append("PASS requires strong signal + return + baseline recheck")
    # Retention: weak signal or non-PASS verdict => keep, never delete.
    if rec["signal_level"] in ("weak", "none") or rec["verdict"] in KEEP_VERDICTS:
        if rec.get("retention") != "keep":
            p.append("weak/FAIL/INCONCLUSIVE evidence retention must be keep")
    return p


def request_delete(rec):
    """Deletion gate: weak/FAIL/INCONCLUSIVE/HARD_STOP evidence is refused."""
    if rec.get("signal_level") in ("weak", "none") \
            or rec.get("verdict") in KEEP_VERDICTS:
        return (False, "refused: weak/failure evidence is never deleted")
    return (False, "refused: synthetic rehearsal never deletes evidence")


BASE = dict(signal_level="weak", verdict="INCONCLUSIVE",
            screen_bds_text=False, usb_timeline=False, returned_ok=True,
            baseline_recheck_ok=True, error_receipt=False,
            instant_return=False, unregistered_boot_item=False,
            hard_stop=False, retention="keep")


def selftest():
    cases = []
    def chk(name, got, want): cases.append((name, got == want, got, want))
    with tempfile.TemporaryDirectory() as td:
        d = day_dir(td, "2026-12-25")
        chk("layout categories", sorted(p.name for p in d.iterdir()),
            CATEGORIES)
        rels = write_synthetic_evidence(d, BASE)
        manifest = build_manifest(d)
        chk("manifest schema", manifest["schema"], SCHEMA)
        chk("manifest file count", len(manifest["files"]), len(rels))
        chk("verify intact", verify_manifest(d), [])
        # tamper detection
        victim = d / "02-host-log/host.log"
        orig = victim.read_bytes()
        victim.write_bytes(orig + b"tamper\n")
        chk("tamper detected", any("host.log" in x
            for x in verify_manifest(d)), True)
        victim.write_bytes(orig)
        chk("verify restored", verify_manifest(d), [])
        # missing + extra detection
        gone = d / "03-usb-timeline/usb-timeline.txt"
        saved = gone.read_bytes(); gone.unlink()
        chk("missing detected", any("missing" in x
            for x in verify_manifest(d)), True)
        gone.write_bytes(saved)
        (d / "05-probe-log/extra.txt").write_text("extra\n")
        chk("extra detected", any("extra" in x
            for x in verify_manifest(d)), True)
        (d / "05-probe-log/extra.txt").unlink()
        chk("verify clean again", verify_manifest(d), [])
    # verdict-field consistency
    chk("weak inconclusive ok", check_verdict(BASE), [])
    chk("weak PASS rejected",
        bool(check_verdict(dict(BASE, verdict="PASS"))), True)
    chk("weak FAIL rejected",
        bool(check_verdict(dict(BASE, verdict="FAIL"))), True)
    chk("weak claim strong rejected",
        bool(check_verdict(dict(BASE, signal_level="strong"))), True)
    strong = dict(BASE, signal_level="strong", verdict="PASS",
                  screen_bds_text=True)
    chk("strong PASS ok", check_verdict(strong), [])
    chk("strong w/o recheck rejected",
        bool(check_verdict(dict(strong, baseline_recheck_ok=False))), True)
    medium = dict(BASE, signal_level="medium", verdict="INCONCLUSIVE",
                  usb_timeline=True)
    chk("medium ok", check_verdict(medium), [])
    err = dict(BASE, verdict="FAIL", error_receipt=True)
    chk("error FAIL ok", check_verdict(err), [])
    chk("error as PASS rejected",
        bool(check_verdict(dict(err, verdict="PASS"))), True)
    chk("unregistered must hard-stop",
        bool(check_verdict(dict(BASE, unregistered_boot_item=True))), True)
    chk("retention missing rejected",
        bool(check_verdict(dict(BASE, retention="delete"))), True)
    # retention / deletion gate
    chk("delete weak refused", request_delete(BASE)[0], False)
    chk("delete FAIL refused", request_delete(err)[0], False)
    chk("delete PASS refused in synth", request_delete(strong)[0], False)
    bad = [c for c in cases if not c[1]]
    for n, ok, got, want in cases:
        print(f"{'PASS' if ok else 'FAIL'} {n}"
              + ("" if ok else f" got={got} want={want}"))
    print(f"SUMMARY {len(cases)-len(bad)}/{len(cases)} PASS "
          f"(synthetic, no device)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(selftest())
