#!/usr/bin/env python3
"""ABL ramdisk placement layout checker for ONYX-LINUX (host-side only).

UNVERIFIED / do-not-flash. No device access. Design per Elaina layout
checker check (2026-12-26, relayed): inputs come from the HKUB
container entry table, the kernel Image header (text_offset /
image_size) and the collection table (reserved-memory + memory) --
never hand-filled addresses; the only manual input is the candidate
placement base(s) (hypothetical prevbl_initrd_start_addr values).
Rules, per candidate base:
  1. whole container interval must not intersect any reserved segment
     (incl. cont-splash) and must lie inside the memory union;
  2. kernel expanded by image_size (file + bss/page tables) must not
     intersect the initrd or DTB intervals (in-place booti);
  3. booti relocation target (2 MiB aligned + text_offset) expanded
     by image_size must not intersect initrd/DTB/reserved;
  4. edge-touching is safe but flagged zero-margin.
Output: per-candidate verdict + nearest-conflict distance, safe
interval summary over a scanned range, and sha256 of every input.
Exit 0 iff every explicitly listed candidate is safe.
"""
import argparse, hashlib, json, struct, sys

ALIGN2M = 0x200000

def parse_container(data):
    if data[:4] != b"HKUB":
        raise ValueError("container: missing HKUB magic")
    version, count, header_size = struct.unpack_from("<III", data, 4)
    entries = {}
    for i in range(count):
        raw, off, size, crc, res = struct.unpack_from(
            "<16sIIII", data, 16 + i * 32)
        entries[raw.split(b"\0")[0].decode()] = (off, size)
    return entries

def parse_image_header(data):
    if len(data) < 64 or data[56:60] != b"ARMd":
        raise ValueError("kernel: missing ARM64 Image magic ARMd@56")
    text_offset, image_size = struct.unpack_from("<QQ", data, 8)
    return text_offset, image_size

def overlap(a, b):
    """(intersects, gap) for [a0,a1) vs [b0,b1); gap 0 when touching."""
    if a[0] < b[1] and b[0] < a[1]:
        return True, -min(a[1], b[1]) + max(a[0], b[0])
    return False, max(b[0] - a[1], a[0] - b[1])

def check(base, container_len, entries, text_offset, image_size,
          reserved, memory):
    """Return (safe, [finding,...], nearest_gap)."""
    findings, nearest = [], None
    def note(gap):
        nonlocal nearest
        if nearest is None or gap < nearest:
            nearest = gap
    cont = (base, base + container_len)
    if not any(ma <= cont[0] and cont[1] <= ma + ms for ma, ms in memory):
        findings.append("container outside memory union")
    for name, a, s in reserved:
        hit, gap = overlap(cont, (a, a + s)); note(gap)
        if hit:
            findings.append(f"container overlaps reserved {name} "
                            f"[{a:#x},{a + s:#x}) by {-gap} B")
        elif gap == 0:
            findings.append(f"zero-margin: container touches reserved {name}")
    k_off, _ = entries["kernel"]
    kernel = (base + k_off, base + k_off + image_size)
    for n in ("initrd", "dtb"):
        o, s = entries[n]
        hit, gap = overlap(kernel, (base + o, base + o + s)); note(gap)
        if hit:
            findings.append(f"kernel image_size expansion overlaps {n} "
                            f"by {-gap} B (pack spacing bug)")
        elif gap == 0:
            findings.append(f"zero-margin: kernel expansion touches {n}")
    for name, a, s in reserved:
        hit, gap = overlap(kernel, (a, a + s)); note(gap)
        if hit:
            findings.append(f"kernel expansion overlaps reserved {name} "
                            f"by {-gap} B")
    target = (kernel[0] & ~(ALIGN2M - 1)) + text_offset
    if target != kernel[0]:
        reloc = (target, target + image_size)
        victims = [(n, (base + entries[n][0],
                        base + entries[n][0] + entries[n][1]))
                   for n in ("initrd", "dtb")]
        victims += [(f"reserved {n}", (a, a + s)) for n, a, s in reserved]
        for n, iv in victims:
            hit, gap = overlap(reloc, iv); note(gap)
            if hit:
                findings.append(f"booti relocation target {target:#x} "
                                f"overlaps {n} by {-gap} B")
            elif gap == 0:
                findings.append(f"zero-margin: relocation touches {n}")
    safe = not any("overlaps" in f or "outside" in f for f in findings)
    return safe, findings, nearest

def safe_intervals(lo, hi, step, *args):
    """Scan candidate bases; merge consecutive safe ones."""
    out, start, prev = [], None, None
    b = lo
    while b <= hi:
        safe, _, _ = check(b, *args)
        if safe and start is None:
            start = b
        if not safe and start is not None:
            out.append((start, prev)); start = None
        prev = b; b += step
    if start is not None:
        out.append((start, prev))
    return out

def selftest():
    ok = total = 0
    def t(name, cond):
        nonlocal ok, total; total += 1; ok += bool(cond)
        print(("PASS " if cond else "FAIL ") + name)
    # synthetic layout: container 0x440000, kernel@0x1000 image_size
    # 0x380000, initrd after expansion, dtb after initrd
    entries = {"kernel": (0x1000, 0x334000), "initrd": (0x382000, 0xD0000),
               "dtb": (0x453000, 0x800), "env": (0x454000, 0x100)}
    clen, toff, isize = 0x455000, 0, 0x380000
    reserved = [["hyp", 0x80000000, 0x100000],
                ["cont-splash", 0xF0000000, 0x2000000]]
    memory = [[0x80000000, 0x100000000]]
    args = (clen, entries, toff, isize, reserved, memory)
    # 1: plain safe candidate (kernel 2MiB-aligned, no relocation)
    safe, f, gap = check(0x90000000 - 0x1000, *args)
    t("safe candidate passes", safe and gap > 0)
    # 2: container overlapping reserved cont-splash rejected
    safe, f, _ = check(0xF0000000 - 0x200000, *args)
    t("reserved overlap rejected",
      not safe and any("cont-splash" in x for x in f))
    # 3: tight packing (initrd inside image_size expansion) rejected
    tight = dict(entries); tight["initrd"] = (0x335000, 0xD0000)
    safe, f, _ = check(0x90000000 - 0x1000, clen, tight, toff, isize,
                       reserved, memory)
    t("kernel expansion hits initrd rejected",
      not safe and any("expansion overlaps initrd" in x for x in f))
    # 4: relocation target landing on reserved rejected: base chosen so
    # container itself clears hyp but aligned-down target hits it
    safe, f, _ = check(0x80100000, *args)
    t("relocation onto reserved rejected",
      not safe and any("relocation" in x for x in f))
    # 5: edge-touching cont-splash is safe but zero-margin flagged
    safe, f, gap = check(0xF0000000 - clen, *args)
    t("edge touch safe zero-margin",
      safe and gap == 0 and any("zero-margin" in x for x in f))
    print(f"{ok}/{total} PASS")
    return 0 if ok == total else 1

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--container"); ap.add_argument("--kernel")
    ap.add_argument("--collection")
    ap.add_argument("--candidate", action="append", default=[],
                    help="candidate prevbl base, hex; repeatable")
    ap.add_argument("--scan", help="lo:hi:step hex range for safe intervals")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not (a.container and a.kernel and a.collection):
        ap.print_help(); return 2
    cont = open(a.container, "rb").read()
    kern = open(a.kernel, "rb").read()
    coll_raw = open(a.collection, "rb").read()
    coll = json.loads(coll_raw)
    entries = parse_container(cont)
    text_offset, image_size = parse_image_header(kern)
    reserved = coll["reserved"]["value"]
    memory = coll["memory"]["value"]
    for label, blob in (("container", cont), ("kernel", kern),
                        ("collection", coll_raw)):
        print(f"input {label} sha256={hashlib.sha256(blob).hexdigest()}")
    print(f"container_len={len(cont)} text_offset={text_offset:#x} "
          f"image_size={image_size:#x} entries=" +
          ",".join(f"{n}@{o:#x}+{s:#x}" for n, (o, s) in entries.items()))
    args = (len(cont), entries, text_offset, image_size, reserved, memory)
    all_safe = True
    for c in a.candidate:
        base = int(c, 0)
        safe, findings, gap = check(base, *args)
        all_safe &= safe
        print(f"candidate {base:#x}: {'SAFE' if safe else 'UNSAFE'} "
              f"nearest_gap={gap} B")
        for f in findings:
            print(f"  - {f}")
    if a.scan:
        lo, hi, step = (int(x, 0) for x in a.scan.split(":"))
        ivs = safe_intervals(lo, hi, step, *args)
        print(f"scan {lo:#x}..{hi:#x} step {step:#x}: "
              f"{len(ivs)} safe interval(s)")
        for s, e in ivs:
            print(f"  safe bases {s:#x}..{e:#x}")
    return 0 if all_safe else 1

if __name__ == "__main__":
    sys.exit(main())
