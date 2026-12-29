# 伊蕾娜补线结论落盘：Snapdragon mainline cpuidle/CPU 低功耗现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。cpuidle 主线化不进 L0 分级（L0 走 vendor 闭包、深 idle 关闭），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）cpuidle 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 框架成熟，缺平台数据

- 框架成熟：cpuidle-psci + OSI + genpd 层次，三代 DTSI 均有 CPU/cluster idle 描述；缺的是 SM8735 拓扑、suspend-param、latency/residency 等平台数据（转达）。
- **本地口径修正**：伊蕾娜称 SM8735 平台数据缺失；本地样本实测已登记（`docs/kernel/mainline/CPU_PSCI_GIC_AUDIT_KS_2026-12-24.md`）——`/soc/psci` 为 `arm,psci-1.0`/`method="smc"`，OS-initiated 层次 idle 形态（`cluster-pd` 三态 l3-off/llcc-off/cx-ret，suspend-param `0x41000044`/`0x4100b344`/`0x41001344`；`cpu-pd0..7` 挂 `cluster-pd`），`/idle-states` per-cluster 两态（pc `0x40000003`、rail-pc `0x40000004`）含 latency/min-residency 原值。不得称拓扑/suspend-param 完全未知；但 latency/residency 未逐项转录入草案、启用前须整表复核，样本≠本机等同（U1 未证），不得当 mainline 数据表已就绪。

## 2. 风险在固件契约

- UEFI/Gunyah 下 PSCI 暴露方式、OSI 可用性、suspend-param 编码、local-timer-stop 唤醒源；参数错症状是深睡不进/唤醒异常/挂死（转达）。
- 本地对照：PSCI 固件实际版本/功能位本地未知（样本只声明 1.0），UEFI 路径下 PSCI 暴露与 OSI 可用性未验，不得假设样本 `smc` 形态在 Mu-Silicium 路径原样成立；探针判读不依赖深 idle。local-timer-stop 唤醒源本地未采集。

## 3. 启用分级

- WFI → 单 CPU power-collapse → cluster domain → s2idle 深状态，不要照抄 SM8750 完整 idle 表（转达）。
- 本地对照：与本地分级一致——L0/M1 深 idle 关闭，suspend-to-RAM 为 L2/G6 单独立项、默认禁用（`docs/hardware/POWER_PREP_2026-12-25.md`），G6 门禁未过明示不支持挂起；s2idle 深状态排最后与 `ELAINA_DISPLAY_POWER_2026-12-25.md` 待机推断同口径。分级启用不构成提前开启深 idle 的授权。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 框架 | cpuidle-psci + OSI + genpd 层次，三代 DTSI 有 idle 描述 | 转达；本地样本 OSI 形态已实测登记 |
| 平台数据 | 拓扑/suspend-param/latency/residency 缺 | 转达；本地样本值已登记、未转录复核、U1 未证 |
| 固件契约 | PSCI 暴露/OSI 可用性/param 编码/local-timer-stop，参数错挂死级 | 转达；本地 UEFI 路径未验 |
| 启用分级 | WFI→单核 pc→cluster→s2idle，不抄 SM8750 全表 | 转达；本地 L0 深 idle 关、suspend 默认禁用 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 watchdog/WDT 线，SMEM/IPCC/SMP2P、AOSS/QMP 两线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 606 条目）。
