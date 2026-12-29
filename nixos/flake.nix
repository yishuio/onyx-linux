# UNVERIFIED / NOT BUILT / NOT FLASHABLE — design draft, revised 2026-12-24 (workflow 4).
# Not evaluated: no nix on the authoring host (checked 2026-12-24); static
# text checks only (scripts/run-static-checks.py). Do not claim evaluation.
# See ../docs/nixos/NIXOS_MINIMAL_DESIGN.md and FLAKE_STATIC_CHECK.md.
{
  description = "onyx (Redmi Turbo 4 Pro) NixOS minimal system — UNVERIFIED DRAFT";

  inputs = {
    # Pinned to the nixpkgs HEAD recorded in NIXOS_MINIMAL_DESIGN.md §1
    # (ls-remote check, 2026-12-24). First host with nix must still:
    # generate flake.lock, verify binary-cache hit rate, and re-check
    # stateVersion/option names against this exact rev before building.
    nixpkgs.url = "github:NixOS/nixpkgs/b0447f79471269529c92a48bdf402ffc87ed515c";
    # mobile-nixos intentionally NOT an input (fixes FLAKE_STATIC_CHECK
    # P1-5 dead input): no onyx device definition exists yet, and an
    # unreferenced input still gets fetched/locked. Re-add, pinned and
    # with inputs.nixpkgs.follows, only when a device definition lands.
  };

  # No `system =` argument (P0-C1/P2-2): hostPlatform is declared once,
  # in modules/onyx-hardware.nix.
  outputs = { nixpkgs, ... }: {
    nixosConfigurations.onyx-minimal = nixpkgs.lib.nixosSystem {
      modules = [ ./hosts/onyx-minimal/configuration.nix ];
    };
    # Mesa 825 graphics variant (M0 route A, 2026-12-26); separate host
    # so the onyx-minimal baseline drvPath stays comparable.
    nixosConfigurations.onyx-graphics = nixpkgs.lib.nixosSystem {
      modules = [ ./hosts/onyx-graphics/configuration.nix ];
    };
    # TODO (after candidate-KMI + storage gates): stage1 wiring
    # (initramfs assembly single path), public-key single-source
    # injection, UKI/ESP packaging outputs. Intentionally absent —
    # their absence is what keeps this draft from looking flashable.
    # Extra kernel cmdline single source: modules/onyx-hardware.nix
    # boot.kernelParams (UKI .cmdline must derive from it).
  };
}
