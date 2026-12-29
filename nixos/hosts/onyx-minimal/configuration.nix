# UNVERIFIED / NOT BUILT / NOT FLASHABLE — design draft, revised 2026-12-24 (workflow 4).
# Minimal console system: systemd + SSH + USB gadget network. No desktop.
# Read-only evaluation at the pin done (ME/MM, 2026-12-24, portable
# Nix); evaluation proves option/module merging only, not build/boot.
{ lib, pkgs, ... }:
let
  authorizedKeys = import ./authorized-keys.nix;
in
{
  imports = [
    ../../modules/onyx-hardware.nix
    ../../modules/usb-gadget.nix
  ];

  # --- Login-deadlock fix, fail-closed (P1-1; INITRAMFS_USB_DESIGN §3) ---
  # Empty keys + password auth off + locked root was zero login paths.
  # Now: empty/malformed keys fail evaluation, and sudo is closed by the
  # key-only model below instead of a password the user does not have.
  assertions = [
    {
      assertion = authorizedKeys != [ ];
      message = "onyx-minimal: authorized-keys.nix is empty; refusing to build an image with no login path (fail-closed, P1-1). Inject a real SSH public key first.";
    }
    {
      assertion = lib.all (k: lib.hasPrefix "ssh-" k || lib.hasPrefix "sk-" k) authorizedKeys;
      message = "onyx-minimal: every authorized key must be an OpenSSH public key line (ssh-*/sk-*); placeholder keys are forbidden.";
    }
  ];

  networking.hostName = "onyx-minimal";
  # No NetworkManager / Wi-Fi in the minimal system by design.
  networking.useNetworkd = true;
  networking.useDHCP = false;
  # Explicitly off (FLAKE_RECHECK P2-3): sample kernel has NF_TABLES
  # off (fragment blacklist), so a nixpkgs-default nftables firewall
  # would silently degrade/error. Gadget-link-only minimal system;
  # MUST revisit before any Wi-Fi/network-exposed variant. Same
  # blacklist (USER_NS/PID_NS/VT off) may degrade systemd service
  # sandboxing (PrivateUsers= etc.) — check rendered units at first
  # evaluation; sample SECCOMP/IPV6/NET_NS/UTS_NS/TIME_NS/AUDIT=y is
  # sample-caliber only until candidate config is proven.
  # Option name memory-unverified (no nix on authoring host).
  networking.firewall.enable = false;

  services.openssh = {
    enable = true;
    settings = {
      PasswordAuthentication = false;
      KbdInteractiveAuthentication = false;
      PermitRootLogin = "no";
    };
    # TODO: once the gadget address is proven on hardware, consider
    # binding sshd to 172.16.42.1 only (INITRAMFS_USB_DESIGN §3.4);
    # binding before the interface exists can stop sshd starting, so
    # this stays listen-all in the draft. Re-review before Wi-Fi.
  };

  users.mutableUsers = false; # key-only model; no on-device passwd state
  users.users.onyx = {
    isNormalUser = true;
    extraGroups = [ "wheel" ];
    hashedPassword = "!"; # locked password; SSH key is the only login
    openssh.authorizedKeys.keys = authorizedKeys;
  };
  users.users.root.hashedPassword = "!"; # locked; sudo via wheel only
  # Key-only sudo (INITRAMFS_USB_DESIGN §3.3 option 1): login is already
  # gated by the private key + physical USB link; requiring a sudo
  # password for a passwordless user was the second half of the deadlock.
  # Revisit (option 2: injected password hash) for any multi-user or
  # network-exposed variant.
  security.sudo.wheelNeedsPassword = false;

  # Persistent journal: post-mortem logs are the main diagnostic channel
  # (no serial console, display unproven). Depends on a persistent
  # rootfs, which is still a placeholder below (P1-4).
  # New option name at the pin (ME/MM): services.journald.storage was
  # renamed to settings.Journal.Storage; old name only mapped with a
  # rename warning.
  services.journald.settings.Journal.Storage = "persistent";

  # P2-7 basics so logs are interpretable; NTP over the gadget link is
  # best-effort (host may not route), timestamps stay suspect (A11).
  time.timeZone = "Asia/Shanghai";
  i18n.defaultLocale = "en_US.UTF-8";
  services.timesyncd.enable = true;

  # Stage-2 diagnostics only; must never be dragged into the stage-1
  # initramfs (96 MiB boot-image budget, P2-8).
  environment.systemPackages = with pkgs; [ vim tmux htop iproute2 usbutils ];

  # TODO: rootfs device depends on storage-layout decision (design §5,
  # RECOVERY_STATUS.md). Placeholder only — this partition does not
  # exist; do not build an image from this (P1-4).
  fileSystems."/" = {
    device = "/dev/disk/by-partlabel/linux"; # TODO: confirm label/layout/UUID
    fsType = "ext4";
  };

  # Both bootloaders off is intentional, not an omission. Path is now
  # chosen (UEFI + ESP + systemd-boot/UKI; unsigned stub 257.13 in
  # hand, synthetic UKI acceptance only) but implementation gates are
  # unmet: no ESP/rootfs partitions (PL-01..09), stage1 not wired into
  # this flake, public-key single-source injection not done, probe
  # NO-GO. Enabling either loader now would fake a bootable image.
  # Debian stub 257.13 vs pinned-nixpkgs systemd version: dual-track,
  # switch conditions to be recorded before wiring UKI output.
  boot.loader.grub.enable = false;
  boot.loader.systemd-boot.enable = false;

  warnings = [
    "onyx-minimal UNVERIFIED: rootfs device is a placeholder and no bootloader is enabled; this configuration cannot boot on onyx (P1-4)."
  ];

  # stateVersion records the release of FIRST INSTALL and must not be
  # bumped when the nixpkgs pin moves (fixes P1-6 comment). TODO: set
  # to the actual first-install release at first real deployment and
  # verify it is not newer than the pinned nixpkgs (P0-C2).
  system.stateVersion = "25.11";
}
