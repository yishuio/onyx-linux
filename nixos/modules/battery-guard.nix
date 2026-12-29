# UNVERIFIED DRAFT / NOT WIRED / NOT FLASHABLE — battery-guard service
# materialization (2026-12-25). Host-side only; not imported by
# hosts/onyx-minimal, enable defaults false. Materializes the contract in
# nixos/power-policy-draft.md section 6 and the state machine proven
# synthetically in scripts/test-battery-guard-synthetic.py (47/47).
# Thresholds are POLICY placeholders pending G-C2/G-C3 calibration
# (docs/hardware/POWER_TELEMETRY_CALIB_RECHECK_2026-12-25.md): enabling
# requires currentSignCalibrated = true explicitly, and dryRun defaults
# true so a first enable logs instead of powering off. The guard never
# writes charger/JEITA/fuel-gauge/fast-charge state.
{ config, lib, pkgs, ... }:
let
  cfg = config.services.onyx-battery-guard;
  configFile = pkgs.writeText "onyx-battery-guard.json" (builtins.toJSON {
    inherit (cfg)
      warnMv shutdownMv warnCapacity tempWarnC tempShutdownC
      debounceSamples invalidGraceSamples frozenSamples maxGapS
      pollSeconds currentSignCalibrated dischargeCurrentNegative dryRun;
  });
  daemon = pkgs.writeText "onyx-battery-guard.py"
    (builtins.readFile ./battery-guard.py);
in
{
  options.services.onyx-battery-guard = {
    enable = lib.mkEnableOption "onyx battery/thermal guard (UNVERIFIED draft)";
    warnMv = lib.mkOption { type = lib.types.int; default = 3600; };
    shutdownMv = lib.mkOption { type = lib.types.int; default = 3450; };
    warnCapacity = lib.mkOption { type = lib.types.int; default = 15; };
    tempWarnC = lib.mkOption { type = lib.types.number; default = 45.0; };
    tempShutdownC = lib.mkOption { type = lib.types.number; default = 50.0; };
    debounceSamples = lib.mkOption { type = lib.types.int; default = 3; };
    invalidGraceSamples = lib.mkOption { type = lib.types.int; default = 3; };
    frozenSamples = lib.mkOption { type = lib.types.int; default = 5; };
    maxGapS = lib.mkOption { type = lib.types.number; default = 30.0; };
    pollSeconds = lib.mkOption { type = lib.types.number; default = 5; };
    # G-C2 gate: no calibrated current sign, no arming. No capacity-only
    # option exists by design (fake_soc may mask real charge).
    currentSignCalibrated = lib.mkOption { type = lib.types.bool; default = false; };
    dischargeCurrentNegative = lib.mkOption { type = lib.types.bool; default = true; };
    dryRun = lib.mkOption { type = lib.types.bool; default = true; };
  };

  config = lib.mkIf cfg.enable {
    assertions = [
      {
        assertion = cfg.currentSignCalibrated;
        message = "onyx-battery-guard: current sign uncalibrated (G-C2); refusing to arm fail-open.";
      }
      {
        assertion = cfg.shutdownMv > 3350;
        message = "onyx-battery-guard: shutdownMv must keep margin above factory 3350 mV anchor, not copy it (G-C3).";
      }
      {
        assertion = cfg.warnMv > cfg.shutdownMv;
        message = "onyx-battery-guard: warnMv must exceed shutdownMv.";
      }
      {
        assertion = cfg.tempWarnC < cfg.tempShutdownC && cfg.tempShutdownC < 55;
        message = "onyx-battery-guard: guard must act before factory JEITA stop 55 C; 125 C charger_therm is PMIC-side, never a battery threshold.";
      }
      {
        assertion = cfg.debounceSamples >= 1 && cfg.invalidGraceSamples >= 1
          && cfg.frozenSamples >= 2 && cfg.pollSeconds > 0;
        message = "onyx-battery-guard: debounce/grace >= 1, frozen >= 2, pollSeconds > 0.";
      }
    ];

    systemd.services.onyx-battery-guard = {
      description = "ONYX battery/thermal guard (voltage-triggered, fail-closed) — UNVERIFIED";
      wantedBy = [ "multi-user.target" ];
      after = [ "systemd-udev-settle.service" ];
      serviceConfig = {
        Type = "simple";
        # Guard crash must not silently disarm (power-policy-draft s6).
        Restart = "on-failure";
        RestartSec = 5;
        StateDirectory = "onyx-battery-guard";
        ExecStart = "${pkgs.python3}/bin/python3 ${daemon} --config ${configFile}";
        # Minimal sandbox only: sample kernel namespace blacklist may
        # degrade stronger systemd sandboxing (see configuration.nix);
        # do not stack unproven restrictions on the safety path.
        NoNewPrivileges = true;
        PrivateTmp = true;
        ProtectSystem = "strict";
        ReadWritePaths = [ "/var/lib/onyx-battery-guard" ];
      };
    };
  };
}
