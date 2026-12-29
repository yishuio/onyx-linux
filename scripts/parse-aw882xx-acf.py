#!/usr/bin/env python3
"""ONYX aw882xx ACF entry-table metadata parser (host-side, read-only).

Parses only the ACF container header and per-entry metadata fields
(type/offset/size/counts) of a sample ``aw882xx_acf.bin`` to answer
whether a type-0xa (monitor) section is embedded. Proprietary section
payloads are never printed, copied, or transcribed; only their
declared offset/length and a CRC-8 consistency bit are reported.

Format derived statically from the sample module
``aw882xx_dlkm.ko`` (``aw882xx_dev_parse_check_acf``,
``aw882xx_dev_parse_acf``, ``aw_dev_parse_data_by_sec_type``):

  container = { u32 total_size; u8 data[] }   (in-RAM wrapper)
  file data:
    +0   u32 magic = 0x0a15f908 (LE bytes 08 f9 15 0a)
    +52  u32 hdr_field_52   (check: field_52 + entries_off
                             + sum(entry_len) == total_size)
    +56  u32 entry_count
    +60  u32 entries_off    (relative to file data start)
    +64  u32 version marker: 1 -> 64-byte entries,
                             0x01000000 -> 96-byte entries
  entry (both strides share the head layout):
    +0   u32 bin_type
    +20  u16 field_20
    +22  u16 field_22
    +24  u16 field_24
    +26  u16 field_26 (profile index candidate, <12 in 64B path)
    +28  u32 sec_type   (0xa = monitor, fed to
                         aw882xx_monitor_parse_fw; 0x4 = reg bin)
    +32  u32 data_len
    +36  u32 data_off   (relative to file data start)
    +40  u32 crc8_field (low byte compared against CRC-8 of payload)
    +76  u32 field_76   (96-byte entries only; chip-id candidate)

Usage:
  parse-aw882xx-acf.py <aw882xx_acf.bin> [--json]
  parse-aw882xx-acf.py --self-test
"""
import hashlib
import json
import struct
import sys
from collections import Counter

MAGIC = 0x0A15F908
SEC_MONITOR = 0xA


def crc8(data: bytes) -> int:
    # aw_dev_parse_crc8_check: reflected CRC-8, poly 0x8c, init 0
    # (unrolled in the sample .ko; reimplemented bit-wise here).
    crc = 0
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0x8C if crc & 1 else crc >> 1
    return crc & 0xFF


def parse(data: bytes) -> dict:
    size = len(data)
    out = {"file_size": size, "sha256": hashlib.sha256(data).hexdigest(),
           "errors": [], "entries": []}
    if size <= 0x4F:
        out["errors"].append(f"size {size} <= 0x4f (driver rejects)")
        return out
    magic, = struct.unpack_from("<I", data, 0)
    out["magic_ok"] = magic == MAGIC
    if not out["magic_ok"]:
        out["errors"].append(f"magic {magic:#010x} != {MAGIC:#010x}")
        return out
    field_52, count, entries_off, marker = struct.unpack_from("<IIII", data, 52)
    out.update(field_52=field_52, entry_count=count,
               entries_off=entries_off, version_marker=marker)
    if marker == 1:
        stride = 64
    elif marker == 0x01000000:
        stride = 96
    else:
        out["errors"].append(f"unknown version marker {marker:#010x}")
        return out
    out["entry_stride"] = stride
    if entries_off + count * stride > size:
        out["errors"].append("entry table extends past EOF")
        return out
    total_len = 0
    for i in range(count):
        e = entries_off + i * stride
        bin_type, = struct.unpack_from("<I", data, e)
        f20, f22, f24, f26 = struct.unpack_from("<HHHH", data, e + 20)
        sec_type, data_len, data_off, crc_field = struct.unpack_from(
            "<IIII", data, e + 28)
        entry = {
            "index": i, "entry_off": e, "bin_type": bin_type,
            "field_20": f20, "field_22": f22, "field_24": f24,
            "field_26": f26, "sec_type": sec_type,
            "data_len": data_len, "data_off": data_off,
            "crc8_field_low": crc_field & 0xFF,
            "in_bounds": data_off + data_len <= size,
        }
        if stride == 96:
            entry["field_76"], = struct.unpack_from("<I", data, e + 76)
        if entry["in_bounds"]:
            entry["crc8_match"] = (
                crc8(data[data_off:data_off + data_len]) == (crc_field & 0xFF))
        total_len += data_len
        out["entries"].append(entry)
    out["sum_entry_len"] = total_len
    out["size_equation_ok"] = (field_52 + entries_off + total_len == size)
    out["sec_type_counts"] = dict(sorted(
        Counter(e["sec_type"] for e in out["entries"]).items()))
    out["monitor_entries"] = [e["index"] for e in out["entries"]
                              if e["sec_type"] == SEC_MONITOR]
    out["verdict"] = ("EMBEDDED_TYPE_A_PRESENT" if out["monitor_entries"]
                      else "NO_TYPE_A_ENTRY")
    return out


def build_synthetic(stride: int, sec_types) -> bytes:
    count = len(sec_types)
    entries_off = 80  # >0x4f so even an empty table passes the size gate
    payload_off = entries_off + count * stride
    payloads = [bytes([0xA0 + i]) * (16 + 4 * i) for i in range(count)]
    total = payload_off + sum(len(p) for p in payloads)
    buf = bytearray(total)
    struct.pack_into("<I", buf, 0, MAGIC)
    # field_52 chosen so field_52 + entries_off + sum(len) == total
    struct.pack_into("<IIII", buf, 52, total - entries_off
                     - sum(len(p) for p in payloads), count, entries_off,
                     1 if stride == 64 else 0x01000000)
    off = payload_off
    for i, (sec, payload) in enumerate(zip(sec_types, payloads)):
        e = entries_off + i * stride
        struct.pack_into("<I", buf, e, i % 3)
        struct.pack_into("<HHHH", buf, e + 20, 0x2113, 1, 2, i)
        struct.pack_into("<IIII", buf, e + 28, sec, len(payload), off,
                         crc8(payload))
        if stride == 96:
            struct.pack_into("<I", buf, e + 76, 0x2113)
        buf[off:off + len(payload)] = payload
        off += len(payload)
    return bytes(buf)


def self_test() -> int:
    cases = [
        ("64B with monitor", build_synthetic(64, [0, 4, 0xA]),
         "EMBEDDED_TYPE_A_PRESENT", [2]),
        ("64B without monitor", build_synthetic(64, [0, 4]),
         "NO_TYPE_A_ENTRY", []),
        ("96B with monitor", build_synthetic(96, [0xA, 0]),
         "EMBEDDED_TYPE_A_PRESENT", [0]),
        ("96B without monitor", build_synthetic(96, [4, 4, 0]),
         "NO_TYPE_A_ENTRY", []),
        ("empty table", build_synthetic(64, []), "NO_TYPE_A_ENTRY", []),
    ]
    ok = True
    for name, blob, verdict, monitor in cases:
        r = parse(blob)
        good = (not r["errors"] and r["verdict"] == verdict
                and r["monitor_entries"] == monitor
                and r["size_equation_ok"]
                and all(e["in_bounds"] and e["crc8_match"]
                        for e in r["entries"]))
        print(f"{'PASS' if good else 'FAIL'} {name}: "
              f"verdict={r.get('verdict')} monitor={r.get('monitor_entries')}")
        ok &= good
    bad = parse(b"\x00" * 128)
    good = bool(bad["errors"]) and not bad["entries"]
    print(f"{'PASS' if good else 'FAIL'} bad magic rejected")
    ok &= good
    short = parse(b"\x08\xf9\x15\x0a" + b"\x00" * 16)
    good = bool(short["errors"])
    print(f"{'PASS' if good else 'FAIL'} short file rejected")
    ok &= good
    print("SELF-TEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main(argv) -> int:
    if "--self-test" in argv:
        return self_test()
    paths = [a for a in argv[1:] if not a.startswith("--")]
    if len(paths) != 1:
        print(__doc__)
        return 2
    with open(paths[0], "rb") as f:
        result = parse(f.read())
    if "--json" in argv:
        print(json.dumps(result, indent=2))
    else:
        for k in ("file_size", "sha256", "magic_ok", "field_52",
                  "entry_count", "entries_off", "version_marker",
                  "entry_stride", "sum_entry_len", "size_equation_ok",
                  "sec_type_counts", "monitor_entries", "verdict",
                  "errors"):
            if k in result:
                print(f"{k}: {result[k]}")
        for e in result["entries"]:
            print("entry {index}: bin_type={bin_type} sec_type={sec_type} "
                  "data_off={data_off} data_len={data_len} "
                  "f20={field_20:#x} f22={field_22} f24={field_24} "
                  "f26={field_26} in_bounds={in_bounds}".format(**e))
    return 0 if not result["errors"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
