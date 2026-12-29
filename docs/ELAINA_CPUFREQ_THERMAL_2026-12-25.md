# 伊蕾娜补线结论落盘：Snapdragon mainline CPU 调频/热管理/GPU devfreq 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。本地分级不变：L0 只读热遥测+battery-guard，禁止改 trip/关 cooling/thermal 模拟实验；suspend L2/G6 默认禁用、快充 L0/L1 OUT；M1 固定频率口径不变，固定点无 DT 依据、须探针实测。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）补线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。伊蕾娜只核查、未提交任何东西。

## 1. 框架齐备、策略靠固件

- 框架基本齐备但策略越来越靠固件：SM8550/8650 用 qcom-cpufreq-hw，SM8750 转向 CPUCP＋SCMI；CPU 热限制主要由 LMH/固件闭环，Linux thermal 主要做监测、GPU cooling 与 critical 保护（转达）。
- 本地对照：onyx 温控骨架在样本基底 DTB 已完整（64 个 thermal zone、TSENS×4、PMIC temp-alarm、BCL、cooling provider 全集、cooling-maps 87 条），板级 NTC 区由 dtbo overlay 注入，UEFI DT 透传丢 overlay 时板级热区整体缺失、battery-guard 须 fail-closed。QMI 类 cooling/sensor 依赖 modem/CDSP 固件，固件不响应时 cooling 名义存在、实际无效（未知，须上机观察）——与「策略靠固件、Linux 侧多为监测」方向一致。L0 只读遥测+guard、不改 trip 不变。

## 2. SM8735 DVFS 路径：公开查不到，本地样本为 EPSS

- SM8735 走哪条 CPU DVFS 路径公开查不到（cpufreq-hw/EPSS 还是 CPUCP/SCMI），频率 LUT、TSENS 映射/校准、LMH 阈值、A825 OPP/GMU 带宽 vote 均查不到，不能照抄 SM8750（转达；查不到 ≠ 不存在）。
- **口径修正**：本地样本已有登记，不得称路径未知——样本 DTB 实测 `/soc/qcom,cpufreq-hw` compatible=`qcom,cpufreq-epss`，四频率域（域0=cpu0/1、域1=cpu5/6、域2=cpu7、域3=cpu2/3/4，域序≠簇序），DT 内无 CPU OPP/电压表，OPP/电压由硬件/固件侧（DCVS/EPSS）管理；主线 `qcom-cpufreq-hw` 框架与 EPSS 变体已存在、LUT 由硬件读取，但 SM8735 专属 compatible 主线未见，与 SM8650 节点同构不证明寄存器/LUT 布局兼容。公开查不到与本地样本登记是两层口径，引用时分开写。TSENS 映射本地样本已实测（tsens0..3 共 39 区索引表在册），校准值与 LMH 阈值仍未知；A825 OPP/GMU vote 本地亦无登记，与转达一致。

## 3. GPU devfreq：A830 可工作不等于 A825

- A830 devfreq/GMU 已能工作（Pad 3 实测 14 个 OPP），但频率正确性依赖 RPMh rail/ACD/GMU 固件时序，devfreq 显示不等于实际时钟（转达）。
- 本地对照：A825 与 A830 不同代，Pad 3 实测不得套用 onyx；本地 GPU 路线为 vendor kgsl 闭包（88 件并集复算一致）+ Mesa 825 条目待 M0 拍板，GPU 硬件渲染 L0 OUT 不变。devfreq 读数≠实际时钟的提醒适用于后续任何 devfreq 验收，须独立测频手段佐证。

## 4. 现实预期

- 即使 SoC 能启动，默认可能只能固定频率或依赖固件保守热限制；skin/battery 板级热策略与 EAS/EM 校准是后续项（转达判断）。
- 与本地口径一致：M1 固定频率、固定点须探针实测；skin/battery 区在 dtbo overlay、依赖运行时 FDT 含 dtbo 合并（L0 最大阻塞之一）；EAS/EM 校准本地未立项。调频/热管理不阻塞真机三步，L0 遥测+guard 先行不变。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 框架 | 基本齐备，SM8550/8650 cpufreq-hw、SM8750 CPUCP+SCMI | 转达 |
| 热限制 | LMH/固件闭环为主，Linux thermal 做监测/GPU cooling/critical | 转达；本地骨架完整、QMI cooling 有效性未知 |
| SM8735 DVFS | 公开查不到路径/LUT/TSENS 校准/LMH/A825 OPP，不能照抄 SM8750 | 转达；本地样本 EPSS 四域已登记，见 §2 修正 |
| GPU devfreq | A830 Pad 3 实测 14 OPP，显示≠实际时钟 | 转达；不得套 A825，L0 OUT 不变 |
| 默认预期 | 可能只能固定频率或固件保守热限制 | 转达判断；与 M1 固定频率口径一致 |
| 后续项 | skin/battery 板级热策略、EAS/EM 校准 | 转达；本地依赖 dtbo 合并，未立项 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜其余补线（TEE/TrustZone、虚拟化/EL2/KVM、NPU/Hexagon CDSP 主线现状）回传后另行落盘核对；本文档待下批批量记账入包。
