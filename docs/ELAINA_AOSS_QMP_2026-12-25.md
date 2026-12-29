# 伊蕾娜补线结论落盘：Snapdragon mainline AOSS/QMP 低功耗子系统现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。AOSS/QMP 主线化不进 L0 分级（L0 走 vendor 闭包、深睡关闭），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）AOSS/QMP 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。
- 命名注意：此处 QMP 指 AOP 侧 QMP mailbox 通道，与本地登记的 QMP PHY（UFS `phy-qcom-ufs-qmp-v4-niobe`、USB ssusb-qmp）是不同子系统，不得混同。

## 1. 驱动成熟，缺平台数据

- `qcom_aoss` 驱动长期 mainline，三代 compatible 在上游；SM8735 缺 compatible/节点/mailbox 等平台数据（转达）。
- 本地对照：样本形态已登记——`qcom,qmp`→`qcom,aoss-qmp`（`power-controller@c300000`），基座供应商节点 status 在册（`docs/kernel/L1_WIFI_DT_WPSS_2026-12-25.md`）；vendor `qcom_aoss` 在 L1 WiFi 闭包（77 件）与显示/触控闭包清单内。候选 fragment/stock `CONFIG_QCOM_AOSS_QMP` 未设，即要用须靠 vendor 模块。不得称节点完全未知，也不得称有现成主线数据表；样本≠本机等同（U1 未证）。

## 2. 三件事分清：QMP / cpuidle / SoC 深睡

- QMP 只是 AOP 侧信道，cpuidle 走 PSCI，SoC 深睡（CXSD/AOSD/DDR）是 RPMh 投票清零后硬件自动进入，Linux 无直接调用；深睡不进通常是某投票没清（转达）。
- 本地对照：与 `ELAINA_CPUIDLE_2026-12-25.md`（cpuidle 走 PSCI/OSI）、`ELAINA_RPMH_2026-12-25.md`（投票经 RPMh、TCS 写错睡醒投票失效）同口径。本地 L0 深 idle 关闭、suspend L2/G6 默认禁用（`docs/hardware/POWER_PREP_2026-12-25.md`），深睡路径不构成提前开启的授权；投票清零清单本地未采集。

## 3. 验收看 residency，零售深睡脆弱

- 验收看 `qcom_stats` residency 而非 suspend 返回；零售 SM8750 s2idle 深睡有实证但脆弱（LLCC ways 表错误 suspend reset、DSI PHY 时钟钉 xo.lvl）（转达）。
- 本地对照：LLCC slice 表抄错 suspend reset 与 `ELAINA_PCIE_SMMU_2026-12-25.md` 同口径，SM8750 数值不得套 onyx；`qcom_stats` 本地未采集、residency 验收未入 G6 清单。s2idle 深状态排最后与 cpuidle 分级一致。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 驱动 | `qcom_aoss` 长期 mainline、三代 compatible 在上游 | 转达；本地样本节点/vendor 模块已登记 |
| 平台数据 | SM8735 compatible/节点/mailbox 缺 | 转达；本地 `aoss-qmp@c300000` 样本级已知、U1 未证 |
| 职责划分 | QMP=AOP 信道、cpuidle=PSCI、深睡=RPMh 投票清零硬件自动 | 转达；本地 suspend 默认禁用 |
| 验收 | 看 `qcom_stats` residency；零售 s2idle 深睡脆弱 | 转达；本地未采集、未入 G6 清单 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 RTC/PMIC RTC 线，SMEM/IPCC/SMP2P、watchdog 两线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 607 条目）。
