#!/usr/bin/env python3
"""Synthetic rehearsal of probe stage-1 host preflight. No device contact:
never invokes fastboot/adb; all device inputs are synthetic dicts.
Real payload file is only read (hash/size) to rehearse section-1 check."""
import hashlib, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG = ROOT/"artifacts/onyx-fd-sec-hob-UNVERIFIED/Mu-onyx-sec-hob-UNVERIFIED.img"
EXPECT_SHA = "64ae5dd9e4b6534b102c2341e9fd39c931c194827670e9072d5d60fbaf931178"
EXPECT_SIZE = 3645440
ALLOWED_CMDS = ["fastboot devices", "fastboot getvar current-slot",
                "fastboot boot Mu-onyx-sec-hob-UNVERIFIED.img"]

def preflight(s):
    """s: synthetic host/device state. Returns (go, reasons). Any fail = NO-GO."""
    r = []
    if s["sha256"] != EXPECT_SHA: r.append("hash mismatch -> stop, authorization void")
    if s["size"] != EXPECT_SIZE: r.append("size mismatch")
    if not s["p05m_zero_external"]: r.append("P-05M external media present")
    if s["battery_pct"] < 50: r.append("P-06 battery <50%")
    if not s["baseline_ok"]: r.append("P-07 baseline not recorded/ok")
    if not s["operator_recorder"]: r.append("P-08 no operator+recorder/video")
    if s["devices"] != 1: r.append(f"fastboot devices count={s['devices']} !=1")
    if s["slot"] not in ("a", "b"): r.append("current-slot unreadable")
    if s["cmds"] != ALLOWED_CMDS: r.append("command list deviates from authorized 3")
    if s["device_state_changed"]: r.append("major device change -> re-authorize")
    return (not r, r)

def verdict(o):
    """Observation classifier per execution package section 4."""
    if o["error_receipt"] or o["instant_return"]: return "FAIL_NO_RETRY"
    if o["unregistered_boot_item"] or o["hard_stop"]: return "HARD_STOP"
    if o["screen_bds_text"] and o["returned_ok"] and o["baseline_recheck_ok"]:
        return "PASS_MAY_REQUEST_STAGE2"
    if o["usb_timeline"] and o["returned_ok"] and o["baseline_recheck_ok"]:
        return "MEDIUM_MAY_REQUEST_STAGE2_REVIEW"
    return "INCONCLUSIVE_NO_STAGE2"  # Booting OKAY / solid colour / duration only

BASE = dict(sha256=EXPECT_SHA, size=EXPECT_SIZE, p05m_zero_external=True,
            battery_pct=71, baseline_ok=True, operator_recorder=True,
            devices=1, slot="a", cmds=list(ALLOWED_CMDS), device_state_changed=False)
OBS = dict(error_receipt=False, instant_return=False, unregistered_boot_item=False,
           hard_stop=False, screen_bds_text=False, usb_timeline=False,
           returned_ok=True, baseline_recheck_ok=True)

def selftest():
    cases = []
    def chk(name, got, want): cases.append((name, got == want, got, want))
    chk("all-green GO", preflight(BASE)[0], True)
    for k, v in [("sha256","0"*64),("size",1),("p05m_zero_external",False),
                 ("battery_pct",49),("baseline_ok",False),("operator_recorder",False),
                 ("devices",0),("devices",2),("slot",""),("device_state_changed",True)]:
        s = dict(BASE); s[k] = v; chk(f"block {k}={v}", preflight(s)[0], False)
    s = dict(BASE); s["cmds"] = ALLOWED_CMDS + ["fastboot flash boot x"]
    chk("block extra flash cmd", preflight(s)[0], False)
    s = dict(BASE); s["battery_pct"] = 50; chk("battery=50 GO", preflight(s)[0], True)
    o = dict(OBS); o["screen_bds_text"] = True
    chk("strong PASS", verdict(o), "PASS_MAY_REQUEST_STAGE2")
    o = dict(OBS); o["usb_timeline"] = True
    chk("medium", verdict(o), "MEDIUM_MAY_REQUEST_STAGE2_REVIEW")
    chk("weak only", verdict(OBS), "INCONCLUSIVE_NO_STAGE2")
    o = dict(OBS, screen_bds_text=True, baseline_recheck_ok=False)
    chk("strong w/o recheck", verdict(o), "INCONCLUSIVE_NO_STAGE2")
    o = dict(OBS, error_receipt=True, screen_bds_text=True)
    chk("error overrides", verdict(o), "FAIL_NO_RETRY")
    o = dict(OBS, unregistered_boot_item=True)
    chk("unregistered hard stop", verdict(o), "HARD_STOP")
    # real payload rehearsal (read-only)
    data = IMG.read_bytes()
    chk("real img size", len(data), EXPECT_SIZE)
    chk("real img sha", hashlib.sha256(data).hexdigest(), EXPECT_SHA)
    acc = json.loads((IMG.parent/"acceptance-sec-hob.json").read_text())
    chk("acceptance verdict", acc["verdict"], "ACCEPT_STATIC_ONLY")
    chk("acceptance 14/14", sum(c["status"]=="PASS" for c in acc["checks"]), 14)
    bad = [c for c in cases if not c[1]]
    for n, ok, got, want in cases:
        print(f"{'PASS' if ok else 'FAIL'} {n}" + ("" if ok else f" got={got} want={want}"))
    print(f"SUMMARY {len(cases)-len(bad)}/{len(cases)} PASS (synthetic, no device)")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(selftest())
