# 伊蕾娜补线结论落盘：cpuidle/AOSS 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。cpuidle/AOSS 主线化不进 L0 分级（L0 走 vendor 闭包、深 idle 关闭），不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_CPUIDLE_2026-12-25.md` 与 `docs/ELAINA_AOSS_QMP_2026-12-25.md` 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）cpuidle/AOSS 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 686 条目版为基准核对；只核查、未提交任何东西。
- **重要更正（转达）**：onyx-v-oss Makefile 显示 tuna 是 onyx base DT（`tuna.dtb`/`tuna7.dtb` + `onyx-sm8735-overlay.dtbo`，`CONFIG_ARCH_TUNA`），kera 为 vendor 侧（kera-* boards、`kera-qupv3.dtsi`）。此前「kera 非 tuna」修正为 tuna base + onyx overlay、kera 数据供参考。本地对照：与本地 tuna 系供应商命名同向、本地登记不改；onyx-v-oss 本地未核未采用，不认定代号定版、不套写 kera 数值，旧文档「关系未判别」以本更正为最新转达口径（append-only，不改原件）。
- 命名注意：此处 QMP 指 AOP 侧 QMP mailbox 通道，与本地登记的 QMP PHY（UFS/USB）是不同子系统，不得混同。

## 1. cpuidle/AOSS 深查要点

- 【已验证（转达）】cpuidle-psci + OSI、suspend-param、QMP side channel、CXSD/AOSD 深睡为投票清零结果、qcom_stats residency 验收；sync_state/xo.lvl/LLCC ways 坑。
- 本地对照：与概览线同口径——cpuidle 走 PSCI/OSI、QMP 只是 AOP 侧信道、SoC 深睡是 RPMh 投票清零后硬件自动进入、验收看 `qcom_stats` residency。本地样本实测已登记 OSI 层次与 suspend-param 原值（`cluster-pd` 三态、`cpu-pd0..7`、per-cluster 两态含 latency/min-residency），不得称拓扑/suspend-param 完全未知；但 latency/residency 未逐项转录复核、样本≠本机等同（U1 未证）。样本 `qcom,aoss-qmp`（`power-controller@c300000`）形态已登记、vendor `qcom_aoss` 在闭包清单内，候选 config 未设即要用靠 vendor 模块。sync_state/xo.lvl/LLCC ways 坑与既有 interconnect/电源域/SMMU 口径同向（consumer 未齐零投票、DSI PHY 时钟钉 xo.lvl、LLCC 表抄错 suspend reset），三代数值不套 SM8735。`qcom_stats` 本地未采集、residency 验收未入 G6 清单；投票清零清单本地未采集。

## 2. SM8735 数据查不到与本地分级

- 【查不到（转达）】8735 idle-states/AOSS 数据。
- 本地对照：转达查不到指公开主线数据面；本地样本值已登记（见上），两者不冲突，不得称本地完全未知，也不得称有现成主线数据表。UEFI/Gunyah 下 PSCI 暴露与 OSI 可用性本地未验，不得假设样本 `smc` 形态在 Mu-Silicium 路径原样成立，探针判读不依赖深 idle。L0/M1 深 idle 关闭、suspend-to-RAM 为 L2/G6 单独立项默认禁用不变，深睡路径不构成提前开启的授权。

## 3. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 平台代号更正 | tuna 为 onyx base DT + onyx overlay，kera 为 vendor 侧参考 | 转达更正；与本地 tuna 命名同向，onyx-v-oss 未核未采用 |
| 框架/职责 | cpuidle-psci+OSI、QMP side channel、CXSD/AOSD 为投票清零结果 | 转达已验证；本地样本 OSI/suspend-param 已登记、U1 未证 |
| 验收/坑 | qcom_stats residency 验收；sync_state/xo.lvl/LLCC ways 坑 | 转达已验证；本地未采集、未入 G6 清单 |
| SM8735 数据 | 8735 idle-states/AOSS 数据查不到 | 转达查不到（公开面）；本地样本值在册、非主线数据表 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 watchdog/hwspinlock、SPMI、RTC/TCSR 三线深查维持并行，回传后另行落盘核对；本文档待下批批量记账入包。
