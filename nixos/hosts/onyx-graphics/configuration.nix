# onyx-graphics: onyx-minimal + Mesa 825 graphics module (M0 route A,
# decided 2026-12-26). Separate host so the onyx-minimal builder
# first-trial baseline stays comparable. UNVERIFIED, not flashable.
{ lib, ... }:
{
  imports = [
    ../onyx-minimal/configuration.nix
    ../../modules/mesa-onyx-graphics.nix
  ];

  networking.hostName = lib.mkForce "onyx-graphics";
}
