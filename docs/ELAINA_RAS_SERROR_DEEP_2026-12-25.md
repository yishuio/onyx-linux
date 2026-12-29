# 伊蕾娜补线结论落盘：RAS/SError 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。RAS/SError 不进探针/L0 分级，不改 UKI v4 绑定、不阻塞真机三步。本文与既有 watchdog/hwspinlock、ramoops/pstore、IOMMU fault 等深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）RAS/SError 深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 783 条目版为基准核对（784 条目版已分享、她已确认核对为准）；只核查、未提交任何东西。本线只读 Makefile，tuna ras/edac/llcc 未核实不升级；Mu HEST/BERT 未读原文。已补固件加载深查一线，与 TPM（已完成待整理交付）、initramfs/UKI 构建深查维持三线并行。

## 1. 结论先行

- 【推断（转达）】主敌是同步 SEA `0x96000010` panic——所有权/电源/时钟/映射类错误，EL1 不可恢复；异步 SError 除 CE/UEO 外亦 panic。
- 【推断（转达）】kernel-first：DT `arm,ras` 路线，不造 HEST/BERT/GHES 无 CPER 生产者的空表；Qualcomm EVK patch 未进 mainline。
- 【推断（转达）】SM8735 大概率有 CPU RAS record（X4/A720、v9.2），但 record 数/FHI/Gunyah 行为【查不到】，禁抄 EVK 数值。
- 【查不到（转达）】三代（8550/8650/8750）零售 RAS 实测、onyx 日志、FEAT 宣称、Gunyah 注入行为、Mu 表、tuna 节点原文。查不到 ≠ 不存在。
- 【已验证（转达）】LPDDR ECC 不向 OS 报告；EDAC LLCC 非 DDR 报告面；inline ECC 【查不到】。
- 【推断（转达）】可观测验收走 QEMU soft 静态 panic 链，**不真机注入**。
- 本地对照：与本地纪律同向——探针判读不变（强标记 gadget+SSH，弱信号 INCONCLUSIVE 不进第二段），不为看 RAS/SError 做真机注入、坏址访问或 EINJ；pstore 双 guard（`efi_pstore.pstore_disable=1 pstore.backend=ramoops`）已定版入 UKI v4，panic 证据面 fail-closed 先行。本地未采集 onyx RAS record/FHI/日志，不得据转达称 onyx RAS 已可用。

## 2. RAS/APEI

- 【已验证（转达）】Armv8.2 起 RAS record 为强制：sysreg/MMIO ERR record，CE/DE/UE 分类，FHI/ERI/CRI 中断面；SEA/SError 非中断，SEI 经 GHES 报告。
- 【已验证（转达）】FFH（firmware-first）由 EL3 产 CPER、经 SDEI 通知，禁直读 record；KFH（kernel-first）直读；FMU 非强制、不预设。【源码依据（转达）】
- 【已验证（转达）】APEI/GHES 多年成熟：BERT/HEST 为推荐、ERST 非必须；FFH 路径 TF trace + EDAC。
- 【已验证（转达）】AEST/DT frontend 未合入（Not supported）；core/provider、threshold、storm、UE memory inject 解码为专属面；FFH CPER 与 KFH 二选一，混用双报。
- 【查不到（转达）】WoA HEST/BERT、Mu 表/SDEI；Project 框架不启用；补表须有生产者+通知+持久化，EINJ 不生产。
- 【已验证（转达）】EVK lemans/monaco/shikra 为 L1/L2/L3 soft RAS、GIC/SMMU QEMU 验证，FHI 互异、不可抄零售 LLCC；EDAC LLCC polling 5000、未进 defconfig、IRQ 缺测；DDR 报告【查不到】，on-die ECC 不报、inline 代价 SM8735 未宣称。
- 本地对照：本地无 HEST/BERT/GHES 表源、无 `arm,ras` DT 定版、无 EDAC LLCC 采集；转达 kernel-first 路线只登记不定版。本地定版只发布 DT 不发布 ACPI（`EnableACPIFallback=0`），与「不造空表」同向；将来若做 RAS 须先有 record/FHI 实测依据，EVK/相邻代数值不套写。

## 3. SError/SEA

- 【已验证（转达）】SEA 同步：ESR 区分 EL0（APEI SIGBUS）与 EL1（panic）；`copy_mc` 为特制可恢复路径。
- 【源码依据（转达）】SEI 异步屏蔽、无 FAR/PC；CE/UEO 可活，余者 fatal，日志后杀进程方案被否决。
- 【已验证（转达）】AET/SET、SET0 不构成 Linux 恢复路径，EL1 panic；【推断（转达）】SEI config【查不到】，RAS_EXTN/SEA/pstore/DT 无 APEI 不救。
- 【已验证（转达）】`0x96000010` 读 FAR 有效；`be000011` 为异步 UC、PC 被打断；FnV 旧口径不含 VA、2026 年补；判 SEA/SEI 看字段+trace 时间+DT assign/vote，单 ESR 不清 XPU/NoC/stage2/电源嫌疑。
- 【已验证（转达）】先例面：watchdog SEA reserved SMC、hyp no-map、ADSP assign SEA、LPI vote、GEM SError、RPM WC XPU Device、GPIO ranges、XPU download、PCIe EDL、camera 清理、SMMU 日志关电 NoC secure 日志【查不到】。
- 【推断（转达）】XPU SEA/SEI/TZ 固件面 DT 不触碰 reserved/no-map/Device/vote；Gunyah SEA 注入【查不到】；FFH CPER 与 KFH 直读无 FFH 时 corrected 可活、余 panic，onyx 无 FFH【推断】、Mu【查不到】；watchdog 复位与 minidump/ramdump/ramoops 证据分层【推断】。
- 本地对照：本地 watchdog reserved 姿势**未实施**（`CONFIG_QCOM_WDT` 未设，探针回退不依赖 watchdog），转达先例不构成实施依据；pstore 双 guard 已定版，ramoops 同址 2+2 样本级在册、内存图未验。探针期若遇 SEA 类 panic，按执行包判读（Error/秒回 FAIL 不重试、弱信号 INCONCLUSIVE），不现场试探 reserved/no-map/Device 区域。

## 4. onyx 迁移

- 【已验证（转达）】Makefile 显示 TUNA 为 onyx base、KERA 独立、Mu 列 onyx；tuna 节点/Mu 表【查不到】（未 clone grep 原文）。
- 【推断（转达）】不新造 `sm8735-ras` compatible，通用 `arm,ras` patch 暂缓、不自造；LLCC 家族新条前提是原文依据，禁套 8750 v6。【源码依据（转达）】
- 【推断（转达）】KFH 前提是 FHI 直通 EL1、EL3 不 trap/不消费【查不到】；FFH 走 GHES/CPER 先判；HCR 路由为 KVM 口径、Gunyah 说明【查不到】。
- 【推断（转达）】门序：静态 → QEMU → 只读快照 → soft CE/UE → panic 链（SE7 ramoops）→ HyperOS 对照；BERT 异常无尾、失效分区不 splash/dload、gh 实测；禁 EINJ/hard 注入/坏址。双 OS record 共享零非健康证明，ramoops marker、FHI 不外推，EDAC 只读。非目标：造表/造 compatible/抄数值/注入/dload/DDR 报告。
- 本地对照：tuna base + onyx overlay 与本地 tuna 命名登记同向，onyx-v-oss 未核未采用、不认定代号定版；SE7 debug UART 数值本地未登记（仅 SE4/SE11 样本点）、不套写。门序与本地「静态→探针→分级」纪律同向，只登记不立项；RAS 不进 L0/L1/L2 分级，真机三步不变。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 主敌 | 同步 SEA `0x96000010` panic，EL1 不可恢复 | 转达推断；本地探针判读不变、不注入 |
| 路线 | kernel-first DT `arm,ras`，不造 HEST/BERT/GHES 空表 | 转达推断；本地只登记不定版 |
| SM8735 record | 大概率 X4/A720 v9.2，数/FHI/Gunyah 查不到 | 转达推断+查不到；禁抄 EVK |
| 零售/onyx 实测 | 三代零售 RAS、onyx 日志、Mu 表、tuna 节点查不到 | 转达查不到；本地未采集 |
| DDR/ECC | LPDDR ECC 不报，EDAC LLCC 非 DDR，inline 查不到 | 转达已验证+查不到 |
| 验收 | QEMU soft 静态 panic 链，不真机注入 | 转达推断；本地同向、pstore 双 guard 已定版 |

来源（转达原文链接，本地未独立复核）：

- https://lore.kernel.org/lkml/20261126150048.2221469-1-sashal@kernel.org/T/
- https://lore.kernel.org/linux-edac/20261118192543.GA261024-robh@kernel.org/T/
- https://tf-a.docs.trustedfirmware.org/en/stable/components/ras.html
- https://docs.kernel.org/arch/arm64/acpi_object_usage.html
- https://lore.kernel.org/lkml/20230118150904.26913-5-manivannan.sadhasivam@linaro.org/T/
- https://lore.kernel.org/lkml/20261015071511.977-4-jianping.li@oss.qualcomm.com/T/
- https://lore.kernel.org/lkml/57c90ea4-5521-484a-b829-e763fcf73cd8@oss.qualcomm.com/T/
- https://docs.kernel.org/5.4/admin-guide/ramoops.html
- https://github.com/MiCode/kernel_devicetree/blob/onyx-v-oss/qcom/Makefile
- https://github.com/Project-Silicium/Mu-Silicium/releases
- https://lore.kernel.org/lkml/20260918095746.3347893-4-umang.chheda@oss.qualcomm.com/T/

明确查不到：tuna 原文、Mu 表、frontend 合入、SM8735 拓扑/FHI/LLCC、零售实测、onyx 日志、Gunyah 行为、inline ECC。后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜 TPM（已完成待整理）、initramfs/UKI 构建、固件加载三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
