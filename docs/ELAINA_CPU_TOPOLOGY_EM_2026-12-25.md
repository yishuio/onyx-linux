# 伊蕾娜补线结论落盘：Snapdragon mainline CPU 拓扑与能效模型现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。CPU 拓扑/能效模型不进 L0 分级（L0 走 vendor 闭包、只读遥测+guard、不改 trip），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）CPU 拓扑与能效模型线回传结论，2026-12-25 下午经连接对话转达（她以研究包 645 条目版为基准），**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 框架成熟，数值是难点

- 【已验证（转达）】框架成熟、数值是难点：`capacity-dmips-mhz` + `dynamic-power-coefficient` + cpufreq OPP，EAS EM+PELT 选核、schedutil 选频；capacity 归一 1024 全有全无，漏一核回落。
- 本地对照：样本 DT 已登记 cpu-map 4 簇 2+3+2+1（cluster0=cpu0/1、cluster1=cpu2/3/4、cluster2=cpu5/6、cluster3=cpu7）与四频率域（域序≠簇序），`qcom,cpufreq-epss` 四域、无 DT OPP 表样本级在册；`capacity-dmips-mhz` 样本值 cpu0–6=1024、cpu7=1157，prime 3.2064 GHz。均为样本级、U1 本机等同未证，不得当 mainline 数据表就绪；`dynamic-power-coefficient` 本地未登记。

## 2. 厂商初始值不可信

- 【已验证（转达）】厂商初始值不可信：SM8550 原始值 quite inaccurate 致游戏误派 A510，2026-01 Odin2 功率计实测修正已 Applied（cap 326/693/1024、coeff 低估约 2.5 倍）；SM8650 capacity 2026-06 基准推翻（A720 1792→2909、X4 1894→3591，v3 评审合入未确认）。
- 本地对照：样本 capacity 除 prime 外全为 1024、梯度几乎拉平，与转达「厂商初始值不可信」同向——本地值只能作登记锚点，不得直接当 EAS 能效模型数值定版，更不得按 SM8550/8650 修正值套 SM8735。本地无功率计实测，数值定版须真机基准后单独立项。

## 3. SM8735 推断与查不到项

- 【推断（转达）】SM8735 无小核：1×X4@3.2 + 3×A720@3.0 + 2×@2.8 + 2×@2.0 四档，七核同微架构梯度平缓，EAS 收益/误派代价小，2.0 档 A720 当小核须实测；域划分先于数值，宁粗糙梯度正确勿抄相邻表。
- 【查不到（转达）】SM8735 DTS/capacity/power/cpufreq 域/cpu-map 全部数值公开查不到。
- 本地对照：四档频率与 2+3+2+1 簇形、prime 3.2064 GHz 样本登记方向一致，但各档频率/微架构归属本地未逐核实测，不得把转达推断写成本地已定拓扑；「域划分先于数值」与本地 EPSS 审计口径一致（域表样本级在册、OPP/capacity 数值未定版）。L0 不依赖 EAS 数值，探针 RAM-only 不受影响，不构成调频/选核试探授权。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 框架 | capacity + dynamic-power-coefficient + OPP，EAS EM+PELT 选核、schedutil 选频，capacity 归一 1024 全有全无 | 转达已验证；本地 cpu-map/四域/capacity 样本级在册，coeff 未登记 |
| 厂商初始值 | SM8550 原始值致误派、功率计实测修正已 Applied；SM8650 capacity 基准推翻、v3 合入未确认 | 转达已验证；本地样本值近拉平、只作锚点，不得套相邻表 |
| SM8735 形态 | 无小核四档（1×3.2+3×3.0+2×2.8+2×2.0），梯度平缓，域划分先于数值 | 转达推断；本地簇形/prime 方向一致，各档未逐核实测 |
| 公开数值 | SM8735 DTS/capacity/power/域/cpu-map 数值查不到 | 转达查不到；本地样本登记不等于公开/mainline 数据 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 thermal cooling 一线，与 perf PMU/CoreSight、DSI PHY/MDSS/DPU 维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包（现 647 条目）。
