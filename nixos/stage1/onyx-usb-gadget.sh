#!/bin/sh
# UNVERIFIED DRAFT — stage-1 USB gadget assembly (NCM+ACM), 2026-12-24.
# Design: ../../docs/nixos/INITRAMFS_USB_DESIGN.md §2. Host-side static
# checks only (scripts/test-stage1-synthetic.py); never run on onyx,
# never run on the authoring host (it writes configfs). Binding UDC is
# the LAST step; an already-bound gadget is adopted, never rebuilt.
set -eu

# LK: explicit PATH (LG §2); do not rely on the ash compile-time
# default, whether invoked from stage-1 init or standalone.
PATH=/bin:/usr/bin:/sbin:/usr/sbin
export PATH

G=/sys/kernel/config/usb_gadget/onyx0
SERIAL=${ONYX_GADGET_SERIAL:-ONYX-UNVERIFIED-0000}

log() { echo "onyx-usb-gadget: $*" >&2; }

if [ ! -d /sys/kernel/config/usb_gadget ]; then
  mount -t configfs configfs /sys/kernel/config
fi
if [ ! -d /sys/kernel/config/usb_gadget ]; then
  log "configfs usb_gadget absent (CONFIG_USB_CONFIGFS?)"
  exit 1
fi

# Adopt stage-1/stage-2 predecessor gadget; rebuilding drops host link.
if [ -e "$G/UDC" ] && [ -n "$(cat "$G/UDC")" ]; then
  log "adopting existing bound gadget"
  exit 0
fi

mkdir -p "$G/strings/0x409" "$G/configs/c.1/strings/0x409"
mkdir -p "$G/functions/acm.usb0" "$G/functions/ncm.usb0"
# Linux Foundation multifunction composite ID; never impersonate vendor.
echo 0x1d6b > "$G/idVendor"
echo 0x0104 > "$G/idProduct"
echo 0x0100 > "$G/bcdDevice"
echo ONYX-LINUX > "$G/strings/0x409/manufacturer"
echo "onyx stage1 (NCM+ACM) UNVERIFIED" > "$G/strings/0x409/product"
# Per-install/probe serial only; never IMEI or real device serial.
echo "$SERIAL" > "$G/strings/0x409/serialnumber"
echo "NCM+ACM" > "$G/configs/c.1/strings/0x409/configuration"
# Locally administered unicast MACs, stable across boots (design §2.4).
echo 02:00:00:42:00:01 > "$G/functions/ncm.usb0/dev_addr"
echo 02:00:00:42:00:02 > "$G/functions/ncm.usb0/host_addr"
# Host-facing contract: ACM first, NCM second.
ln -sf "$G/functions/acm.usb0" "$G/configs/c.1/acm.usb0"
ln -sf "$G/functions/ncm.usb0" "$G/configs/c.1/ncm.usb0"

UDC=""
for d in /sys/class/udc/*; do
  [ -e "$d" ] || continue
  UDC=${d##*/}
  break
done
if [ -z "$UDC" ]; then
  log "no UDC registered (dwc3_msm role/ADSP unknown, D-USB-1)"
  exit 1
fi
# Bind last: enumeration is the host-visible ready signal, so ACM getty
# and dropbear must already be listening before this script is called
# in the final ordering, or started immediately after (see init draft).
echo "$UDC" > "$G/UDC"
log "bound to $UDC"
