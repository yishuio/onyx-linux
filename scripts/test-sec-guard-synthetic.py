#!/usr/bin/env python3
# UNVERIFIED SYNTHETIC HOST-SIDE TESTS ONLY -- ONYX-LINUX SEC guard.
# Pure-Python reference model of edk2/SecOnyxHandoff/OnyxHandoff.c
# OnyxValidateFdtHandoff decision order + 48B HOB publish/consumer
# fail-closed contract. Proves logic self-consistency on synthetic
# inputs, esp. negative cases. NOT device evidence, no subprocess,
# no network, stdlib only. A PASS never means guard works on onyx.
import argparse, json, sys

MAX_U64 = (1 << 64) - 1
HEADER = 40
MAX_FDT = 16 * 1024 * 1024
OK, ARG_INVALID, NOT_OWNED, FDT_INVALID, INITRD_MISSING, RANGE_INVALID = 0, -1, -2, -3, -4, -5
# Static owner regions (source-basis placeholders for model; Kernel
# 0xA8000000+0x10000000, XBL_DT 0x81A00000+0x40000 from prior docs)
REGIONS = [(0xA8000000, 0x10000000), (0x81A00000, 0x40000)]

class Mem:
    """Synthetic memory: dict addr->bytes blob; tracks reads to prove
    ownership-before-dereference (no read when not owned)."""
    def __init__(self, blobs=None):
        self.blobs = blobs or {}  # base -> dict of fields
        self.reads = []
    def read_header(self, addr):
        self.reads.append(addr)
        return self.blobs.get(addr)

def contained(base, length, regions=REGIONS):
    if length == 0 or base > MAX_U64 - length:
        return False
    end = base + length
    return any(base >= b and end <= b + l and b + l >= b for b, l in regions)

def overlap(a, la, b, lb):
    return a < b + lb and b < a + la

def validate(arg0, mem, regions=REGIONS):
    """Mirror C order exactly. mem blob fields: header_ok, totalsize,
    full_ok, chosen (dict or None). Returns (code, result_dict)."""
    result = dict(FdtAddress=0, FdtSize=0, InitrdStart=0, InitrdEnd=0,
                  InitrdEndRounded512=0, ResultCode=0)
    def reject(code):
        result["ResultCode"] = code
        return code, result
    if arg0 == 0 or (arg0 & 0x7):
        return reject(ARG_INVALID)
    if not contained(arg0, HEADER, regions):
        return reject(NOT_OWNED)  # before any dereference
    blob = mem.read_header(arg0)
    if blob is None or not blob.get("header_ok", True):
        return reject(FDT_INVALID)
    total = blob.get("totalsize", 0x10000)
    if total < HEADER or total > MAX_FDT:
        return reject(FDT_INVALID)
    if not contained(arg0, total, regions):
        return reject(RANGE_INVALID)
    if not blob.get("full_ok", True):
        return reject(FDT_INVALID)
    chosen = blob.get("chosen")
    if not chosen or "linux,initrd-start" not in chosen or "linux,initrd-end" not in chosen:
        return reject(INITRD_MISSING)
    # chosen cell length rule: only 4 or 8 bytes accepted (modelled)
    for k in ("linux,initrd-start", "linux,initrd-end"):
        if chosen.get(k + ":len", 8) not in (4, 8):
            return reject(INITRD_MISSING)
    start, end = chosen["linux,initrd-start"], chosen["linux,initrd-end"]
    if start == 0 or end <= start or end > MAX_U64 - 511:
        return reject(RANGE_INVALID)
    rounded = (end + 511) & ~511
    if not contained(start, rounded - start, regions):
        return reject(RANGE_INVALID)
    if overlap(arg0, total, start, rounded - start):
        return reject(RANGE_INVALID)
    result.update(FdtAddress=arg0, FdtSize=total, InitrdStart=start,
                  InitrdEnd=end, InitrdEndRounded512=rounded, ResultCode=OK)
    return OK, result

def publish_hob(code, result):
    """48B HOB: rejected -> Status=2, addr/size/initrd zeroed."""
    if code == OK:
        return dict(Version=1, Status=1, ResultCode=0, Reserved=0,
                    FdtAddr=result["FdtAddress"], FdtSize=result["FdtSize"],
                    InitrdStart=result["InitrdStart"], InitrdEnd=result["InitrdEnd"])
    return dict(Version=1, Status=2, ResultCode=code, Reserved=0,
                FdtAddr=0, FdtSize=0, InitrdStart=0, InitrdEnd=0)

def consumer_accepts(hob, hob_size=48):
    """DXE consumer fail-closed: unknown version/size/status reject."""
    if hob is None or hob_size < 48:
        return False
    if hob.get("Version") != 1 or hob.get("Status") != 1:
        return False
    if not hob.get("FdtAddr") or not hob.get("FdtSize"):
        return False
    return True

def good_blob(**kw):
    b = dict(header_ok=True, totalsize=0x80000, full_ok=True,
             chosen={"linux,initrd-start": 0xB5921000,
                     "linux,initrd-end": 0xB7FFEB18})  # recorded range, end unaligned
    b.update(kw); return b

FDT = 0xA9000000

def run_tests():
    cases = []
    def rec(name, ok, detail=""):
        cases.append({"case": name, "ok": bool(ok), "detail": detail})
    def check(name, arg0, blob, want, regions=REGIONS):
        mem = Mem({arg0: blob} if blob is not None else {})
        code, res = validate(arg0, mem, regions)
        rec(name, code == want, f"code={code} want={want} reads={len(mem.reads)}")
        return code, res, mem

    # positives
    code, res, _ = check("accept_recorded_initrd_unaligned_end", FDT, good_blob(), OK)
    rec("accept_rounded_end_512", res["InitrdEndRounded512"] == 0xB7FFEC00,
        hex(res["InitrdEndRounded512"]))
    check("accept_fdt_in_xbl_dt", 0x81A00000, good_blob(
        totalsize=0x10000, chosen={"linux,initrd-start": 0xA9000000,
        "linux,initrd-end": 0xA9100000}), OK)
    check("accept_4byte_chosen_cells", FDT, good_blob(chosen={
        "linux,initrd-start": 0xB5921000, "linux,initrd-start:len": 4,
        "linux,initrd-end": 0xB7FFEB18, "linux,initrd-end:len": 4}), OK)
    check("accept_initrd_exact_region_end", FDT, good_blob(chosen={
        "linux,initrd-start": 0xB7F00000, "linux,initrd-end": 0xB8000000}), OK)

    # arg invalid
    check("reject_arg0_zero", 0, None, ARG_INVALID)
    check("reject_arg0_unaligned_1", FDT + 1, good_blob(), ARG_INVALID)
    check("reject_arg0_unaligned_4", FDT + 4, good_blob(), ARG_INVALID)

    # not owned + ownership before dereference (zero reads)
    for name, addr in [("reject_not_owned_below_kernel", 0xA7000000),
                       ("reject_not_owned_fd_region", 0xA7100000),
                       ("reject_not_owned_heap", 0xC0000000),
                       ("reject_not_owned_header_straddles_region_end", 0xB7FFFFF0),
                       ("reject_not_owned_overflow_addr", MAX_U64 - 7)]:
        mem = Mem({addr: good_blob()})
        code, _ = validate(addr, mem)
        rec(name, code == NOT_OWNED and mem.reads == [],
            f"code={code} reads={mem.reads} (must be [])")
    code, _, mem = check("reject_no_owner_regions", FDT, good_blob(), NOT_OWNED, regions=[])
    rec("no_regions_no_deref", mem.reads == [], f"reads={mem.reads}")

    # FDT invalid
    check("reject_bad_header_magic", FDT, good_blob(header_ok=False), FDT_INVALID)
    check("reject_no_blob_at_owned_addr", FDT, None, FDT_INVALID)
    check("reject_totalsize_too_small", FDT, good_blob(totalsize=39), FDT_INVALID)
    check("reject_totalsize_zero", FDT, good_blob(totalsize=0), FDT_INVALID)
    check("reject_totalsize_over_max", FDT, good_blob(totalsize=MAX_FDT + 8), FDT_INVALID)
    check("reject_full_check_fail", FDT, good_blob(full_ok=False), FDT_INVALID)

    # range invalid: FDT escapes
    check("reject_fdt_escapes_owner", 0xB7F80000, good_blob(totalsize=0x100000), RANGE_INVALID)
    check("reject_fdt_spans_two_regions", 0x81A3F000, good_blob(totalsize=0x2000), RANGE_INVALID)

    # initrd missing (fail-closed core)
    check("reject_chosen_absent", FDT, good_blob(chosen=None), INITRD_MISSING)
    check("reject_initrd_start_missing", FDT, good_blob(
        chosen={"linux,initrd-end": 0xB7FFEB18}), INITRD_MISSING)
    check("reject_initrd_end_missing", FDT, good_blob(
        chosen={"linux,initrd-start": 0xB5921000}), INITRD_MISSING)
    check("reject_chosen_cell_len_2", FDT, good_blob(chosen={
        "linux,initrd-start": 0xB5921000, "linux,initrd-start:len": 2,
        "linux,initrd-end": 0xB7FFEB18}), INITRD_MISSING)
    check("reject_chosen_cell_len_16", FDT, good_blob(chosen={
        "linux,initrd-start": 0xB5921000,
        "linux,initrd-end": 0xB7FFEB18, "linux,initrd-end:len": 16}), INITRD_MISSING)

    # initrd range invalid
    for name, s, e in [("reject_initrd_start_zero", 0, 0xB7FFEB18),
                       ("reject_initrd_end_eq_start", 0xB5921000, 0xB5921000),
                       ("reject_initrd_end_lt_start", 0xB7FFEB18, 0xB5921000),
                       ("reject_initrd_end_overflow_guard", 0xB5921000, MAX_U64 - 100),
                       ("reject_initrd_outside_owner", 0xC0000000, 0xC1000000),
                       ("reject_initrd_escapes_owner", 0xB7F00000, 0xB8100000),
                       ("reject_initrd_rounded_end_escapes", 0xB7FFF000, 0xB8000001),
                       ("reject_initrd_in_fd_region", 0xA7100000, 0xA7200000)]:
        check(name, FDT, good_blob(chosen={
            "linux,initrd-start": s, "linux,initrd-end": e}), RANGE_INVALID)

    # overlap FDT/initrd (incl. rounded tail overlap)
    check("reject_fdt_initrd_overlap", FDT, good_blob(chosen={
        "linux,initrd-start": FDT + 0x1000, "linux,initrd-end": FDT + 0x20000}),
        RANGE_INVALID)
    check("reject_initrd_contains_fdt", FDT, good_blob(chosen={
        "linux,initrd-start": FDT - 0x100000, "linux,initrd-end": FDT + 0x100000}),
        RANGE_INVALID)
    check("accept_initrd_adjacent_after_fdt", FDT, good_blob(
        totalsize=0x10000, chosen={"linux,initrd-start": FDT + 0x10000,
        "linux,initrd-end": FDT + 0x20000}), OK)

    # order: not-owned beats bad header; arg-invalid beats not-owned;
    # totalsize beats chosen; initrd-missing beats range checks
    mem = Mem({0xC0000000: good_blob(header_ok=False)})
    code, _ = validate(0xC0000000, mem)
    rec("order_not_owned_before_header", code == NOT_OWNED and not mem.reads, str(code))
    check("order_arg_invalid_before_not_owned", 0xC0000001, good_blob(), ARG_INVALID)
    check("order_totalsize_before_chosen", FDT,
          good_blob(totalsize=0, chosen=None), FDT_INVALID)
    check("order_initrd_missing_before_range", FDT, good_blob(chosen={}), INITRD_MISSING)

    # HOB publish / consumer
    code, res = validate(FDT, Mem({FDT: good_blob()}))
    hob = publish_hob(code, res)
    rec("hob_accepted_fields", hob["Status"] == 1 and hob["FdtAddr"] == FDT
        and consumer_accepts(hob), str(hob))
    for name, addr, blob in [("hob_rejected_arg", 0, None),
                             ("hob_rejected_not_owned", 0xC0000000, good_blob()),
                             ("hob_rejected_initrd_missing", FDT, good_blob(chosen=None))]:
        code, res = validate(addr, Mem({addr: blob} if blob else {}))
        hob = publish_hob(code, res)
        rec(name, hob["Status"] == 2 and hob["FdtAddr"] == 0 and hob["FdtSize"] == 0
            and hob["InitrdStart"] == 0 and hob["ResultCode"] == code
            and not consumer_accepts(hob), str(hob))
    rec("consumer_rejects_no_hob", not consumer_accepts(None), "")
    rec("consumer_rejects_unknown_version",
        not consumer_accepts(dict(Version=99, Status=1, FdtAddr=FDT, FdtSize=1)), "")
    rec("consumer_rejects_short_hob",
        not consumer_accepts(publish_hob(OK, res), hob_size=40), "")
    rec("consumer_rejects_unknown_status",
        not consumer_accepts(dict(Version=1, Status=0, FdtAddr=FDT, FdtSize=1)), "")
    rec("consumer_rejects_zero_fdtaddr_despite_accepted",
        not consumer_accepts(dict(Version=1, Status=1, FdtAddr=0, FdtSize=1)), "")
    rec("hob_size_48_layout", 4 * 4 + 4 * 8 == 48, "4xUINT32/INT32 + 4xUINT64")

    ok = all(c["ok"] for c in cases)
    return ok, cases

def main(argv=None):
    ap = argparse.ArgumentParser(description="SEC guard synthetic negative tests (UNVERIFIED)")
    ap.add_argument("--json", action="store_true")
    ap.parse_args(argv)
    ok, cases = run_tests()
    print(json.dumps({"self_test": "PASS" if ok else "FAIL", "synthetic_only": True,
        "evidence_grade": "host-side synthetic logic test; NOT onyx hardware evidence",
        "note": "Reference model of OnyxHandoff.c decision order; negative-case heavy.",
        "passed": sum(1 for c in cases if c["ok"]), "total": len(cases),
        "cases": cases}, indent=2, ensure_ascii=False))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
