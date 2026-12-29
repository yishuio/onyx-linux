# 伊蕾娜补线结论落盘：Snapdragon mainline SPMI/PMIC 仲裁器现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。SPMI 主线化不进 L0 分级（L0 走 vendor 闭包），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）SPMI/PMIC 仲裁器线回传结论，2026-12-25 下午经连接对话转达（她已核对 609 条目版研究包），**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 驱动框架成熟，门槛在平台数据与所有权

- 驱动框架成熟，三代（SM8550/8650/8750）已接入；门槛是 onyx PMIC 型号/SID 清单、EL1 可见性与 APID 所有权、双写避免（转达）。
- **口径修正**：本地样本已登记 PMIC 形态——基底 `spmi@c42d000/pmk8550@0/pon_hlos@1300/pwrkey`，vendor 件 `pm8941-pwrkey`，DT 供应商缺口含 `qcom-spmi-pmic`、`spmi-pmic-arb`、`clk-rpmh`、`rpmh-regulator`，另有 `pinctrl-spmi-gpio/mpp`（`docs/kernel/L0_RUNTIME_PREREQ_2026-12-25.md`，与 `ELAINA_POWERDOMAIN_IRQ_2026-12-25.md`、`ELAINA_PINCTRL_TLMM_2026-12-25.md` 同口径）。即 PMIC 节点/供应商形态样本级已知，不得称 PMIC 型号完全未知；但 SID 清单、APID 所有权、EL1 可见性本地均未采集/未验，不得称有现成主线数据表，样本≠本机等同（U1 未证）。

## 2. APID 写错外设是整机崩，不是报错

- APID 写不属于 APPS 的外设不是报错而是整机崩，DTS 子节点必须分级、逐个确认所有权；SID 同型号不同平台可不同，不可照抄（转达）。
- 本地对照：与 `ELAINA_WATCHDOG_2026-12-25.md`「节点写成可用致 external abort、默认 reserved」、`ELAINA_SMEM_IPCC_SMP2P_2026-12-25.md`「outbound 单写者所有权」同属所有权类整机级风险；本地 DTS 子节点分级/所有权确认未实施，探针/L0 不依赖 SPMI 主线节点，不构成提前试写外设的授权。所有权逐个确认前，不得把样本子节点整表照抄进主线 DTS 并置为可用。

## 3. 三通道分工不同，别混

- SPMI、PMIC GLINK、RPMh 三通道分工不同，别混（转达）：SPMI 是 AP 直达 PMIC 外设的仲裁总线，PMIC GLINK 是 ADSP 侧电池/充电/Type-C 服务通道，RPMh 是电源域/regulator/clock/interconnect 投票通道。
- 本地对照：与 `ELAINA_RPMH_2026-12-25.md`「rpmhpd/regulator/clk-rpmh/BCM 全经 RPMh 投票」、电源预备「PD 经 ADSP charger_pd、MCA↔ADSP glink」同口径；本地 L0 只读遥测+guard、不改充电/JEITA 不变，三通道的 onyx 资源 ID/所有权均未采集。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 驱动/门槛 | 框架成熟、三代已接入；门槛在 PMIC 型号/SID、EL1 可见性、APID 所有权 | 转达；本地 pmk8550 形态样本级已知，SID/APID/EL1 未采集未验 |
| APID 风险 | 写错外设整机崩非报错；子节点分级逐个确认，SID 不可照抄 | 转达；本地未实施、未试写 |
| 通道分工 | SPMI/PMIC GLINK/RPMh 分工不同别混 | 转达；本地同口径，资源 ID 未采集 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 PON/按键与重启原因线，RTC、TCSR 两线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 611 条目）。
