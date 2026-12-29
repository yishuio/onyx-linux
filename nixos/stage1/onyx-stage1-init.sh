#!/bin/sh
# UNVERIFIED DRAFT — busybox stage-1 init for RAM-only probe form (c),
# 2026-12-24. Design: ../../docs/nixos/INITRAMFS_USB_DESIGN.md §1.5/§1.6/§3.
# NOT BUILT, NOT RUN on any device. Static checks only.
# Invariants: gadget before storage; fail-closed on empty authorized_keys;
# SSH key-only on port 2222 (stage-2 OpenSSH uses 22); emergency shell
# only on explicit cmdline switch or failure path, never on normal path;
# no telnet, no password auth, no private keys in image.
set -u

# LK: never rely on the ash compile-time default PATH (LG §2). Staging
# places busybox applet links in /bin|/usr/bin|/sbin and dropbear in
# /usr/sbin (STAGE1_WIRING §4.1); this explicit PATH covers all four.
PATH=/bin:/usr/bin:/sbin:/usr/sbin
export PATH

STATE=/run/onyx-stage1
mkdir -p "$STATE"
log() { echo "onyx-stage1: $*" > /dev/kmsg 2>/dev/null || echo "onyx-stage1: $*" >&2; }

# === KX pstore evidence functions (extractable for synthetic test) ===
# KI-4..KI-7 host-side draft. These functions only READ kernel/DT/sysfs
# state and copy pstore residue; they never delete pstore originals,
# never write EFI variables, and never choose the pstore option for
# the user. Production call sites pass fixed /proc, /sys, /dev paths;
# parameters exist so the synthetic test can use fake trees. Kernel
# cmdline unknown params become init environment, so no environment
# override is honoured here.
_kx_read_first() { # file -> first line or MISSING
  if [ -f "$1" ]; then
    IFS= read -r _kx_line < "$1" 2>/dev/null || _kx_line=""
    echo "${_kx_line:-EMPTY}"
  else
    echo "MISSING"
  fi
}
_kx_hex() { # file -> lowercase hex, or MISSING/EMPTY/UNAVAILABLE
  # LK (LG §3): a missing/failing od must read UNAVAILABLE, never an
  # empty string indistinguishable from an empty property. EMPTY is
  # reserved for a present zero-length file read successfully.
  if [ ! -f "$1" ]; then
    echo "MISSING"
    return 0
  fi
  if ! command -v od >/dev/null 2>&1 || ! command -v tr >/dev/null 2>&1; then
    echo "UNAVAILABLE"
    return 0
  fi
  _kx_hex_value=$(od -An -tx1 "$1" 2>/dev/null | tr -d ' \n')
  if [ -n "$_kx_hex_value" ]; then
    echo "$_kx_hex_value"
  elif [ -s "$1" ]; then
    echo "UNAVAILABLE"
  else
    echo "EMPTY"
  fi
}
pmsg_mark() { # pmsg_dev state_dir proc_root code; rc1 on failure, caller must not block
  _kx_uptime=$(_kx_read_first "$3/uptime")
  _kx_uptime=${_kx_uptime%% *}
  if [ -e "$1" ] && printf 'onyx-stage1 marker=%s uptime=%s\n' "$4" "$_kx_uptime" >> "$1" 2>/dev/null; then
    echo "ok marker=$4 uptime=$_kx_uptime" >> "$2/pmsg-marks.log" 2>/dev/null || true
    return 0
  fi
  echo "FAIL marker=$4 uptime=$_kx_uptime dev=$1" >> "$2/pmsg-failures.log" 2>/dev/null || true
  return 1
}
harvest_pstore() { # src_dir dst_dir manifest_tsv; copies, never deletes originals
  mkdir -p "$2" 2>/dev/null || return 1
  printf 'name\tsize\tsha256\tcopy_ok\n' > "$3" || return 1
  _kx_files=0; _kx_fail=0
  for _kx_f in "$1"/*; do
    [ -f "$_kx_f" ] || continue
    _kx_name=${_kx_f##*/}
    _kx_size=$(wc -c < "$_kx_f" 2>/dev/null | tr -d ' ')
    if command -v sha256sum >/dev/null 2>&1; then
      _kx_sha=$(sha256sum "$_kx_f" 2>/dev/null | cut -d' ' -f1)
      [ -n "$_kx_sha" ] || _kx_sha=UNAVAILABLE
    else
      _kx_sha=UNAVAILABLE
    fi
    if cp "$_kx_f" "$2/$_kx_name" 2>/dev/null && \
       [ "$(wc -c < "$2/$_kx_name" 2>/dev/null | tr -d ' ')" = "$_kx_size" ]; then
      _kx_ok=yes
    else
      _kx_ok=no; _kx_fail=$((_kx_fail + 1))
    fi
    printf '%s\t%s\t%s\t%s\n' "$_kx_name" "${_kx_size:-UNKNOWN}" "$_kx_sha" "$_kx_ok" >> "$3"
    _kx_files=$((_kx_files + 1))
  done
  echo "files=$_kx_files copy_fail=$_kx_fail"
  [ "$_kx_fail" = 0 ]
}
collect_pstore_evidence() { # proc_root sys_root state_dir dmesg_file_or_-
  _kx_out="$3/pstore-evidence.txt"
  _kx_dt="$1/device-tree/reserved-memory/ramoops_region"
  _kx_ram_params="$2/module/ramoops/parameters"
  {
    echo "evidence_format=onyx-pstore-evidence-v1"
    echo "cmdline=$(_kx_read_first "$1/cmdline")"
    # Exact-token counts only (KI-2 form); presence here is evidence,
    # not a choice made by this script.
    _kx_dis=0; _kx_dis_conflict=0; _kx_be=0; _kx_be_conflict=0
    set -f
    for _kx_tok in $(cat "$1/cmdline" 2>/dev/null); do
      [ "$_kx_tok" = "--" ] && break
      case "$_kx_tok" in
        efi_pstore.pstore_disable=1) _kx_dis=$((_kx_dis + 1)) ;;
        efi_pstore.pstore_disable|efi_pstore.pstore_disable=*) _kx_dis_conflict=$((_kx_dis_conflict + 1)) ;;
        pstore.backend=ramoops) _kx_be=$((_kx_be + 1)) ;;
        pstore.backend|pstore.backend=*) _kx_be_conflict=$((_kx_be_conflict + 1)) ;;
      esac
    done
    set +f
    echo "cmdline_efi_pstore_disable_exact_count=$_kx_dis conflict_count=$_kx_dis_conflict"
    echo "cmdline_pstore_backend_ramoops_exact_count=$_kx_be conflict_count=$_kx_be_conflict"
    if [ -d "$_kx_dt" ]; then echo "dt_ramoops_region=present"; else echo "dt_ramoops_region=MISSING"; fi
    echo "dt_reg_hex=$(_kx_hex "$_kx_dt/reg")"
    echo "dt_console_size_hex=$(_kx_hex "$_kx_dt/console-size")"
    echo "dt_pmsg_size_hex=$(_kx_hex "$_kx_dt/pmsg-size")"
    for _kx_prop in record-size ftrace-size ecc-size no-map compatible; do
      if [ -e "$_kx_dt/$_kx_prop" ]; then
        echo "dt_prop_$_kx_prop=present hex=$(_kx_hex "$_kx_dt/$_kx_prop")"
      else
        echo "dt_prop_$_kx_prop=absent"
      fi
    done
    echo "dt_reserved_memory_entries=$(ls "$1/device-tree/reserved-memory" 2>/dev/null | tr '\n' ',' )"
    for _kx_p in mem_address mem_size console_size pmsg_size record_size; do
      echo "ramoops_param_$_kx_p=$(_kx_read_first "$_kx_ram_params/$_kx_p")"
    done
    echo "pstore_backend_param=$(_kx_read_first "$2/module/pstore/parameters/backend")"
    echo "pstore_backend_param_not_proof=1"
    echo "efi_pstore_disable_param=$(_kx_read_first "$2/module/efi_pstore/parameters/pstore_disable")"
    if [ "$4" = "-" ]; then
      _kx_dmesg=$(dmesg 2>/dev/null | grep -E 'Registered .* as persistent store backend|ramoops:|efi_pstore' | head -n 20)
    else
      _kx_dmesg=$(grep -E 'Registered .* as persistent store backend|ramoops:|efi_pstore' "$4" 2>/dev/null | head -n 20)
    fi
    echo "dmesg_pstore_lines_begin"
    [ -n "$_kx_dmesg" ] && echo "$_kx_dmesg"
    echo "dmesg_pstore_lines_end"
    _kx_mem_size=$(_kx_read_first "$_kx_ram_params/mem_size")
    case "$_kx_dmesg" in
      *"Registered efi_pstore as persistent store backend"*|*"Registered efi as persistent store backend"*)
        _kx_verdict=EFI_BACKEND_REGISTERED_ALERT ;;
      *"Registered ramoops as persistent store backend"*)
        if [ -d "$_kx_dt" ] && [ "$_kx_mem_size" != "MISSING" ] && [ "$_kx_mem_size" != "0" ] && [ "$_kx_mem_size" != "EMPTY" ]; then
          _kx_verdict=RAMOOPS_REGISTERED_EVIDENCED
        else
          _kx_verdict=UNKNOWN_RAMOOPS_LINE_BUT_DT_OR_PARAMS_MISSING
        fi ;;
      *"Registered "*" as persistent store backend"*)
        _kx_verdict=OTHER_BACKEND_REGISTERED_ALERT ;;
      *)
        _kx_verdict=UNKNOWN_NO_REGISTRATION_LINE ;;
    esac
    echo "backend_evidence=$_kx_verdict"
    echo "note=no dmesg-ramoops record file is layout-expected (console+pmsg only); absence alone is not failure"
  } > "$_kx_out" 2>/dev/null
  grep '^backend_evidence=' "$_kx_out" 2>/dev/null || echo "backend_evidence=UNKNOWN_EVIDENCE_WRITE_FAILED"
}
# === end KX pstore evidence functions ===

mark() {
  echo "$1" > "$STATE/stage"; log "marker $1"
  # KI-6: pmsg stage mark; failure is recorded, never blocks stage-1.
  pmsg_mark /dev/pmsg0 "$STATE" /proc "$1" || log "pmsg mark failed: $1 (recorded in pmsg-failures.log, non-blocking)"
}

# T0: cmdline switches (default off).
EMERGENCY=0
RAM_ONLY=1
for tok in $(cat /proc/cmdline 2>/dev/null); do
  case "$tok" in
    onyx.stage1.emergency=1) EMERGENCY=1 ;;
    onyx.stage1.ram_only=0) RAM_ONLY=0 ;;
  esac
done

# T1: pseudo-filesystems.
mount -t proc proc /proc 2>/dev/null || true
mount -t sysfs sysfs /sys 2>/dev/null || true
mount -t devtmpfs devtmpfs /dev 2>/dev/null || true
mkdir -p /dev/pts /run
mount -t devpts devpts /dev/pts 2>/dev/null || true
mount -t tmpfs tmpfs /run 2>/dev/null || true
mkdir -p "$STATE"

# T2: harvest pstore residue before anything can overwrite it.
# KI-7: copy to tmpfs with per-file size/SHA256 manifest; originals in
# /sys/fs/pstore are never deleted by stage-1. KI-4/KI-5: collect DT
# node, ramoops parameters and backend registration evidence alongside.
mkdir -p "$STATE/pstore"
if mount -t pstore pstore /sys/fs/pstore 2>/dev/null; then
  echo "mount=ok" > "$STATE/pstore-harvest.txt"
else
  echo "mount=failed" > "$STATE/pstore-harvest.txt"
  log "pstore mount failed; evidence collection continues, verdict stays UNKNOWN"
fi
harvest_pstore /sys/fs/pstore "$STATE/pstore" "$STATE/pstore-manifest.tsv" \
  >> "$STATE/pstore-harvest.txt" 2>/dev/null \
  || log "pstore harvest copy failure recorded in pstore-manifest.tsv"
collect_pstore_evidence /proc /sys "$STATE" - >> "$STATE/pstore-harvest.txt" 2>/dev/null || true
log "pstore evidence: $(cat "$STATE/pstore-harvest.txt" 2>/dev/null | tr '\n' ' ')"
mark S1

# Fail-closed login gate (P1-1): refuse to proceed without a real key.
# Build-time assertion is primary; this is defence in depth.
if [ ! -s /etc/onyx/authorized_keys ] || ! grep -qE '^(ssh-|sk-)' /etc/onyx/authorized_keys; then
  log "FATAL: authorized_keys empty/malformed; refusing login-less image"
  mark S1-NOKEY
  # No channel can be trusted open without a key path; park for watchdog
  # / manual intervention instead of opening an unauthenticated shell.
  while true; do sleep 3600; done
fi

# T3/T4: module closure placeholders. Real list comes from modules.dep
# closure once KMI is proven (H-2); modules.load order is forbidden.
# load_closure platform; load_closure usb   # TODO(H-2)

# Wait for UDC (draft timeout 15 s, design §1.5).
i=0
while [ $i -lt 15 ]; do
  ls /sys/class/udc/* >/dev/null 2>&1 && break
  sleep 1; i=$((i+1))
done
if ! ls /sys/class/udc/* >/dev/null 2>&1; then
  log "UDC timeout (D-USB-1 unknown); no channel, park, no reboot loop"
  mark S1-NOUDC
  while true; do sleep 3600; done
fi

# === LK channel degradation functions (extractable for synthetic test) ===
# LG §3: missing dropbear/ip used to degrade silently (enumeration
# visible, no SSH/address, plain S2). These functions return explicit
# failure so the caller can mark S1-NOSSH / S2-NOIP instead. They never
# park and never open an unauthenticated channel; gadget assembly
# still proceeds for ACM diagnostics.
start_dropbear() { # host_key authorized_keys_dir; rc0 only if started
  command -v dropbearkey >/dev/null 2>&1 || return 1
  command -v dropbear >/dev/null 2>&1 || return 1
  dropbearkey -t ed25519 -f "$1" >/dev/null 2>&1 || return 1
  [ -s "$1" ] || return 1
  dropbear -p 2222 -s -g -r "$1" -D "$2" 2>/dev/null
}
start_ssh_channel() { # host_key authorized_keys_dir; marks S1-NOSSH
  if start_dropbear "$1" "$2"; then
    return 0
  fi
  log "dropbear unavailable/failed to start; SSH channel down, gadget continues for ACM diagnostics"
  mark S1-NOSSH
  return 1
}
configure_ncm_address() { # net_root address_cidr; rc0 only if verified
  # Address presence is verified from `ip addr show` output, not from
  # the add/link exit codes alone: an already-present address (add
  # fails with EEXIST) still counts, a silently unconfigured interface
  # does not. Substring match avoids depending on grep -F.
  command -v ip >/dev/null 2>&1 || return 1
  _lk_seen=0
  _lk_verified=0
  for _lk_ifc_path in "$1"/usb*; do
    [ -e "$_lk_ifc_path" ] || continue
    _lk_seen=1
    _lk_ifc=${_lk_ifc_path##*/}
    ip addr add "$2" dev "$_lk_ifc" 2>/dev/null || true
    ip link set "$_lk_ifc" up 2>/dev/null || true
    _lk_show=$(ip addr show dev "$_lk_ifc" 2>/dev/null) || _lk_show=""
    case "$_lk_show" in
      *"$2"*) _lk_verified=1 ;;
    esac
  done
  [ "$_lk_seen" = 1 ] && [ "$_lk_verified" = 1 ]
}
channel_marker() { # ssh_ok ip_ok -> final S2 marker (degraded forms)
  if [ "$1" = 1 ] && [ "$2" = 1 ]; then
    echo "S2"
  elif [ "$1" = 1 ]; then
    echo "S2-NOIP"
  elif [ "$2" = 1 ]; then
    echo "S2-NOSSH"
  else
    echo "S2-NOSSH-NOIP"
  fi
}
# === end LK channel degradation functions ===

# T6a: listeners first (dropbear key-only, port 2222; host key is
# ephemeral in RAM-only form, fingerprint echoed on ACM for checking).
mkdir -p /etc/dropbear
SSH_OK=1
start_ssh_channel /etc/dropbear/dropbear_ed25519_host_key /etc/onyx \
  || SSH_OK=0

# T5: assemble + bind gadget (enumeration = host ready signal).
if ! /etc/onyx/onyx-usb-gadget.sh; then
  log "gadget assembly failed; single-channel degradation TBD"
  mark S1-GADGET-FAIL
fi

# T6b: NCM static address (host uses 172.16.42.2/24, no DHCP/gateway).
# LK: verify the address is actually configured before marking S2;
# failure marks a degraded S2 form instead of plain S2.
IP_OK=1
if ! configure_ncm_address /sys/class/net 172.16.42.1/24; then
  IP_OK=0
  log "NCM address 172.16.42.1/24 not verified (ip missing, no usb interface, or configure failed); SSH unreachable over NCM"
fi
printf 'ssh_ok=%s\nip_ok=%s\n' "$SSH_OK" "$IP_OK" \
  > "$STATE/channel-status.txt" 2>/dev/null || true
mark "$(channel_marker "$SSH_OK" "$IP_OK")"

emergency_shell() {
  log "entering emergency shell: $1"
  mark S2-EMERGENCY
  echo "ONYX stage1 EMERGENCY (UNVERIFIED probe) — SSH key-only :2222" >&2
  # ACM getty only here / explicit switch, never normal path (§1.6).
  # TODO: ttyGS0 node numbering unverified (U_SERIAL_CONSOLE unknown).
  exec sh
}

[ "$EMERGENCY" = 1 ] && emergency_shell "cmdline switch"

# RAM-only probe form: rootfs is initramfs itself; acceptance is
# gadget + ACM + SSH + UFS read-only enumeration + charge readable.
if [ "$RAM_ONLY" = 1 ]; then
  log "RAM-only form: staying in stage-1, no rootfs mount, no writes"
  # LK: keep any NOSSH/NOIP degradation visible in the parked marker
  # (plain S2-RAMONLY only when both channels verified).
  mark "$(channel_marker "$SSH_OK" "$IP_OK")-RAMONLY"
  while true; do sleep 3600; done
fi

# T7/T8/T9 persistent form: NOT implemented in draft. Rootfs by UUID,
# read-only fsck first, gadget adopted by stage-2 (never rebuilt).
# Falling through here is a design gap, so degrade visibly.
emergency_shell "persistent rootfs path not implemented in draft (TODO)"
