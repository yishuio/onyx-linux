# ONYX pstore KX 实现与独立 diff 说明（2026-12-24）

主机侧草案实现，承接 [PSTORE_EFI_VARS_DECISION_2026-12-24.md](PSTORE_EFI_VARS_DECISION_2026-12-24.md) KI-3..KI-7。未碰设备、未改共享看板、未把双 token 写入任何 flake/cmdline 默认值：扫描器只判定镜像形态，stage1 只采集证据；pstore 三选一仍待用户拍板，探针仍 NO-GO，产物 UNVERIFIED。

## 改动摘要

1. **扫描器 fail-closed（KI-2/KI-3）** `scripts/scan-image-prohibited.py`：删除弱候选 token（`efi_pstore.disable`/`pstore.backend` 裸名/`efi-pstore`/`disable_efivars`）与 WARN 放行；UKI 含 `.cmdline` 时必须同时含整 token `efi_pstore.pstore_disable=1` 与 `pstore.backend=ramoops`，任一缺失、错名、错值（`=0`/`=yes`/`=efi_pstore`）、嵌入前后缀、引号包裹、位于 `--` 之后、或与冲突出现并存，一律 FAIL（无 warn 路径）。重复 exact token 与尾随 NUL 终止符允许；`.cmdline` ASCII 检查同步允许尾随 NUL、仍拒嵌入控制字符。无 `.cmdline` 的 FD/img/EFI 不因此 FAIL（压缩 FD 标记缺失不证模块缺失的既有限制不变）。扫描器 PASS 只覆盖 KI 选项 1 形态；用户若选 2/3，须另行评审扫描器口径，不得弱化本判定放行。
2. **stage1 证据采集（KI-4..KI-7）** `nixos/stage1/onyx-stage1-init.sh`：新增可抽取函数块（生产调用点固定 `/proc`、`/sys`、`/dev/pmsg0`，不接受环境覆盖，防 cmdline 未知参数注入 init 环境改路径）。T2 挂载 pstore 后逐文件复制到 tmpfs 并写 `pstore-manifest.tsv`（名/大小/SHA256/copy_ok；修复旧草案目标目录未建的静默失败），原件永不删除；`pstore-evidence.txt` 回报 cmdline exact-token 计数与冲突数、DT `ramoops_region` 的 `reg/console-size/pmsg-size` 原始 hex 与 `record-size/ftrace-size/ecc-size/no-map/compatible` 有无、reserved-memory 条目、ramoops 参数、EFI disable 参数、dmesg 注册行，并给出 `backend_evidence=` 判读：仅 dmesg ramoops 注册行 + DT 节点 + 非零 `mem_size` 三者齐备记 `RAMOOPS_REGISTERED_EVIDENCED`，EFI/其他后端注册记 `*_ALERT`，其余 `UNKNOWN_*`；`pstore.backend` 参数值明示 `not_proof`。每阶段 `mark` 另写 `/dev/pmsg0`（阶段码+uptime，节点须预先存在，不在 devtmpfs 造普通文件掩盖缺失），失败记 `pmsg-failures.log` 且不阻断主流程。busybox 须含 `sha256sum`/`od` applet，缺失时哈希记 `UNAVAILABLE` 明示。
3. **合成测试**：扫描器自测扩至 27 例（含 15 例 pstore 负例矩阵）；stage1 合成扩至 44 项，抽取 KX 函数块在假 proc/sys/pstore 树实跑（init 本体不执行）：收割清单哈希、原件保留、DT hex、exact 计数、ramoops/EFI/UNKNOWN 三判读、pmsg 成功与失败记录不阻断、空收割。
4. `nixos/stage1/README.md` 同步上述口径与 applet 前提。

## 验证（主机侧，2026-12-24）

- `python3 scripts/scan-image-prohibited.py --self-test` → `27/27`，exit 0。
- `sh -n nixos/stage1/onyx-stage1-init.sh` → exit 0。
- `python3 scripts/test-stage1-synthetic.py` → 44 项 PASS，exit 0（首跑 pmsg 合成 1 FAIL，系测试未预建节点文件；生产逻辑要求节点预先存在，修测试后全过，负例证明测试能失败）。
- 证据等级：静态 + 合成。未构建镜像、未上机、未证明 ramoops 运行时注册/跨复位保留、未证明变量零写；KI-1/KI-8/KI-9/KI-10 与用户拍板仍未关闭。

## 文件哈希（改前 → 改后）

| 文件 | 改前 SHA256 | 改后 SHA256 | 行数（改后） |
|---|---|---|---|
| `scripts/scan-image-prohibited.py` | `386412ad491446d7de93425c1f4b575cc1d5373ac3c5e56f4b60a1dd45715dcd` | `9b1a26883b778d4e49326e3e1995360f57b7f4c6b1c4e51054d72d31c3b1dd55` | 317 |
| `nixos/stage1/onyx-stage1-init.sh` | `64d788830336214184694bcfff04b48b3d959d5241e45cad47fa9d22549cb396` | `26d4dfcbeb38f0a8b5a7ea47f24daf022178e97b93effa920419e1bf2a89de72` | 258 |
| `scripts/test-stage1-synthetic.py` | `087393153b6743f5870745507ac3a5f2c0167b2ff9b88db08dd52c9af5b43eb7` | `12f0aea118f25c00cd956be12524dd63233311b3529c09afef653a004e36b8eb` | 120 |
| `nixos/stage1/README.md` | `19a29b16783d4a321ad07c043256a5cf4b51a47f40a8411fea1bb2e6775b6253` | `007127a61e2bd3853e17fe2ef8f5c3c9d4962ff81a3fdeb24edf75033677279d` | 28 |

## Unified diff

### `scripts/scan-image-prohibited.py`

```diff
--- a/scripts/scan-image-prohibited.py
+++ b/scripts/scan-image-prohibited.py
@@ -16,11 +16,17 @@
 #   FAIL  UKI .dtb/.dtbauto section (DT only via configuration table)
 #   FAIL  UKI/EFI certificate table non-empty (signed stub rejected)
 #   FAIL  UKI .cmdline non-ASCII / dtb= / androidboot.* tokens
+#   FAIL  UKI .cmdline pstore exact tokens (KI-2/KI-3, option-1 form):
+#         must contain BOTH whole whitespace-separated tokens
+#         efi_pstore.pstore_disable=1 and pstore.backend=ramoops,
+#         with no conflicting occurrence of either parameter.
+#         Missing/wrong-name/wrong-value/embedded/after-`--` = FAIL,
+#         never WARN. This scanner verdict therefore only covers the
+#         KI option-1 cmdline form; it does not choose that option for
+#         the user, and options 2/3 must not be passed by weakening it.
 #   FAIL  Android boot img: gzip payload, text_offset != 0
 #   WARN  SecureBoot/MokList strings (presence != enabled; attribute)
 #   WARN  ACPI table protocol strings (dual-publication attribution)
-#   WARN  cmdline lacks efivars-pstore disable candidate token
-#         (param name unverified, RAMOOPS R-2 open; not a FAIL)
 #   WARN  write-intent strings in text-like files (flash/set_active/…)
 import argparse, hashlib, json, struct, sys
 from pathlib import Path
@@ -31,8 +37,14 @@
     b"MokList": "moklist_string",
     b"AcpiTable": "acpi_table_string",
 }
-PSTORE_DISABLE_CANDIDATES = [b"efi_pstore.disable", b"pstore.backend",
-                             b"efi-pstore", b"disable_efivars"]
+# KI option-1 exact tokens (ACK r15: efi-pstore.c module_param_named
+# pstore_disable; fs/pstore/platform.c backend name check). Whole-token
+# equality only: substrings, spelling variants and other values FAIL.
+PSTORE_EXACT_TOKENS = {
+    "cmdline_efi_pstore_disable_exact": "efi_pstore.pstore_disable=1",
+    "cmdline_pstore_backend_ramoops_exact": "pstore.backend=ramoops",
+}
+PSTORE_PARAM_NAMES = ("efi_pstore.pstore_disable", "pstore.backend")
 WRITE_INTENT = [b"fastboot flash", b"set_active", b"flash_all",
                 b"erase ", b"oem unlock", b"flashing unlock"]
 
@@ -49,6 +61,43 @@
     return b"".join(bytes([c, 0]) for c in s)
 
 
+def pstore_token_verdicts(cmd):
+    """Exact-token KI-2/KI-3 verdicts for a UKI .cmdline section.
+
+    Returns {check_name: (ok, detail)}. Tokens are whitespace-separated
+    whole tokens before any `--` separator (tokens after `--` go to
+    init, not the kernel, so they cannot satisfy the gate). A trailing
+    NUL terminator is stripped for tokenisation. Any occurrence of
+    either parameter with a non-exact value (e.g. =0, =efi_pstore, a
+    bare name with no value) is a conflict and FAILs even if the exact
+    token also appears, because parameter precedence must not be
+    guessed. Duplicate exact tokens are harmless and allowed.
+    """
+    text = cmd.rstrip(b"\0").decode("ascii", "replace")
+    tokens = []
+    for tok in text.split():
+        if tok == "--":
+            break
+        tokens.append(tok)
+    verdicts = {}
+    for check_name, exact in PSTORE_EXACT_TOKENS.items():
+        param = exact.split("=", 1)[0]
+        occurrences = [t for t in tokens
+                       if t == param or t.startswith(param + "=")]
+        conflicts = [t for t in occurrences if t != exact]
+        ok = exact in tokens and not conflicts
+        if ok:
+            detail = f"exact token {exact} present x{tokens.count(exact)}"
+        elif conflicts:
+            detail = (f"conflicting occurrence(s) {conflicts}; "
+                      f"required exact token {exact}")
+        else:
+            detail = (f"exact token {exact} missing "
+                      f"(whole-token match required; KI option-1 form)")
+        verdicts[check_name] = (ok, detail)
+    return verdicts
+
+
 def scan_bytes(name, data, checks):
     def check(n, ok, detail, warn=False):
         checks.append({"file": name, "name": n,
@@ -101,17 +150,21 @@
                       f"sections={sorted(sections)}")
             if ".cmdline" in sections:
                 cmd = sections[".cmdline"]
+                # Printable ASCII plus an optional trailing NUL
+                # terminator; embedded NULs/control chars still FAIL.
+                body = cmd.rstrip(b"\0")
                 check("cmdline_ascii_only",
-                      all(0x20 <= c <= 0x7e for c in cmd),
+                      all(0x20 <= c <= 0x7e for c in body),
                       f"cmdline={cmd[:80]!r}")
                 for tok in (b"dtb=", b"androidboot."):
                     check(f"cmdline_no_{tok.decode()}", tok not in cmd,
                           f"token={tok.decode()}")
-                has_pstore = any(t in cmd for t in PSTORE_DISABLE_CANDIDATES)
-                check("cmdline_efivars_pstore_disable", has_pstore,
-                      "candidate token present" if has_pstore else
-                      "no candidate token; param name unverified (RAMOOPS R-2), V-7 choice pending",
-                      warn=not has_pstore)
+                # KI-2/KI-3 fail-closed: no warn= path. A UKI whose
+                # .cmdline lacks either exact token is REJECTed; the
+                # scanner must not be cited as passing options 2/3.
+                for check_name, (ok, detail) in \
+                        pstore_token_verdicts(cmd).items():
+                    check(check_name, ok, detail)
     # write-intent strings: only meaningful in text-like files
     if Path(name).suffix in (".sh", ".txt", ".md", ".py", ".cfg", ".ini", ""):
         for m in WRITE_INTENT:
@@ -147,10 +200,47 @@
     cases.append(("uki_dtb_fail", has(c, "FAIL", ".dtb")))
     cases.append(("uki_cmdline_nonascii_fail", has(c, "FAIL", "cmdline_ascii")))
     cases.append(("uki_signed_fail", has(c, "FAIL", "pe_unsigned")))
-    uki = make_uki({".cmdline": b"console=tty0 loglevel=7"})
+    good_cmd = (b"console=tty0 loglevel=7 "
+                b"efi_pstore.pstore_disable=1 pstore.backend=ramoops")
+    uki = make_uki({".cmdline": good_cmd})
     c = run("ok.efi", uki)
     cases.append(("uki_clean_no_fail", not has(c, "FAIL", "")))
-    cases.append(("uki_pstore_warn", has(c, "WARN", "pstore")))
+    cases.append(("uki_pstore_exact_pass",
+                  has(c, "PASS", "efi_pstore_disable_exact") and
+                  has(c, "PASS", "pstore_backend_ramoops_exact")))
+    # Trailing NUL terminator still tokenises; duplicate exact ok.
+    uki = make_uki({".cmdline": good_cmd + b" pstore.backend=ramoops\0"})
+    c = run("oknul.efi", uki)
+    cases.append(("uki_pstore_nul_dup_pass", not has(c, "FAIL", "")))
+    # KI-3 negative matrix: every variant must FAIL (never WARN-pass).
+    pstore_negatives = {
+        "missing_both": b"console=tty0 loglevel=7",
+        "missing_backend": b"efi_pstore.pstore_disable=1",
+        "missing_disable": b"pstore.backend=ramoops",
+        "wrong_name": b"efi_pstore.disable=1 pstore.backend=ramoops",
+        "bare_backend": b"efi_pstore.pstore_disable=1 pstore.backend",
+        "backend_efi": (b"efi_pstore.pstore_disable=1 "
+                        b"pstore.backend=efi_pstore"),
+        "disable_zero": b"efi_pstore.pstore_disable=0 pstore.backend=ramoops",
+        "disable_yes": b"efi_pstore.pstore_disable=yes pstore.backend=ramoops",
+        "embedded_prefix": (b"xefi_pstore.pstore_disable=1 "
+                            b"pstore.backend=ramoops"),
+        "embedded_suffix": (b"efi_pstore.pstore_disable=1x "
+                            b"pstore.backend=ramoops2"),
+        "after_dashdash": (b"console=tty0 -- efi_pstore.pstore_disable=1 "
+                           b"pstore.backend=ramoops"),
+        "conflict_duplicate": (good_cmd + b" pstore.backend=efi_pstore"),
+        "conflict_disable_zero": (good_cmd +
+                                  b" efi_pstore.pstore_disable=0"),
+        "quoted_token": (b'"efi_pstore.pstore_disable=1" '
+                         b"pstore.backend=ramoops"),
+        "weak_candidates_only": b"efi-pstore disable_efivars pstore.backend",
+    }
+    for label, cmdline in pstore_negatives.items():
+        c = run(f"neg-{label}.efi", make_uki({".cmdline": cmdline}))
+        cases.append((f"uki_pstore_neg_{label}",
+                      has(c, "FAIL", "pstore") and
+                      not has(c, "WARN", "pstore")))
     # android boot img gzip + text_offset
     img = b"ANDROID!" + struct.pack("<I", 64) + b"\0" * (4096 - 12) + \
         b"\x1f\x8b" + b"\0" * 6 + struct.pack("<Q", 0xA7100000) + b"\0" * 48
```

### `nixos/stage1/onyx-stage1-init.sh`

```diff
--- a/nixos/stage1/onyx-stage1-init.sh
+++ b/nixos/stage1/onyx-stage1-init.sh
@@ -11,7 +11,143 @@
 STATE=/run/onyx-stage1
 mkdir -p "$STATE"
 log() { echo "onyx-stage1: $*" > /dev/kmsg 2>/dev/null || echo "onyx-stage1: $*" >&2; }
-mark() { echo "$1" > "$STATE/stage"; log "marker $1"; }
+
+# === KX pstore evidence functions (extractable for synthetic test) ===
+# KI-4..KI-7 host-side draft. These functions only READ kernel/DT/sysfs
+# state and copy pstore residue; they never delete pstore originals,
+# never write EFI variables, and never choose the pstore option for
+# the user. Production call sites pass fixed /proc, /sys, /dev paths;
+# parameters exist so the synthetic test can use fake trees. Kernel
+# cmdline unknown params become init environment, so no environment
+# override is honoured here.
+_kx_read_first() { # file -> first line or MISSING
+  if [ -f "$1" ]; then
+    IFS= read -r _kx_line < "$1" 2>/dev/null || _kx_line=""
+    echo "${_kx_line:-EMPTY}"
+  else
+    echo "MISSING"
+  fi
+}
+_kx_hex() { # file -> lowercase hex without spaces, or MISSING
+  if [ -f "$1" ]; then
+    od -An -tx1 "$1" 2>/dev/null | tr -d ' \n'
+    echo ""
+  else
+    echo "MISSING"
+  fi
+}
+pmsg_mark() { # pmsg_dev state_dir proc_root code; rc1 on failure, caller must not block
+  _kx_uptime=$(_kx_read_first "$3/uptime")
+  _kx_uptime=${_kx_uptime%% *}
+  if [ -e "$1" ] && printf 'onyx-stage1 marker=%s uptime=%s\n' "$4" "$_kx_uptime" >> "$1" 2>/dev/null; then
+    echo "ok marker=$4 uptime=$_kx_uptime" >> "$2/pmsg-marks.log" 2>/dev/null || true
+    return 0
+  fi
+  echo "FAIL marker=$4 uptime=$_kx_uptime dev=$1" >> "$2/pmsg-failures.log" 2>/dev/null || true
+  return 1
+}
+harvest_pstore() { # src_dir dst_dir manifest_tsv; copies, never deletes originals
+  mkdir -p "$2" 2>/dev/null || return 1
+  printf 'name\tsize\tsha256\tcopy_ok\n' > "$3" || return 1
+  _kx_files=0; _kx_fail=0
+  for _kx_f in "$1"/*; do
+    [ -f "$_kx_f" ] || continue
+    _kx_name=${_kx_f##*/}
+    _kx_size=$(wc -c < "$_kx_f" 2>/dev/null | tr -d ' ')
+    if command -v sha256sum >/dev/null 2>&1; then
+      _kx_sha=$(sha256sum "$_kx_f" 2>/dev/null | cut -d' ' -f1)
+      [ -n "$_kx_sha" ] || _kx_sha=UNAVAILABLE
+    else
+      _kx_sha=UNAVAILABLE
+    fi
+    if cp "$_kx_f" "$2/$_kx_name" 2>/dev/null && \
+       [ "$(wc -c < "$2/$_kx_name" 2>/dev/null | tr -d ' ')" = "$_kx_size" ]; then
+      _kx_ok=yes
+    else
+      _kx_ok=no; _kx_fail=$((_kx_fail + 1))
+    fi
+    printf '%s\t%s\t%s\t%s\n' "$_kx_name" "${_kx_size:-UNKNOWN}" "$_kx_sha" "$_kx_ok" >> "$3"
+    _kx_files=$((_kx_files + 1))
+  done
+  echo "files=$_kx_files copy_fail=$_kx_fail"
+  [ "$_kx_fail" = 0 ]
+}
+collect_pstore_evidence() { # proc_root sys_root state_dir dmesg_file_or_-
+  _kx_out="$3/pstore-evidence.txt"
+  _kx_dt="$1/device-tree/reserved-memory/ramoops_region"
+  _kx_ram_params="$2/module/ramoops/parameters"
+  {
+    echo "evidence_format=onyx-pstore-evidence-v1"
+    echo "cmdline=$(_kx_read_first "$1/cmdline")"
+    # Exact-token counts only (KI-2 form); presence here is evidence,
+    # not a choice made by this script.
+    _kx_dis=0; _kx_dis_conflict=0; _kx_be=0; _kx_be_conflict=0
+    set -f
+    for _kx_tok in $(cat "$1/cmdline" 2>/dev/null); do
+      [ "$_kx_tok" = "--" ] && break
+      case "$_kx_tok" in
+        efi_pstore.pstore_disable=1) _kx_dis=$((_kx_dis + 1)) ;;
+        efi_pstore.pstore_disable|efi_pstore.pstore_disable=*) _kx_dis_conflict=$((_kx_dis_conflict + 1)) ;;
+        pstore.backend=ramoops) _kx_be=$((_kx_be + 1)) ;;
+        pstore.backend|pstore.backend=*) _kx_be_conflict=$((_kx_be_conflict + 1)) ;;
+      esac
+    done
+    set +f
+    echo "cmdline_efi_pstore_disable_exact_count=$_kx_dis conflict_count=$_kx_dis_conflict"
+    echo "cmdline_pstore_backend_ramoops_exact_count=$_kx_be conflict_count=$_kx_be_conflict"
+    if [ -d "$_kx_dt" ]; then echo "dt_ramoops_region=present"; else echo "dt_ramoops_region=MISSING"; fi
+    echo "dt_reg_hex=$(_kx_hex "$_kx_dt/reg")"
+    echo "dt_console_size_hex=$(_kx_hex "$_kx_dt/console-size")"
+    echo "dt_pmsg_size_hex=$(_kx_hex "$_kx_dt/pmsg-size")"
+    for _kx_prop in record-size ftrace-size ecc-size no-map compatible; do
+      if [ -e "$_kx_dt/$_kx_prop" ]; then
+        echo "dt_prop_$_kx_prop=present hex=$(_kx_hex "$_kx_dt/$_kx_prop")"
+      else
+        echo "dt_prop_$_kx_prop=absent"
+      fi
+    done
+    echo "dt_reserved_memory_entries=$(ls "$1/device-tree/reserved-memory" 2>/dev/null | tr '\n' ',' )"
+    for _kx_p in mem_address mem_size console_size pmsg_size record_size; do
+      echo "ramoops_param_$_kx_p=$(_kx_read_first "$_kx_ram_params/$_kx_p")"
+    done
+    echo "pstore_backend_param=$(_kx_read_first "$2/module/pstore/parameters/backend")"
+    echo "pstore_backend_param_not_proof=1"
+    echo "efi_pstore_disable_param=$(_kx_read_first "$2/module/efi_pstore/parameters/pstore_disable")"
+    if [ "$4" = "-" ]; then
+      _kx_dmesg=$(dmesg 2>/dev/null | grep -E 'Registered .* as persistent store backend|ramoops:|efi_pstore' | head -n 20)
+    else
+      _kx_dmesg=$(grep -E 'Registered .* as persistent store backend|ramoops:|efi_pstore' "$4" 2>/dev/null | head -n 20)
+    fi
+    echo "dmesg_pstore_lines_begin"
+    [ -n "$_kx_dmesg" ] && echo "$_kx_dmesg"
+    echo "dmesg_pstore_lines_end"
+    _kx_mem_size=$(_kx_read_first "$_kx_ram_params/mem_size")
+    case "$_kx_dmesg" in
+      *"Registered efi_pstore as persistent store backend"*|*"Registered efi as persistent store backend"*)
+        _kx_verdict=EFI_BACKEND_REGISTERED_ALERT ;;
+      *"Registered ramoops as persistent store backend"*)
+        if [ -d "$_kx_dt" ] && [ "$_kx_mem_size" != "MISSING" ] && [ "$_kx_mem_size" != "0" ] && [ "$_kx_mem_size" != "EMPTY" ]; then
+          _kx_verdict=RAMOOPS_REGISTERED_EVIDENCED
+        else
+          _kx_verdict=UNKNOWN_RAMOOPS_LINE_BUT_DT_OR_PARAMS_MISSING
+        fi ;;
+      *"Registered "*" as persistent store backend"*)
+        _kx_verdict=OTHER_BACKEND_REGISTERED_ALERT ;;
+      *)
+        _kx_verdict=UNKNOWN_NO_REGISTRATION_LINE ;;
+    esac
+    echo "backend_evidence=$_kx_verdict"
+    echo "note=no dmesg-ramoops record file is layout-expected (console+pmsg only); absence alone is not failure"
+  } > "$_kx_out" 2>/dev/null
+  grep '^backend_evidence=' "$_kx_out" 2>/dev/null || echo "backend_evidence=UNKNOWN_EVIDENCE_WRITE_FAILED"
+}
+# === end KX pstore evidence functions ===
+
+mark() {
+  echo "$1" > "$STATE/stage"; log "marker $1"
+  # KI-6: pmsg stage mark; failure is recorded, never blocks stage-1.
+  pmsg_mark /dev/pmsg0 "$STATE" /proc "$1" || log "pmsg mark failed: $1 (recorded in pmsg-failures.log, non-blocking)"
+}
 
 # T0: cmdline switches (default off).
 EMERGENCY=0
@@ -33,9 +169,21 @@
 mkdir -p "$STATE"
 
 # T2: harvest pstore residue before anything can overwrite it.
+# KI-7: copy to tmpfs with per-file size/SHA256 manifest; originals in
+# /sys/fs/pstore are never deleted by stage-1. KI-4/KI-5: collect DT
+# node, ramoops parameters and backend registration evidence alongside.
+mkdir -p "$STATE/pstore"
 if mount -t pstore pstore /sys/fs/pstore 2>/dev/null; then
-  cp -a /sys/fs/pstore/. "$STATE/pstore/" 2>/dev/null || true
+  echo "mount=ok" > "$STATE/pstore-harvest.txt"
+else
+  echo "mount=failed" > "$STATE/pstore-harvest.txt"
+  log "pstore mount failed; evidence collection continues, verdict stays UNKNOWN"
 fi
+harvest_pstore /sys/fs/pstore "$STATE/pstore" "$STATE/pstore-manifest.tsv" \
+  >> "$STATE/pstore-harvest.txt" 2>/dev/null \
+  || log "pstore harvest copy failure recorded in pstore-manifest.tsv"
+collect_pstore_evidence /proc /sys "$STATE" - >> "$STATE/pstore-harvest.txt" 2>/dev/null || true
+log "pstore evidence: $(cat "$STATE/pstore-harvest.txt" 2>/dev/null | tr '\n' ' ')"
 mark S1
 
 # Fail-closed login gate (P1-1): refuse to proceed without a real key.
```

### `scripts/test-stage1-synthetic.py`

```diff
--- a/scripts/test-stage1-synthetic.py
+++ b/scripts/test-stage1-synthetic.py
@@ -32,5 +32,89 @@
     chk(f"absent:{bad.strip()}", bad not in strip(INIT) and bad not in strip(GADGET))
 chk("no-vendor-impersonation", "0x1d6b" in GADGET and "0x18d1" not in GADGET and "0x2717" not in GADGET)
 chk("no-real-serial", "IMEI" in GADGET)  # mentioned only as prohibition
+# KX / KI-4..KI-7 text invariants
+for needle in ["pmsg_mark /dev/pmsg0", "harvest_pstore /sys/fs/pstore",
+               "collect_pstore_evidence /proc /sys",
+               "pstore-manifest.tsv", "pstore-evidence.txt",
+               "backend_evidence=", "pstore_backend_param_not_proof=1",
+               "never deletes originals"]:
+    chk(f"kx-present:{needle[:28]}", needle in INIT)
+chk("kx:no-pstore-delete", "rm " not in strip(INIT))
+chk("kx:harvest-before-S1", pos(INIT, "harvest_pstore /sys/fs/pstore") < pos(INIT, "mark S1"))
+chk("kx:evidence-before-S1", pos(INIT, "collect_pstore_evidence /proc /sys") < pos(INIT, "mark S1"))
+
+# KX synthetic execution: extract only the marked function block and run
+# it against fake proc/sys/pstore trees in a temp dir. The init script
+# itself is never executed; no device paths are touched.
+import hashlib, os, tempfile
+from pathlib import Path as _P
+_begin = INIT.index("# === KX pstore evidence functions")
+_end = INIT.index("# === end KX pstore evidence functions ===")
+_funcs = INIT[_begin:_end]
+with tempfile.TemporaryDirectory() as _td:
+    td = _P(_td)
+    def w(p, data):
+        p.parent.mkdir(parents=True, exist_ok=True)
+        p.write_bytes(data if isinstance(data, bytes) else data.encode())
+    # good tree: DT node + params + ramoops registration + exact tokens
+    proc, sysd, state, src = td/"proc", td/"sys", td/"state", td/"pstore-src"
+    w(proc/"cmdline", "console=tty0 efi_pstore.pstore_disable=1 pstore.backend=ramoops\n")
+    w(proc/"uptime", "12.34 40.00\n")
+    dt = proc/"device-tree/reserved-memory/ramoops_region"
+    w(dt/"reg", bytes.fromhex("00000000a35000000000000000400000"))
+    w(dt/"console-size", bytes.fromhex("00200000"))
+    w(dt/"pmsg-size", bytes.fromhex("00200000"))
+    w(dt/"compatible", b"ramoops\0")
+    rp = sysd/"module/ramoops/parameters"
+    w(rp/"mem_address", "2743078912\n"); w(rp/"mem_size", "4194304\n")
+    w(rp/"console_size", "2097152\n"); w(rp/"pmsg_size", "2097152\n")
+    w(sysd/"module/pstore/parameters/backend", "ramoops\n")
+    w(sysd/"module/efi_pstore/parameters/pstore_disable", "Y\n")
+    w(src/"console-ramoops-0", b"console-bytes")
+    w(src/"pmsg-ramoops-0", b"pmsg-bytes!")
+    w(td/"dmesg-good.txt", "[1.0] pstore: Registered ramoops as persistent store backend\n")
+    w(td/"dmesg-efi.txt", "[1.0] pstore: Registered efi_pstore as persistent store backend\n")
+    w(td/"dmesg-none.txt", "[1.0] unrelated\n")
+    state.mkdir(parents=True)
+    (td/"pmsg0").write_bytes(b"")  # node must pre-exist, as /dev/pmsg0 would
+    harness = td/"harness.sh"
+    harness.write_text(
+        "#!/bin/sh\nset -u\n" + _funcs + f'''
+harvest_pstore "{src}" "{state}/pstore" "{state}/pstore-manifest.tsv"; echo "harvest_rc=$?"
+collect_pstore_evidence "{proc}" "{sysd}" "{state}" "{td}/dmesg-good.txt"
+pmsg_mark "{td}/pmsg0" "{state}" "{proc}" S1; echo "pmsg_rc=$?"
+pmsg_mark "{td}/no-such-dir/pmsg0" "{state}" "{proc}" S2 || echo "pmsg_fail_rc=$?"
+echo "continued_after_pmsg_failure=yes"
+collect_pstore_evidence "{proc}" "{sysd}" "{td}/state-efi" "{td}/dmesg-efi.txt"
+mkdir -p "{td}/state-efi" "{td}/state-unknown"
+collect_pstore_evidence "{proc}" "{sysd}" "{td}/state-efi" "{td}/dmesg-efi.txt"
+collect_pstore_evidence "{td}/empty-proc" "{sysd}" "{td}/state-unknown" "{td}/dmesg-none.txt"
+harvest_pstore "{td}/empty-src" "{td}/empty-dst" "{td}/empty-manifest.tsv"; echo "empty_harvest_rc=$?"
+''')
+    r = subprocess.run(["sh", str(harness)], capture_output=True, text=True)
+    out = r.stdout + r.stderr
+    chk("kx-synth:harness-rc", r.returncode == 0)
+    chk("kx-synth:harvest-2-files", "files=2 copy_fail=0" in out and "harvest_rc=0" in out)
+    man = (state/"pstore-manifest.tsv").read_text()
+    chk("kx-synth:manifest-sha", hashlib.sha256(b"console-bytes").hexdigest() in man
+        and hashlib.sha256(b"pmsg-bytes!").hexdigest() in man)
+    chk("kx-synth:originals-kept", (src/"console-ramoops-0").read_bytes() == b"console-bytes"
+        and (state/"pstore/console-ramoops-0").read_bytes() == b"console-bytes")
+    ev = (state/"pstore-evidence.txt").read_text()
+    chk("kx-synth:verdict-ramoops", "backend_evidence=RAMOOPS_REGISTERED_EVIDENCED" in ev)
+    chk("kx-synth:dt-hex", "dt_reg_hex=00000000a35000000000000000400000" in ev
+        and "dt_console_size_hex=00200000" in ev
+        and "dt_prop_record-size=absent" in ev)
+    chk("kx-synth:exact-counts", "cmdline_efi_pstore_disable_exact_count=1 conflict_count=0" in ev
+        and "cmdline_pstore_backend_ramoops_exact_count=1 conflict_count=0" in ev)
+    chk("kx-synth:pmsg-ok", "pmsg_rc=0" in out
+        and "marker=S1 uptime=12.34" in (td/"pmsg0").read_text())
+    chk("kx-synth:pmsg-fail-recorded-nonblocking",
+        "pmsg_fail_rc=1" in out and "continued_after_pmsg_failure=yes" in out
+        and "FAIL marker=S2" in (state/"pmsg-failures.log").read_text())
+    chk("kx-synth:efi-alert", "backend_evidence=EFI_BACKEND_REGISTERED_ALERT" in out)
+    # backend param=ramoops alone (no DT, no registration line) != proof
+    chk("kx-synth:param-not-proof", "backend_evidence=UNKNOWN_NO_REGISTRATION_LINE" in out)
+    chk("kx-synth:empty-harvest", "files=0 copy_fail=0" in out and "empty_harvest_rc=0" in out)
 print(f"stage1 synthetic: {'PASS' if not fails else 'FAIL '+str(fails)}")
 sys.exit(1 if fails else 0)
```

### `nixos/stage1/README.md`

```diff
--- a/nixos/stage1/README.md
+++ b/nixos/stage1/README.md
@@ -10,8 +10,17 @@
 - `onyx-usb-gadget.sh`：configfs NCM+ACM 组装，ACM 在前、绑定最后、
   已绑定则接管不重建、无 UDC 可见失败。与 stage-2
   `../modules/usb-gadget.nix` 同契约（VID/PID/MAC/IP/顺序一致）。
+- pstore 证据（KX，KI-4..KI-7 草案）：T2 挂载后复制 residue 到
+  tmpfs 并生成 `pstore-manifest.tsv`（文件名/大小/SHA256/复制结果，
+  原件不删除），`pstore-evidence.txt` 回报 DT ramoops 节点原始
+  hex、ramoops 参数、cmdline exact-token 计数与 dmesg 后端注册
+  判读（`backend_evidence=`；`pstore.backend` 参数值本身不作证）；
+  每阶段 `mark` 另写 `/dev/pmsg0`（阶段码+uptime），失败记录到
+  `pmsg-failures.log` 且不阻断主流程。busybox 须含 `sha256sum`、
+  `od` applet，否则清单哈希记 `UNAVAILABLE` 明示。
 - 静态检查：`../../scripts/test-stage1-synthetic.py`（sh -n + 文本
-  不变量，脚本从不执行）。通过不等于可启动。
+  不变量 + 抽取 KX 函数块在假 proc/sys/pstore 树合成实跑；init
+  本体从不执行）。通过不等于可启动。
 - 未知/待定：模块闭包（H-2/KMI）、UDC/ADSP（D-USB-1）、ttyGS0
   节点与 ACM getty 认证、序列号持久化、dropbear authorized_keys
   路径细节（`-D` 语义须构建期核）、看门狗喂狗。
```
