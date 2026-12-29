#!/usr/bin/env python3
"""userdata core-set collection draft (WiFi/USB). DRY-RUN ONLY by default.

Does not contact any device unless --execute AND ONYX_USERDATA_CONFIRM=YES
are both given at real run time (separate user authorization required).
Core set per docs/recovery/USERDATA_INVENTORY_2026-12-25.md:
DCIM+Pictures+Documents+Movies+Music (~4.89 GiB, 6329 files).
Download optional opt-in; Android/ excluded always.
"""
import argparse, hashlib, json, os, shlex, sys

CORE = ["DCIM", "Pictures", "Documents", "Movies", "Music"]
OPTIONAL = ["Download"]
EXCLUDE_ALWAYS = ["Android"]
CORE_BYTES_EST = 5132988 * 1024
DOWNLOAD_BYTES_EST = 10706096 * 1024

def select_dirs(include_download=False):
    dirs = list(CORE) + (list(OPTIONAL) if include_download else [])
    assert not (set(dirs) & set(EXCLUDE_ALWAYS))
    return dirs

def estimate_bytes(include_download=False):
    return CORE_BYTES_EST + (DOWNLOAD_BYTES_EST if include_download else 0)

def preflight(free_bytes, include_download=False, margin=1.2):
    need = int(estimate_bytes(include_download) * margin)
    return {"need_bytes": need, "free_bytes": free_bytes, "ok": free_bytes >= need}

def build_plan(transport, host, dest, include_download=False):
    """Return list of argv lists (not executed). transport: wifi|usb."""
    dirs = select_dirs(include_download)
    cmds = []
    if transport == "wifi":
        # rsync over SSH on LAN; resumable per-file, no phone temp files.
        for d in dirs:
            cmds.append(["rsync", "-a", "--partial", "--append-verify",
                         "-e", "ssh -p 8022",
                         f"{host}:/sdcard/{d}/", f"{dest}/{d}/"])
    elif transport == "usb":
        for d in dirs:
            cmds.append(["adb", "pull", "-a", f"/sdcard/{d}", f"{dest}/"])
    else:
        raise ValueError(f"unknown transport {transport}")
    # manifest + encrypt-after-collect (plaintext never uploaded)
    cmds.append(["bash", "-c",
                 f"cd {shlex.quote(dest)} && find . -type f -print0 | sort -z | "
                 "xargs -0 sha256sum > MANIFEST.sha256"])
    cmds.append(["gpg", "--symmetric", "--cipher-algo", "AES256",
                 "-o", f"{dest}.tar.gpg", f"{dest}.tar"])
    return cmds

def manifest_digest(entries):
    """entries: list of (relpath, sha256hex). Order-independent digest."""
    h = hashlib.sha256()
    for rel, digest in sorted(entries):
        h.update(f"{digest}  {rel}\n".encode())
    return h.hexdigest()

def self_test():
    n = 0
    def check(cond, msg):
        nonlocal n
        assert cond, msg; n += 1
    check(select_dirs() == CORE, "core dirs")
    check("Download" in select_dirs(True), "download opt-in")
    check("Android" not in select_dirs(True), "android excluded")
    check(estimate_bytes() == CORE_BYTES_EST, "core estimate")
    check(estimate_bytes(True) > estimate_bytes(), "download larger")
    check(preflight(10**12)["ok"], "preflight ok")
    check(not preflight(1024)["ok"], "preflight blocks small disk")
    for t in ("wifi", "usb"):
        plan = build_plan(t, "<termux-user>@192.168.1.50", "/tmp/ud")
        check(len(plan) == len(CORE) + 2, f"{t} plan length")
        flat = " ".join(" ".join(c) for c in plan)
        check("Android" not in flat and "Download" not in flat, f"{t} exclusions")
        check("MANIFEST.sha256" in flat and "AES256" in flat, f"{t} manifest+encrypt")
    plan = build_plan("wifi", "h", "/tmp/ud", include_download=True)
    check(any("Download" in " ".join(c) for c in plan), "download in plan when opted")
    try:
        build_plan("relay", "h", "/tmp/ud"); check(False, "relay rejected")
    except ValueError:
        check(True, "relay rejected (mobile relay stalled 2026-12-25)")
    d1 = manifest_digest([("a", "00"), ("b", "11")])
    d2 = manifest_digest([("b", "11"), ("a", "00")])
    check(d1 == d2 and len(d1) == 64, "manifest digest order-independent")
    print(f"self-test {n}/{n} PASS")
    return 0

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--transport", choices=["wifi", "usb"], default="wifi")
    ap.add_argument("--host", default="<termux-user>@<LAN-IP>")
    ap.add_argument("--dest", default="backups/userdata-core")
    ap.add_argument("--include-download", action="store_true")
    ap.add_argument("--execute", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    plan = build_plan(a.transport, a.host, a.dest, a.include_download)
    print(json.dumps({"dry_run": not a.execute, "transport": a.transport,
                      "est_bytes": estimate_bytes(a.include_download),
                      "commands": [" ".join(map(shlex.quote, c)) for c in plan]},
                     ensure_ascii=False, indent=2))
    if a.execute:
        if os.environ.get("ONYX_USERDATA_CONFIRM") != "YES":
            print("REFUSED: --execute needs ONYX_USERDATA_CONFIRM=YES "
                  "and separate user authorization", file=sys.stderr)
            return 2
        print("REFUSED: draft only; real execution is a separate authorized step",
              file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
