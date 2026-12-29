# 最小内核构建（2026-12-26）

> 主机侧构建，未上机未刷机，产物 UNVERIFIED 禁刷，探针 NO-GO、
> 三门不变。按伊蕾娜最小内核配置结论（转达）：tinyconfig +
> fragment，PSCI/GICv3/arch-timer/simpledrm，关网络/USB/存储/
> 模块/EFI stub，`console=tty0`。目标是 booti 首启证明
> （framebuffer 控制台 + 外部 initramfs shell），不是 L0 系统。

## 来源与工具链

| 项 | 值 |
|---|---|
| 源码 | 本地 ACK kernel-common 6.6.77（与设备内核同基线），commit `4a507830d8909940399dbc711cc4d0bf54f4069b`，树未改动，out-of-tree 构建 |
| 工具链 | aarch64-linux-gnu-gcc 13.3.0（Ubuntu 13.3.0-6ubuntu2~24.04.2），GNU ld 2.42 |
| 主机工具补齐 | flex 2.6.4 / bison 3.8.2 / bc 1.07.1 / m4 1.4.19，Ubuntu noble deb 本地解包使用（未装系统），deb SHA256 记录于构建日志会话 |
| 配置 | `tinyconfig` + `artifacts/min-kernel-UNVERIFIED/onyx-min.fragment`（SHA256 `68cc1506…d76a2`）merge_config 合并 |
| 构建 | `make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- -j2 Image`，rc=0 |

fragment 要点：SMP + `ARM_PSCI_FW`、`ARM_GIC_V3`、
`ARM_ARCH_TIMER`、OF、`BLK_DEV_INITRD` + RD_GZIP/XZ、
DEVTMPFS(_MOUNT)、VT + `DRM_SIMPLEDRM` +
`DRM_FBDEV_EMULATION` + `FRAMEBUFFER_CONSOLE`、
proc/sysfs/tmpfs、ELF/script binfmt、`CC_OPTIMIZE_FOR_SIZE`、
`CMDLINE="console=tty0"` + `CMDLINE_EXTEND`（bootargs 仍可追加）。
显式关：NET、USB_SUPPORT、BLOCK、MODULES、EFI（含 stub）、
PCI、SOUND。INPUT 被 VT select 强制 =y，但无任何输入设备驱动，
不构成输入路径。

构建中发现并绕过两处：① `/tmp` tmpfs 512M 写满，改
`TMPDIR` 到构建目录；② ACK 6.6 tinyconfig 兼容 bug：
`COREDUMP=n` 时 binfmt_elf compat 路径引用不存在的
`min_coredump` 成员编译失败，fragment 补 `CONFIG_COREDUMP=y`
（+3 个 =y，无功能影响）。

## 产物与静态验收

| 件 | 大小 | SHA256 |
|---|---|---|
| `artifacts/min-kernel-UNVERIFIED/Image-UNVERIFIED` | 3,364,872 B | `e92d90f8bb50fa6958f434dab060ccb26e5f0892ddf190b052ca31dca8ddb40a` |
| `artifacts/min-kernel-UNVERIFIED/min.config` | 55,951 B | `f639d312681842551d8bf1973dd8b361018d09329a4d7c592efc16df587bfe3c` |

- `file`：Linux kernel ARM64 boot executable Image，little-endian，
  4K pages。header：magic `ARM\x64`，`text_offset=0`，
  `image_size=3,670,016 B`（3.50 MiB，含 BSS），flags `0xa`。
- 版本串：`Linux version 6.6.77+ … #1 SMP`。
- 符号在：simpledrm platform driver initcall、gic_*、
  arch_timer_*（vmlinux nm 实查）。
- 配置审计：518 个 `=y`、0 个 `=m`；NET/USB_SUPPORT/BLOCK/
  MODULES/EFI/PCI/SOUND 均 not set。
- gzip -9 后 1,305,135 B（仅预算参考，booti 吃未压缩 Image）。

## 大小预算对账

| 对照 | 大小 | 结论 |
|---|---|---|
| 本 Image | 3.36 MB（image_size 3.50 MiB） | — |
| 候选 ACK Image（KMI 线） | 36,125,184 B | 本件约为其 9.3%，首启证明足够小 |
| HKUB 容器 / ABL ramdisk | 上限未实测（伊蕾娜结论：只能真机 getvar + 递增体积） | Image+initrd+DTB+env 四条预计 <6 MB，远低于 56 MiB 有效 payload 窗口参考值，但 ABL ramdisk 上限本身仍是未知数 |
| booti kernel 区布局 | 0xA8000000 起（UBOOT_MAINLINE_PREP） | image_size 3.50 MiB 与 initrd/FDT 偏移需按新大小重算，旧布局按 36 MB 候选 Image 预留，空间只多不少 |

未做优化：`NR_CPUS=256`（tinyconfig 默认）可降到 8 再省一点，
当前大小已满足预算，不为此重构建。

## 未关闭 / 真机实测点

- simpledrm 依赖 DTB 提供 simple-framebuffer 节点（ABL
  framebuffer 延续），自带 Linux DTB 设计在伊蕾娜线，未合流。
- 无串口 console：`console=tty0` 是唯一输出，simpledrm 失败
  即无任何日志——首启排障盲区，真机前应评估是否临时加
  earlycon/串口（需 SM8735 UART 驱动与地址确认）。
- PSCI 次核、GICv3 ITS（未开）、SMMU bypass 状态、reserved-
  memory 冲突均未验证；本构建只证明 aarch64 可编译与静态
  格式正确，不证明 onyx 可启动。
- 真机步须单独授权；产物 UNVERIFIED 禁刷。

> **Supersede（2026-12-26）**：本文「ABL ramdisk 上限未知」句已被真机实测取代——fastboot `max-download-size:805306368`（768 MiB，ABL 模式，2026-12-26 只读采集）。见 `SMALL_ITEMS_CLOSE_2026-12-26.md` 与 `LIVE_PROBE_ANALYSIS_2026-12-26.md`。落点可用量仍待实测，不等同上限。
