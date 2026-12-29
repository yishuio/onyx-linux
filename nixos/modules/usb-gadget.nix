# UNVERIFIED / NOT BUILT / NOT FLASHABLE — design draft, revised 2026-12-24 (workflow 4).
# USB gadget NCM+ACM (INITRAMFS_USB_DESIGN §2, USB_GADGET_CONFIG_AUDIT):
# r15 sample IKCONFIG (offline, U1 device equivalence unproven):
# CONFIG_USB_CONFIGFS_ACM/NCM=y and F_ACM/F_NCM/LIBCOMPOSITE/U_SERIAL/
# U_ETHER all built in; CONFIG_USB_CONFIGFS_RNDIS off. So no gadget .ko
# belongs in the module closure. UDC registration / dwc3_msm peripheral
# forcing / ADSP dependency remain UNKNOWN and probe-gated.
# RNDIS is deliberately absent (sample-off; D-USB-2 decision first).
# This is the stage-2 service; stage-1 must assemble the same gadget
# earlier (rescue channel) and stage-2 must ADOPT, not rebuild, it.
{ pkgs, ... }:
{
  systemd.services.onyx-usb-gadget = {
    description = "onyx USB gadget (NCM+ACM) via configfs — UNVERIFIED";
    wantedBy = [ "multi-user.target" ];
    # TODO: ordering vs dwc3_msm module load / ADSP chain is unknown
    # (D-USB-1). Sample config also has USB_DWC3_QCOM=y built in,
    # coexisting with vendor dwc3_msm, and USB_DWC3_DUAL_ROLE=y; if the
    # candidate kernel lacks USB_DWC3_QCOM that is a config delta for
    # the build line to attribute — do not paper over it here by adding
    # modules. If the UDC is absent the script fails visibly rather
    # than pretending the rescue channel exists.
    path = [ pkgs.coreutils pkgs.util-linux ];
    serviceConfig = {
      Type = "oneshot";
      RemainAfterExit = true;
    };
    script = ''
      set -eu
      G=/sys/kernel/config/usb_gadget/onyx0
      if [ ! -d /sys/kernel/config/usb_gadget ]; then
        mount -t configfs configfs /sys/kernel/config
      fi
      if [ ! -d /sys/kernel/config/usb_gadget ]; then
        echo "onyx-usb-gadget: configfs usb_gadget absent (CONFIG_USB_CONFIGFS?)" >&2
        exit 1
      fi
      # Adopt an already-bound gadget (stage-1 assembled it before
      # switch_root); rebuilding would drop the host link and SSH.
      if [ -e "$G/UDC" ] && [ -n "$(cat "$G/UDC")" ]; then
        echo "onyx-usb-gadget: adopting existing bound gadget"
        exit 0
      fi
      mkdir -p "$G/strings/0x409" "$G/configs/c.1/strings/0x409"
      mkdir -p "$G/functions/ncm.usb0" "$G/functions/acm.usb0"
      # Linux Foundation multifunction composite ID; never impersonate
      # Xiaomi/Google. Own VID/PID required before any distribution.
      echo 0x1d6b > "$G/idVendor"
      echo 0x0104 > "$G/idProduct"
      echo 0x0100 > "$G/bcdDevice"
      echo ONYX-LINUX > "$G/strings/0x409/manufacturer"
      echo "onyx minimal (NCM+ACM) UNVERIFIED" > "$G/strings/0x409/product"
      # TODO: per-install random serial persisted in rootfs state;
      # never IMEI/real serial. Placeholder marks the draft as such.
      echo ONYX-UNVERIFIED-0000 > "$G/strings/0x409/serialnumber"
      echo "NCM+ACM" > "$G/configs/c.1/strings/0x409/configuration"
      # Locally administered unicast MACs, stable across boots.
      # TODO: derive from the persisted serial hash (design §2.4);
      # never reuse WLAN/Bluetooth MACs.
      echo 02:00:00:42:00:01 > "$G/functions/ncm.usb0/dev_addr"
      echo 02:00:00:42:00:02 > "$G/functions/ncm.usb0/host_addr"
      # Interface order is part of the host-facing contract: ACM first,
      # NCM second. Changing it requires bcdDevice bump + host docs.
      ln -sf "$G/functions/acm.usb0" "$G/configs/c.1/acm.usb0"
      ln -sf "$G/functions/ncm.usb0" "$G/configs/c.1/ncm.usb0"
      UDC=$(ls /sys/class/udc 2>/dev/null | head -n 1)
      if [ -z "$UDC" ]; then
        echo "onyx-usb-gadget: no UDC registered (dwc3_msm role/ADSP unknown, D-USB-1)" >&2
        exit 1
      fi
      # Binding is the last step: enumeration is the host-visible
      # ready signal, so getty/sshd must already be listening.
      echo "$UDC" > "$G/UDC"
      echo "onyx-usb-gadget: bound to $UDC"
    '';
  };

  # TODO: ACM getty on ttyGS0. Two separate facts: (1) console=ttyGS0
  # is NOT available — sample U_SERIAL_CONSOLE is off (r15 recheck);
  # do not add it to kernelParams. (2) A getty on the ttyGS0 node does
  # not need U_SERIAL_CONSOLE, but node numbering is unverified.
  # Emergency-shell
  # authentication policy must be decided before enabling any getty
  # (INITRAMFS_USB_DESIGN §1.6); do not enable an unauthenticated
  # shell on the normal boot path.

  systemd.network.networks."10-usb-gadget" = {
    # Name pattern, not a guessed exact name (P2-3); TODO: switch to
    # MAC matching once the netdev/MAC pairing is proven on hardware.
    matchConfig.Name = "usb*";
    address = [ "172.16.42.1/24" ];
    networkConfig = {
      # Address pre-configured without carrier so the link works the
      # moment the host enumerates (P2-5). No gateway/DNS is ever
      # advertised: the gadget link is not the host's uplink.
      # DHCP server stays off in stage-1/2 draft (P2-4); host uses
      # static 172.16.42.2/24. Option rendering unverified (no nix).
      ConfigureWithoutCarrier = true;
      LinkLocalAddressing = "ipv6";
    };
  };
}
