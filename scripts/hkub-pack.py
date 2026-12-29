#!/usr/bin/env python3
"""HKUB container pack/verify tool for ONYX-LINUX Linux payload (host-side only).

UNVERIFIED / do-not-flash. No device access. Spec per Elaina HKUB check
(2026-12-26, relayed): header 16 B (magic HKUB/version/count/header_size),
entry 32 B (name[16]/offset/size/crc32/reserved), bodies 4 KiB aligned,
CRC = zlib.crc32 over data only, count <= 16. Linux payload = 4 entries:
kernel/initrd/dtb/env. env is plain name=value text; the six linux_*
offset/size values are generated here from the same layout as the entry
table (never hand-written), plus bootargs (single source; boot image
cmdline stays empty). No absolute addresses are emitted: the booti
board env computes them at runtime as prevbl_initrd_start_addr+offset
via setexpr, so the container is independent of ABL ramdisk placement
(see docs/boot-chain/UBOOT_ENV_OFFSET_FIX_2026-12-26.md).
Field widths/endianness verified 2026-12-26 against hakios load source
(oosexgang/hakios-uefi @ 93e98ee8, u-boot/files/cmd/hakios.c struct
hkub_header/hkub_entry + u-boot/pack.py hkub()): little-endian u32
everywhere, magic u32 0x42554B48 ("HKUB" in memory), version 1,
count <= 16, header_size = 16 + 32*count, entry name[16] NUL-padded +
u32 offset/size/crc32/reserved(=0), bodies 4 KiB aligned, CRC-32
(U-Boot crc32(0,...) == zlib.crc32) over entry data only. Unknown entry
names are CRC-checked then skipped by hakios load; "env" is imported.
See docs/boot-chain/HKUB_FORMAT_VERIFY_2026-12-26.md.
"""
import argparse, hashlib, json, struct, sys, zlib

MAGIC = b"HKUB"
VERSION = 1
HEADER = struct.Struct("<4sIII")          # magic, version, count, header_size
ENTRY = struct.Struct("<16sIIII")         # name, offset, size, crc32, reserved
ALIGN = 0x1000
MAX_COUNT = 16
NAMES = ("kernel", "initrd", "dtb", "env")

def align(x, a=ALIGN): return (x + a - 1) & ~(a - 1)

def check_magics(kernel, initrd, dtb):
    errs = []
    if len(kernel) < 64 or kernel[56:60] != b"ARMd":
        errs.append("kernel: missing ARM64 Image magic ARMd@56")
    if initrd[:2] not in (b"\x1f\x8b", b"\x28\xb5", b"\xfd7", b"\x5d\x00") \
       and initrd[4:6] != b"070701"[:2] and not initrd.startswith(b"070701"):
        errs.append("initrd: unrecognized magic (gzip/zstd/xz/lzma/cpio expected)")
    if len(dtb) < 8 or dtb[:4] != struct.pack(">I", 0xD00DFEED):
        errs.append("dtb: missing FDT magic d00dfeed")
    elif struct.unpack_from(">I", dtb, 4)[0] != len(dtb):
        errs.append("dtb: totalsize != file size")
    return errs

# First-boot final string (2026-12-26 small-items close): default is
# already correct so a forgotten --bootargs cannot silently deviate;
# --bootargs remains as a debug override only.
DEFAULT_BOOTARGS = ("console=tty0 loglevel=8 maxcpus=1 panic=0 "
                    "earlyprintk ignore_loglevel printk.devkmsg=on")

def build(kernel, initrd, dtb, bootargs=None):
    errs = check_magics(kernel, initrd, dtb)
    if errs: raise ValueError("; ".join(errs))
    bodies = {"kernel": kernel, "initrd": initrd, "dtb": dtb}
    header_size = HEADER.size + ENTRY.size * len(NAMES)
    offsets, pos = {}, align(header_size)
    # Kernel slot reserves image_size (file + bss/page tables), not
    # just file size: booti in-place execution clears/uses up to
    # image_size, so initrd/DTB must start after the expansion
    # (layout-check.py rule 2; caught by synthetic dry-run).
    image_size = struct.unpack_from("<Q", kernel, 16)[0]
    for n in ("kernel", "initrd", "dtb"):
        offsets[n] = pos
        span = max(len(bodies[n]), image_size) if n == "kernel" \
            else len(bodies[n])
        pos = align(pos + span)
    # env generated from the same offsets/sizes (single source of truth)
    lines = []
    for n in ("kernel", "initrd", "dtb"):
        lines.append(f"linux_{n}_offset=0x{offsets[n]:x}")
        lines.append(f"linux_{n}_size=0x{len(bodies[n]):x}")
    lines.append(f"bootargs={bootargs or DEFAULT_BOOTARGS}")
    bodies["env"] = ("\n".join(lines) + "\n").encode()
    offsets["env"] = pos; pos = align(pos + len(bodies["env"]))
    out = bytearray(pos)
    HEADER.pack_into(out, 0, MAGIC, VERSION, len(NAMES), header_size)
    for i, n in enumerate(NAMES):
        name = n.encode().ljust(16, b"\0")
        ENTRY.pack_into(out, HEADER.size + i * ENTRY.size, name,
                        offsets[n], len(bodies[n]),
                        zlib.crc32(bodies[n]) & 0xFFFFFFFF, 0)
        out[offsets[n]:offsets[n] + len(bodies[n])] = bodies[n]
    return bytes(out)

def verify(data):
    """Return (ok, report lines, manifest dict)."""
    lines, man = [], {"entries": {}}
    def chk(name, cond, extra=""):
        lines.append(("PASS " if cond else "FAIL ") + name + (f" {extra}" if extra else ""))
        return bool(cond)
    ok = True
    if len(data) < HEADER.size: return False, ["FAIL truncated-header"], man
    magic, version, count, header_size = HEADER.unpack_from(data, 0)
    ok &= chk("magic", magic == MAGIC, repr(magic))
    ok &= chk("version", version == VERSION, str(version))
    ok &= chk("count<=16", 0 < count <= MAX_COUNT, str(count))
    ok &= chk("header_size", header_size == HEADER.size + ENTRY.size * count,
              str(header_size))
    entries = {}
    for i in range(count):
        raw_name, off, size, crc, res = ENTRY.unpack_from(
            data, HEADER.size + i * ENTRY.size)
        name = raw_name.split(b"\0")[0].decode(errors="replace")
        entries[name] = (off, size, crc)
        body = data[off:off + size]
        ok &= chk(f"{name}-bounds", off + size <= len(data))
        ok &= chk(f"{name}-align4k", off % ALIGN == 0, hex(off))
        ok &= chk(f"{name}-crc32", (zlib.crc32(body) & 0xFFFFFFFF) == crc)
        ok &= chk(f"{name}-reserved0", res == 0)
        man["entries"][name] = {"offset": off, "size": size,
                                "crc32": f"{crc:08x}",
                                "sha256": hashlib.sha256(body).hexdigest()}
    ok &= chk("four-entries", set(entries) == set(NAMES), ",".join(entries))
    if set(entries) == set(NAMES):
        for e in check_magics(*[data[entries[n][0]:entries[n][0] + entries[n][1]]
                                for n in ("kernel", "initrd", "dtb")]):
            ok &= chk("magic-" + e.split(":")[0], False, e)
        if not check_magics(*[data[entries[n][0]:entries[n][0] + entries[n][1]]
                              for n in ("kernel", "initrd", "dtb")]):
            chk("payload-magics", True)
        env = dict(l.split("=", 1) for l in
                   data[entries["env"][0]:entries["env"][0] + entries["env"][1]]
                   .decode().strip().splitlines() if "=" in l)
        for n in ("kernel", "initrd", "dtb"):
            ok &= chk(f"env-{n}-offset",
                      int(env.get(f"linux_{n}_offset", "-1"), 0) == entries[n][0])
            ok &= chk(f"env-{n}-size",
                      int(env.get(f"linux_{n}_size", "-1"), 0) == entries[n][1])
        # offset assertions: placement-independent, no absolute addrs
        ok &= chk("env-no-absolute-addrs",
                  not any(k.endswith("_addr") for k in env),
                  ",".join(k for k in env if k.endswith("_addr")))
        ok &= chk("env-bootargs-present", bool(env.get("bootargs")),
                  env.get("bootargs", ""))
        offs = [entries[n][0] for n in NAMES]
        ok &= chk("env-offsets-nonzero-aligned-ordered",
                  all(o > 0 and o % ALIGN == 0 for o in offs)
                  and offs == sorted(offs)
                  and all(entries[NAMES[i]][0] + entries[NAMES[i]][1]
                          <= entries[NAMES[i + 1]][0]
                          for i in range(len(NAMES) - 1)),
                  ",".join(hex(o) for o in offs))
        man["env"] = env
    man["sha256"] = hashlib.sha256(data).hexdigest()
    man["size"] = len(data)
    return ok, lines, man

def synth():
    k = bytearray(0x10000); struct.pack_into("<QQQ", k, 8, 0, 0x18000, 0xA)
    k[56:60] = b"ARMd"
    initrd = b"\x1f\x8b" + bytes(5000)
    dtb = struct.pack(">II", 0xD00DFEED, 4096) + bytes(4088)
    return bytes(k), initrd, dtb

def selftest():
    k, i, d = synth()
    tests = []
    def t(name, cond): tests.append((name, bool(cond)))
    data = build(k, i, d)
    # golden layout vs hakios.c struct hkub_header/hkub_entry (LE u32)
    t("golden-magic-le-u32",
      struct.unpack_from("<I", data, 0)[0] == 0x42554B48)
    t("golden-header-16B", data[:16] == b"HKUB" + struct.pack("<III", 1, 4, 144))
    t("golden-entry32-layout",
      ENTRY.size == 32 and data[16:32] == b"kernel" + bytes(10)
      and struct.unpack_from("<IIII", data, 32)
      == (0x1000, len(k), zlib.crc32(k) & 0xFFFFFFFF, 0))
    ok, lines, man = verify(data)
    for l in lines: print(l)
    t("verify-ok", ok)
    t("sha256-manifest", man["sha256"] == hashlib.sha256(data).hexdigest())
    bad = bytearray(data); bad[-1] ^= 0xFF
    # corrupt a body byte inside kernel entry instead of padding
    bad2 = bytearray(data); bad2[0x1000 + 100] ^= 0xFF
    t("crc-detects-corruption", not verify(bytes(bad2))[0])
    env0 = verify(build(k, i, d))[2]["env"]
    t("env-no-absolute-addrs", not any(x.endswith("_addr") for x in env0))
    t("env-default-bootargs", env0.get("bootargs") == DEFAULT_BOOTARGS)
    t("env-default-bootargs-verbatim",
      env0.get("bootargs") == "console=tty0 loglevel=8 maxcpus=1 panic=0 "
                              "earlyprintk ignore_loglevel printk.devkmsg=on")
    env1 = verify(build(k, i, d, bootargs="console=tty0 debug"))[2]["env"]
    t("env-override-bootargs", env1.get("bootargs") == "console=tty0 debug")
    t("env-override-no-absolute-addrs",
      not any(x.endswith("_addr") for x in env1))
    t("env-offsets-match-entries",
      all(int(env0[f"linux_{n}_offset"], 0) > 0
          and int(env0[f"linux_{n}_offset"], 0) % ALIGN == 0
          for n in ("kernel", "initrd", "dtb")))
    t("kernel-slot-reserves-image-size",
      man["entries"]["initrd"]["offset"]
      >= man["entries"]["kernel"]["offset"] + 0x18000)
    try:
        build(b"bad", i, d); t("bad-kernel-rejected", False)
    except ValueError: t("bad-kernel-rejected", True)
    try:
        build(k, i, b"\x00" * 16); t("bad-dtb-rejected", False)
    except ValueError: t("bad-dtb-rejected", True)
    for n, c in tests: print(("PASS " if c else "FAIL ") + n)
    total = len(lines) + len(tests)
    passed = sum(l.startswith("PASS") for l in lines) + sum(c for _, c in tests)
    print(f"{passed}/{total}")
    return ok and all(c for _, c in tests)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--kernel"); ap.add_argument("--initrd"); ap.add_argument("--dtb")
    ap.add_argument("--bootargs")
    ap.add_argument("-o", "--output")
    ap.add_argument("--verify")
    a = ap.parse_args()
    if a.selftest: sys.exit(0 if selftest() else 1)
    if a.verify:
        ok, lines, man = verify(open(a.verify, "rb").read())
        print("\n".join(lines)); print(json.dumps(man, indent=1))
        sys.exit(0 if ok else 1)
    if not (a.kernel and a.initrd and a.dtb and a.output):
        ap.error("pack needs --kernel --initrd --dtb -o (or --selftest/--verify)")
    data = build(open(a.kernel, "rb").read(), open(a.initrd, "rb").read(),
                 open(a.dtb, "rb").read(), a.bootargs)
    open(a.output, "wb").write(data)
    ok, lines, man = verify(data)
    print("\n".join(lines)); print(json.dumps(man, indent=1))
    sys.exit(0 if ok else 1)
