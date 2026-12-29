# 伊蕾娜补线结论落盘：ACPI/DT 双轨深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。本结论不改分级、不改 UKI v4 绑定、不授权改 DT/ACPI 发布形态。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）ACPI/DT 双轨深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。交付前她最近明确核对研究包 718 条目版，结论本身未明示基准版。她自述本线独立拉到 onyx-v-oss Makefile 原文，tuna.dtsi/overlay 未能逐节点复核，内部节点沿用此前已交付各线、不升级等级。只核查、未提交任何东西。
- 与既有 `ELAINA_ABL_UKI_2026-12-25.md` §2（UKI `.dtb` 成熟、`.dtbauto`/hwids 手机 EDK2 基本不成立、无条件 `.dtb` 或 Type 1+`acpi=off` 建议）互补；该建议本地当时即未实施，本线不改变此状态。

## 1. 结论先行：DT 优先，墙在 DT 供给与表/绑定

- 【源码依据（转达）】arm64 为 DT 优先、ACPI 兜底：非空 DT 默认忽略 ACPI，`acpi=off` 是保险；真正的墙在 DT 供给 EFI configuration table，而非内核选择逻辑。
- 【已验证（转达）】Mu-Silicium 以 ACPI 为中心、Windows 向，未查到它供给 mainline DT；DT 须靠 UKI `.dtb`、Type 1 entry 或 dtbloader 注入。
- 【已验证（转达）】缺口在表内容与驱动绑定、非签名：WoA 机器 ACPI 启 Windows、Linux 靠 DT，hybrid 实验不能只靠 ACPI。
- 【已验证（转达）】SPCR 不识别 GENI，只认 PL011/16550/SBSA，硬填有害；console 应走 DT stdout。
- 【查不到（转达）】8550/8650/8750 纯 ACPI 可用先例、Mu 逐表与 IORT/MADT ITS 细节。
- 【推断（转达）】Mu 只作 UEFI，UKI 单 `.dtb`+`acpi=off`+裸 earlycon，Type 1 迭代，ACPI 只保留最小静态集。
- 本地对照（重要分歧）：本地定版设计与转达推断在 DT 供给路线上**不一致，不采信转达路线为实施方案**。本地 `DT_ACPI_PUBLICATION_DESIGN` 定版「只发布 DT、不发布 ACPI」、`EnableACPIFallback=0` 保持不变，DTB 来源为运行时 FDT 唯一生产来源、静态 DTB 禁止作运行时 DT，供给靠自备 `DtPlatformDtbLoaderLib` 从 SEC HOB 取运行时 FDT 复制净化后以 `EFI_DTB_TABLE_GUID` 发布、fail-closed 不回退静态树。本地探针打包纪律更明确禁止 `.dtb`/`.dtbauto` 段、DT 唯一来源是固件 `EFI_DTB_TABLE_GUID` 配置表、`EFI_ARMSTUB_DTB_LOADER` 关闭使 `dtb=` 恒被忽略（PROBE_IMAGE_PACKAGING）。转达「UKI 单 .dtb 收口」若要采用，等于推翻上述定版与打包纪律，须另行设计评审+重打包+重新绑哈希授权，不得沿用 UKI v4 授权；当前不实施。SPCR 不识 GENI 与本地 earlycon 线（DT stdout 正道）同向。

## 2. ACPI 表集与绑定缺口

- 【已验证（转达）】必需表 DSDT/FADT/GTDT/MADT/MCFG/RSDP/SPCR/XSDT，SSDT 推荐，IORT 功能必需（P0）。
- 【源码依据（转达）】Silicium-ACPI 三层结构，8550 为 Kailua qrd、8650 为 Lanai，8750 fork 查不到；WoA dump 只能作形状对照、禁抄。
- 【已验证（转达）】DSDT 用 `_CCA`/`_CRS`/`_HID`，`_DSD` 慎用、`_DSM` 不用，ACPI0007 `_LPI`/`_CPC`，SSDT 只做加法。
- 【源码依据（转达）】MTP 改版存在 HID/PEPH/TLMM UID/UFS DEP/PMIC 计数错误，S23 SSDT 有 PCIe；QCOM 无驱动时枚举为空为推断。
- 【推断（转达）】MADT 先审计，GTDT 管 timer，PPTT 有 OEM quirk 误触风险，DBG2 供 KDNET，SPMI 不支持 ACPI 描述。FADT 看 HW_REDUCED/PSCI/X_DSDT，PNP0A03 CRS 有反通例，PCIe 需 MCFG/CRS/PRT/IORT 成套。
- 本地对照：本地 onyxPkg 无 ACPI 表源（无 `AcpiTables.inf`、无表目录，FDF ACPI 三行注释），Silicium-ACPI 有 Xiaomi/Qualcomm 路径参考但 onyx 未接表、表完整性未知；厂商 DXE 是否自带 ACPI 发布（RSDP）本地未知，探针须枚举全部 configuration table 核对，不能假设「我们不发就没人发」（DT_ACPI_PUBLICATION_DESIGN §1.2）。转达表集清单只登记为审计参照，不构成补表立项；本地路线仍是不发布 ACPI。IortDtDxe 本地已启用但改的是原地 XBL DT、与 ACPI IORT 表无关，勿混淆。

## 3. DT 供给规则

- 【源码依据（转达）】`acpi_disabled` 语义与 `acpi=off/on/force/nospcr` 解析：DT stub 的 chosen/hypervisor 判定，默认非空 DT 忽略 ACPI，stub 试 `on` 回落、`force` 不回落、`off` 禁用；earlycon 走 DT/SPCR。编译期优先的说法查不到，2016 年有拒绝记录。
- 【已验证（转达）】EFI table 供给下 `dtb=` 仅供调试、Secure Boot 下被禁且丢运行时合并；无 EFI table 时空 DTB 转 ACPI，日志可判未注入；stub 删 memory、填 chosen。
- 【已验证（转达）】UKI `.dtb` 替换走 EFI_DT_FIXUP_PROTOCOL（253+），`.dtbauto`/hwids 可覆盖，Type 1 ESP 有 T14s/X13s 先例；单 `.dtb`>Type 1>auto 为推断，Mu 的 Fixup 支持查不到。
- 【已验证（转达）】Mu 零售机 DT 靠外供给（RedMagic/S20 先例），ABL DTBO≠mainline DT，8550 label 失败、UEFI 后绕过为推断。8650 SoC 先行、ishtar chainloader、Y700 未 boot、X 四代，8735 mainline DT 查不到。
- 本地对照：本地 UKI v4 cmdline 为 `console=tty0 printk.time=1 loglevel=7 efi_pstore.pstore_disable=1 pstore.backend=ramoops lsm=bpf`，无 `acpi=` token、无 `.dtb` 段（accept 段清单 .text/.rodata/.data/.sbat/.sdmagic/.reloc/.linux/.osrel/.cmdline/.initrd），第二段授权仍绑 v4 哈希 `c4c84aed…83f1b`，本线不改。本地运行时 FDT 846,401 B 为板级完整树、静态 `onyx.dtb` 483,524 B 为 Tuna SoC 级占位（memory.reg 全零）禁止作运行时 DT；转达「ABL DTBO≠mainline」与本地「静态树≠运行时 FDT、dtbo 合并结果须含在运行时 FDT」同向。Mu Fixup 查不到与本地「DtPlatformDxe 偏好变量行为须核 Mu_Basecore 锁定版」未知项同向，均未验。

## 4. onyx 迁移与门序

- 【源码依据（转达）】TUNA base 为 tuna/tuna7、tunap boards，onyx overlay，base+dtbo fdt 合并、VM 树；矩阵验收为推断，身份数值查不到。
- 【推断（转达）】clock/GDSC/RPMh/SPMI/TLMM/icc/remoteproc/thermal/panel/touch/camera/audio/PHY/OPP 只能走 DT。缺 MADT/GTDT/FADT 时早期受限，IORT bypass、DSDT defer、PPTT 退化、SPCR 盲。
- 【推断（转达）】门序：冻结真值→最小 ACPI→DT 主审计→低风险实例→瘦身→only 门；门判据含 checksum/MPIDR/PPI parity、defer、IORT 零、电源热、回退 HyperOS。审计对象 MADT/FADT/GTDT/IORT/DSDT/PPTT/SPCR。
- 【推断（转达）】非目标：替换 HyperOS/ABL、camera/modem 走 ACPI、自创 `_DSD`、抄 kera、提交真机。SPCR 不填 GENI。双 OS 须处理 A/B、OTA、AVB、userdata/EFS/persist、RTC 回归与身份统一。
- 本地对照：tuna base+onyx overlay 与本地 tuna 命名登记同向（onyx-v-oss 本地未核未采用、不认定代号定版）；「只能 DT」清单与本地 vendor 闭包+DT 供应商路线同向。转达门序与最小 ACPI 路线本地未立项：本地定版是不发布 ACPI、运行时 FDT fail-closed 发布，审计对象应以 configuration table 枚举+RSDP 有无核对为先，而非补 ACPI 表。双 OS 回归项与本地共存边界（不写关键分区、GPT/槽位单独授权、★备份门）同向，不新增授权。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 内核选择 | DT 优先、ACPI 兜底，非空 DT 忽略 ACPI | 转达源码依据；本地同向 |
| Mu 供给 | ACPI 中心、不供给 mainline DT | 转达已验证；本地 FDF 现状同向 |
| DT 供给路线 | UKI 单 .dtb+acpi=off 收口 | 转达推断；**与本地定版冲突，不采信不实施** |
| SPCR | 不识 GENI，console 走 DT stdout | 转达已验证；本地 earlycon 同向 |
| 表集 | 必需八表+IORT P0，绑定是缺口 | 转达已验证/推断；本地无表源不立项 |
| 门序 | 冻结真值→最小 ACPI→DT 审计→only | 转达推断；本地未立项 |

明确查不到（转达）：Mu 逐表/IORT/GTDT/MADT、纯 ACPI 可用、8750 表集、Mu DT 供给/Fixup、8735 mainline DT、本线 tuna 原文逐节点与分区细节。墙在 DT 供给与表/绑定。

转达来源（本地未复核原文）：https://docs.kernel.org/_sources/arch/arm64/acpi_object_usage.rst.txt ；https://lore.kernel.org/linux-devicetree/akHMf0MiXrYydnAg@baldur/T/ ；https://docs.qualcomm.com/doc/80-70022-27/topic/configure_and_secure_boot_with_systemd_boot_and_uki.html ；https://github.com/Project-Silicium/Mu-Silicium/blob/main/.gitmodules ；https://github.com/nishant713/woa-pipa ；https://lkml.iu.edu/hypermail/linux/kernel/2304.2/07613.html ；https://docs.kernel.org/admin-guide/efi-stub.html ；https://www.freedesktop.org/software/systemd/man/devel/sd-stub.html ；https://github.com/TravMurav/dtbloader ；https://github.com/MiCode/kernel_devicetree/blob/onyx-v-oss/qcom/Makefile ；https://docs.kernel.org/arch/arm64/arm-acpi.html ；https://source.android.com/docs/core/architecture/dto/multiple

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜 IOMMU fault、EFI runtime、Secure Boot 三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
