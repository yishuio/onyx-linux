# ONYX-LINUX dropbear T5 裁定（线 ND，2026-12-24）

- 性质：**主机侧集成裁定。** 未碰设备，未改共享看板/构建输入，
  未注入真实公钥，未付费。本线唯一实质改动是把 MX 已实跑的
  runtime 断言回填进 MO 身份 manifest（见 §3），其余为证据对账。
- 承接：[DROPBEAR_SMOKE_2026-12-24.md](DROPBEAR_SMOKE_2026-12-24.md)
  （线 EK）§2 三档、§5 矩阵、§6 判定词；
  [DROPBEAR_EQ23_2026-12-24.md](DROPBEAR_EQ23_2026-12-24.md)
  （线 GB）S-A/S-B 逻辑面；
  [DROPBEAR_PIN_A_2026-12-24.md](DROPBEAR_PIN_A_2026-12-24.md)
  （线 KF）S-C 流程与 A4；
  [DROPBEAR_A2_MO_2026-12-24.md](DROPBEAR_A2_MO_2026-12-24.md)
  （线 MO）A2 身份；
  [QEMU_AARCH64_SMOKE_MX_2026-12-24.md](QEMU_AARCH64_SMOKE_MX_2026-12-24.md)
  （线 MX）目标件 qemu 实跑与回环登录。
- 裁定：**`SMOKE_PASS_T5`（主机侧登录逻辑 + pin aarch64
  目标件身份/运行断言，EK §6 口径）。** 这只关闭 T5，
  不证明 stage1 SSH 在设备上成立，不改变探针 NO-GO、
  L0 冻结、空钥 fail-closed、UNVERIFIED 禁刷；真实唯一钥源
  仍为用户动作，未注入前不得宣称 stage1 SSH 就绪。

## 1. EK §6 判据逐项对账

EK §6：`SMOKE_PASS_T5` = SMK-01..09、11、12 全过
（SMK-10 按定版适用性过或 BLOCKED 登记）+ S-C 身份登记齐全；
EK §2：T5 关闭 = S-B 通过 + S-C 身份登记齐全。

| 判据 | 证据 | 结果 |
|---|---|---|
| SMK-01 版本/flag | GB x86 件 `-V`=`Dropbear v2026.95`、`-h` 含 `-D/-F/-E/-s/-g/-r/-p`；MX pin aarch64 件同断言实跑 rc=0 | PASS（逻辑件 + 目标件双面） |
| SMK-02/03 双钥正例 | GB 注释行+空行+双 ed25519，两把均 rc=0、uid=0、pwd `/root` | PASS |
| SMK-04/05 错钥/无钥 | GB 均 rc=255、无 shell、无密码提示；MX 目标件错钥 rc=1 拒绝（dbclient 形态） | PASS |
| SMK-06/07/08 权限负例 | GB `etc/onyx` 0775、钥 0664、`etc` 0775 均拒登且日志命中权限文案，恢复后复登 rc=0；0664 一例区分 ≥2026.95 与 2025.87–94 回归版 | PASS |
| SMK-09 options 前缀 | GB `command=` 唯一钥行只执行 forced command、不作普通登录；注入侧拦截禁令仍必需 | PASS（语义面） |
| SMK-10 sk 钥 | 钥型未定版、无真实 sk 钥+认证器，GB/MX 均记 BLOCKED，未合成假行 | BLOCKED 登记（EK 允许形态） |
| SMK-11 S-B chroot | GB materializer 登录段 chroot 正例 rc=0 + 0775 负例拒登/恢复复登；偏差见 §2 | PASS（带登记偏差） |
| SMK-12 清理 | GB 两服务退出、端口释放、冒烟根删除、仓内临时钥注释零命中；MX 临时钥/guest 整目录删除、端口释放复核 | PASS |
| S-C 身份登记 | MO：pin rev `b0447f79…515c`、`flake.lock`、attr `legacyPackages.aarch64-linux.dropbear`、version 2026.95、drv/out、cache narHash+签名经 Nix 验证、两二进制大小/SHA256/AArch64/interp/DT_NEEDED、references/closure、patches、bundled libtom 排除法、src 967/967 与 EQ-1 双验 tarball 逐文件相同 | 齐全 |
| S-C 运行断言（KF A4） | MX qemu-aarch64 8.2.2 实跑目标件 `-V`/`-h` + aarch64 server/dbclient/busybox ash 回环登录 `MX_LOGIN_OK`、uid=0、错钥拒绝 | PASS（qemu-user 等级） |

## 2. 偏差与等价性论证（不掩盖）

1. **GB S-B 用 dash 代 busybox `/bin/sh`、x86_64 dropbear。**
   当时 busybox 真件与 pin 件均未到位，此偏差使 GB 单独
   只能记 `SMOKE_LOGIC_ONLY`。现 MX 已补齐另一半：
   MU 静态 busybox 1.37.0 目标件 `--list` 396 行、
   `grep -E`/`od -An -tx1`/`ip`/ash 默认 PATH 全过，
   且回环登录的 shell 即 busybox ash、server 即 pin
   aarch64 dropbear。两批拼合覆盖 EK S-B 的全部要素
   （DE 登录段 + 真 busybox + 真 dropbear + `-D` 登录），
   但须如实登记：**没有单次运行同时跑完 SMK 全矩阵于
   aarch64 目标件**——权限负例/双钥/`command=` 矩阵在
   x86 同版本件上完成，目标件只跑了正例+错钥。
   等价性依据：两件同为 2026.95、pin src 树与 EQ-1
   双验 tarball 967/967 逐文件相同（MO §3）；差异面为
   pin 件多 `pass-path.patch`（会话 PATH/LD_LIBRARY_PATH
   透传，见 §4）、链接 zlib（EQ-1 件 `--disable-zlib`）、
   configureFlags 空 vs EQ-1 明示 bundled（pin 件 bundled
   为 derivation+DT_NEEDED 排除法，MO §4）。这些差异不触
   `-D` 钥解析/权限检查代码路径，但「不触」是源码面判断，
   非目标件负例实测——残余登记于 §4，不阻断 EK 口径裁定，
   探针日仍须以 dmesg/登录实测为准。
2. **MX 登录形态偏差**：bwrap guest root 拼装（非 materializer
   chroot 原形）、客户端为 aarch64 dbclient（非 OpenSSH）、
   `/bin/sh` 为 x86 wrapper 转 qemu busybox ash、dropbear
   re-exec 因无 binfmt 降级。真机原生执行无 wrapper/re-exec
   面；此偏差只影响证据形态，不影响 `-D`/公钥认证语义结论。
3. **qemu-user 等级**：宿主 x86_64 内核语义，不证 ACK 6.6
   内核、vendor 模块、UDC/gadget、devtmpfs、真机 NSS/熵源。

## 3. 本线回填：manifest runtime 断言（A4 关闭）

- MO manifest 原 `runtime_assertions.execution="not-run"`，
  校验器判定 `SC_IDENTITY_READY_RUNTIME_NOT_RUN`
  （manifest SHA256 `a800d15b…dc6e`）。
- 本线按 MX 实跑证据回填：`execution="qemu-aarch64"`、
  `version_output="Dropbear v2026.95"`、`help_has_d=true`、
  `help_flags=["-D","-F","-E","-s","-g","-r","-p"]`、
  `evidence_sha256` = MX `smoke.log` SHA256
  `6c69822d…ac07`（与该目录 `SHA256SUMS` 一致，本线复算）。
- 回填后 manifest SHA256 `46ae3862…15c`，同目录
  `SHA256SUMS` 15 项同步更新并复核全 OK；校验器
  `scripts/check-dropbear-pin-manifest.py` 自测 18/18、
  manifest 校验 exit 0，判定升级为
  **`SC_IDENTITY_READY_RUNTIME_ASSERTED`**。
  校验器 NOTE 仍明示「identity evidence only; not
  SMOKE_PASS_T5」——T5 裁定由本文按 EK §6 作出，
  不由校验器宣称。
- reproducibility 仍 `not-run`（KF A5 可选，未做）；
  bundled libtom 仍为排除法证据强度，如需更强走 A5。

## 4. 残余与表述纪律

- **R-071（dropbear 版本门未断言）**：版本门已在 pin
  aarch64 目标件上实跑断言（≥2026.95 且 `-h` 含 `-D`），
  该子项关闭；R-071 残余降为运行时面（真机 NSS/devtmpfs/
  熵源、目标件权限负例未复跑、SMK-10 sk 未定版），
  集成线回填看板时不得把 T5 通过表述为 stage1 SSH 就绪。
- `pass-path.patch` 使会话继承 server 环境的 PATH 与
  LD_LIBRARY_PATH：stage1 init 已显式设 PATH（LK），
  但 LD_LIBRARY_PATH 透传面须在 staging 接线批登记
  （init 环境不得带入不可信 LD_LIBRARY_PATH）。
- 未关闭且不属 T5：真实唯一钥源注入（用户动作）、
  T4 derivation 接线、闭包裁剪与 initramfs 32 MiB 对照、
  applet 链接落点/`default.script` 处置、设备
  gadget/UDC/ttyGS0/NCM 通道、探针授权与 ★备份+异地。
- 候选目录 `artifacts/kmi-candidate-2026-12-24/` 本线
  实查仍空（0 项），KMI/三道门与 T5 互不替代。
- 索引/证据/看板登记待集成线同步（manifest 哈希已变，
  R-072 漂移预期内）；`artifacts/`、`tools/` 不进研究包
  口径不变。
