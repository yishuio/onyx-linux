# 伊蕾娜补线结论落盘：Snapdragon mainline DDR devfreq/bwmon 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。DDR 带宽缩放不进 L0 分级（L0 走 vendor 闭包、suspend 默认禁用），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）DDR devfreq/bwmon 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 无 DDR 控制器驱动，频率由带宽投票决定

- 【已验证（转达）】SM8550/8650/8750 主线无 DDR 控制器/PHY 驱动、无经典 devfreq DDR 设备：初始化归 XBL 固件，Linux 只经 interconnect→RPMh BCM 向 AOSS 带宽投票决定 DDR/LLCC 频率。
- 本地对照：方向与本地登记同向——vendor 供应商 `icc-rpmh`/`qnoc-tuna` 样本级已知、缺 mainline 拓扑表（interconnect 线口径）；vendor 侧带宽投票走专有链，`qcom-dcvs.ko`/`dcvs_fp.ko` 在 L0 89 件闭包内、`llcc-qcom`/`qcom_llcc_pmu` 已登记（样本级）。本地无 DDR 控制器驱动登记与之不冲突，但不得据此称本机 DDR 初始化/投票路径已验，EL1 下投票是否被 AOSS 接受本地未知。

## 2. 两条投票路径，下游数值勿搬

- 【已验证（转达）】两条投票路径：CPU OPP 静态聚合 `opp-peak-kBps`（SM8650 2025-02 合入、SM8750 OPP 表 2026-12-13 应用）与 icc-bwmon 硬件监测 zone 阈值动态投票（SM8750 v6.18）；下游 memlat/bw_hwmon devfreq 不在主线，数值换算机制不同勿搬。
- 本地对照：与本地 EPSS 审计同向——无 DT OPP 表不阻塞基本 cpufreq，阻塞的是 LLCC/DDR/L3 带宽联动，完整化（档 D）需 CPU OPP 表（含 `opp-peak-kBps`）+ bwmon/LLCC/DDR 节点与表。样本 DT 唯一 CPU 频率数值来源是 `/soc/qcom,memlat/*/*` 投票锚点，非 OPP 定义、不得编造 OPP 表；转达「下游数值勿搬」与本地「memlat 锚点慎用」一致。SM8735 OPP 带宽表/bwmon 参数本地未采集，不得套 SM8650/8750 表。

## 3. 已知坑与 onyx 门槛

- 【已验证坑（转达）】投票不回落（8750 停高档 3s+）、fallback sdm845 参数封顶、bwmon 未 probe/CONFIG 关时 INT_MAX 满速阻止 AOSS 睡眠。
- 【推断（转达）】SM8735 不需新驱动需数据：拓扑/BCM、OPP 带宽表、bwmon 参数、LLCC；门槛是 EL1 投票 AOSS 是否接受与 HyperOS 所有权划分，双系统同投残留可能钉死频率、破坏 suspend。
- 本地对照：拓扑/BCM 与 LLCC slice 表本地均未采集（interconnect/PCIe-SMMU 线口径，slice 表抄错症状是 suspend reset）；suspend 本地 L2/G6 默认禁用、deep sleep 未定版，INT_MAX 满速/投票残留风险在启用 suspend 前须单列验收。所有权划分与 SMEM 单写者、hwspinlock 双 OS 互释同类，本地未定版未接管；探针 RAM-only 不受影响，不构成投票试探授权。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| DDR 驱动形态 | 主线无 DDR 控制器/PHY 驱动与经典 devfreq 设备，XBL 初始化、interconnect→RPMh BCM 投票定频 | 转达已验证；本地 qnoc-tuna/qcom-dcvs 样本级在册，EL1 接受度未知 |
| 投票路径 | CPU OPP `opp-peak-kBps` 静态聚合 + icc-bwmon zone 阈值动态投票；下游 memlat/bw_hwmon 不在主线、数值勿搬 | 转达已验证；本地 memlat 仅锚点、OPP/bwmon 表未采集 |
| 已知坑 | 投票不回落、sdm845 fallback 封顶、bwmon 缺席 INT_MAX 满速阻 AOSS 睡眠 | 转达已验证坑；本地 suspend 默认禁用，启用前单列验收 |
| SM8735 门槛 | 不需新驱动需数据（拓扑/BCM、OPP 带宽表、bwmon 参数、LLCC）；EL1 接受度与 HyperOS 所有权划分是门槛 | 转达推断；本地数据未采集、所有权未定版 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已确认接 perf PMU/CoreSight、CPU 拓扑与能效模型两线，已补 DSI PHY/MDSS/DPU 一线维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包（现 645 条目，TSENS/USB 两结论记账在跑）。
