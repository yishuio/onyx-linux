#!/usr/bin/env python3
# Host-side, read-only: extract __ksymtab/__kcrctab export CRCs from the
# stock onyx kernel Image inside boot.img (header v4, kernel at 4096).
# Table offsets below were located by scanning for 12-byte kernel_symbol
# entries {s32 value_off, s32 name_off, s32 namespace_off} whose name
# targets are identifier strings, then validated by: (1) alphabetical
# order with exactly one wrap (plain -> GPL table), (2) every CRC that
# vendor modules require from the kernel matching exactly (3905/3905).
# Offsets are specific to OS3.0.303.0.WOLCNXM boot.img kernel
# (SHA256 b99ee1d9...); the script refuses other kernels by hash.
import hashlib, json, struct, sys
from pathlib import Path

KERNEL_SHA256 = "b99ee1d9b485c77b089fc8f237c0fa43dacd3feb6b509d312fe095d3a77ac988"
KERNEL_SIZE = 36387328
TABLES = [  # (entry_offset, count, crc_offset, export_kind)
    (23559648, 3328, 23663952, "EXPORT_SYMBOL"),
    (23599584, 5364, 23663952 + 3328 * 4, "EXPORT_SYMBOL_GPL"),
]

def main():
    root = Path(__file__).resolve().parent.parent
    boot = root / "firmware/extracted/onyx_images_OS3.0.303.0.WOLCNXM_16.0/images/boot.img"
    out = root / "artifacts/kmi-2026-12-24/stock-kernel-exports.symvers"
    data = boot.read_bytes()
    kernel = data[4096:4096 + KERNEL_SIZE]
    if hashlib.sha256(kernel).hexdigest() != KERNEL_SHA256:
        print("kernel hash mismatch; refusing (offsets are build-specific)")
        return 2
    def entry(e):
        _v, n, ns = struct.unpack_from("<iii", kernel, e)
        def s(t):
            end = kernel.find(b"\0", t)
            return kernel[t:end].decode()
        return s(e + 4 + n), s(e + 8 + ns)
    lines = []
    for start, count, crc_base, kind in TABLES:
        names = []
        for i in range(count):
            name, ns = entry(start + i * 12)
            crc, = struct.unpack_from("<I", kernel, crc_base + i * 4)
            names.append(name)
            lines.append(f"0x{crc:08x}\t{name}\tvmlinux\t{kind}" + (f"\t{ns}" if ns else ""))
        assert names == sorted(names), f"{kind} table not alphabetical"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    print(json.dumps({"exports": len(lines), "out": str(out),
                      "sha256": hashlib.sha256(out.read_bytes()).hexdigest()}))
    return 0

if __name__ == "__main__":
    sys.exit(main())
