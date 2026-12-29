# 伊蕾娜补线结论落盘：Snapdragon mainline hwspinlock/TCSR mutex 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。hwspinlock 主线化不进 L0 分级（L0 走 vendor 闭包），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）hwspinlock/TCSR mutex 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 驱动成熟，锁号是固件协议常量

- 驱动长期 mainline、通用 compatible，SMEM 固定用 3 号锁，编号是固件协议常量非动态协商，写错互斥失效/死等（转达）。
- 本地对照：vendor `qcom_hwspinlock` 已在 L0 v3 供应商闭包 89 件内（`docs/kernel/L0_SUPPLIER_CLOSURE_V3_2026-12-25.md`，为 `smem` softdep 前置，softdep insmod 不消费）；候选 stock `HWSPINLOCK_QCOM` 未设（`docs/kernel/L0_RUNTIME_PREREQ_2026-12-25.md`），即现行路径走 vendor 模块、非主线驱动。本地未登记 TCSR mutex 节点/锁号数值，不得称锁号已核或有现成主线数值表；样本≠本机等同（U1 未证）。

## 2. remoteproc bust 强拆与 SSR

- remoteproc bust 强拆 2024 已合入，SSR 恢复现成，前提是各 remote 的 smem_host_id 正确（转达）。
- 本地对照：与 `ELAINA_REMOTEPROC_SCM_2026-12-25.md` 同口径——remoteproc 框架成熟、阻塞在 SM8735 平台数据与 Gunyah 预启动状态；本地各 remote 的 smem_host_id 未采集登记，SSR/bust 路径本地未验，不得预设恢复现成可用。`rmtfs` 命中 0、H-PD-2/基带六门不变。

## 3. 真正风险是所有权：双 OS 同身份

- owner ID 写死 APPS，双 OS 同身份并发操作会互相释放锁；共存须先定谁拥有 AP 侧 SMEM 锁（转达）。
- 本地对照：与 `ELAINA_SMEM_IPCC_SMP2P_2026-12-25.md`「outbound SMP2P 单写者所有权、双系统切换后 SMEM 无自愈」同类所有权问题，本地未定版、未实施任何接管；探针/L0 阶段 HyperOS 不同时运行 AP 侧 SMEM 操作（RAM-only 单次启动），该风险主要约束未来共存/切换设计，不构成提前并发操作的授权。所有权定版前不得默认 NixOS 侧接管 AP 侧 SMEM 锁。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 驱动/锁号 | 长期 mainline、通用 compatible；SMEM 固定 3 号锁、协议常量 | 转达；本地 vendor 件在 L0 闭包、主线 config 未设 |
| SSR/bust | 2024 合入、恢复现成，前提 smem_host_id 正确 | 转达；本地 host_id 未采集、未验 |
| 所有权 | owner 写死 APPS，双 OS 同身份互相释放锁；共存先定所有权 | 转达；本地未定版、未接管 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 TCSR 线，RTC、SPMI 两线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 610 条目）。
