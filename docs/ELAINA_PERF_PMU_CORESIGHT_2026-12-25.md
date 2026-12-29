# 伊蕾娜补线结论落盘：Snapdragon mainline perf PMU 与 CoreSight 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。perf/CoreSight 不进 L0/L1 功能面，不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）perf PMU 与 CoreSight 线回传结论，2026-12-25 下午经连接对话转达（她以研究包 648 条目版为基准），**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. CPU PMU 通用路径

- 【已验证（转达）】CPU PMU 通用 `arm,armv8-pmuv3` + `arm_pmuv3`，DTS 基本只中断；SM8650 2025-02 GIC 4 cells PPI partitions 异构数据问题。私有事件表查不到，SPE VM 通常不可用勿预设。
- 本地对照：stock 与 fragment config 均 `CONFIG_ARM_PMU=y`、`CONFIG_ARM_PMUV3=y`、`CONFIG_HW_PERF_EVENTS=y`（artifacts/kmi-*/config.* 实查），候选内核侧 PMU 框架在册；但 onyx PMU 节点 compatible/中断 cells/PPI 分区本地未逐项登记、未验，不得按 SM8650 异构数据预设，也不得称 PMU 已可用。SPE 本地无登记，不预设。

## 2. L2/LLCC 专用 PMU 查不到

- 【查不到（转达）】SM8550/8650/8750 L2/LLCC 专用 PMU（`qcom_l2`/`l3` 是 Centriq），手机靠 CPU architected L2D/LL_CACHE 间接。
- 本地对照（口径区分）：vendor 样本有 `qcom_llcc_pmu.ko`（DT 字符串 `qcom,llcc-pmu-ver2`）与 `qcom-pmu-lib.ko`（`qcom,pmu`）在 L0 runtime prereq 清单登记，属 vendor 下游模块形态，与转达「mainline 无 L2/LLCC 专用 PMU」不矛盾；不得把 vendor 模块当 mainline 驱动就绪，也不得反称本地无 LLCC PMU 形态。mainline 路径维持 CPU architected 事件间接观测（转达口径）。

## 3. CoreSight 缺 DTS 拓扑与电源域

- 【源码依据（转达）】CoreSight 缺的是 DTS 拓扑与电源域非驱动：8650 ETE+funnel+ETF、8750 APSS ETM sysreg+replicator+funnel+TMC 2026-12 v4；cluster LPM 时 funnel 不可达是头号坑。
- 本地对照：stock/fragment 均 `# CONFIG_CORESIGHT is not set`，候选内核未启用 CoreSight；vendor `coresight` 模块仅在 GPU/kgsl 闭包独有 6 件中登记（样本级），拓扑/电源域/EL1 MMIO 可见性本地均未采集未验。8650/8750 拓扑为他代先例，不得套 onyx。

## 4. onyx 推断与顺序

- 【推断（转达）】onyx CPU PMU 先行、CoreSight 后置默认不描述，EL1 MMIO 未证盲描会 probe 访问未映射/未上电；Gunyah PMU/CoreSight 策略查不到。
- 本地对照：与本地纪律一致——未定版前不描述 CoreSight 节点、不盲 probe；CPU PMU 即使先行也须先核 onyx 节点/中断登记与 EL1 可见性，探针判读不依赖 perf/trace。Gunyah 策略本地同为未知，不得预设 EL1 可直达。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| CPU PMU | 通用 `arm,armv8-pmuv3`+`arm_pmuv3`，DTS 基本只中断；8650 GIC 4 cells PPI partitions 异构坑 | 转达已验证；本地 config PMUV3=y 在册，节点/中断未登记未验 |
| 私有事件/SPE | 私有事件表查不到，SPE VM 通常不可用勿预设 | 转达已验证/查不到；本地无登记不预设 |
| L2/LLCC PMU | mainline 无专用 PMU（qcom_l2/l3 属 Centriq），靠 CPU architected 间接 | 转达查不到；本地 vendor qcom_llcc_pmu 样本级在册，非 mainline 就绪 |
| CoreSight | 缺 DTS 拓扑与电源域非驱动；8650 ETE+funnel+ETF、8750 ETM sysreg+replicator+funnel+TMC v4；cluster LPM funnel 不可达头号坑 | 转达源码依据；本地 CORESIGHT 未启用，拓扑/电源域/EL1 未验 |
| onyx 顺序 | CPU PMU 先行、CoreSight 后置默认不描述；Gunyah 策略查不到 | 转达推断；本地未定版不描述、不盲 probe |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 Adreno GMU/GPU devfreq 一线，与 thermal cooling、USB PHY 维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包（现 649 条目）。
