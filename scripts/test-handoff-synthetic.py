#!/usr/bin/env python3
# UNVERIFIED SYNTHETIC HOST-SIDE TESTS ONLY -- ONYX-LINUX UEFI->Linux handoff.
#
# What this is: a pure-Python reference model of the *decision logic* in
# docs/boot-chain/HANDOFF_DESIGN.md (which extends
# DT_ACPI_PUBLICATION_DESIGN.md): memory-map descriptor validation,
# /chosen sanitisation, bootargs whitelist, initrd-channel selection,
# GOP mode sanity, and ExitBootServices sequencing/map-key retry.
# Running it proves the logic is self-consistent on synthetic inputs.
#
# What this is NOT: evidence about onyx hardware. No device, no
# adb/fastboot, no subprocess, no network, stdlib only. Known addresses
# below are copied from prior project docs (MemoryMapLib static table,
# third-party initrd record) and are labelled with their evidence grade;
# the synthetic descriptors built around them are invented for testing.
# A PASS here must never be reported as "handoff works on onyx".
#
# Exit codes: 0 = all synthetic cases behave as designed, 1 = a case
# failed (logic bug), 2 = usage error.
import argparse
import json
import shlex
import sys

PAGE = 0x1000

# --- Known quantities (see HANDOFF_DESIGN.md section 2 for sources) ---
# Static MemoryMapLib table (source-basis, NOT a measured runtime map):
FD_BASE, FD_SIZE = 0xA7100000, 0x300000            # UEFI_FD, BsData
FD_RESERVED = (0xA7000000, 0x100000)
UEFI_FD_RESERVED = (0xA7400000, 0x200000)
STACK = (0xA760D000, 0x40000)
KERNEL_REGION = (0xA8000000, 0x10000000)           # Reserv XN, ABL load area
DXE_HEAP = (0xBAE40000, 0x1D1C0000)                # Conv
DISPLAY_RESERVED = (0xFC800000, 0x2B00000)         # Reserv
XBL_DT = (0x81A00000, 0x40000)                     # Reserv
# Third-party record of ABL /chosen initrd range on onyx (content
# retention UNKNOWN; another record has end 0xB7FFEB04):
INITRD_RECORDED = (0xB5921000, 0xB7FFEB18)         # [start, end)
FB_WIDTH, FB_HEIGHT, FB_BPP = 1280, 2772, 4        # DSC framebuffer geometry

# EFI memory types (UEFI spec values, subset used by the model)
EFI_RESERVED = "EfiReservedMemoryType"
EFI_LOADER_CODE = "EfiLoaderCode"
EFI_LOADER_DATA = "EfiLoaderData"
EFI_BS_CODE = "EfiBootServicesCode"
EFI_BS_DATA = "EfiBootServicesData"
EFI_RUNTIME_CODE = "EfiRuntimeServicesCode"
EFI_RUNTIME_DATA = "EfiRuntimeServicesData"
EFI_CONVENTIONAL = "EfiConventionalMemory"
EFI_ACPI_RECLAIM = "EfiACPIReclaimMemory"
EFI_ACPI_NVS = "EfiACPIMemoryNVS"
EFI_MMIO = "EfiMemoryMappedIO"

# Types the kernel may reclaim immediately after ExitBootServices.
RECLAIMABLE_AFTER_EBS = {EFI_LOADER_CODE, EFI_LOADER_DATA, EFI_BS_CODE,
                         EFI_BS_DATA, EFI_CONVENTIONAL}
# Types that must survive EBS for anything the kernel still needs.
SURVIVES_EBS = {EFI_RESERVED, EFI_RUNTIME_CODE, EFI_RUNTIME_DATA,
                EFI_ACPI_RECLAIM, EFI_ACPI_NVS}


def rng(base, size):
    return (base, base + size)


def overlaps(a, b):
    return a[0] < b[1] and b[0] < a[1]


def contains(outer, inner):
    return outer[0] <= inner[0] and inner[1] <= outer[1]


# ----------------------------------------------------------------------
# 1. Memory-map model
# ----------------------------------------------------------------------
class Descriptor:
    """One EFI_MEMORY_DESCRIPTOR, simplified: type, page-aligned start,
    page count, runtime attribute flag, and a human label."""

    def __init__(self, mtype, start, size, label="", runtime=False):
        self.type = mtype
        self.start = start
        self.size = size
        self.label = label
        self.runtime = runtime

    @property
    def end(self):
        return self.start + self.size

    @property
    def span(self):
        return (self.start, self.end)

    def __repr__(self):
        return "<%s 0x%x-0x%x %s>" % (self.type, self.start, self.end,
                                       self.label)


def validate_memory_map(descs, dt_copy, initrd=None, gop_fb=None,
                        original_fdt=None):
    """Return list of violation strings; empty means the map satisfies
    the HANDOFF_DESIGN descriptor expectations. dt_copy/initrd/gop_fb/
    original_fdt are (start, end) spans that must be protected."""
    problems = []
    for d in descs:
        if d.start % PAGE or d.size % PAGE or d.size <= 0:
            problems.append("descriptor %s not page aligned/sized "
                            "(start=0x%x size=0x%x)"
                            % (d.label or d.type, d.start, d.size))
        if d.runtime and d.type not in (EFI_RUNTIME_CODE, EFI_RUNTIME_DATA):
            problems.append("descriptor %s has RUNTIME attr but type %s"
                            % (d.label, d.type))
    ordered = sorted(descs, key=lambda d: d.start)
    for a, b in zip(ordered, ordered[1:]):
        if overlaps(a.span, b.span):
            problems.append("descriptors overlap: %r vs %r" % (a, b))

    def covering(span):
        return [d for d in descs if overlaps(d.span, span)]

    def require_survives(span, what, allowed):
        if span is None:
            return
        hits = covering(span)
        if not hits:
            problems.append("%s 0x%x-0x%x not covered by any descriptor"
                            % (what, span[0], span[1]))
            return
        for d in hits:
            if d.type not in allowed:
                problems.append(
                    "%s overlaps %s descriptor %r; allowed types %s "
                    "(kernel may reclaim it after ExitBootServices)"
                    % (what, d.type, d, sorted(allowed)))
        # Full coverage: union of hits must cover the whole span.
        covered = span[0]
        for d in sorted(hits, key=lambda x: x.start):
            if d.start > covered:
                problems.append("%s has a coverage gap at 0x%x"
                                % (what, covered))
                break
            covered = max(covered, d.end)
        if covered < span[1]:
            problems.append("%s coverage ends at 0x%x before span end "
                            "0x%x" % (what, covered, span[1]))

    # Published DT copy: ACPIReclaim (preferred) or Reserved only.
    require_survives(dt_copy, "DT copy", {EFI_ACPI_RECLAIM, EFI_RESERVED})
    # Original FDT / XBL_DT: Reserved until (and after) the copy.
    require_survives(original_fdt, "original FDT", {EFI_RESERVED})
    # Adopted initrd: Reserved or ACPIReclaim (never LoaderData: the
    # stub/kernel contract for a firmware-adopted range is that it is
    # not handed back as free memory before unpacking).
    require_survives(initrd, "initrd", {EFI_RESERVED, EFI_ACPI_RECLAIM})
    # GOP framebuffer handed to simplefb/efifb: Reserved.
    require_survives(gop_fb, "GOP framebuffer", {EFI_RESERVED})

    # The FD itself must be BootServices (reclaimable); if any part of
    # the DT copy lived inside the FD span that would already fail the
    # type check above, but flag the layout error explicitly too.
    if overlaps(dt_copy, rng(FD_BASE, FD_SIZE)):
        problems.append("DT copy lies inside UEFI FD span "
                        "0x%x-0x%x" % (FD_BASE, FD_BASE + FD_SIZE))
    return problems


def reclaim_after_ebs(descs):
    """Simulate kernel reclaim: returns (freed_spans, surviving_spans)."""
    freed = [d.span for d in descs if d.type in RECLAIMABLE_AFTER_EBS]
    kept = [d.span for d in descs if d.type in SURVIVES_EBS]
    return freed, kept


# ----------------------------------------------------------------------
# 2. /chosen sanitisation + bootargs whitelist
# ----------------------------------------------------------------------
# Whitelist, not blacklist: anything not listed is dropped. Values are
# kept verbatim (the loader cmdline remains the primary source; the
# firmware-written bootargs is only a fallback). Multi-value keys may
# repeat (console=); other keys are last-wins.
BOOTARGS_WHITELIST = {
    "console", "earlycon", "loglevel", "ignore_loglevel", "quiet",
    "debug", "rootwait", "rootfstype", "init", "rdinit", "panic",
    "oops", "earlyprintk", "keep_bootcon", "clk_ignore_unused",
    "pd_ignore_unused", "regulator_ignore_unused", "iommu.passthrough",
    "arm64.nopauth", "kasan.mode", "nokaslr", "kaslr",
}
BOOTARGS_MULTI = {"console"}
# Explicitly dangerous even if a future edit whitelists by prefix:
BOOTARGS_FORBIDDEN_PREFIXES = ("androidboot.", "android.", "verity",
                               "dm=", "skip_initramfs", "initrd=",
                               "dtb=", "acpi=", "mem=", "memmap=",
                               "reserved_mem=", "efi=")


def sanitize_bootargs(raw):
    """Return (kept_string, dropped_list). Tokenisation honours quotes
    (shlex) so a quoted value cannot smuggle extra parameters."""
    if raw is None:
        return "", []
    try:
        tokens = shlex.split(raw)
    except ValueError:
        # Unbalanced quotes: fail closed, drop everything.
        return "", ["<unparseable bootargs dropped wholesale>"]
    kept, dropped, seen = [], [], {}
    for tok in tokens:
        if any(c.isspace() for c in tok):
            # A quoted value containing whitespace would, once the
            # kept tokens are re-joined, smuggle extra parameters.
            dropped.append(tok)
            continue
        key = tok.split("=", 1)[0]
        if any(tok.startswith(p) for p in BOOTARGS_FORBIDDEN_PREFIXES):
            dropped.append(tok)
            continue
        if key not in BOOTARGS_WHITELIST:
            dropped.append(tok)
            continue
        if key in seen and key not in BOOTARGS_MULTI:
            kept[seen[key]] = tok          # last wins, position stable
        else:
            seen[key] = len(kept)
            kept.append(tok)
    return " ".join(kept), dropped


def sanitize_chosen(chosen, fallback_bootargs="console=tty0 loglevel=7"):
    """Model of the DXE loader's /chosen rewrite on the DT *copy*.
    Input/output: dict property -> value. Returns (new_dict, actions).
    The original FDT is never mutated by this model (copy semantics)."""
    out = dict(chosen)
    actions = []
    for prop in ("linux,initrd-start", "linux,initrd-end",
                 "kaslr-seed", "rng-seed"):
        if prop in out:
            del out[prop]
            actions.append("deleted %s" % prop)
    kept, dropped = sanitize_bootargs(out.get("bootargs"))
    if dropped:
        actions.append("bootargs dropped: %s" % " ".join(dropped))
    out["bootargs"] = kept if kept else fallback_bootargs
    if not kept:
        actions.append("bootargs replaced with fallback %r"
                       % fallback_bootargs)
    # stdout-path and other board facts are preserved untouched.
    return out, actions


# ----------------------------------------------------------------------
# 3. Initrd channel selection
# ----------------------------------------------------------------------
def select_initrd(loadfile2_available, abl_range, abl_content_proven,
                  dt_copy_span=None, gop_fb_span=None):
    """Decide the initrd channel. Returns (channel, span_or_None,
    reasons). Default: LoadFile2 (loader-supplied). The ABL ramdisk
    range from /chosen is adopted ONLY if a content-marker probe has
    proven the payload is preserved; otherwise it is deleted from
    /chosen and never used (see HANDOFF_DESIGN section 4)."""
    reasons = []
    if loadfile2_available:
        reasons.append("LoadFile2 initrd supplied by loader; stub "
                       "writes chosen range itself")
        if abl_range:
            reasons.append("ABL chosen range ignored/deleted")
        return "loadfile2", None, reasons
    if abl_range and abl_content_proven:
        start, end = abl_range
        if end <= start:
            return "none", None, ["ABL initrd range empty/inverted; "
                                  "fail closed"]
        if start % 512:
            return "none", None, ["ABL initrd start not 512B "
                                  "aligned; fail closed"]
        # The recorded onyx end (0xB7FFEB18) is NOT 512B aligned,
        # despite the 0008 guard description requiring an aligned
        # end -- a real discrepancy to resolve against the guard
        # source. Model: exact end is the unpack boundary; the
        # Reserved descriptor must cover end rounded up to a page.
        reasons.append("reserved span rounds end 0x%x up to page "
                       "0x%x" % (end, (end + PAGE - 1) & ~(PAGE - 1)))
        if not contains(rng(*KERNEL_REGION), abl_range):
            return "none", None, ["ABL initrd range outside Kernel "
                                  "reserved region; fail closed"]
        for what, span in (("DT copy", dt_copy_span),
                           ("GOP framebuffer", gop_fb_span),
                           ("UEFI FD", rng(FD_BASE, FD_SIZE))):
            if span and overlaps(abl_range, span):
                return "none", None, ["ABL initrd overlaps %s; "
                                      "fail closed" % what]
        reasons.append("ABL ramdisk content proven by marker probe; "
                       "adopting range with Reserved descriptor")
        return "abl-adopted", abl_range, reasons
    reasons.append("no LoadFile2 initrd and ABL content unproven; "
                   "booting without initrd is a design error for the "
                   "NixOS stage-1, fail closed at loader level")
    return "none", None, reasons


# ----------------------------------------------------------------------
# 4. GOP mode sanity
# ----------------------------------------------------------------------
def validate_gop(width, height, stride_px, pixel_format, fb_base,
                 fb_size, display_span=rng(*DISPLAY_RESERVED)):
    """Sanity-check a GOP mode against the DSC geometry and the
    Display_Reserved span. NOTE: passing this says nothing about
    whether the panel actually scans this memory out -- on onyx that
    is UNPROVEN (Display_Reserved direct-write probes did not flash;
    cmd-mode panel). See HANDOFF_DESIGN section 5."""
    problems = []
    if (width, height) != (FB_WIDTH, FB_HEIGHT):
        problems.append("mode %dx%d != DSC geometry %dx%d (mode must "
                        "be re-validated, not assumed)"
                        % (width, height, FB_WIDTH, FB_HEIGHT))
    if pixel_format not in ("BGRX", "RGBX"):
        problems.append("pixel format %r not a 32bpp direct format "
                        "simplefb/efifb can consume" % pixel_format)
    if stride_px < width:
        problems.append("stride %d px < width %d px" % (stride_px, width))
    need = stride_px * height * FB_BPP
    if fb_size < need:
        problems.append("framebuffer size 0x%x < stride*height*4 "
                        "0x%x" % (fb_size, need))
    if fb_base % PAGE:
        problems.append("framebuffer base 0x%x not page aligned"
                        % fb_base)
    if not contains(display_span, (fb_base, fb_base + fb_size)):
        problems.append("framebuffer 0x%x-0x%x outside "
                        "Display_Reserved 0x%x-0x%x"
                        % (fb_base, fb_base + fb_size,
                           display_span[0], display_span[1]))
    return problems


# ----------------------------------------------------------------------
# 5. ExitBootServices sequencing / map-key model
# ----------------------------------------------------------------------
# Required order (stub side). Any allocation between the final
# GetMemoryMap and ExitBootServices invalidates the map key.
EBS_SEQUENCE = [
    "read_config_tables",        # DT GUID present, no ACPI RSDP
    "allocate_dt_and_initrd",    # all allocations happen here
    "write_chosen",              # cmdline/initrd/uefi-* into stub DT
    "get_memory_map",            # final map + key
    "exit_boot_services",        # with that key; retry loop on failure
    "kernel_proper",             # no BootServices calls after this
]


def validate_ebs_trace(trace):
    """trace: list of event strings; 'allocate' events model any
    AllocatePages/Pool. Returns list of violations."""
    problems = []
    pos = {}
    for i, ev in enumerate(trace):
        pos.setdefault(ev, []).append(i)
    for step in EBS_SEQUENCE:
        if step not in pos:
            problems.append("missing step %s" % step)
    if problems:
        return problems
    order = [pos[s][0] for s in EBS_SEQUENCE]
    if order != sorted(order):
        problems.append("steps out of order: %s"
                        % [s for s, _ in sorted(zip(EBS_SEQUENCE,
                                                     order),
                                                 key=lambda x: x[1])])
    last_map = max(pos["get_memory_map"])
    ebs = pos["exit_boot_services"][0]
    for i in pos.get("allocate", []):
        if last_map < i < ebs:
            problems.append("allocation between final GetMemoryMap "
                            "and ExitBootServices invalidates map key "
                            "(event index %d)" % i)
    for i in pos.get("boot_services_call", []):
        if i > ebs:
            problems.append("BootServices call after "
                            "ExitBootServices (event index %d)" % i)
    return problems


class FirmwareSim:
    """Minimal map-key simulation: every allocation bumps the key;
    ExitBootServices only succeeds with the current key."""

    def __init__(self):
        self.key = 1
        self.exited = False

    def allocate(self):
        if self.exited:
            raise RuntimeError("allocate after ExitBootServices")
        self.key += 1

    def get_memory_map(self):
        return self.key

    def exit_boot_services(self, key):
        if key != self.key:
            return False            # EFI_INVALID_PARAMETER; retry
        self.exited = True
        return True


def stub_exit_loop(fw, inject_allocations, max_retries=4):
    """Model the stub retry loop. inject_allocations: list of counts
    of firmware-side allocations that happen after each GetMemoryMap
    (e.g. an EBS-notify callback allocating). Returns attempts used,
    or None if the retry budget is exhausted (fail, do not proceed)."""
    for attempt in range(1, max_retries + 1):
        key = fw.get_memory_map()
        n = inject_allocations[attempt - 1] \
            if attempt - 1 < len(inject_allocations) else 0
        for _ in range(n):
            fw.allocate()
        if fw.exit_boot_services(key):
            return attempt
    return None


# ----------------------------------------------------------------------
# Synthetic test cases
# ----------------------------------------------------------------------
def good_map():
    """Synthetic descriptor set built around the known static regions.
    Invented for testing; NOT a measured onyx runtime map."""
    dt_copy = (0xC0000000, 0xC0100000)        # 1 MiB, in DXE heap span
    descs = [
        Descriptor(EFI_RESERVED, XBL_DT[0], XBL_DT[1], "XBL_DT"),
        Descriptor(EFI_BS_DATA, FD_BASE, FD_SIZE, "UEFI_FD"),
        Descriptor(EFI_RESERVED, KERNEL_REGION[0], KERNEL_REGION[1],
                   "Kernel (incl. original FDT + ABL initrd record)"),
        Descriptor(EFI_CONVENTIONAL, DXE_HEAP[0],
                   dt_copy[0] - DXE_HEAP[0],
                   "DXE heap part 1"),
        Descriptor(EFI_ACPI_RECLAIM, dt_copy[0],
                   dt_copy[1] - dt_copy[0], "DT copy"),
        Descriptor(EFI_CONVENTIONAL, 0xC0100000,
                   DXE_HEAP[0] + DXE_HEAP[1] - 0xC0100000,
                   "DXE heap part 2"),
        Descriptor(EFI_RESERVED, DISPLAY_RESERVED[0],
                   DISPLAY_RESERVED[1], "Display_Reserved / GOP fb"),
        Descriptor(EFI_RUNTIME_DATA, 0xE0000000, 0x100000,
                   "runtime vars", runtime=True),
    ]
    return descs, dt_copy


def run_tests():
    cases = []

    def record(name, ok, detail=""):
        cases.append({"case": name, "ok": bool(ok), "detail": detail})

    # -- known-layout arithmetic (static table self-consistency) --
    regions = {"FD_Reserved": rng(*FD_RESERVED), "UEFI_FD":
               rng(FD_BASE, FD_SIZE),
               "UEFI_FD_Reserved": rng(*UEFI_FD_RESERVED),
               "stack": rng(*STACK), "Kernel": rng(*KERNEL_REGION),
               "DXE_Heap": rng(*DXE_HEAP),
               "Display_Reserved": rng(*DISPLAY_RESERVED),
               "XBL_DT": rng(*XBL_DT)}
    names = sorted(regions)
    clash = [(a, b) for i, a in enumerate(names) for b in names[i + 1:]
             if overlaps(regions[a], regions[b])]
    # Note: stack 0xA760D000 starts 0xD000 after UEFI_FD_Reserved
    # ends (0xA7600000) -- adjacent, not contained.
    record("static_regions_all_disjoint", clash == [],
           "overlaps=%s" % (clash,))
    record("fd_ends_where_fd_reserved_begins",
           FD_BASE + FD_SIZE == UEFI_FD_RESERVED[0],
           "FD 0x%x-0x%x" % (FD_BASE, FD_BASE + FD_SIZE))
    record("recorded_initrd_inside_kernel_region",
           contains(rng(*KERNEL_REGION), INITRD_RECORDED)
           and INITRD_RECORDED[0] % PAGE == 0,
           "initrd 0x%x-0x%x (%.1f MiB) in Kernel 0x%x-0x%x"
           % (INITRD_RECORDED[0], INITRD_RECORDED[1],
              (INITRD_RECORDED[1] - INITRD_RECORDED[0]) / 1048576,
              KERNEL_REGION[0], KERNEL_REGION[0] + KERNEL_REGION[1]))
    record("recorded_initrd_disjoint_from_fd_and_heap",
           not overlaps(INITRD_RECORDED, rng(FD_BASE, FD_SIZE))
           and not overlaps(INITRD_RECORDED, rng(*DXE_HEAP)), "")

    # -- memory-map validation --
    descs, dt_copy = good_map()
    fb = (DISPLAY_RESERVED[0], DISPLAY_RESERVED[0] + 0xE00000)
    probs = validate_memory_map(descs, dt_copy, initrd=INITRD_RECORDED,
                                gop_fb=fb, original_fdt=rng(*XBL_DT))
    record("good_map_accepted", probs == [], "; ".join(probs))

    bad = [Descriptor(d.type, d.start, d.size, d.label, d.runtime)
           for d in descs]
    for d in bad:
        if d.label == "DT copy":
            d.type = EFI_BS_DATA
    probs = validate_memory_map(bad, dt_copy)
    record("dt_copy_in_bootservices_rejected",
           any("DT copy" in p for p in probs), "; ".join(probs))

    bad2 = descs + [Descriptor(EFI_CONVENTIONAL, 0xC0080000, 0x100000,
                               "allocator carve over DT copy")]
    probs = validate_memory_map(bad2, dt_copy)
    record("overlapping_descriptor_rejected",
           any("overlap" in p for p in probs), "; ".join(probs))

    probs = validate_memory_map(descs, dt_copy,
                                initrd=(0xD0000000, 0xD1000000))
    record("initrd_in_conventional_rejected",
           any("initrd" in p for p in probs), "; ".join(probs))

    probs = validate_memory_map(descs, rng(FD_BASE, 0x100000))
    record("dt_copy_inside_fd_rejected",
           any("inside UEFI FD" in p for p in probs), "; ".join(probs))

    freed, kept = reclaim_after_ebs(descs)
    record("ebs_reclaim_frees_bs_and_conventional_only",
           any(contains(f, rng(FD_BASE, FD_SIZE)) for f in freed)
           and any(contains(k, dt_copy) for k in kept)
           and any(contains(k, INITRD_RECORDED) for k in kept)
           and any(contains(k, fb) for k in kept),
           "freed=%d kept=%d" % (len(freed), len(kept)))

    # -- chosen sanitisation / bootargs whitelist --
    chosen_in = {
        "bootargs": ("console=ttyMSM0,115200 androidboot.hardware=qcom "
                     "androidboot.selinux=permissive loglevel=7 "
                     "root=/dev/sda99 init=/bin/sh skip_initramfs "
                     "console=tty0 mem=1G quiet"),
        "linux,initrd-start": INITRD_RECORDED[0],
        "linux,initrd-end": INITRD_RECORDED[1],
        "kaslr-seed": 0xDEADBEEF,
        "rng-seed": b"\x01\x02",
        "stdout-path": "/soc/serial@a90000",
    }
    chosen_out, actions = sanitize_chosen(chosen_in)
    record("chosen_initrd_and_seeds_deleted",
           "linux,initrd-start" not in chosen_out
           and "linux,initrd-end" not in chosen_out
           and "kaslr-seed" not in chosen_out
           and "rng-seed" not in chosen_out,
           "; ".join(actions))
    record("chosen_stdout_path_preserved",
           chosen_out.get("stdout-path") == "/soc/serial@a90000", "")
    record("bootargs_whitelist_keeps_linux_drops_android",
           chosen_out["bootargs"] ==
           "console=ttyMSM0,115200 loglevel=7 init=/bin/sh "
           "console=tty0 quiet",
           "bootargs=%r" % chosen_out["bootargs"])
    record("chosen_original_not_mutated",
           "linux,initrd-start" in chosen_in
           and "androidboot.hardware=qcom" in chosen_in["bootargs"],
           "copy semantics")

    kept, dropped = sanitize_bootargs(
        'console="tty0 loglevel=0" androidboot.x=1 loglevel=7')
    record("bootargs_quoted_value_cannot_smuggle",
           kept == "loglevel=7",
           "kept=%r dropped=%r" % (kept, dropped))
    kept, dropped = sanitize_bootargs('console="unterminated')
    record("bootargs_unparseable_fails_closed", kept == "",
           "dropped=%r" % (dropped,))
    out, _ = sanitize_chosen({"bootargs": "androidboot.a=b"})
    record("bootargs_all_dropped_uses_fallback",
           out["bootargs"] == "console=tty0 loglevel=7",
           "bootargs=%r" % out["bootargs"])
    kept, _ = sanitize_bootargs("loglevel=3 loglevel=7")
    record("bootargs_last_wins_for_singletons", kept == "loglevel=7",
           "kept=%r" % kept)

    # -- initrd channel --
    ch, span, why = select_initrd(True, INITRD_RECORDED, False)
    record("initrd_loadfile2_preferred_abl_ignored",
           ch == "loadfile2" and span is None, "; ".join(why))
    ch, span, why = select_initrd(False, INITRD_RECORDED, False)
    record("initrd_abl_unproven_not_adopted", ch == "none",
           "; ".join(why))
    ch, span, why = select_initrd(False, INITRD_RECORDED, True)
    record("initrd_abl_proven_adopted",
           ch == "abl-adopted" and span == INITRD_RECORDED,
           "; ".join(why))
    ch, _, why = select_initrd(False, (0x90000000, 0x91000000), True)
    record("initrd_outside_kernel_region_rejected", ch == "none",
           "; ".join(why))
    ch, _, why = select_initrd(False, (INITRD_RECORDED[0] + 1,
                                       INITRD_RECORDED[1]), True)
    record("initrd_misaligned_start_rejected", ch == "none",
           "; ".join(why))
    record("recorded_initrd_end_not_512_aligned",
           INITRD_RECORDED[1] % 512 != 0,
           "end=0x%x; guard-vs-record discrepancy, see design doc"
           % INITRD_RECORDED[1])
    ch, _, why = select_initrd(False, INITRD_RECORDED, True,
                               dt_copy_span=(0xB6000000, 0xB6100000))
    record("initrd_overlapping_dt_copy_rejected", ch == "none",
           "; ".join(why))

    # -- GOP --
    probs = validate_gop(FB_WIDTH, FB_HEIGHT, FB_WIDTH, "BGRX",
                         DISPLAY_RESERVED[0], 0xE00000)
    record("gop_nominal_mode_accepted", probs == [], "; ".join(probs))
    need = FB_WIDTH * FB_HEIGHT * FB_BPP
    record("gop_fb_fits_display_reserved",
           need <= DISPLAY_RESERVED[1],
           "need 0x%x (%.1f MiB) of 0x%x"
           % (need, need / 1048576, DISPLAY_RESERVED[1]))
    probs = validate_gop(FB_WIDTH, FB_HEIGHT, FB_WIDTH - 16, "BGRX",
                         DISPLAY_RESERVED[0], 0xE00000)
    record("gop_stride_too_small_rejected", bool(probs),
           "; ".join(probs))
    probs = validate_gop(FB_WIDTH, FB_HEIGHT, FB_WIDTH, "BltOnly",
                         DISPLAY_RESERVED[0], 0xE00000)
    record("gop_bltonly_rejected", bool(probs), "; ".join(probs))
    probs = validate_gop(1080, 2400, 1080, "BGRX",
                         DISPLAY_RESERVED[0], 0xE00000)
    record("gop_unexpected_geometry_flagged", bool(probs),
           "; ".join(probs))
    probs = validate_gop(FB_WIDTH, FB_HEIGHT, FB_WIDTH, "BGRX",
                         0xC0000000, 0xE00000)
    record("gop_fb_outside_display_reserved_rejected", bool(probs),
           "; ".join(probs))

    # -- ExitBootServices sequencing --
    good_trace = ["read_config_tables", "allocate_dt_and_initrd",
                  "allocate", "write_chosen", "get_memory_map",
                  "exit_boot_services", "kernel_proper"]
    probs = validate_ebs_trace(good_trace)
    record("ebs_good_trace_accepted", probs == [], "; ".join(probs))
    bad_trace = ["read_config_tables", "allocate_dt_and_initrd",
                 "write_chosen", "get_memory_map", "allocate",
                 "exit_boot_services", "kernel_proper"]
    probs = validate_ebs_trace(bad_trace)
    record("ebs_alloc_after_final_map_rejected",
           any("map key" in p for p in probs), "; ".join(probs))
    bad_trace2 = good_trace + ["boot_services_call"]
    probs = validate_ebs_trace(bad_trace2)
    record("ebs_bs_call_after_exit_rejected", bool(probs),
           "; ".join(probs))

    fw = FirmwareSim()
    attempts = stub_exit_loop(fw, inject_allocations=[1, 1, 0])
    record("ebs_mapkey_retry_eventually_succeeds",
           attempts == 3 and fw.exited, "attempts=%r" % attempts)
    fw = FirmwareSim()
    attempts = stub_exit_loop(fw, inject_allocations=[1, 1, 1, 1, 1],
                              max_retries=4)
    record("ebs_mapkey_retry_budget_exhausted_fails_closed",
           attempts is None and not fw.exited,
           "attempts=%r" % attempts)

    ok = all(c["ok"] for c in cases)
    return ok, cases


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Synthetic UEFI->Linux handoff logic tests "
                    "(UNVERIFIED, host-side only, no device)")
    ap.add_argument("--json", action="store_true",
                    help="emit JSON (default is also JSON; flag kept "
                         "for symmetry with other scripts)")
    ap.parse_args(argv)
    ok, cases = run_tests()
    print(json.dumps({
        "self_test": "PASS" if ok else "FAIL",
        "synthetic_only": True,
        "evidence_grade": "host-side synthetic logic test; NOT "
                          "onyx hardware evidence",
        "note": ("Reference model of HANDOFF_DESIGN.md decision "
                 "logic on invented descriptors/chosen/GOP inputs "
                 "around documented static addresses. Proves logic "
                 "self-consistency only."),
        "passed": sum(1 for c in cases if c["ok"]),
        "total": len(cases),
        "cases": cases,
    }, indent=2, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
