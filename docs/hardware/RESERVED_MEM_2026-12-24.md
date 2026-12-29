# ONYX reserved-memory 全表（离线样本）

> 并行 BF，2026-12-24。主机侧只读，未碰设备/共享看板。证据等级：同版本官方样本 `OS3.0.303.0.WOLCNXM` vendor_boot 基底 DTB 离线解析（沙箱内自写 FDT 解析器）；U1 本机等同未证，运行时 FDT（ABL 合并 dtbo 后）未采集，Linux 功能验证为零。

## 1. 来源与方法

- `vendor_boot.img`（v4，page 4096，vendor ramdisk 27,533,782 B）SHA256 `4a050d92d149551b3f10ae62c9cc6210fa9b6b81cb01fd9377e1631be8e23136`。
- DTB 区含两份拼接 FDT：dtb[0] Tuna SoC 483,475 B SHA256 `8da4e3f8dc6e52498962df3059d54b44619d64d85c725245d78a000de4becd5c`（3355 节点）；dtb[1] Tuna 7 SoC 483,315 B SHA256 `33891a02d7cd269b751d8d8460695c39a47925ab5f41787cbb3ea781f9635b1a`。
- **两份 reserved-memory 逐项完全一致**（固定 reg 44 项 + 动态池 11 项），下表只列一份。FDT memory reserve map 两份均为空。
- 基底 `/memory` reg 全零（SoC 级树，真实 DRAM 由 ABL 运行时填入）——本表地址是 carveout 声明，不证明运行时内存图。
- dtbo overlay 增量见 §4；本批 dtbo.img 重新解包被终止（10.78 GB tgz 顺序解压超时），overlay 全 fragment reserved 扫描未复跑，§4 只引用既有 dtbo 批实测并明示缺口。

## 2. 固定 reg 区（44 项，合计约 637.3 MiB）

| 节点 | 基址 | 大小 | 结束（excl） | compatible | 标志 |
|---|---|---|---|---|---|
| `gunyah_hyp_region@80000000` | `0x80000000` | `0xe00000` (14 MiB) | `0x80e00000` | — | no-map |
| `cpusys_vm_region@80e00000` | `0x80e00000` | `0x400000` (4 MiB) | `0x81200000` | — | no-map |
| `cpucp_region@81200000` | `0x81200000` | `0x100000` (1 MiB) | `0x81300000` | — | no-map |
| `xbl_dtlog_region@81a00000` | `0x81a00000` | `0x40000` (0.25 MiB) | `0x81a40000` | — | no-map |
| `aop_image_region@81c00000` | `0x81c00000` | `0x60000` (0.375 MiB) | `0x81c60000` | — | no-map |
| `aop_cmd_db_region@81c60000` | `0x81c60000` | `0x20000` (0.125 MiB) | `0x81c80000` | qcom,cmd-db | no-map |
| `aop_config_region@81c80000` | `0x81c80000` | `0x20000` (0.125 MiB) | `0x81ca0000` | — | no-map |
| `tme_crash_dump_region@81ca0000` | `0x81ca0000` | `0x40000` (0.25 MiB) | `0x81ce0000` | — | no-map |
| `tme_log_region@81ce0000` | `0x81ce0000` | `0x4000` (0.01562 MiB) | `0x81ce4000` | — | no-map |
| `uefi_log_region@81ce4000` | `0x81ce4000` | `0x10000` (0.0625 MiB) | `0x81cf4000` | — | no-map |
| `chipinfo_region@81cf4000` | `0x81cf4000` | `0x1000` (0.003906 MiB) | `0x81cf5000` | — | no-map |
| `smem_region@81d00000` | `0x81d00000` | `0x200000` (2 MiB) | `0x81f00000` | qcom,smem | no-map |
| `cpucp_scandump_region@82200000` | `0x82200000` | `0x180000` (1.5 MiB) | `0x82380000` | — | no-map |
| `adsp_mhi_region@82380000` | `0x82380000` | `0x20000` (0.125 MiB) | `0x823a0000` | — | no-map |
| `soccp_sdi_region@823a0000` | `0x823a0000` | `0x40000` (0.25 MiB) | `0x823e0000` | — | no-map |
| `pmic_minii_dump_region@823e0000` | `0x823e0000` | `0x80000` (0.5 MiB) | `0x82460000` | — | no-map |
| `pvm_fw_region@824a0000` | `0x824a0000` | `0x100000` (1 MiB) | `0x825a0000` | — | no-map |
| `hyp_mem_database_region@825a0000` | `0x825a0000` | `0x60000` (0.375 MiB) | `0x82600000` | — | no-map |
| `global_sync_region@82600000` | `0x82600000` | `0x100000` (1 MiB) | `0x82700000` | — | no-map |
| `tz_stat_region@82700000` | `0x82700000` | `0x100000` (1 MiB) | `0x82800000` | — | no-map |
| `qdss_apps_region@82800000` | `0x82800000` | `0x2000000` (32 MiB) | `0x84800000` | shared-dma-pool | reusable |
| `dsm_partition_1_region@84a00000` | `0x84a00000` | `0x3700000` (55 MiB) | `0x88100000` | — | no-map |
| `mpss_region@88100000` | `0x88100000` | `0xcd00000` (205 MiB) | `0x94e00000` | — | no-map |
| `q6_mpss_dtb_region@94e00000` | `0x94e00000` | `0x80000` (0.5 MiB) | `0x94e80000` | — | no-map |
| `ipa_fw_region@94e80000` | `0x94e80000` | `0x10000` (0.0625 MiB) | `0x94e90000` | — | no-map |
| `ipa_gsi_region@94e90000` | `0x94e90000` | `0xa000` (0.03906 MiB) | `0x94e9a000` | — | no-map |
| `gpu_microcode_region@94e9a000` | `0x94e9a000` | `0x2000` (0.007812 MiB) | `0x94e9c000` | — | no-map |
| `camera_region@94f00000` | `0x94f00000` | `0x800000` (8 MiB) | `0x95700000` | — | no-map |
| `camera_2_region@95700000` | `0x95700000` | `0x800000` (8 MiB) | `0x95f00000` | — | no-map |
| `video_region@95f00000` | `0x95f00000` | `0x800000` (8 MiB) | `0x96700000` | — | no-map |
| `cvp_region@96700000` | `0x96700000` | `0x700000` (7 MiB) | `0x96e00000` | — | no-map |
| `soccp_region@96e00000` | `0x96e00000` | `0x180000` (1.5 MiB) | `0x96f80000` | — | no-map |
| `wpss_region@97000000` | `0x97000000` | `0x1900000` (25 MiB) | `0x98900000` | — | no-map |
| `cdsp_region@98900000` | `0x98900000` | `0x1400000` (20 MiB) | `0x99d00000` | — | no-map |
| `q6_cdsp_dtb_region@99d00000` | `0x99d00000` | `0x80000` (0.5 MiB) | `0x99d80000` | — | no-map |
| `q6_adsp_dtb_region@99d80000` | `0x99d80000` | `0x80000` (0.5 MiB) | `0x99e00000` | — | no-map |
| `adspslpi_region@99e00000` | `0x9a300000` | `0x4080000` (64.5 MiB) | `0x9e380000` | — | no-map |
| `ramoops_region` | `0xa3500000` | `0x400000` (4 MiB) | `0xa3900000` | ramoops | — |
| `wlan_msa_region@a6400000` | `0xa6400000` | `0xc00000` (12 MiB) | `0xa7000000` | — | no-map |
| `xbl_ramdump_region@b8000000` | `0xb8000000` | `0x1c0000` (1.75 MiB) | `0xb81c0000` | — | no-map |
| `tz_merged_region@d8000000` | `0xd8000000` | `0x600000` (6 MiB) | `0xd8600000` | — | no-map |
| `trust_ui_vm_region@f3800000` | `0xf3800000` | `0x4400000` (68 MiB) | `0xf7c00000` | shared-dma-pool | reusable |
| `oem_vm_region@f7c00000` | `0xf7c00000` | `0x4c00000` (76 MiB) | `0xfc800000` | shared-dma-pool | reusable |
| `llcc_lpi_region@ff800000` | `0xff800000` | `0x600000` (6 MiB) | `0xffe00000` | — | no-map |

注：`adspslpi_region@99e00000` 节点名后缀与 reg 基址 `0x9a300000` 不一致（名字是 q6_adsp_dtb 结束地址），以 reg 为准；`ramoops_region` 无 `no-map`、无子属性在本批解析面内（console/record/pmsg 分区属性未在本表展开，见 RAMOOPS 文档 R 项）。

## 3. 动态池（无固定 reg，11 项）

| 节点 | size | alloc-ranges | compatible | 标志 |
|---|---|---|---|---|
| `cdsp_eva_region` | 4 MiB | <4 GiB | shared-dma-pool | reusable, align 4 MiB |
| `linux,cma` | 36 MiB | <4 GiB | shared-dma-pool | reusable, align 4 MiB |
| `debug_kinfo_region` | 4 KiB | 全域 | — | no-map |
| `va_md_mem_region` | 16 MiB | <4 GiB | shared-dma-pool | reusable |
| `vm_comm_mem_region` | 8 MiB | <4 GiB | shared-dma-pool | reusable, align 4 MiB |
| `adsp_heap_region` | 12 MiB | <4 GiB | shared-dma-pool | reusable, align 4 MiB |
| `secure_cdsp_region` | 72 MiB | <4 GiB | shared-dma-pool | reusable, align 4 MiB |
| `non_secure_display_region` | 200 MiB | <4 GiB | shared-dma-pool | reusable, align 4 MiB |
| `qseecom_region` | 20 MiB | <4 GiB | shared-dma-pool | reusable, align 4 MiB |
| `qseecom_ta_region` | 20 MiB | <4 GiB | shared-dma-pool | reusable, align 4 MiB |
| `mem_dump_region` | 24 MiB | ≥4 GiB | — | — |

动态池合计约 416 MiB，由内核 reserved-memory 分配器在运行时落位；UEFI 交接时这些区尚未分配，内存图不得预先把它们标死，但内核 proper 必须按 DT 分配——DT 透传丢失任一池节点都会改变驱动 probe 形态。

## 4. dtbo overlay 增量（引用既有实测，未复跑全扫描）

- `cont_splash_region` `0xfc800000` + 43 MiB 与 `disp_rdump_region` 同基址 + 8 MiB 重叠（[DTBO_PANEL_TOUCH_2026-12-24.md](DTBO_PANEL_TOUCH_2026-12-24.md) §4，fragment@111/@110）。与基底表对照：`oem_vm_region` 恰结束于 `0xfc800000`，`llcc_lpi_region` 起于 `0xff800000`，splash 区正好填满两者之间 43 MiB 空档——布局自洽，重叠只在 splash/rdump 两 overlay 节点之间，口径（同区两用途 vs 合并后一存一删）仍待核。
- ramoops 不在 dtbo 面板/触摸 fragment 内，且基底已有 `ramoops_region 0xa3500000+4 MiB`——**ramoops 位置本批关闭**（此前记为未知）：与 `wlan_msa_region`（0xa6400000）之间隔 0x2b00000 空档，与 FD 区（0xa7000000）不重叠。
- 缺口：dtbo 全部 fragment 是否还有其他 reserved-memory 注入（音频/充电/传感器 fragment 已分别解析但未做 reserved 专项扫描）未证；探针 stage-1 须回报 `/proc/device-tree/reserved-memory` 全清单与本表 diff（RAMOOPS R-5）。

## 5. 重叠检查（脚本实跑）

- 固定 44 项内部：**零重叠**（按基址排序逐对检查）。
- 与 UEFI 静态表/已知区对照：FD_Reserved `0xa7000000+1MiB`、UEFI_FD `0xa7100000+3MiB`、UEFI_FD_Reserved `0xa7400000+2MiB`、Kernel `0xa8000000+256MiB`、DXE_Heap `0xbae40000`、Display_Reserved/splash `0xfc800000+43MiB`、记录 initrd `0xb5921000`——**均无固定 carveout 命中**。布局意图清晰：`wlan_msa` 恰结束于 FD_Reserved 起点，Kernel 区落在 adspslpi 结束（0x9e380000）与 xbl_ramdump（0xb8000000）之间空档，DXE_Heap 与记录 initrd 同处该空档且互不重叠（HANDOFF_DESIGN §2）。
- 唯一命中：静态表 `XBL_DT 0x81a00000+0x40000` 与基底 `xbl_dtlog_region@81a00000` 同址同大小——同区两名，SEC 守卫所有权区与 DT 声明一致，属互证非冲突。
- 动态池落位未知，无法静态查与 FD/Kernel/Heap 的运行时重叠；内核分配器只从可用内存划池，UEFI 内存图若把 FD/Kernel 区标 Reserved，池不会落入——内存图标记正确性仍是探针门禁（R-055）。

## 6. 对既有结论的影响

- **ADSP/modem**：`mpss_region` 205 MiB、`adspslpi_region` 64.5 MiB、`cdsp_region` 20 MiB、`wpss_region` 25 MiB、`q6_*_dtb_region` 各 0.5 MiB 全部定版；ADSP_CHAIN 缺口项「reserved-memory 全表」基底部分关闭，overlay 增量与运行时落位仍开。
- **GPU**：`gpu_microcode_region@94e9a000+8KiB` 与 GPU_OFFLINE 记录一致，zap 保留区保全要求不变。
- **WiFi**：`wlan_msa_region@a6400000+12MiB` 与交接枚举一致。
- **ramoops**：位置关闭（§4），分区属性（console/record/pmsg/ecc）与 EFI 内存图标记仍待核。
- **相机/视频/CVP**：各 8/8/8/7 MiB 固定区存在，L0/L1 排除不变，区存在不证明驱动可用。

## 7. 未关闭

- [ ] dtbo 全 fragment reserved 专项扫描（须 dtbo.img 在手时复跑；本批解包被终止未完成）。
- [ ] 运行时 FDT reserved-memory 与本表 diff（探针 stage-1 回报，含 ABL 注入/改写）。
- [ ] 动态池运行时落位与 EFI 内存图 Reserved 标记一致性（4c 内存图 dump）。
- [ ] ramoops 子属性与 pstore 后端实测。
- [ ] splash/rdump 同址重叠口径。
