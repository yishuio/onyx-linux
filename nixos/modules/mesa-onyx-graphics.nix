# Mesa Adreno 825 minimal adaptation (M0 route A, decided 2026-12-26).
# Imported only by the onyx-graphics host; onyx-minimal never references
# this module, so the builder first-trial baseline drvPath is untouched.
# Rollback: remove the import line from the graphics host.
# UNVERIFIED: build success does not prove Turnip enumeration/rendering
# on onyx; that remains a real-device gate. See
# docs/hardware/MESA825_WIRING_PREP_2026-12-26.md.
{ pkgs, ... }:
{
  nixpkgs.overlays = [ (import ../overlays/mesa-onyx.nix) ];
  hardware.graphics.enable = true;
  hardware.graphics.package = pkgs.mesa-onyx;
}
