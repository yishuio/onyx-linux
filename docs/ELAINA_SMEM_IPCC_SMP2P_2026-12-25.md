# 伊蕾娜补线结论落盘：Snapdragon mainline SMEM/IPCC/SMP2P 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。SMEM/IPCC/SMP2P 主线化不进 L0 分级（L0 走 vendor 闭包），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）SMEM/IPCC/SMP2P 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西；研究包 607 条目版她已核对。

## 1. 驱动成熟，门槛在数值与 EL1 可见性

- 三驱动成熟且 SoC 无关，SM8735 大概率只需 DTS 数值；门槛是全部数值公开查不到、EL1 VM 能否拿到 SMEM/TCSR/IPCC 的 stage-2 映射、共存时 outbound SMP2P 单写者所有权（转达）。
- 本地对照：样本形态已登记——`smem_region@81d00000` 2 MiB、`qcom,smem`、no-map（`docs/hardware/RESERVED_MEM_2026-12-24.md`，两份 reserved-memory 逐项一致）；vendor `smem` 在 L0 供应商闭包内、`qcom_hwspinlock` 为其 softdep 前置（`docs/kernel/L0_SUPPLIER_CLOSURE_V3_2026-12-25.md`，softdep insmod 不消费）。候选 stock `QCOM_SMEM` 未设、`QCOM_SMEM_STATE=y`，即传输层走 vendor 模块。不得称节点完全未知，也不得称有现成主线数值表；样本≠本机等同（U1 未证），EL1 stage-2 映射本地未验。

## 2. SMP2P v2 与 early-attach

- SMP2P v2 + irqchip-state 2026-03 已合入，正为 remote 预启动 early-attach 设计；前提是 SMEM 在 EL1 可见（转达）。
- 本地对照：与 `ELAINA_REMOTEPROC_SCM_2026-12-25.md` 同口径——UEFI 下 Gunyah 预启动状态（冷启动 vs early-attach）是最大不确定点，本地 ADSP 交接状态同为未知；early-attach 漏边沿事件坑已记。SMEM EL1 可见性未证前不得预设 early-attach 路径成立。

## 3. 内存图对齐与双系统切换

- UEFI 内存图与 DT reserved-memory 必须对齐，否则分配器踩坏 SMEM 堆；双系统切换后 SMEM 无自愈（转达）。
- 本地对照：reserved-memory 全表已登记（固定 reg 44 项 + 动态池 11 项），动态池 UEFI 交接时尚未分配、内存图不得预先标死、内核须按 DT 分配（`docs/hardware/RESERVED_MEM_2026-12-24.md`）；运行时 FDT 与样本表 diff 是探针 stage-1 回报项，尚未采集。双系统切换 SMEM 状态本地未验，不构成提前切换的授权。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 驱动 | 三驱动成熟、SoC 无关，大概率只需 DTS 数值 | 转达；本地样本节点/vendor 模块已登记 |
| 门槛 | 数值查不到、EL1 stage-2 映射、outbound 单写者所有权 | 转达；本地 EL1 可见性未验 |
| SMP2P v2 | 2026-03 合入，为 early-attach 设计，前提 SMEM EL1 可见 | 转达；本地交接状态未知 |
| 内存图 | UEFI 内存图与 DT reserved-memory 须对齐，切换后无自愈 | 转达；本地全表已登记、运行时 diff 待探针 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 hwspinlock/TCSR mutex 线，watchdog、RTC 两线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 608 条目）。
