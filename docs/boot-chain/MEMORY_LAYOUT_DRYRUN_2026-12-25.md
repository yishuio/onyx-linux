# FD/UKI 内存布局 dry-run 复核 2026-12-25

> 证据等级：**静态实读**（本线实读产物头字段）+ **样本依据**（同版本官方样本 reserved-memory
> 全表，[RESERVED_MEM_2026-12-24.md](../hardware/RESERVED_MEM_2026-12-24.md) 固定 44 项 +
> dtbo splash/shm 两项）+ **源码依据**（Mu-Silicium 静态 MemoryMapLib 表，见
> [HANDOFF_DESIGN.md](HANDOFF_DESIGN.md) §2）。运行时内存图、ABL/UEFI 实际落位均**未知**，
> 本机零验证；产物 UNVERIFIED 禁刷，探针 NO-GO 不变。
> 方法：脚本解析 reserved 全表 44 项 + dtbo 2 项，对候选区间逐项求交集（半开区间）。

## 1. 产物头实读（本线）

| 产物 | 大小 (B) | SHA256 前缀 | 头字段实读 |
|---|---:|---|---|
| FD `SILICIUM_UEFI-sec-hob-UNVERIFIED.fd` | 3,145,728 (`0x300000`) | `c3c51e90…` | 恰 3 MiB |
| FD boot img `Mu-onyx-sec-hob-UNVERIFIED.img` | 3,645,440 | `64ae5dd9…` | header v4；`kernel_size=0x376134`；payload@`0x1000`：`text_offset=0`、`image_size=0x300070`（shim `0x70` + FD `0x300000`）、magic `ARMd`；appended DTB @payload+`0x300070`，483,524 B（静态 DTB，非运行时 DT） |
| UKI v4 `onyx-probe-UKI-v4-lsm-UNVERIFIED.efi` | 40,804,352 | `c4c84aed…` | PE32+，10 节；`SizeOfImage=0x26F1000`（40,833,024 B，比文件大 28,672 B）；`.linux` VA `0x1C000` vsize 36,125,184；`.initrd` vsize 4,580,758；无 `.dtb` 节（与定版一致） |
| 内核 Image（v4 内嵌同件） | 36,125,184 | `53299cab…` | `text_offset=0`、`image_size=0x2310000`（36,765,696 B，比文件大 640,512 B 的 BSS/尾部空间）、flags `0xA`、magic `ARMd`、PE offset `0x40` |

注：UKI `.linux` 节 vsize 只覆盖 Image 文件本体，EFI stub 实际须按 `image_size`
（多 640,512 B）分配/清零，dry-run 预算按下文取 `image_size` 口径。

## 2. 候选区间 × reserved 全表求交（脚本实跑）

| 候选区间 | 范围 | 与 44+2 项交集 | 相邻关系 |
|---|---|---|---|
| FD 拷贝目标 | `0xA7100000+0x300000` → `0xA7400000` | **无** | 前：`wlan_msa` 结束于 `0xA7000000`（隔 FD_Reserved 1 MiB）；后最近固定区 `xbl_ramdump@0xB8000000` |
| FD 区全 span（Reserved+FD+Reserved+主核栈） | `0xA7000000`–`0xA764D000` | **无** | 起点恰接 `wlan_msa` 结束，零间隙相邻不重叠；`ramoops 0xA3500000+4MiB` 在其前、间隔 `0x2B00000` |
| 静态 `Kernel` 区（ABL 加载区） | `0xA8000000+0x10000000` → `0xB8000000` | **无** | 结束恰接 `xbl_ramdump` 起点；区内无固定 carveout |
| FD img payload 若落 Kernel 基址（假设落位） | `0xA8000000+0x376134` | **无** | `image_size` span（`0x300070`）为其子集；appended DTB 亦在区内 |
| 记录的 initrd（第三方 live 记录） | `0xB5921000+0x26DDB18` → `0xB7FFEB18` | **无** | 完全落在 Kernel 区内；距 `xbl_ramdump` 仅 `0x14E8`，end 非 512 B 对齐的既有张力不变（HANDOFF_DESIGN §2.2） |
| `DXE_Heap` | `0xBAE40000+0x1D1C0000` → `0xD8000000` | **无** | 前：`xbl_ramdump` 结束 `0xB81C0000`（隔约 44.5 MiB）；结束恰接 `tz_merged@0xD8000000` |
| UKI `SizeOfImage` 若落 heap 基址（假设落位） | `0xBAE40000+0x26F1000` | **无** | heap 内余量约 427 MiB |
| Display/splash | `0xFC800000+0x2B00000` → `0xFF300000` | 仅与 dtbo `splash_region` 同址同大小 | 同区两名（静态表 Display_Reserved = dtbo splash），互证非冲突；基底表 `oem_vm` 恰结束于其起点（dtbo 合并后 oem 缩容、另有 shm 区，均不交叠）；后隔 5 MiB 为 `llcc_lpi@0xFF800000` |
| 静态 `XBL_DT` | `0x81A00000+0x40000` | 仅与 `xbl_dtlog_region` 同址同大小 | 同区两名，互证非冲突；与 `smem@0x81D00000`、cmd-db `0x81C60000` 均不交叠 |

## 3. 容量预算（静态算术）

- UKI 全 footprint `SizeOfImage` 40,833,024 B；若 loader/stub 另行拷贝内核
  （`image_size` 36,765,696 B）与 initrd（4,580,758 B）且三者同时存活，
  最坏合计约 82.2 MB，仍远小于 DXE_Heap 约 466 MiB——**容量不是约束，
  分配落位与内存图标记才是**（运行时未知）。
- FD 3 MiB 恰填满静态 `UEFI_FD` span，无余量；FD 若增胖必先改静态表/onyx.toml，
  不得靠侵占前后 Reserved垫（栈在 `0xA760D000`，后垫实际可用余量有限）。

## 4. 结论与未关闭

- 静态口径下 FD 目标区、Kernel 区、DXE Heap、splash 区与样本 reserved 全表
  **无冲突性重叠**；仅两处同区两名（XBL_DT、splash）。
- 以下仍**未知**，dry-run 不能关闭：ABL 实际把 FD img payload / x0 FDT / initrd
  放在何处；UEFI loader 给 UKI 的实际分配地址与内存图类型；RamManager 运行时
  内存图是否把 FD/Kernel/heap 区正确标 Reserved；动态池（11 项约 416 MiB）
  运行时落位；本机（官改系统）reserved 表与样本逐项等同未证。
- 探针判读不变：以上全绿只说明静态布局自洽，不构成上机依据；第一段 FD
  已授权待主机执行、第二段 UKI 未授权（绑 v4 哈希），NO-GO / UNVERIFIED 禁刷不变。
