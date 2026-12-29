#!/usr/bin/env python3
# ONYX-LINUX local cron wrapper for static regression (UNVERIFIED).
# Host-side only: runs scripts/run-static-checks.py, no network, no
# device, no external CI service. Intended for a user crontab entry;
# this script never installs or modifies any crontab itself.
# Exit codes: checker rc propagated; 75 = another run holds the lock
# (cron overlap, skipped); 124 = timeout.
import argparse
import fcntl
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOG_DIR = ROOT / "backups" / "ci-local-logs"
SUMMARY_RE = re.compile(r"SUMMARY pass=(\d+) fail=(\d+) skip=(\d+) total=(\d+)")


def rotate(log_dir, keep):
    logs = sorted(log_dir.glob("run-*.log"))
    for old in logs[:-keep] if keep > 0 else logs:
        old.unlink(missing_ok=True)


def run_once(command, log_dir, timeout, keep):
    log_dir.mkdir(parents=True, exist_ok=True)
    lock_f = open(log_dir / ".lock", "w")
    try:
        fcntl.flock(lock_f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("ci-local: another run holds the lock, skipping")
        return 75
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    log_path = log_dir / f"run-{stamp}.log"
    t0 = time.monotonic()
    timed_out = False
    try:
        p = subprocess.run(command, cwd=ROOT, capture_output=True,
                           text=True, timeout=timeout)
        rc, out = p.returncode, p.stdout + p.stderr
    except subprocess.TimeoutExpired as e:
        timed_out = True
        rc = 124
        out = (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        out += f"\nci-local: TIMEOUT after {timeout}s\n"
    dur = round(time.monotonic() - t0, 1)
    log_path.write_text(out)
    m = SUMMARY_RE.search(out)
    summary = ({"pass": int(m.group(1)), "fail": int(m.group(2)),
                "skip": int(m.group(3)), "total": int(m.group(4))}
               if m else None)
    latest = {"run_at": stamp, "rc": rc, "duration_s": dur,
              "timed_out": timed_out, "summary": summary,
              "log": log_path.name,
              "note": "static/synthetic only, not device verification"}
    tmp = log_dir / ".latest.json.tmp"
    tmp.write_text(json.dumps(latest, indent=2) + "\n")
    tmp.replace(log_dir / "latest.json")
    rotate(log_dir, keep)
    print(f"ci-local: rc={rc} dur={dur}s summary={summary} log={log_path}")
    return rc


def self_test():
    results = []

    def check(name, cond):
        results.append(cond)
        print(f"[{'PASS' if cond else 'FAIL'}] {name}")

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        fake_pass = [sys.executable, "-c",
                     "print('SUMMARY pass=3 fail=0 skip=1 total=4')"]
        rc = run_once(fake_pass, td / "a", 30, 5)
        latest = json.loads((td / "a" / "latest.json").read_text())
        check("pass rc+summary", rc == 0 and latest["summary"]["pass"] == 3)
        fake_fail = [sys.executable, "-c",
                     "import sys; print('SUMMARY pass=1 fail=2 skip=0 total=3'); sys.exit(1)"]
        rc = run_once(fake_fail, td / "b", 30, 5)
        check("fail rc propagated", rc == 1)
        rc = run_once([sys.executable, "-c", "print('no summary')"],
                      td / "c", 30, 5)
        latest = json.loads((td / "c" / "latest.json").read_text())
        check("missing summary recorded null", rc == 0 and latest["summary"] is None)
        # lock contention
        d = td / "d"; d.mkdir()
        held = open(d / ".lock", "w")
        fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        rc = run_once(fake_pass, d, 30, 5)
        check("lock contention rc=75", rc == 75)
        held.close()
        # timeout
        rc = run_once([sys.executable, "-c", "import time; time.sleep(5)"],
                      td / "e", 1, 5)
        check("timeout rc=124", rc == 124)
        # rotation
        d = td / "f"; d.mkdir()
        for i in range(6):
            (d / f"run-2026010{i}T000000Z.log").write_text("x")
        rotate(d, 2)
        check("rotation keeps newest", len(list(d.glob("run-*.log"))) == 2)
    ok = all(results)
    print(json.dumps({"self_test": "PASS" if ok else "FAIL",
                      "passed": sum(results), "total": len(results)}))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--log-dir", type=Path, default=DEFAULT_LOG_DIR)
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--keep", type=int, default=30)
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    cmd = [sys.executable, str(ROOT / "scripts" / "run-static-checks.py")]
    return run_once(cmd, args.log_dir, args.timeout, args.keep)


if __name__ == "__main__":
    sys.exit(main())
