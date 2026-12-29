# 伊蕾娜补线结论落盘：中断深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。中断主线化不进 L0 分级（L0 走 vendor 闭包），不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_POWERDOMAIN_IRQ_2026-12-25.md` 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）中断深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 679 条目版为基准核对；只核查、未提交任何东西。

## 1. GIC/ITS/PDC/TLMM 框架三代齐

- 【已验证（转达）】arm,gic-v3 + ITS、qcom-pdc pass-through、TLMM summary/wake 三代框架齐；8650 GIC 0x17100000、8750 0x16000000，pdc-ranges 映射 GPIO→PDC。
- 本地对照：与概览线「现代唤醒路径是 PDC 不是 qcom-mpm」一致，深查补 GIC 基址与 pdc-ranges 映射。本地 SM8735 GIC 基址/PDC 模式未采集，三代基址（8650 0x17100000、8750 0x16000000）逐代不同、不得套 SM8735。

## 2. PDC 版本与 ranges

- 【已验证（转达）】PDC 版本 8550 v3.0、8650/8750 v3.2，compatible qcom,sm8550/8650/8750-pdc；8650 147 个 ranges，8550/8750 ranges/wakeirq 查不到。
- 本地对照：概览线登记 SM8735 中断数据表公开查不到、PDC 模式本地未采集，深查补三代版本与 8650 ranges 数。本地 SM8735 PDC 版本/compatible/ranges/wakeirq 均未采集，147 个 ranges 为 8650 数值、不得套 SM8735；查不到 ≠ 不存在。

## 3. MSI DeviceID/SID 与 swapped 坑

- 【已验证（转达）】MSI DeviceID/SID：PCIe0 0x1400/0x1401、PCIe1 0x1480/0x1481，msi-map-mask 0xff00；2024 swapped BDF/SID 坑，endpoint/Root Port PME/AER 绕行。
- 本地对照：onyx 本地已定 WCN7750+icnss2 集成、PCIe disabled（见 `docs/ELAINA_PCIE_DEEP_2026-12-25.md` 本地口径修正），PCIe MSI 面本地不存在，DeviceID/SID 数值只登记不套用；swapped BDF/SID 坑为相邻代先例、不推断本机。

## 4. wake 路径与 PMIC/GLINK 中断语义

- 【已验证（转达）】wake 路径 DT 写 pdc；PMIC latched、pmic_glink IRQF_NO_SUSPEND、PDC hibernation restore 2026-12 系列。
- 本地对照：本地 suspend 本就 L2/G6 默认禁用，wake 路径与 hibernation restore 只登记不实施；pmic_glink 本地 H-PD-2 BLOCKED 不变，IRQF_NO_SUSPEND 语义不改变分级。PMIC latched 与本地样本级 `spmi@c42d000/pmk8550@0/pon_hlos@1300/pwrkey` 形态的关系本地未判别，不得据转达认定本机行为。

## 5. SM8735/onyx 未知项

- 【查不到（转达）】SM8735/tuna dtsi 的 pinctrl/PDC/GIC/TLMM 数据、onyx DTB/dtbo（onyx-v-oss 无）；Gunyah 下 PDC/ITS 归属查不到。
- 本地对照：与概览线及 pinctrl 深查「sm8735-tlmm/tuna-tlmm 查不到」一致。onyx-v-oss 本地未核未采用，查不到 DTB/dtbo 为转达信息、不构成提取或实施授权；Gunyah EL2+Linux EL1 为推断非实测（见 SMMU 深查本地对照），PDC/ITS 归属本地未证，探针设计未假设 EL2 不变。本地运行时 FDT 含 dtbo 合并的要求（L0 供应商闭包文档）不因转达查不到而改变。

## 6. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 框架 | arm,gic-v3+ITS、qcom-pdc pass-through、TLMM summary/wake 三代齐；8650 GIC 0x17100000、8750 0x16000000 | 转达已验证；基址不套 SM8735 |
| PDC | 8550 v3.0、8650/8750 v3.2，compatible 三代齐；8650 147 ranges，8550/8750 ranges/wakeirq 查不到 | 转达已验证；本地未采集 |
| MSI | PCIe0 0x1400/0x1401、PCIe1 0x1480/0x1481、mask 0xff00；2024 swapped BDF/SID 坑 | 转达已验证；本地 PCIe disabled 不套用 |
| wake | DT 写 pdc；PMIC latched、pmic_glink IRQF_NO_SUSPEND、PDC hibernation restore 2026-12 系列 | 转达已验证；suspend 默认禁用只登记 |
| SM8735 数据 | tuna dtsi pinctrl/PDC/GIC/TLMM、onyx DTB/dtbo、Gunyah 下 PDC/ITS 归属查不到 | 转达查不到；本地未采集未证 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 QUP I2C/SPI/UART 深查一线，与 DMA 深查、interconnect 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
