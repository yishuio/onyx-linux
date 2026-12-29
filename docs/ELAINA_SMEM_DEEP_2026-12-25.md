# 伊蕾娜补线结论落盘：SMEM/IPCC/SMP2P 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。SMEM/IPCC/SMP2P 主线化不进 L0 分级（L0 走 vendor 闭包），不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_SMEM_IPCC_SMP2P_2026-12-25.md` 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）SMEM 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 686 条目版为基准核对；只核查、未提交任何东西。
- **重要更正（转达）**：onyx-v-oss Makefile 显示 tuna 是 onyx base DT（`tuna.dtb`/`tuna7.dtb` + `onyx-sm8735-overlay.dtbo`，`CONFIG_ARCH_TUNA`），kera 为 vendor 侧（kera-* boards、`kera-qupv3.dtsi`）。此前「kera 非 tuna」修正为 tuna base + onyx overlay、kera 数据供参考。本地对照：与本地 tuna 系供应商命名同向、本地登记不改；onyx-v-oss 本地未核未采用，不认定代号定版、不套写 kera 数值，旧文档「关系未判别」以本更正为最新转达口径（append-only，不改原件）。

## 1. SMEM/IPCC/SMP2P 深查要点

- 【已验证（转达）】`qcom,smem` + TCSR hwlock3、IPCC、SMP2P v2 irqchip-state early-attach、EL1 stage-2/XPU；kera SMEM `0x81d00000` 2MiB no-map。
- 本地对照：与概览线同口径——三驱动成熟、门槛在数值与 EL1 可见性，SMP2P v2+irqchip-state 为 remote 预启动 early-attach 设计、前提 SMEM 在 EL1 可见。本地样本形态已登记 `smem_region@81d00000` 2 MiB、`qcom,smem`、no-map，与转达 kera SMEM 地址/大小/no-map 一致——这是样本级一致性登记，不构成 kera 数值套写 onyx 定版的依据（样本≠本机等同，U1 未证）。vendor `smem` 在 L0 供应商闭包内、`qcom_hwspinlock` 为其 softdep 前置（softdep insmod 不消费）；候选 stock `QCOM_SMEM` 未设、`QCOM_SMEM_STATE=y`，传输层走 vendor 模块。TCSR hwlock3 与既有 hwspinlock 口径（SMEM 固定用 3 号锁）同向，本地 TCSR 节点/锁号数值未登记。EL1 stage-2 映射/XPU 本地未验，EL1 为推断非实测；UEFI 交接 ADSP 状态未知，不得预设 early-attach 路径成立。UEFI 内存图与 DT reserved-memory 须对齐，本地全表已登记、运行时 FDT diff 待探针回报。

## 2. tuna/onyx 数据查不到

- 【查不到（转达）】tuna/onyx SMEM/IPCC/SMP2P 表、Gunyah assignment。
- 本地对照：本地 SMEM 节点形态样本级已知（见上），不得称完全未知；但 IPCC/SMP2P 边表、outbound 单写者所有权清单、Gunyah assignment 本地同样未采集。共存场景 outbound SMP2P 单写者所有权未定版前不得默认接管。

## 3. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 平台代号更正 | tuna 为 onyx base DT + onyx overlay，kera 为 vendor 侧参考 | 转达更正；与本地 tuna 命名同向，onyx-v-oss 未核未采用 |
| 驱动/机制 | `qcom,smem`+TCSR hwlock3、IPCC、SMP2P v2 early-attach、EL1 stage-2/XPU | 转达已验证；本地 EL1 可见性未验、交接状态未知 |
| kera SMEM | `0x81d00000` 2MiB no-map | 转达；与本地样本登记一致，样本级、不套写定版 |
| tuna/onyx 数据 | SMEM/IPCC/SMP2P 表、Gunyah assignment 查不到 | 转达查不到；本地节点形态已知、边表/assignment 未采集 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 watchdog/hwspinlock、SPMI、RTC/TCSR 三线深查维持并行，回传后另行落盘核对；本文档待下批批量记账入包。
