#!/usr/bin/env python3
"""First-boot assembly pipeline dry-run for ONYX-LINUX (host-side only).

UNVERIFIED / do-not-flash. No device access, no fastboot. Runs the
whole assembly chain end to end so process bugs surface before real
collection data exists (design per Elaina synthetic dry-run check,
2026-12-26, relayed):
  collection -> dtb-gen gen -> reverse verify -> dtc -> DTB
  kernel+initrd+DTB -> hkub-pack (env same-source, bootargs assert)
  gzip(u-boot.bin)+appended u-boot.dtb + HKUB ramdisk
      -> Android boot image header v1 (page 2048, cmdline empty)
  static acceptance (parse-back, magics, sizes, budget vs the
      measured 768 MiB max-download-size, hash manifest)
  layout-check over synthetic candidate placements + range scan
With --synthetic every output filename carries SYNTHETIC, outputs go
to a dedicated directory, and the manifest is marked SYNTHETIC; a
synthetic image must never enter a formal manifest. Real assembly
later swaps only the collection input (and drops --synthetic).
Proves toolchain flow only -- not device values, placement, or boot.
"""
import argparse, gzip, hashlib, json, os, shutil, struct, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOTARGS = ("console=tty0 loglevel=8 maxcpus=1 panic=0 earlyprintk "
            "ignore_loglevel printk.devkmsg=on")
MAX_DOWNLOAD = 805306368  # measured 2026-12-26, ABL mode

def sha(b): return hashlib.sha256(b).hexdigest()
def align(x, a): return (x + a - 1) & ~(a - 1)

def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    print("+", " ".join(cmd), "rc=", r.returncode)
    if r.stdout.strip(): print(r.stdout.strip())
    if r.returncode != 0:
        print(r.stderr.strip(), file=sys.stderr)
        raise SystemExit(f"FAILED: {' '.join(cmd)}")
    return r

def boot_image_v1(kernel_seg, ramdisk):
    """Android boot image header v1, mkbootimg defaults (base
    0x10000000, page 2048); cmdline empty -- bootargs live only in
    the HKUB env entry. Address fields are defaults, never used to
    try to dictate ABL placement."""
    page, base = 2048, 0x10000000
    ident = hashlib.sha1()
    for blob in (kernel_seg, ramdisk, b""):
        ident.update(blob); ident.update(struct.pack("<I", len(blob)))
    hdr = struct.pack(
        "<8s10I16s512s32s1024sIQI",
        b"ANDROID!", len(kernel_seg), base + 0x8000,
        len(ramdisk), base + 0x1000000, 0, base + 0xF00000,
        base + 0x100, page, 1, 0, b"", b"",
        ident.digest().ljust(32, b"\0"), b"", 0, 0, 1648)
    assert len(hdr) == 1648, len(hdr)
    out = bytearray()
    for blob in (hdr, kernel_seg, ramdisk):
        out += blob
        out += b"\0" * (align(len(out), page) - len(out))
    return bytes(out)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--collection", required=True)
    ap.add_argument("--kernel", required=True)
    ap.add_argument("--initrd", required=True)
    ap.add_argument("--uboot", required=True)
    ap.add_argument("--uboot-dtb", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--allow-borrowed", action="store_true")
    ap.add_argument("--candidate", action="append", default=[])
    ap.add_argument("--scan")
    ap.add_argument("--bootargs", default=BOOTARGS)
    ap.add_argument("--dts-append", help="file with DTS nodes inserted before final root close")
    a = ap.parse_args()
    tag = "-SYNTHETIC" if a.synthetic else ""
    os.makedirs(a.outdir, exist_ok=True)
    def out(name): return os.path.join(a.outdir, name + tag)
    py = sys.executable
    borrowed = ["--allow-borrowed"] if a.allow_borrowed else []

    # 1-3. DTB: gen -> reverse verify -> dtc
    r = run([py, f"{ROOT}/scripts/dtb-gen.py", "gen", a.collection]
            + borrowed)
    dts = r.stdout
    if a.synthetic:
        dts = ("/* SYNTHETIC collection values -- invented, not device "
               "data, not for flashing */\n" + dts)
    if a.dts_append:
        frag = open(a.dts_append).read()
        assert dts.rstrip().endswith("};")
        dts = dts.rstrip()[:-2] + frag + "};\n"
    open(out("firstboot") + ".dts", "w").write(dts)
    if not a.dts_append:
        run([py, f"{ROOT}/scripts/dtb-gen.py", "verify", a.collection,
             out("firstboot") + ".dts"] + borrowed)
    else:
        print("dtb-gen verify skipped for --dts-append variant (extra nodes); dtc + static checks still run")
    dtc = os.environ.get("DTC") or shutil.which("dtc")
    if not dtc:
        raise SystemExit("FAILED: no dtc (set DTC=path); not skipping")
    run([dtc, "-I", "dts", "-O", "dtb", "-o", out("firstboot") + ".dtb",
         out("firstboot") + ".dts"])
    dtb = open(out("firstboot") + ".dtb", "rb").read()

    # 4. HKUB container
    run([py, f"{ROOT}/scripts/hkub-pack.py", "--kernel", a.kernel,
         "--initrd", a.initrd, "--dtb", out("firstboot") + ".dtb",
         "-o", out("payload") + ".hkub", "--bootargs", a.bootargs])
    run([py, f"{ROOT}/scripts/hkub-pack.py", "--verify",
         out("payload") + ".hkub"])
    container = open(out("payload") + ".hkub", "rb").read()

    # 5. boot header v1: kernel = gzip(u-boot) + appended DTB
    uboot = open(a.uboot, "rb").read()
    uboot_dtb = open(a.uboot_dtb, "rb").read()
    kernel_seg = gzip.compress(uboot, compresslevel=9, mtime=0) + uboot_dtb
    img = boot_image_v1(kernel_seg, container)
    open(out("boot") + ".img", "wb").write(img)

    # 6. static acceptance: parse everything back
    checks = []
    def chk(name, cond, extra=""):
        checks.append((name, bool(cond)))
        print(("PASS " if cond else "FAIL ") + name + (f" {extra}" if extra else ""))
    magic, ksize, kaddr, rsize, raddr, ssize, saddr, taddr, page, hver, \
        osver = struct.unpack_from("<8s10I", img, 0)
    cmdline = img[64:64 + 512].split(b"\0")[0]
    rec_size, rec_off, hdr_size = struct.unpack_from("<IQI", img, 1632)
    chk("boot-magic", magic == b"ANDROID!")
    chk("header-version-1", hver == 1 and hdr_size == 1648)
    chk("page-2048", page == 2048)
    chk("kernel-size-matches", ksize == len(kernel_seg), str(ksize))
    chk("ramdisk-size-matches", rsize == len(container), str(rsize))
    chk("second-size-0", ssize == 0)
    chk("cmdline-empty", cmdline == b"")
    chk("recovery-dtbo-0", rec_size == 0 and rec_off == 0)
    kseg = img[page:page + ksize]
    chk("kernel-seg-gzip", kseg[:2] == b"\x1f\x8b")
    # gzip stream length: decompressobj unused_data = appended DTB
    import zlib
    d = zlib.decompressobj(31)
    plain = d.decompress(kseg)
    chk("gzip-roundtrip-uboot", plain == uboot, sha(plain)[:12])
    appended = d.unused_data
    chk("appended-dtb-exact", appended == uboot_dtb)
    chk("appended-dtb-totalsize",
        struct.unpack_from(">I", appended, 4)[0] == len(appended))
    ramdisk = img[page + align(ksize, page):][:rsize]
    chk("ramdisk-is-container", ramdisk == container)
    chk("dtb-magic-totalsize", dtb[:4] == struct.pack(">I", 0xD00DFEED)
        and struct.unpack_from(">I", dtb, 4)[0] == len(dtb), str(len(dtb)))
    kern = open(a.kernel, "rb").read()
    chk("kernel-image-magic", kern[56:60] == b"ARMd")
    initrd = open(a.initrd, "rb").read()
    chk("initrd-gzip-magic", initrd[:2] == b"\x1f\x8b")
    chk("budget-vs-768MiB", len(img) < MAX_DOWNLOAD,
        f"{len(img)} B = {len(img) / MAX_DOWNLOAD:.2%} of max-download")
    # env bootargs verbatim, from the container itself
    count = struct.unpack_from("<I", container, 8)[0]
    env = None
    for i in range(count):
        raw, off, size, crc, res = struct.unpack_from(
            "<16sIIII", container, 16 + i * 32)
        if raw.split(b"\0")[0] == b"env":
            env = dict(l.split("=", 1) for l in
                       container[off:off + size].decode().strip().splitlines())
    chk("env-bootargs-verbatim", env and env.get("bootargs") == a.bootargs)

    # 7. layout check over candidate placements
    lc = [py, f"{ROOT}/scripts/layout-check.py", "--container",
          out("payload") + ".hkub", "--kernel", a.kernel,
          "--collection", a.collection]
    for c in a.candidate:
        lc += ["--candidate", c]
    if a.scan:
        lc += ["--scan", a.scan]
    r = subprocess.run(lc, capture_output=True, text=True)
    print(r.stdout.strip())
    open(out("layout-check") + ".log", "w").write(r.stdout)
    chk("layout-candidates-safe", r.returncode == 0)

    manifest = {
        "synthetic": a.synthetic,
        "warning": "SYNTHETIC dry-run image -- UNVERIFIED, do not flash"
                   if a.synthetic else "UNVERIFIED, do not flash",
        "inputs": {p: sha(open(p, "rb").read()) for p in
                   (a.collection, a.kernel, a.initrd, a.uboot, a.uboot_dtb)},
        "outputs": {os.path.basename(p): {"size": os.path.getsize(p),
                    "sha256": sha(open(p, "rb").read())}
                    for p in (out("firstboot") + ".dts",
                              out("firstboot") + ".dtb",
                              out("payload") + ".hkub",
                              out("boot") + ".img")},
        "checks": {n: ok for n, ok in checks},
    }
    open(out("manifest") + ".json", "w").write(
        json.dumps(manifest, indent=2) + "\n")
    passed = sum(ok for _, ok in checks)
    print(f"static acceptance {passed}/{len(checks)} PASS; "
          f"boot image {len(img)} B sha256={sha(img)}")
    return 0 if passed == len(checks) else 1

if __name__ == "__main__":
    sys.exit(main())
