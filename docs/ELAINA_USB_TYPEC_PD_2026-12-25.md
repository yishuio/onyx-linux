# 伊蕾娜补线结论落盘：Snapdragon mainline USB Type-C/PD 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。Type-C/PD 不改分级（USB gadget+SSH L0 IN，快充/suspend OUT），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）USB Type-C/PD 线回传结论，2026-12-25 下午经连接对话转达（她已核对 644 条目版研究包为基准），**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 近代手机非 AP tcpm 直驱，PD 状态机在固件

- 【已验证（转达）】近代手机非 AP tcpm 直驱，而是 PMIC GLINK+ucsi_glink+altmode+battmgr，PD 状态机在固件（SM8650 明写 aDSP 提供）；ishtar 真机 ADSP 后 battery/USB/UCSI 出现、peripheral 可用。
- 本地对照：方向与本地登记同向——PD 协商经 ADSP charger_pd、MCA↔ADSP glink 启用，charger_pd 消费方是 pmic_glink/UCSI（charger/FG 线、AUDIO_HPD2 复核）。本地 H-PD-2 仍 BLOCKED（有件、无 onyx 数据），ADSP 拉起与 PDR UP 时序未验；ishtar 先例为他机零售实证，不得冒充 onyx 验证。L0 走 vendor 闭包 dwc3-msm、gadget+SSH 为强标记，与 mainline UCSI 路径是两层口径，不得混同。

## 2. suspend 插拔坑与 onyx 推进顺序

- 【已验证坑（转达）】suspend 插拔 GLINK 中断致 dwc3 reset，freezable wq 系列 2026-12 对照 5/5 无复位但合入未确认。
- 【推断（转达）】onyx 顺序固件可见→UCSI→peripheral→保守 PD sink→普通 OTG，不先 90W/反向/DP。
- 本地对照：与本地分级一致——suspend L2/G6 默认禁用、快充 L2 末单独评审、L0/L1 OUT，DP alt mode 后置（UFS/USB 线：UCSI mux 竞态、s2idle 拔 USB 复位修复未确认合入）。freezable wq 系列本地未核、合入未确认不得当已修复；保守 PD sink/OTG 顺序本地未定版未实施，状态机所有权（guest 只观测 vs 主 VM 自拉全链）未定版，不构成试写授权。

## 3. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| Type-C/PD 形态 | 非 AP tcpm 直驱，走 PMIC GLINK+ucsi_glink+altmode+battmgr，状态机在固件/aDSP | 转达已验证；本地 charger_pd/UCSI 形态已登记，H-PD-2 BLOCKED |
| 零售先例 | ishtar ADSP 后 battery/USB/UCSI 出现、peripheral 可用 | 转达已验证；他机先例，不得冒充 onyx |
| suspend 坑 | 插拔 GLINK 中断致 dwc3 reset，freezable wq 对照 5/5 无复位、合入未确认 | 转达已验证；本地 suspend 默认禁用，未核未实施 |
| onyx 顺序 | 固件可见→UCSI→peripheral→保守 PD sink→普通 OTG，不先 90W/反向/DP | 转达推断；本地快充/suspend/DP 后置，所有权未定版 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜 DDR devfreq/bwmon 线在跑，已补 perf PMU/CoreSight、CPU 拓扑与能效模型两线维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包（现 644 条目）。
