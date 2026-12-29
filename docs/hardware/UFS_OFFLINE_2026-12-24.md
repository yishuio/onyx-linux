# UFS / 存储离线核对（2026-12-24，并行 AB）

> 主机侧只读核对：同版本官方样本 `OS3.0.303.0.WOLCNXM` 的模块清单/依赖/fstab/LP 元数据 + 样本原厂 IKCONFIG + 既有交接/驱动矩阵。未碰设备、未刷写、未运行包内脚本、未改共享看板。离线样本 ≠ 本机逐字节等同（U1 未证）；模块存在/闭包完整 ≠ Linux 实机 probe/读写通过。

## 1. 结论速览

- **厂商轨 UFS 链在样本侧闭合**：GKI 内建 `ufshcd` 核心 + vendor_boot first-stage 模块 `ufs_qcom`（传递闭包 **37**，含自身）+ QMP PHY + `ufshcd-crypto-qti/qcom_ice`；`modules.load` 中顺序位置明确（见 §3）。这是 L0 rootfs 的第一优先级子系统，失效即 L0 不成立，但 gadget-first 诊断通道须先于 UFS（既有定版不变）。
- **PHY 双变体并存是样本实测新细节**：ramdisk 同时带 `phy-qcom-ufs-qmp-v4-niobe` 与 `-sun`（及旧 `qrbtc-sdm845`），`modules.load` 三者全列（第 9/10/11 行）。交接 FDT 记录 onyx compatible 为 `qcom,ufs-phy-qmp-v4-niobe`、控制器 `qcom,ufshc@1d84000`；样本 fstab 的 userdata `sysfs_path=/sys/devices/platform/soc/1d84000.ufshc` 与之互证。实际 probe 选哪一 PHY 由 DT 决定，**不得**因 ramdisk 有 sun 变体就推断本机 PHY 为 sun（平台名 tuna/sun 与 PHY compatible 是两回事）。
- **`ufs_ffu` 明确排除 L0**：21,850,400 B 的固件升级（FFU）模块只在 `modules.load.recovery`（第 372 行），不在正常 `modules.load`；闭包 39。Linux 侧永不加载它做日常存储；UFS 固件升级不在项目范围。
- **userdata 加密形态由样本 fstab 实证**（此前记为细节未知）：f2fs + `inlinecrypt`，`fileencryption=aes-256-xts:aes-256-cts:v2+inlinecrypt_optimized+wrappedkey_v0`，`metadata_encryption=aes-256-xts:wrappedkey_v0`，keydirectory 在 `/metadata/vold/metadata_encryption`，`checkpoint=fs`，`reservedsize=128M`，quota。推论不变且加强：Linux 不挂 userdata/metadata、文件镜像 rootfs 否决、裸 userdata 镜像非有效备份；独立 `linux` 分区不依赖解密 userdata。
- **super 样本侧再确认**：LP 元数据 A 槽 8 逻辑分区求和 10,229,096,448 B（≈9.53 GiB），组 maximum 11,800,674,304 B，super raw 11,811,160,064 B（恰 11.0 GiB，见 PROVENANCE）；B 槽 extents 全 0。旧「7612.91/7680 MiB」与此不可能同时成立；设备 GPT 未实测，R-004 不关闭，约 1.46 GiB 未分配量不得计入 Linux 空间（R-066），super 禁区不变。

## 2. 硬件与 DT 锚点（交接记录 + 样本互证）

| 项 | 值 | 证据 |
|---|---|---|
| UFS 器件 | `HN8T271EJKX152`，rev `X004`，512 GB 机型 | 交接硬件清单（已验证·本项目）；型号本身不需专用驱动 |
| 控制器 | `soc/1d84000.ufshc`，compatible `qcom,ufshc` | 交接 FDT；样本 fstab sysfs_path 互证 |
| PHY | `ufsphy_mem@1d80000`，compatible `qcom,ufs-phy-qmp-v4-niobe` | 交接 FDT（样本 ramdisk 另带 sun/qrbtc 变体，见 §1） |
| LUN 布局/健康/gear/HPB/write-booster/RPMB | 未知 | 无离线材料可证；须实机只读枚举（单独授权） |
| UEFI 阶段 UFS | Mu-Silicium 厂商 UFSDxe + `EnableUfsIOC=1`（源码层） | UEFI 识别 UFS ≠ Linux 驱动可用；探针观察项 |

主线状态（既有结论复述）：`ufs-qcom` 有通用 `qcom,ufshc`，QMP UFS PHY 表至 sm8750、**无 niobe**，缺 tuna 时钟/供电/互连 DT；HS 速率能否跑满未知。厂商轨为 L0 唯一现实路径。

## 3. 模块闭包与加载顺序（样本实测）

样本 `.ko` 清单中 UFS 相关条目（`firmware/ko-manifest.tsv`，vermagic 均为 `6.6.57-android15-8-gec8b9cedb7ab-4k … modversions`，与 KMI 样本侧 CRC 全等结论一致；候选内核 symvers 仍待证）：

| 模块 | 来源 | 大小 B | SHA256（前 16） |
|---|---|---:|---|
| `ufs_qcom.ko` | vendor_boot | 1,027,080 | `6a0c8d08d0fe0dd0` |
| `phy-qcom-ufs.ko` | vendor_boot | 49,352 | `f40a188865f643af` |
| `phy-qcom-ufs-qmp-v4-niobe.ko` | vendor_boot | 27,816 | `0b1354e1a306cf58` |
| `phy-qcom-ufs-qmp-v4-sun.ko` | vendor_boot | 30,688 | `802ca19cc4523bf9` |
| `phy-qcom-ufs-qrbtc-sdm845.ko` | vendor_boot | 20,080 | `f0728e9419c85604` |
| `ufshcd-crypto-qti.ko` | vendor_boot | 26,312 | `c9932fabe7b1f995` |
| `ufs_ffu.ko` | vendor_boot + vendor_dlkm（同哈希） | 21,850,400 | `0b02a99ad6149e15` |

`modules.load`（正常启动，142 行）中位置：`phy-qcom-ufs` 第 8 行 → 三个 PHY 变体第 9–11 行 → `qcom_ice` 第 53 行 → `ufs_qcom` 第 97 行 → `ufshcd-crypto-qti` 第 98 行。`modules.load.recovery` 同序，另在第 372 行加 `ufs_ffu`。即 PHY 层远早于控制器加载，ICE 在控制器之前——initramfs 模块闭包打包须保持此相对序，不得只按 depends 拓扑任意重排后宣称等价（depends 序与 load 序的差异本身是风险，实机以 load 序为准）。

`ufs_qcom` 传递闭包 37（含自身，depends 口径，与 KMI 报告一致）：

```
clk-qcom, cmd-db, cpu_phys_log_map, crm-v2, dcvs_fp, debug-regulator,
debug_symbol, gdsc-regulator, gh_arm_drv, gh_dbl, gh_msgq, gh_rm_drv,
hwid, mem_buf_dev, metis, mi_schedule, miev, minidump, mist,
msm_dma_iommu_mapping, phy-qcom-ufs, proxy-consumer, qcom-dcvs,
qcom-pmu-lib, qcom-scm, qcom_dma_heaps, qcom_ice, qcom_ipc_logging,
qcom_llcc_pmu, qcom_rpmh, qcom_scmi_client, sched-walt, secure_buffer,
smem, socinfo, ufs_qcom, ufshcd-crypto-qti
```

要点：

- 闭包不含具体 PHY 变体（niobe/sun 由 DT/platform 绑定，不在 depends 内）——**打包闭包时须手动加 niobe 变体**（及 `phy-qcom-ufs`），只按 depends 自动闭包会漏 PHY，这是本线最具体的打包陷阱。sun/qrbtc 变体可不进 L0 镜像（DT 不匹配则不 probe），但保留与否须记录，不得静默删改后与原厂 load 序对比失效。
- `ufshcd-crypto-qti` 闭包 7（`qcom_ice/qcom-scm/gh_*`）：ICE 是 userdata inline crypto 的硬件路径；Linux 独立分区即使不用 FBE，`ufs_qcom` depends 仍硬拉它，**不能**为「不用加密」而剔除。
- 反向依赖：`mi_memory`、`ufs_ffu` 依赖 `ufs_qcom`；二者均非 L0 必需，不进首发闭包。
- `sdhci-msm`（SD 卡槽路径，fstab 有 `8804000.sdhci` voldmanaged 条目）与 UFS 无关；onyx 无 microSD 槽的机型判断未在本线核实，L0 不依赖它。

## 4. 内核内建面（样本 IKCONFIG 实测）

样本原厂 final config（`artifacts/kmi-2026-12-24/stock-ikconfig.txt`，r15 样本口径，≠ 裸 defconfig ≠ 本机 config）：

- UFS/SCSI：`SCSI_UFSHCD=y`、`SCSI_UFS_CRYPTO=y`、`SCSI_UFS_BSG=y`、`SCSI_UFSHCD_PLATFORM=y`、`BLK_DEV_SD=y`、`SCSI_SCAN_ASYNC=y`。即 ufshcd 核心内建（KMI 报告 modules.builtin 实证），vendor 只补 qcom glue/PHY/crypto。
- 块层/加密：`BLK_INLINE_ENCRYPTION=y`（+FALLBACK）、`FS_ENCRYPTION_INLINE_CRYPT=y`、`DM_CRYPT/DM_DEFAULT_KEY/DM_SNAPSHOT/DM_VERITY(+FEC)/DM_BOW=y`——Virtual A/B COW、metadata 加密、AVB 的内核面齐全，与 fstab 互证。
- 文件系统：`EXT4_FS=y`、`F2FS_FS=y`（含 compression/lz4/zstd）、`EROFS_FS=y`（含 ZIP）——样本逻辑分区实际为 EROFS（vendor_dlkm/system_dlkm 提取实证），fstab ext4/erofs 双条目为兼容写法。Linux `linux` 分区 ext4 倾向（布局文档）有内建支持，不需 fragment 新增项。
- `BLK_DEV_LOOP=y`、`BLK_DEV_RAM=y`、`BLK_DEV_UBLK=y` 在——RAM-only 探针/initramfs 形态无 config 层障碍（运行时仍未证）。

## 5. 分区样本（LP 元数据 + fstab）

LP 逻辑分区（`firmware/lp-metadata.json`，A 槽；B 槽同名全 0 extent）：

| 分区 | 大小 MiB | | 分区 | 大小 MiB |
|---|---:|---|---|---:|
| product_a | 4880.42 | | system_ext_a | 672.56 |
| vendor_a | 1679.10 | | mi_ext_a | 48.38 |
| odm_a | 1545.65 | | vendor_dlkm_a | 45.09 |
| system_a | 869.53 | | system_dlkm_a | 14.51 |

合计 ≈9.53 GiB；metadata_max_size 65536、slots 3、logical_block_size 4096、header 10.2。

fstab（vendor_boot first_stage_ramdisk）要点：

- 逻辑分区（system/system_ext/product/vendor/vendor_dlkm/system_dlkm/odm/mi_ext）全部 `slotselect,logical,first_stage_mount` + AVB（vbmeta_system/vbmeta）——first-stage 必须先有 UFS+dm+LP 才能挂，与 §3 load 序（UFS 在第 97 行、仍在 first-stage 内）一致。
- 物理分区：boot/init_boot/vendor_boot/dtbo/recovery 为 emmc 原始条目（slotselect+avb）；`metadata` f2fs `first_stage_mount,formattable`；`persist` ext4（bootdevice by-name）；`userdata` 见 §1；`misc`、modem/dsp/bluetooth 等固件分区 vfat/ext4 slotselect。
- 对 Linux 的含义：by-name 依赖 bootdevice 符号链（UFS LUN 枚举后由 ueventd/init 建）；Linux 侧定位 `linux`/ESP 必须用 PARTUUID/UUID，不得硬编码 `sdaNN`（LUN 枚举序未实测，且多 LUN 下 sdX 分配可变）。

## 6. L0 验收与禁止项（复述定版，本线不新增授权）

- 顺序：gadget/SSH 先就绪 → UFS 只读冒烟（枚举、LUN 清单、只读挂 `linux` 或 ramdisk 内校验）→ 读写校验（仅 `linux` 分区，掉电一致性）→ 长时运行。模块加载/节点存在/枚举成功均不算通过。
- 禁止：挂载/写入 userdata、metadata、persist、modemst、super 逻辑分区；加载 `ufs_ffu`；对 UFS 做 format/LUN 配置/固件升级类操作；以 discard/trim 实验触碰 Android 分区。`checkpoint=fs` 与 COW 快照状态未知时，任何 userdata 尺寸动作默认 NO-GO（既有门禁）。
- 失效隔离：UFS 失败时 SSH/ACM 诊断通道必须仍活；不得为重试 UFS 而重启 ADSP/整机循环（slot-retry 未知，R-033）。

## 7. 未关闭

1. 本机 LUN 布局、GPT 全表、super 物理尺寸实测（R-004）、userdata 实际起止/空闲、COW 峰值（L-009）——全须实机只读采集（单独授权）。
2. 候选内核 symvers/CRC + protected 两表（KMI 门）；UFS 是最先暴露 KMI 失败的子系统之一。
3. DT 透传中 ufshc/PHY/供电节点完整性（dtbo overlay 合并证明，音频线已指出板级节点全在 overlay；UFS 节点在基底还是 overlay 本线未解析 dtbo，待 DT 线）。
4. HS gear/速率、HPB、write booster、RPMB 可用性、健康度（UFS health descriptor）——离线无据，实机只读观察项；性能不进 L0 门禁。
5. 主线 niobe PHY 表缺失——主线轨 M1+ 事项，不阻塞厂商轨 L0。
6. U1 本机等同、ARB 设备侧——不变。

## 8. 来源

- `firmware/PROVENANCE.md`、`firmware/ko-manifest.tsv`、`firmware/lp-metadata.json`、`firmware/modules/vendor_boot/lib/modules/modules.{load,load.recovery,dep}`、`firmware/modules/vendor_boot/first_stage_ramdisk/fstab.qcom`（样本提取物，只读）。
- `artifacts/kmi-2026-12-24/depends-edges.tsv`、`stock-ikconfig.txt`；`docs/kernel/KMI_REAL_ANALYSIS_2026-12-24.md`（闭包 37、ufshcd 内建）。
- `DRIVER_MATRIX.md` §3.4/§7；`docs/hardware/DRIVER_FEASIBILITY_PHASE2.md` §2.4；`docs/recovery/DUAL_BOOT_PARTITION_LAYOUT.md`（super/COW/尺寸设计）；`docs/CONSISTENCY_AUDIT_V2.md` V2-07。
