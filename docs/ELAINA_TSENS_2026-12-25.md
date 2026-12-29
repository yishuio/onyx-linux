# 伊蕾娜补线结论落盘：Snapdragon mainline TSENS 热传感器现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。TSENS 不改热分级（L0 只读遥测+guard、不改 trip），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）TSENS 热传感器线回传结论，2026-12-25 下午经连接对话转达（她已核对 644 条目版研究包为基准），**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. qcom-tsens 成熟，近代平台靠 v2 fallback

- 【已验证（转达）】qcom-tsens 成熟、近代平台 TSENS v2 靠 fallback，新 SoC 多为 compatible+DTS 数据工程。
- 【源码依据（转达）】v2 自校准不需 qfprom cell，CPU DCVS 闭环在 LMH+EPSS，Linux 只留 critical（SM8650 删 CPU passive、SM8750 trip 仅 warning）。
- 本地对照：方向与本地登记同向——样本 DTB 温控骨架完整（64 个 thermal zone、TSENS×4、cooling-maps 87 条），TSENS 映射本地样本已实测（tsens0..3 共 39 区索引表在册），EPSS 四频率域已登记、OPP/电压由硬件/固件侧管理（调频/热管理线口径修正）。校准值与 LMH 阈值本地仍未知；SM8735 专属 compatible 主线未见，v2 fallback 是否覆盖本机未验，引用带转达限定，不得称 mainline 数据表就绪。

## 2. onyx 姿势：critical-only，不抄下游降频表

- 【推断（转达）】onyx 直接采用 critical-only，不抄下游降频表；实例/映射/SPI/max-reset 必须下游 DT。
- 本地对照：与本地纪律一致——L0 只读遥测+guard、不改 trip，battery-guard 未武装、阈值待标定（G-C2/G-C3），125 °C 占位 trip 须逐通道剔除、清洗未实施。实例/映射本地样本级在册，SPI/max-reset 本地未登记；板级 NTC 区由 dtbo overlay 注入，UEFI DT 透传丢 overlay 时板级热区整体缺失、guard 须 fail-closed。critical-only 本地未定版未实施，不构成改 trip 授权。

## 3. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| TSENS 框架 | qcom-tsens 成熟，近代 v2 靠 fallback，新 SoC 为 compatible+DTS 数据工程 | 转达已验证；本地 TSENS×4/39 区映射样本级在册，SM8735 compatible 未验 |
| DCVS 闭环 | v2 自校准不需 qfprom cell，闭环在 LMH+EPSS，Linux 只留 critical | 转达源码依据；本地 EPSS 四域已登记，校准/LMH 阈值未知 |
| onyx 姿势 | critical-only，不抄下游降频表；实例/映射/SPI/max-reset 须下游 DT | 转达推断；本地 L0 不改 trip，SPI/max-reset 未登记，未定版未实施 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜 DDR devfreq/bwmon 线在跑，已补 perf PMU/CoreSight、CPU 拓扑与能效模型两线维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包（现 644 条目）。
