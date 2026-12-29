# ONYX-LINUX：r15 基线复核——USB / GKI stub / fragment 旧结论（文本级）

- 日期：2026-12-24（Asia/Shanghai）；并行线 U。
- 性质：**主机侧文本级复核。** 未接触设备，未 adb/fastboot，未刷写，未碰 `research/ack-kmi/` 构建树，未运行 ACK 树内代码，未改 fragment、未改历史正文（旧文档仅追加指针段）。
- 动因：一致性审计 V2-01 / R-065——旧文档以 `8d05d8f2439f6a6659b324db458b27fb2f53bb50`（设备 KSU 内核对应的 deprecated 分支 HEAD）为「精确基线」；同版本官方样本内核实为 ACK r15 `4a507830d8909940399dbc711cc4d0bf54f4069b`（tag `android15-6.6-2025-03_r15`，版本串 `6.6.77-android15-8-g4a507830d890-ab13636293-4k`）。旧 defconfig 结论须以 r15 口径复核后才能升级引用。
- 复核材料（本项目已有离线实测，非新下载）：
  - `artifacts/kmi-2026-12-24/stock-ikconfig.txt`：官方同版本样本 boot.img 内核 IKCONFIG 提取，7743 行，SHA256 `4fb30c55e3761a1bbe5f24b1dd453763a652907b9e16955156ea7ce6cc3e7afd`（本次复算一致）。这是**样本原厂 final config**（含 GKI 构建叠加层），不是 r15 `gki_defconfig` 原文，也不是用户本机 config（U1 本机等同未证；本机运行 KSU 内核，config 可偏离）。
  - 旧文档三份：[USB_GADGET_CONFIG_AUDIT.md](../nixos/USB_GADGET_CONFIG_AUDIT.md)、[GKI_STUB_CONFIG.md](GKI_STUB_CONFIG.md)、[ACK_FRAGMENT.md](ACK_FRAGMENT.md) 及 `kernel/onyx-systemd.fragment`（SHA256 `c666df86…`，本次未改）。
- 证据口径：下表「样本实测」= IKCONFIG 逐字行（离线样本实测级）；「候选待证」= r15 `gki_defconfig` + fragment 经 olddefconfig/构建后的 final `.config`，只能由候选构建线产出，本线不预称。样本 final ≠ 候选 final：样本含构建叠加层（见 §1 两处实锤），候选若只用裸 defconfig+fragment，可能与样本在叠加层项上不同——差异本身须在构建线 config diff 中逐项归因，不得默认等同。

## 0. 一句话结论

**三份旧文档的核心结论在 r15 样本口径下全部成立且多数由「源码依据/推导」升级为「样本实测」：NCM+ACM 内建、EFI stub 完整且 `dtb=` 被关、fragment 五项新增的前提（原厂缺失）属实。但发现两处必须修正的旧表述：① fragment 的 `TMPFS_XATTR/TMPFS_POSIX_ACL` 两项 pin 前提不成立——样本实测为关，它们是普通新增项而非 no-op pin；② 样本 final 中 `USB_DWC3_QCOM=y` 已内建（与 vendor `dwc3_msm` 模块并存），旧审计「ACK 内存在但 defconfig 未启用、不得加」的表述不能再用来推断候选/样本的 glue 构成。** 候选侧（r15 defconfig 原文、olddefconfig 存活、CRC）仍待构建线证明，本复核不关闭 KMI 门。

## 1. USB gadget（对照 USB_GADGET_CONFIG_AUDIT）

样本 IKCONFIG 逐字值：

| 项 | 样本实测 | 旧结论判定 |
|---|---|---|
| `USB_GADGET` / `USB_CONFIGFS` / `TYPEC` / `USB` / `NET` / `TTY` | 全部 `=y` | 成立，升级样本实测 |
| `USB_CONFIGFS_ACM/NCM/ECM/EEM` | 全部 `=y` | 成立：旧「基线 defconfig `=y`、onyx 实机未知」→ 样本 final 实测 `=y`；本机仍未知（U1） |
| `USB_F_NCM/F_ACM/F_ECM/F_EEM`、`USB_LIBCOMPOSITE`、`USB_U_SERIAL/U_ETHER`、`CONFIGFS_FS` | 全部 `=y` | 成立：select 拉起推导被样本 final 证实为内建、无 `.ko`；stage-1 清单不列它们正确 |
| `USB_CONFIGFS_RNDIS` | `is not set`；`USB_F_RNDIS` 无行 | 成立：RNDIS 仍是唯一不在内的 function，条件处置（D-USB-2 单独评审）不变 |
| `U_SERIAL_CONSOLE` | `is not set` | **旧未知关闭（样本口径）**：`console=ttyGS0` gadget serial console 不可用，降级链不得依赖它；ACM getty 不受影响 |
| `USB_DWC3` + 模式 | `=y`，`USB_DWC3_DUAL_ROLE=y`（HOST/GADGET 两 choice 均关） | 成立：旧「DUAL_ROLE 为 Kconfig 默认推导」→ 样本实测；fragment 不得改模式 choice 不变 |
| `USB_DWC3_QCOM` | **`=y`** | **修正**：旧审计称其在 ACK 内存在但 8d05 defconfig 未启用、警告不得以它替代 vendor `dwc3_msm`。样本 final 中它已内建且与 vendor `dwc3_msm` 模块并存（模块存在为交接实机证据）。推论：①「两 glue 并存必抢 probe」的警告在样本构成下不成立（原厂即如此出厂）；②候选裸 defconfig 是否含此项未知——若候选缺失，是候选与样本的 config delta，须构建线 diff 归因（可能来自 GKI 构建叠加层），不得默默接受也不能顺手加 fragment |
| `USB_DWC3_MSM` | 无行（vendor 专有符号不在 GKI config） | 成立：glue 在 vendor 模块层，fragment 不触碰 |
| 主机侧 `USB_NET_CDCETHER/CDC_NCM/CDC_EEM`、`USB_ACM` | 全部 `=m` | 成立且补实：旧「CDCETHER/CDC_NCM 不在 8d05 defconfig、来自基线外层」与样本 final `=m` 自洽，证明样本 final 确含 defconfig 外叠加层；命名空间陷阱警告不变，主机侧项仍不能论证 gadget function |
| fragment 无需追加 USB 项 | — | 成立（样本口径）：所需项全内建，零改动零新增 CRC 风险；可选 pin 仍不推荐默认启用 |

仍未知（本复核不关闭）：UDC 注册条件与角色/ADSP 链（最大未知不变，待探针 D-USB-a）；本机 function 级 config（U1）；`onyx_perf.config` 板级叠加（GitHub 限流未取，路径不变）；候选 final 中 USB 项存活（H-USB-1 仍须构建线 olddefconfig 后逐项断言，现断言表可直接以本表样本值为期望值）。

## 2. GKI EFI stub（对照 GKI_STUB_CONFIG）

旧文档 B 层为「8d05 defconfig + Kconfig 推导」，C 层实机未采。样本 IKCONFIG 使 B 层逐项获得样本 final 对照：

| 项 | 样本实测 | 判定 |
|---|---|---|
| `EFI` / `EFI_STUB` / `EFI_GENERIC_STUB` / `EFI_RUNTIME_WRAPPERS` / `EFI_PARAMS_FROM_FDT` | 全部 `=y` | 推导成立，升级样本实测：完整 arm64 EFI stub 存在 |
| `EFI_ARMSTUB_DTB_LOADER` | `is not set` | 成立：`dtb=` 恒被忽略，DT 只能经配置表 `EFI_DTB_TABLE_GUID`；漏发布时 stub 生成空 DTB 的探针判据不变 |
| `EFIVAR_FS` / `EFI_BOOTLOADER_CONTROL` | 均 `is not set` | 成立：无 efivarfs、启动项管理走 ESP 文件 |
| `EFI_ESRT` / `EFI_VARS_PSTORE` / `PSTORE` | 全部 `=y` | 成立：变量写入面非零（pstore-efivars），探针观测项不变 |
| `ACPI` | `is not set` | 成立：误发布 RSDP 无消费者，但双发布禁令不放松 |
| `CMDLINE` | `"console=ttynull stack_depot_disable=on cgroup_disable=pressure kasan.stacktrace=off kvm-arm.mode=protected bootconfig ioremap_guard"`（逐字同旧文档 defconfig:70） | 成立：内建串在 r15 样本未变 |
| `CMDLINE_EXTEND` / `CMDLINE_FORCE` | `=y` / `is not set` | 成立：loader 只能追加不能删内建项 |
| `BOOT_CONFIG` / `BOOT_CONFIG_EMBED` / `BLK_DEV_INITRD` / `INITRAMFS_SOURCE` | `=y` / `is not set` / `=y` / `""` | 成立：LoadFile2 + `initrd=` 双通道的唯一 config 门 `BLK_DEV_INITRD=y` 在样本 final 实测开启；「靠 BOOT_CONFIG select 的脆弱链」在样本构成下结果为开，候选侧仍须 final `.config` 必查（pin 与否待 KMI 流程，旧建议不变） |
| `RD_GZIP/RD_LZ4/RD_ZSTD`；`RD_BZIP2/LZMA/XZ/LZO` | `=y`；全部 `is not set` | 成立：initramfs 压缩只许 gzip/lz4/zstd/未压缩，NixOS 不得选 XZ |
| `RANDOMIZE_BASE` | `=y` | 成立：kaslr-seed 由 stub 处理的旧推论前提不变 |
| `DRM_SIMPLEDRM` | `is not set`；`SIMPLEFB/FB_EFI/FRAMEBUFFER_CONSOLE` 无行 | 补实旧未知：样本无 simpledrm/simplefb/efifb 内建通道，GOP 机会性通道在样本 config 层无消费者，L0 framebuffer 级显示不得假设 stub GOP 直达（与 DRIVER_MATRIX L0 限定一致） |

仍未知：bootconfig trailer 缺失行为、多 `console=` 实际去向、pstore-efivars 禁用机制、固件 runtime 质量——均为运行时/文本续查项，r15 口径不改变其状态；本机 C 层仍未采（KSU 内核可偏离）。

## 3. fragment（对照 ACK_FRAGMENT + onyx-systemd.fragment）

| fragment 项 | 样本实测 | 判定 |
|---|---|---|
| `DEVTMPFS=y`（新增） | `is not set`（`DEVTMPFS_MOUNT` 无行） | 前提成立：原厂缺失属实，新增必要性不变 |
| `FHANDLE=y`（新增） | `is not set`；**`EXPORTFS=y`** | 前提成立且依赖链补实：旧「EXPORTFS 链须树内确认」在样本 final 已是 `=y`，FHANDLE 的 select/依赖面在样本构成下无缺口；候选 olddefconfig 存活仍须构建线断言 |
| `AUTOFS_FS=m`（新增） | `is not set` | 前提成立 |
| `CRYPTO_USER_API_HASH/SKCIPHER=m`（新增） | 均 `is not set`；父项 `CRYPTO_USER_API` 无行 | 前提成立；父项无行与「不可见 bool 由子项 select 拉起」的旧预期自洽，候选 final 须断言父项被拉起（checker 既有要求不变） |
| `TMPFS=y`（pin） | `=y` | pin 前提成立，确为 no-op |
| `TMPFS_XATTR=y`（pin） | **`is not set`** | **前提不成立，修正**：旧依据为交接实机摘录 `=y`，样本 final 为关。按 ACK_FRAGMENT §2 注的既定规则，此项立刻从 pin 降级为普通新增项，须单独布局论证 + CRC 洗清，不得沿用「无风险」结论 |
| `TMPFS_POSIX_ACL=y`（pin） | **`is not set`** | 同上修正 |
| 黑名单 `USER_NS/PID_NS/NF_TABLES/VT` | 全部 `is not set` | 成立：明确不补的原厂证据在样本口径复实 |
| 黑名单中旧标未知项 | `SECCOMP/SECCOMP_FILTER/IPV6/NET_NS/UTS_NS/TIME_NS/AUDIT/TASK_XACCT` 样本均为 `=y`；`SYSVIPC/POSIX_MQUEUE` 为关；`CGROUP_NS/IPC_NS` 无行 | **未知关闭（样本口径）**：systemd 强推荐的 seccomp/IPv6 与 `PrivateNetwork=` 的 NET_NS 在样本已内建，NixOS 功能降级清单相应缩小（候选 final 须复实，裸 defconfig 是否同值未知）；SYSVIPC/POSIX_MQUEUE 维持不补 |
| systemd 硬性/强推荐其余项 | `CGROUPS/MEMCG/PSI/INOTIFY_USER/SIGNALFD/TIMERFD/EPOLL/UNIX/SYSFS/PROC_FS/OVERLAY_FS/BPF_SYSCALL/CGROUP_BPF/WIREGUARD` 全部 `=y` | 旧「defconfig 有、实机未摘录」升级样本实测；fragment 不动处置不变 |
| `MODVERSIONS/CFI_CLANG/TRIM_UNUSED_KSYMS` | 全部 `=y` | KMI 约束前提复实 |

处置建议（仅建议，本线不改 fragment、不替构建线定版）：

1. fragment 头部注释仍写 8d05 为精确基线，须在下一次 fragment 修订时改 r15 并注明 TMPFS 两项重分类；**候选构建进行中不得中途改 fragment 输入**，先以现 fragment 出 stock/fragment 两版 symvers，CRC 结果出来后再决定 TMPFS_XATTR/ACL 去留（保留则按新增项洗清；若 CRC 异常且归因到此二项，删除是低代价选项——systemd 强推荐而非硬性）。
2. 构建线 config diff 的期望基线应同时对两张表：r15 裸 defconfig（候选输入）与样本 IKCONFIG（原厂 final）。`USB_DWC3_QCOM`、主机侧 CDC 三项、`SECCOMP/IPV6/NET_NS` 等叠加层嫌疑项若在候选缺失，须逐项记录是「接受 delta」还是「补叠加层」，不得以「defconfig 如此」含糊带过——KMI CRC 只管符号面，功能面 delta 另行登记。
3. checker 的 pin 语义（allowlist 中 TMPFS 三项同组）应在 fragment 修订时拆分，TMPFS_XATTR/ACL 按新增项要求理由字段。

## 4. 复核边界与未关闭项

- 本复核只用样本 IKCONFIG 文本，未读 r15 `gki_defconfig`/Kconfig 原文（不碰构建树、未联网取源码文本）：「r15 defconfig 逐字行与 8d05 defconfig 是否相同」仍未知，旧文档中 defconfig 行号引用（785 行、:70、:327 等）不得直接当作 r15 行号引用；候选构建线应回填 r15 defconfig 哈希与关键行。
- 样本 final 含叠加层已实锤（CDCETHER/CDC_NCM `=m`、`USB_DWC3_QCOM=y`），故样本值不能反推 defconfig 值；反之候选裸 defconfig 值也不能冒充原厂 final。两层差异清单是构建线交付物的一部分。
- U1 本机等同、UDC/角色链、bootconfig trailer、CRC/protected 两表、探针 NO-GO——状态均不因本复核改变。
- 证据等级总评：USB function 内建、EFI stub 完整、`dtb=` 关闭、fragment 五项新增前提、黑名单原厂关——由旧 `源码依据` 升级为**离线样本实测**；TMPFS 两 pin 与 DWC3_QCOM 两处旧表述**已修正**（本文件为准，旧文档追加指针）；候选兼容性仍**未证**，KMI 门关闭标准不变（两版 symvers CRC 全等 + protected 两表入档）。
