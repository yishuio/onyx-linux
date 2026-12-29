#!/usr/bin/env python3
# UNVERIFIED SYNTHETIC HOST-SIDE TESTS ONLY -- ONYX-LINUX battery-guard.
# Pure-Python reference model of the battery-guard state machine in
# docs/hardware/POWER_SUSPEND_2026-12-24.md section 4 (parallel AL),
# whose section 7 item 3 asked for exactly this test: telemetry
# missing / frozen / sign-inverted / temperature out of bounds must
# fail closed. Anchors from the same-version official sample (offline):
# factory shutdown-voltage=3350 mV, JEITA derate >48 C / stop >55 C,
# design capacity 7550 mAh. Thresholds below are POLICY placeholders
# for logic testing only: the real shutdown voltage must come from
# G-C3 controlled-discharge calibration with margin above 3350 mV --
# copying 3350 mV (or yupei's 3.3 V) as the trigger is forbidden, and
# this model rejects such a config. Temperature 45/50 C are the
# existing project policy suggestions, not cell specifications.
# Proves logic self-consistency on synthetic inputs only. NOT device
# evidence, no subprocess, no network, no sysfs, stdlib only.
# A PASS never means the guard protects onyx hardware.
import argparse, json, sys

# --- offline-sample anchors (see header; not trigger values) ---
FACTORY_SHUTDOWN_MV = 3350     # qcom,shutdown-voltage, dtbo sample
JEITA_STOP_C = 55.0            # factory stop-charge; guard must act earlier
CHARGER_THERM_TRIP_C = 125.0   # PMIC-side trip; must never be used as battery temp
DESIGN_CAPACITY_MAH = 7550

# plausible telemetry envelope (sample: min_vbat=3000, max_vbat=4570,
# bat-ovp=4750); outside = sensor/parse fault, not a real reading
VOLTAGE_PLAUSIBLE = (2000, 4800)
TEMP_PLAUSIBLE = (-30.0, 90.0)

OK, WARN, SHUTDOWN, FAIL_CLOSED = "OK", "WARN", "SHUTDOWN", "FAIL_CLOSED"
# complete action vocabulary; anything else (charger register writes,
# JEITA rewrite, hl7603 control, fast-charge enable, fuel-gauge writes)
# is outside the guard by design and must never appear
ALLOWED_ACTIONS = {"log", "alert", "prompt_unplug", "orderly_shutdown",
                   "prohibit_unattended"}


class ConfigError(ValueError):
    pass


class GuardConfig:
    """Policy placeholders; calibration (G-C2/G-C3) replaces values,
    not the validation rules."""

    def __init__(self, warn_mv=3600, shutdown_mv=3450, warn_capacity=15,
                 temp_warn_c=45.0, temp_shutdown_c=50.0,
                 debounce_samples=3, invalid_grace_samples=3,
                 frozen_samples=5, max_gap_s=30.0,
                 recovery_hysteresis_mv=150, temp_hysteresis_c=5.0,
                 current_sign_calibrated=True, discharge_current_negative=True,
                 capacity_only=False):
        self.warn_mv = warn_mv
        self.shutdown_mv = shutdown_mv
        self.warn_capacity = warn_capacity
        self.temp_warn_c = temp_warn_c
        self.temp_shutdown_c = temp_shutdown_c
        self.debounce_samples = debounce_samples
        self.invalid_grace_samples = invalid_grace_samples
        self.frozen_samples = frozen_samples
        self.max_gap_s = max_gap_s
        self.recovery_hysteresis_mv = recovery_hysteresis_mv
        self.temp_hysteresis_c = temp_hysteresis_c
        self.current_sign_calibrated = current_sign_calibrated
        self.discharge_current_negative = discharge_current_negative
        self.capacity_only = capacity_only
        self.validate()

    def validate(self):
        if self.capacity_only:
            raise ConfigError("capacity-only guard forbidden: fake_soc may "
                              "mask real charge; voltage must trigger")
        if self.shutdown_mv <= FACTORY_SHUTDOWN_MV:
            raise ConfigError("shutdown_mv must keep margin above factory "
                              "3350 mV anchor, not copy it")
        if not self.shutdown_mv < self.warn_mv:
            raise ConfigError("warn_mv must exceed shutdown_mv")
        if not self.temp_warn_c < self.temp_shutdown_c:
            raise ConfigError("temp warn must be below temp shutdown")
        if self.temp_shutdown_c >= JEITA_STOP_C:
            raise ConfigError("guard must act before factory JEITA stop "
                              "(55 C); 125 C charger_therm is PMIC-side, "
                              "never a battery threshold")
        if self.debounce_samples < 1 or self.invalid_grace_samples < 1:
            raise ConfigError("debounce/grace must be >= 1 sample")
        if self.frozen_samples < 2:
            raise ConfigError("frozen detection needs >= 2 samples")
        if self.max_gap_s <= 0:
            raise ConfigError("max_gap_s must be positive")


class BatteryGuard:
    """State machine: OK / WARN / SHUTDOWN (latched) / FAIL_CLOSED.

    Decision order per sample:
      1. latched SHUTDOWN stays until explicit healthy reset
      2. invalid telemetry -> FAIL_CLOSED (treated as low battery:
         alert + prohibit unattended; shutdown after grace samples)
      3. temperature >= shutdown -> SHUTDOWN + prompt_unplug
         (charging does not cancel; shutdown does not stop charging,
         only physical unplug does)
      4. voltage <= factory anchor -> immediate SHUTDOWN (no debounce:
         already at factory shutdown point)
      5. voltage <= shutdown_mv for debounce_samples consecutive,
         while not charging -> SHUTDOWN; while charging -> WARN
         (attended recovery allowed, unattended prohibited)
      6. warn band (voltage / capacity auxiliary / temperature) -> WARN
      7. otherwise OK. Capacity alone never shuts down; voltage wins
         over a reassuring capacity (fake_soc).
    """

    def __init__(self, config=None):
        self.cfg = config or GuardConfig()
        self.state = OK
        self.latched = False
        self._low_streak = 0
        self._invalid_streak = 0
        self._last_t = None
        self._frozen_key = None
        self._frozen_streak = 0

    # -- telemetry validation -------------------------------------------
    def _invalid_reason(self, s):
        if s is None:
            return "telemetry_missing"
        for field in ("t", "voltage_mv", "capacity", "temp_c",
                      "current_ma", "status"):
            if s.get(field) is None:
                return f"field_missing:{field}"
        if self._last_t is not None:
            if s["t"] < self._last_t:
                return "timestamp_regressed"
            if s["t"] - self._last_t > self.cfg.max_gap_s:
                return "telemetry_stale_gap"
        lo, hi = VOLTAGE_PLAUSIBLE
        if not lo <= s["voltage_mv"] <= hi:
            return "voltage_out_of_plausible_range"
        if not 0 <= s["capacity"] <= 100:
            return "capacity_out_of_range"
        lo, hi = TEMP_PLAUSIBLE
        if not lo <= s["temp_c"] <= hi:
            return "temp_out_of_plausible_range"
        if s["status"] not in ("Charging", "Discharging", "Full",
                               "Not charging", "Unknown"):
            return "status_unknown_value"
        if s["status"] == "Unknown":
            return "status_unknown"
        if not self.cfg.current_sign_calibrated:
            # G-C2: uncalibrated current sign makes the guard untrustworthy
            return "current_sign_uncalibrated"
        if s["current_ma"] != 0:
            discharging = s["status"] == "Discharging"
            negative = s["current_ma"] < 0
            expect_negative = discharging == self.cfg.discharge_current_negative
            if negative != expect_negative and s["status"] in (
                    "Charging", "Discharging"):
                return "current_sign_inverted"
        # frozen: identical tuple while time advances and discharging.
        # (Charging at Full with identical readings is not proof of freeze.)
        key = (s["voltage_mv"], s["capacity"], s["current_ma"], s["temp_c"])
        if key == self._frozen_key and s["status"] == "Discharging":
            self._frozen_streak += 1
        else:
            self._frozen_key, self._frozen_streak = key, 1
        if self._frozen_streak >= self.cfg.frozen_samples:
            return "telemetry_frozen"
        return None

    # -- main step --------------------------------------------------------
    def step(self, s):
        if self.latched:
            return self._result(SHUTDOWN, "latched", {"log"})
        reason = self._invalid_reason(s)
        if s is not None and s.get("t") is not None:
            if self._last_t is None or s["t"] >= self._last_t:
                self._last_t = s["t"]
        if reason is not None:
            self._invalid_streak += 1
            self._low_streak = 0
            if self._invalid_streak >= self.cfg.invalid_grace_samples:
                self.latched = True
                return self._result(FAIL_CLOSED, reason,
                                    {"log", "alert", "prohibit_unattended",
                                     "orderly_shutdown"})
            return self._result(FAIL_CLOSED, reason,
                                {"log", "alert", "prohibit_unattended"})
        self._invalid_streak = 0
        charging = s["status"] in ("Charging", "Full") or s.get("vbus_online")

        if s["temp_c"] >= self.cfg.temp_shutdown_c:
            self.latched = True
            return self._result(SHUTDOWN, "temp_shutdown",
                                {"log", "alert", "prompt_unplug",
                                 "orderly_shutdown"})
        if s["voltage_mv"] <= FACTORY_SHUTDOWN_MV:
            self.latched = True
            return self._result(SHUTDOWN, "voltage_at_factory_anchor",
                                {"log", "alert", "orderly_shutdown"})
        if s["voltage_mv"] <= self.cfg.shutdown_mv:
            if charging:
                self._low_streak = 0
                return self._result(WARN, "voltage_low_but_charging",
                                    {"log", "alert", "prohibit_unattended"})
            self._low_streak += 1
            if self._low_streak >= self.cfg.debounce_samples:
                self.latched = True
                return self._result(SHUTDOWN, "voltage_shutdown_debounced",
                                    {"log", "alert", "orderly_shutdown"})
            return self._result(WARN, "voltage_shutdown_pending_debounce",
                                {"log", "alert"})
        self._low_streak = 0

        warns = []
        if s["voltage_mv"] <= self.cfg.warn_mv:
            warns.append("voltage_warn")
        if s["capacity"] <= self.cfg.warn_capacity:
            warns.append("capacity_warn_auxiliary")
        if s["temp_c"] >= self.cfg.temp_warn_c:
            warns.append("temp_warn")
        if warns:
            actions = {"log", "alert"}
            if "temp_warn" in warns:
                actions.add("prompt_unplug")
            return self._result(WARN, "+".join(warns), actions)
        return self._result(OK, "healthy", {"log"})

    def reset(self, s):
        """Explicit reset only, and only on healthy telemetry with
        hysteresis above warn band; never auto-recovers from latch."""
        if not self.latched:
            return False
        probe = BatteryGuard(self.cfg)
        if probe._invalid_reason(s) is not None:
            return False
        if s["voltage_mv"] < self.cfg.warn_mv + self.cfg.recovery_hysteresis_mv:
            return False
        if s["temp_c"] > self.cfg.temp_warn_c - self.cfg.temp_hysteresis_c:
            return False
        self.__init__(self.cfg)
        return True

    def _result(self, state, reason, actions):
        assert actions <= ALLOWED_ACTIONS, actions
        self.state = state
        return {"state": state, "reason": reason, "actions": sorted(actions)}


def sample(t=0.0, voltage_mv=3900, capacity=60, temp_c=30.0,
           current_ma=-500, status="Discharging", vbus_online=False):
    return dict(t=t, voltage_mv=voltage_mv, capacity=capacity, temp_c=temp_c,
                current_ma=current_ma, status=status, vbus_online=vbus_online)


def run_tests():
    cases = []

    def rec(name, ok, detail=""):
        cases.append({"case": name, "ok": bool(ok), "detail": detail})

    def seq(samples, cfg=None):
        g = BatteryGuard(cfg)
        return g, [g.step(s) for s in samples]

    # --- config validation (fail-closed configuration) ---
    for name, kw in [
            ("config_reject_shutdown_copies_factory_3350", dict(shutdown_mv=3350)),
            ("config_reject_shutdown_below_factory", dict(shutdown_mv=3300)),
            ("config_reject_yupei_3300_copy", dict(shutdown_mv=3300, warn_mv=3400)),
            ("config_reject_warn_below_shutdown", dict(warn_mv=3400)),
            ("config_reject_capacity_only", dict(capacity_only=True)),
            ("config_reject_temp_shutdown_at_jeita_stop", dict(temp_shutdown_c=55.0)),
            ("config_reject_charger_therm_125_misuse",
             dict(temp_warn_c=100.0, temp_shutdown_c=CHARGER_THERM_TRIP_C)),
            ("config_reject_temp_warn_inverted",
             dict(temp_warn_c=50.0, temp_shutdown_c=45.0)),
            ("config_reject_zero_debounce", dict(debounce_samples=0))]:
        try:
            GuardConfig(**kw)
            rec(name, False, "config accepted, must reject")
        except ConfigError as e:
            rec(name, True, str(e))
    rec("config_default_accepted", GuardConfig().shutdown_mv > FACTORY_SHUTDOWN_MV,
        "placeholder margin above anchor; G-C3 calibration still required")

    # --- healthy / warn bands ---
    _, r = seq([sample()])
    rec("healthy_ok", r[0]["state"] == OK, str(r[0]))
    _, r = seq([sample(voltage_mv=3550, capacity=20)])
    rec("voltage_warn_band", r[0]["state"] == WARN
        and "voltage_warn" in r[0]["reason"], str(r[0]))
    _, r = seq([sample(capacity=10)])
    rec("capacity_low_warn_only_never_shutdown", r[0]["state"] == WARN
        and "orderly_shutdown" not in r[0]["actions"], str(r[0]))
    _, r = seq([sample(temp_c=46.0)])
    rec("temp_warn_prompts_unplug", r[0]["state"] == WARN
        and "prompt_unplug" in r[0]["actions"], str(r[0]))

    # --- voltage shutdown: debounce, anchor, fake_soc, charging ---
    _, r = seq([sample(t=i * 5.0, voltage_mv=3440 - i, capacity=8)
                for i in range(3)])
    rec("voltage_shutdown_after_debounce",
        [x["state"] for x in r] == [WARN, WARN, SHUTDOWN], str(r))
    _, r = seq([sample(t=0.0, voltage_mv=3440, capacity=8),
                sample(t=5.0, voltage_mv=3700, capacity=9),
                sample(t=10.0, voltage_mv=3440, capacity=8),
                sample(t=15.0, voltage_mv=3439, capacity=8)])
    rec("debounce_streak_resets_on_recovery",
        all(x["state"] != SHUTDOWN for x in r), str(r))
    _, r = seq([sample(voltage_mv=3350, capacity=5)])
    rec("voltage_at_factory_anchor_immediate_shutdown",
        r[0]["state"] == SHUTDOWN
        and r[0]["reason"] == "voltage_at_factory_anchor", str(r[0]))
    _, r = seq([sample(voltage_mv=3200, capacity=80)])  # fake_soc reassuring
    rec("fake_soc_capacity_cannot_mask_low_voltage",
        r[0]["state"] == SHUTDOWN, str(r[0]))
    _, r = seq([sample(t=i * 5.0, voltage_mv=3440, capacity=8,
                       current_ma=1000, status="Charging", vbus_online=True)
                for i in range(5)])
    rec("low_voltage_while_charging_warns_not_shutdown",
        all(x["state"] == WARN for x in r)
        and all("prohibit_unattended" in x["actions"] for x in r), str(r))
    _, r = seq([sample(voltage_mv=3340, capacity=5, current_ma=1000,
                       status="Charging", vbus_online=True)])
    rec("anchor_voltage_shutdown_even_while_charging",
        r[0]["state"] == SHUTDOWN, str(r[0]))

    # --- temperature shutdown: charging does not cancel ---
    _, r = seq([sample(temp_c=50.0, current_ma=1000, status="Charging",
                       vbus_online=True)])
    rec("temp_shutdown_while_charging_prompts_unplug",
        r[0]["state"] == SHUTDOWN and "prompt_unplug" in r[0]["actions"]
        and "orderly_shutdown" in r[0]["actions"], str(r[0]))
    _, r = seq([sample(temp_c=49.9)])
    rec("temp_just_below_shutdown_warns_only", r[0]["state"] == WARN, str(r[0]))

    # --- fail-closed: missing / invalid telemetry ---
    _, r = seq([None, None, None])
    rec("telemetry_missing_fail_closed_then_shutdown",
        [x["state"] for x in r] == [FAIL_CLOSED] * 3
        and "orderly_shutdown" in r[-1]["actions"]
        and "prohibit_unattended" in r[0]["actions"], str(r))
    for name, s in [
            ("field_missing_voltage", {**sample(), "voltage_mv": None}),
            ("voltage_implausible_high", sample(voltage_mv=9000)),
            ("voltage_implausible_zero", sample(voltage_mv=0)),
            ("capacity_out_of_range", sample(capacity=101)),
            ("temp_implausible", sample(temp_c=200.0)),
            ("status_unknown", sample(status="Unknown")),
            ("status_garbage", sample(status="Exploding"))]:
        _, r = seq([s])
        rec(f"invalid_{name}_fail_closed", r[0]["state"] == FAIL_CLOSED, str(r[0]))
    _, r = seq([sample(t=0.0), sample(t=100.0)])
    rec("stale_gap_fail_closed", r[1]["state"] == FAIL_CLOSED
        and r[1]["reason"] == "telemetry_stale_gap", str(r))
    _, r = seq([sample(t=10.0), sample(t=5.0)])
    rec("timestamp_regression_fail_closed", r[1]["state"] == FAIL_CLOSED, str(r))
    _, r = seq([None, sample(t=0.0), None, sample(t=5.0)])
    rec("invalid_streak_resets_on_valid_sample",
        all("orderly_shutdown" not in x["actions"] for x in r), str(r))

    # --- sign inversion / uncalibrated (G-C2) ---
    _, r = seq([sample(current_ma=500, status="Discharging")])
    rec("sign_inverted_discharging_fail_closed",
        r[0]["state"] == FAIL_CLOSED
        and r[0]["reason"] == "current_sign_inverted", str(r[0]))
    _, r = seq([sample(current_ma=-1000, status="Charging", vbus_online=True)])
    rec("sign_inverted_charging_fail_closed", r[0]["state"] == FAIL_CLOSED, str(r[0]))
    _, r = seq([sample()], cfg=GuardConfig(current_sign_calibrated=False))
    rec("uncalibrated_sign_fail_closed", r[0]["state"] == FAIL_CLOSED
        and r[0]["reason"] == "current_sign_uncalibrated", str(r[0]))
    _, r = seq([sample(current_ma=500, status="Discharging")],
               cfg=GuardConfig(discharge_current_negative=False))
    rec("opposite_calibrated_convention_accepted", r[0]["state"] == OK, str(r[0]))
    _, r = seq([sample(current_ma=0, status="Not charging")])
    rec("zero_current_not_sign_fault", r[0]["state"] == OK, str(r[0]))

    # --- frozen telemetry ---
    _, r = seq([sample(t=i * 5.0) for i in range(5)])
    rec("frozen_discharging_fail_closed_at_threshold",
        r[-1]["state"] == FAIL_CLOSED
        and r[-1]["reason"] == "telemetry_frozen"
        and all(x["state"] == OK for x in r[:-1]), str(r))
    _, r = seq([sample(t=i * 5.0, voltage_mv=3900 - i) for i in range(6)])
    rec("varying_telemetry_not_frozen", all(x["state"] == OK for x in r), str(r))
    _, r = seq([sample(t=i * 5.0, voltage_mv=4400, capacity=100, current_ma=0,
                       status="Full", vbus_online=True) for i in range(6)])
    rec("full_charging_identical_not_frozen",
        all(x["state"] == OK for x in r), str(r))

    # --- latch / reset hysteresis ---
    g, r = seq([sample(temp_c=52.0), sample(t=5.0)])
    rec("shutdown_latched_despite_healthy_sample",
        r[1]["state"] == SHUTDOWN and r[1]["reason"] == "latched", str(r))
    rec("reset_rejected_without_hysteresis",
        not g.reset(sample(t=10.0, voltage_mv=3650, temp_c=30.0)), "")
    rec("reset_rejected_hot", not g.reset(
        sample(t=10.0, voltage_mv=4000, temp_c=44.0)), "")
    rec("reset_rejected_invalid_telemetry", not g.reset(None), "")
    rec("reset_accepted_healthy_with_hysteresis",
        g.reset(sample(t=10.0, voltage_mv=4000, temp_c=30.0))
        and g.step(sample(t=15.0))["state"] == OK, "")

    # --- action vocabulary: guard never writes hardware ---
    _, r = seq([sample(temp_c=60.0), sample(voltage_mv=3000), None])
    rec("actions_within_whitelist_only",
        all(set(x["actions"]) <= ALLOWED_ACTIONS for x in r), str(r))

    ok = all(c["ok"] for c in cases)
    return ok, cases


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="battery-guard synthetic state-machine tests (UNVERIFIED)")
    ap.add_argument("--json", action="store_true")
    ap.parse_args(argv)
    ok, cases = run_tests()
    print(json.dumps({
        "self_test": "PASS" if ok else "FAIL", "synthetic_only": True,
        "evidence_grade": "host-side synthetic logic test; NOT onyx hardware evidence",
        "note": "Reference model of POWER_SUSPEND_2026-12-24.md section 4; "
                "thresholds are policy placeholders pending G-C2/G-C3 calibration.",
        "passed": sum(1 for c in cases if c["ok"]), "total": len(cases),
        "cases": cases}, indent=2, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
