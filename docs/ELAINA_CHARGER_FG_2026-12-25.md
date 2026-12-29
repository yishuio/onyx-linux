# 伊蕾娜补线结论落盘：Snapdragon mainline PMIC charger/fuel gauge 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。charger/FG 不改电源分级（遥测+guard L0 IN 待标定，suspend/快充 OUT），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）PMIC charger/fuel gauge 线回传结论，2026-12-25 下午经连接对话转达（她已核对 640 条目版研究包为基准），**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 近代手机无 SPMI 直驱 charger/FG，走 pmic-glink + battmgr

- 【已验证（转达）】近代手机 mainline 无 SPMI 直驱 charger/FG，走 pmic-glink + qcom_battmgr，逻辑在 ADSP charger_pd/QBG 固件；零售 ishtar 有 ADSP 后 battery/USB/UCSI 出现先例。
- 本地对照：方向与本地登记同向——PD 协商经 ADSP charger_pd、MCA↔ADSP glink 启用（POWER_PREP）；charger_pd 是 ADSP 固件内 PDR 服务、消费方是 pmic_glink/UCSI，不是 adsprpcd 实例（AUDIO_HPD2 复核）。本地 H-PD-2 仍 BLOCKED、阻塞为「有件、无 onyx 数据」，ADSP 拉起与 PDR UP 时序未验；ishtar 先例为他机零售实证，不得冒充 onyx 验证。qcom_battmgr/QBG 本地形态未登记，SPMI 直驱有无本地未独立核查，引用带转达限定。

## 2. 90W 非 mainline 目标，先 PD；最大风险是状态机所有权

- 【推断（转达）】90W 非 mainline 目标，先 PD 9/15V；最大风险是状态机所有权（guest 只观测 vs 主 VM 自拉全链）、残留限流与插电 suspend。
- 本地对照：与本地分级一致——快充 L2 末单独评审、L0/L1 OUT，无线排除，suspend L2/G6 默认禁用（电源线）；电池 `O10U_7550mah_90w` 7550 mAh 为本机登记，90W 私有快充 mainline 无路径与显示/电源线转达同口径。状态机所有权与本地所有权类风险面同类（SMEM 单写者、SDAM 共享状态等，只报未编号）；guest 只观测 vs 主 VM 自拉全链本地未定版，残留限流/插电 suspend 本地未采集未验。battery-guard 未武装、阈值待标定（G-C2/G-C3），本地未实施任何充电控制，不构成试写授权。

## 3. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| charger/FG 形态 | 无 SPMI 直驱，走 pmic-glink + qcom_battmgr，逻辑在 ADSP charger_pd/QBG | 转达已验证；本地 charger_pd/PDR 形态已登记，battmgr/QBG 未登记、H-PD-2 BLOCKED |
| 零售先例 | ishtar ADSP 后 battery/USB/UCSI 出现 | 转达已验证；他机先例，不得冒充 onyx |
| onyx 姿势 | 90W 非目标，先 PD 9/15V；风险在状态机所有权/残留限流/插电 suspend | 转达推断；本地快充/suspend OUT，所有权未定版，未实施 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已接补线 USB Type-C/PD、TSENS 热传感器、DDR devfreq/bwmon 三线并行，回传后另行落盘核对；本文档待下批批量记账入包（现 640 条目）。
