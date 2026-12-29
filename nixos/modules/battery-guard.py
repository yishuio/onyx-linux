#!/usr/bin/env python3
# UNVERIFIED DRAFT -- ONYX-LINUX battery-guard daemon (host-side only).
# Materializes the state machine proven synthetically in
# scripts/test-battery-guard-synthetic.py (47/47) as a poll loop over
# /sys/class/power_supply. Thresholds arrive via JSON config generated
# by modules/battery-guard.nix; defaults are POLICY placeholders pending
# G-C2/G-C3 calibration, never the 3350 mV factory anchor copied as a
# trigger. Action vocabulary is closed: log/alert/prompt_unplug/
# prohibit_unattended/orderly_shutdown. This daemon never writes charger
# registers, JEITA, fuel-gauge or fast-charge state. NOT device evidence.
import argparse, glob, json, os, subprocess, sys, time

FACTORY_SHUTDOWN_MV = 3350
JEITA_STOP_C = 55.0
VOLTAGE_PLAUSIBLE = (2000, 4800)
TEMP_PLAUSIBLE = (-30.0, 90.0)
OK, WARN, SHUTDOWN, FAIL_CLOSED = "OK", "WARN", "SHUTDOWN", "FAIL_CLOSED"


def validate(cfg):
    if cfg["shutdownMv"] <= FACTORY_SHUTDOWN_MV:
        raise ValueError("shutdownMv must keep margin above factory 3350 mV")
    if not cfg["shutdownMv"] < cfg["warnMv"]:
        raise ValueError("warnMv must exceed shutdownMv")
    if not cfg["tempWarnC"] < cfg["tempShutdownC"] < JEITA_STOP_C:
        raise ValueError("temp thresholds must act before JEITA stop 55 C")
    if not cfg["currentSignCalibrated"]:
        raise ValueError("current sign uncalibrated (G-C2); refusing to arm")


class Guard:
    """Same decision order as the synthetic reference model."""

    def __init__(self, cfg):
        validate(cfg)
        self.cfg = cfg
        self.latched = False
        self._low = self._invalid = 0
        self._last_t = None
        self._frozen_key = None
        self._frozen = 0

    def _invalid_reason(self, s):
        if s is None:
            return "telemetry_missing"
        for f in ("t", "voltage_mv", "capacity", "temp_c", "current_ma", "status"):
            if s.get(f) is None:
                return f"field_missing:{f}"
        if self._last_t is not None:
            if s["t"] < self._last_t:
                return "timestamp_regressed"
            if s["t"] - self._last_t > self.cfg["maxGapS"]:
                return "telemetry_stale_gap"
        if not VOLTAGE_PLAUSIBLE[0] <= s["voltage_mv"] <= VOLTAGE_PLAUSIBLE[1]:
            return "voltage_out_of_plausible_range"
        if not 0 <= s["capacity"] <= 100:
            return "capacity_out_of_range"
        if not TEMP_PLAUSIBLE[0] <= s["temp_c"] <= TEMP_PLAUSIBLE[1]:
            return "temp_out_of_plausible_range"
        if s["status"] not in ("Charging", "Discharging", "Full", "Not charging"):
            return "status_unknown"
        if s["current_ma"] != 0 and s["status"] in ("Charging", "Discharging"):
            expect_neg = (s["status"] == "Discharging") == self.cfg["dischargeCurrentNegative"]
            if (s["current_ma"] < 0) != expect_neg:
                return "current_sign_inverted"
        key = (s["voltage_mv"], s["capacity"], s["current_ma"], s["temp_c"])
        if key == self._frozen_key and s["status"] == "Discharging":
            self._frozen += 1
        else:
            self._frozen_key, self._frozen = key, 1
        if self._frozen >= self.cfg["frozenSamples"]:
            return "telemetry_frozen"
        return None

    def step(self, s):
        if self.latched:
            return SHUTDOWN, "latched", ["log"]
        reason = self._invalid_reason(s)
        if s is not None and s.get("t") is not None:
            if self._last_t is None or s["t"] >= self._last_t:
                self._last_t = s["t"]
        if reason is not None:
            self._invalid += 1
            self._low = 0
            actions = ["log", "alert", "prohibit_unattended"]
            if self._invalid >= self.cfg["invalidGraceSamples"]:
                self.latched = True
                actions.append("orderly_shutdown")
            return FAIL_CLOSED, reason, actions
        self._invalid = 0
        charging = s["status"] in ("Charging", "Full") or s.get("vbus_online")
        if s["temp_c"] >= self.cfg["tempShutdownC"]:
            self.latched = True
            return SHUTDOWN, "temp_shutdown", ["log", "alert", "prompt_unplug", "orderly_shutdown"]
        if s["voltage_mv"] <= FACTORY_SHUTDOWN_MV:
            self.latched = True
            return SHUTDOWN, "voltage_at_factory_anchor", ["log", "alert", "orderly_shutdown"]
        if s["voltage_mv"] <= self.cfg["shutdownMv"]:
            if charging:
                self._low = 0
                return WARN, "voltage_low_but_charging", ["log", "alert", "prohibit_unattended"]
            self._low += 1
            if self._low >= self.cfg["debounceSamples"]:
                self.latched = True
                return SHUTDOWN, "voltage_shutdown_debounced", ["log", "alert", "orderly_shutdown"]
            return WARN, "voltage_shutdown_pending_debounce", ["log", "alert"]
        self._low = 0
        warns = []
        if s["voltage_mv"] <= self.cfg["warnMv"]:
            warns.append("voltage_warn")
        if s["capacity"] <= self.cfg["warnCapacity"]:
            warns.append("capacity_warn_auxiliary")  # auxiliary only, never triggers
        if s["temp_c"] >= self.cfg["tempWarnC"]:
            warns.append("temp_warn")
        if warns:
            actions = ["log", "alert"] + (["prompt_unplug"] if "temp_warn" in warns else [])
            return WARN, "+".join(warns), actions
        return OK, "healthy", ["log"]


def read_sysfs(root="/sys/class/power_supply"):
    """First Battery supply wins; any missing field stays None so the
    guard fails closed instead of assuming a healthy battery."""
    batt = None
    vbus = False
    for path in sorted(glob.glob(os.path.join(root, "*"))):
        def rd(name):
            try:
                with open(os.path.join(path, name)) as fh:
                    return fh.read().strip()
            except OSError:
                return None
        typ = rd("type")
        if typ == "USB" and rd("online") == "1":
            vbus = True
        if typ == "Battery" and batt is None:
            def num(name, scale):
                v = rd(name)
                try:
                    return int(v) / scale
                except (TypeError, ValueError):
                    return None
            batt = {
                "t": time.monotonic(),
                "voltage_mv": num("voltage_now", 1000),      # uV -> mV
                "current_ma": num("current_now", 1000),      # uA -> mA
                "capacity": num("capacity", 1),
                "temp_c": num("temp", 10),                   # deci-C -> C
                "status": rd("status"),
            }
    if batt is None:
        return None
    batt["vbus_online"] = vbus
    return batt


def main(argv=None):
    ap = argparse.ArgumentParser(description="onyx battery-guard (UNVERIFIED draft)")
    ap.add_argument("--config", required=True)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    with open(args.config) as fh:
        cfg = json.load(fh)
    guard = Guard(cfg)  # validate() refuses uncalibrated/unsafe config
    if args.self_test:
        base = dict(t=0.0, voltage_mv=3900, capacity=60, temp_c=30.0,
                    current_ma=-500, status="Discharging", vbus_online=False)
        cases = [
            (Guard(cfg).step(base)[0], OK),
            (Guard(cfg).step({**base, "temp_c": 52.0})[0], SHUTDOWN),
            (Guard(cfg).step(None)[0], FAIL_CLOSED),
            (Guard(cfg).step({**base, "voltage_mv": 3200, "capacity": 80})[0], SHUTDOWN),
        ]
        ok = all(got == want for got, want in cases)
        print(json.dumps({"self_test": "PASS" if ok else "FAIL", "cases": len(cases)}))
        return 0 if ok else 1
    print("onyx-battery-guard: UNVERIFIED, thresholds are policy placeholders "
          "pending G-C2/G-C3 calibration", flush=True)
    while True:
        sample = read_sysfs(cfg.get("powerSupplyRoot", "/sys/class/power_supply"))
        state, reason, actions = guard.step(sample)
        print(json.dumps({"state": state, "reason": reason, "actions": actions,
                          "sample": sample}), flush=True)
        if "orderly_shutdown" in actions:
            snap = os.path.join(os.environ.get("STATE_DIRECTORY", "/var/lib/onyx-battery-guard"),
                                "last.json")
            try:
                with open(snap, "w") as fh:
                    json.dump({"initiator": "onyx-battery-guard", "reason": reason,
                               "sample": sample}, fh)
            except OSError as exc:
                print(f"snapshot failed: {exc}", file=sys.stderr, flush=True)
            if cfg.get("dryRun", True):
                print("dryRun: orderly_shutdown NOT executed", flush=True)
                return 0
            subprocess.run(["systemctl", "poweroff", "--no-block"], check=False)
            return 0
        time.sleep(cfg["pollSeconds"])


if __name__ == "__main__":
    sys.exit(main())
