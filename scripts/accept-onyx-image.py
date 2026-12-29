#!/usr/bin/env python3
# UNVERIFIED / NOT FLASHABLE / HOST-SIDE READ-ONLY STATIC ACCEPTANCE ONLY.
# Validates an onyx UEFI boot image file against constraints from
# docs/boot-chain/UEFI_FEASIBILITY_PHASE1.md. Never calls fastboot/adb,
# never writes to any device or partition. Default-reject: any FAIL or
# missing required input => exit nonzero. Passing this script does NOT
# prove the image boots; RAM-only probe still needs explicit user approval.
#
# Constraints checked (third-party onyx evidence, not reproduced here):
#   - Android boot image header v4 (magic ANDROID!)
#   - ARM64 kernel header in payload: magic ARM\x64 at offset 56
#   - text_offset (u64 @8) == 0          (ABL jump = load + text_offset)
#   - image_size  (u64 @16) == shim_size + fd_size
#   - kernel payload not gzip-compressed (UniXNU evidence: none)
#   - optional: appended DTB magic d00dfeed present (warn-only by default)
#   - optional: separate FD file size == fd_size exactly
import argparse, hashlib, json, struct, sys
from pathlib import Path

def sha256(b): return hashlib.sha256(b).hexdigest()

def main():
    ap = argparse.ArgumentParser(description="onyx UEFI image static acceptance (UNVERIFIED, read-only)")
    ap.add_argument("image", help="boot image file to validate (read-only)")
    ap.add_argument("--fd", help="optional raw FD file; size must equal --fd-size")
    ap.add_argument("--fd-size", type=lambda s: int(s, 0), default=0x300000)
    ap.add_argument("--shim-size", type=lambda s: int(s, 0), default=112)
    ap.add_argument("--require-dtb", action="store_true", help="fail if no appended DTB magic")
    a = ap.parse_args()

    checks = []
    def check(name, ok, detail, warn=False):
        checks.append({"name": name, "status": "PASS" if ok else ("WARN" if warn else "FAIL"), "detail": detail})

    p = Path(a.image)
    if not p.is_file():
        print(json.dumps({"verdict": "REJECT", "error": f"image not found: {a.image}"}, indent=2)); return 2
    data = p.read_bytes()
    check("file_nonempty", len(data) > 4096, f"size={len(data)}")

    # Android boot header: magic(8) kernel_size u32@8 ramdisk_size u32@12
    # os_version u32@16 header_size u32@20 reserved 16B@24 header_version u32@40
    magic = data[:8]
    check("boot_magic", magic == b"ANDROID!", f"magic={magic!r}")
    if len(data) >= 44 and magic == b"ANDROID!":
        kernel_size, ramdisk_size, os_ver, header_size = struct.unpack_from("<IIII", data, 8)
        header_version, = struct.unpack_from("<I", data, 40)
        check("header_version_4", header_version == 4, f"header_version={header_version}")
        check("header_size_sane", 0 < header_size <= 4096, f"header_size={header_size}")
        # v3/v4: kernel follows one 4096 page
        k_off = 4096
        kernel = data[k_off:k_off + kernel_size]
        check("kernel_size_within_file", len(kernel) == kernel_size and kernel_size > 0,
              f"kernel_size={kernel_size} available={len(kernel)}")
        check("ramdisk_size_recorded", True, f"ramdisk_size={ramdisk_size} (channel unverified on onyx)")
    else:
        kernel = data  # treat whole file as payload for header checks below
        check("header_version_4", False, "no Android boot header")

    # Compression: gzip magic at payload start => reject (evidence: none)
    check("kernel_not_gzip", kernel[:2] != b"\x1f\x8b", f"payload_head={kernel[:4].hex()}")

    # ARM64 image header
    if len(kernel) >= 64:
        text_offset, image_size, flags = struct.unpack_from("<QQQ", kernel, 8)
        arm_magic = kernel[56:60]
        check("arm64_magic", arm_magic == b"ARM\x64", f"magic@56={arm_magic!r}")
        check("text_offset_zero", text_offset == 0, f"text_offset=0x{text_offset:x} (must be 0)")
        expect = a.shim_size + a.fd_size
        check("image_size_shim_plus_fd", image_size == expect,
              f"image_size=0x{image_size:x} expect=0x{expect:x} (shim 0x{a.shim_size:x}+fd 0x{a.fd_size:x})")
        check("kernel_payload_covers_image_size", len(kernel) >= expect,
              f"kernel_len=0x{len(kernel):x} expect>=0x{expect:x}")
    else:
        check("arm64_magic", False, "payload too small for ARM64 header")

    # Appended DTB (warn unless required): FDT magic d00dfeed big-endian
    dtb_at = kernel.find(b"\xd0\x0d\xfe\xed")
    check("appended_dtb_magic", dtb_at >= 0, f"offset={dtb_at}", warn=not a.require_dtb)

    if a.fd:
        fd = Path(a.fd)
        if fd.is_file():
            fdb = fd.read_bytes()
            check("fd_size_exact", len(fdb) == a.fd_size, f"fd_size=0x{len(fdb):x} expect=0x{a.fd_size:x}")
            check("fd_sha256_recorded", True, sha256(fdb))
        else:
            check("fd_size_exact", False, f"fd not found: {a.fd}")

    failed = [c for c in checks if c["status"] == "FAIL"]
    verdict = "ACCEPT_STATIC_ONLY" if not failed else "REJECT"
    print(json.dumps({
        "verdict": verdict,
        "unverified": True,
        "note": "Static host-side check only; not boot-tested; not flashable; probe needs explicit user approval.",
        "image": str(p), "image_size_bytes": len(data), "image_sha256": sha256(data),
        "checks": checks,
    }, indent=2, ensure_ascii=False))
    return 0 if not failed else 1

if __name__ == "__main__":
    sys.exit(main())
