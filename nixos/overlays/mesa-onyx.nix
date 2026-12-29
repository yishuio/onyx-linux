# UNVERIFIED — Mesa Adreno 825 backport overlay (2026-12-25).
# M0 route A decided 2026-12-26 (DECISION_LOG); wired only via
# modules/mesa-onyx-graphics.nix into the onyx-graphics host, never
# into onyx-minimal. See
# docs/hardware/MESA825_OVERLAY_DRAFT_2026-12-25.md and
# patches-draft/mesa-825-backport.md.
#
# Differential is exactly one patch against pin Mesa 26.3.3
# (src/freedreno/common/freedreno_devices.py, +28 lines); no
# mesonFlags or dependency changes (pin defaults already include
# freedreno-kmds=msm,kgsl,virtio,wsl, Zink and GBM).
final: prev: {
  mesa-onyx = prev.mesa.overrideAttrs (old: {
    patches = (old.patches or [ ]) ++ [ ./patches/mesa-825-backport.patch ];
  });
}
