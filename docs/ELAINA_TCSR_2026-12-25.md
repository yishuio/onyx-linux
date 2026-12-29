# 伊蕾娜补线结论落盘：Snapdragon mainline TCSR 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。TCSR 主线化不进 L0 分级（L0 走 vendor 闭包），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）TCSR 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西；611 条目版研究包她已分享待核对。

## 1. TCSR 四角色；clkref 归属逐代翻转，SM8735 不可类推

- TCSR 四角色：syscon、tcsrcc clkref、mutex、secure IO；clkref 归属逐代翻转（SM8550/8650 在 TCSR、SM8750 在 TLMM、下一代回 TCSR），SM8735 不可类推（转达）。
- 本地对照：下游两树含 `drivers/clk/qcom/tcsrcc-tuna.c` 平台件（`docs/hardware/PANEL_TOUCH_DEEPDIVE.md`），形态样本级已知；但主线无 SM8735/tuna 支持（`docs/kernel/KERNEL_REUSE_FEASIBILITY.md`：`sm8735`、`qcom,tuna` 均 0 命中），本地草案 `docs/kernel/mainline/sm8735.dtsi` 的 `qcom,sm8735-tcsrcc` 只是 PROPOSAL compatible 且审计指出 unit/reg 不一致、label 未引用（`DTS_DRAFT_AUDIT_KK_2026-12-24.md`），不得当主线数据表就绪。clkref 归属（TCSR 还是 TLMM）本地未登记未采集，与转达「不可类推」一致，不得按 SM8750 或 SM8650 任一侧预设；mutex 角色与 `ELAINA_HWSPINLOCK_2026-12-25.md` TCSR 节点/锁号未登记同口径，secure IO 与 `ELAINA_REMOTEPROC_SCM_2026-12-25.md`「secure IO 只 allowlist 寄存器」同口径。

## 2. 整块 syscon 后置，先描述已确认子窗口；clkref 与 UFS 同内建/initramfs

- 整块 syscon 后置，先描述已确认子窗口；clkref provider 与 UFS 同内建/initramfs，否则 rootfs 挂载失败（转达）。
- 本地对照：与 `ELAINA_SPMI_2026-12-25.md`「子节点分级、逐个确认所有权」、`ELAINA_WATCHDOG_2026-12-25.md`「节点默认 reserved」同属所有权类保守姿势；本地未实施任何 TCSR syscon 描述，未确认子窗口清单未采集。UFS 在 L0 89 件 vendor 闭包内（ufs_qcom+phy），主线化时 clkref provider 内建/initramfs 要求本地未定版、未改 UKI v4 绑定，不得预设现行 initrd 已满足。

## 3. dload 位双系统共享，偏移确认前禁用 download mode

- dload 位双系统共享，偏移确认前禁用 download mode 功能（转达）。
- 本地对照：dload 偏移本地未登记未采集，与探针纪律一致——永不选 FFU/Mass Storage、回退不依赖 download mode（`docs/boot-chain/PROBE_TWO_STAGE_P04_2026-12-25.md`）；本地未实施 download mode 功能，不构成试写 dload 位的授权，偏移确认须探针后单独授权。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 四角色/clkref 归属 | syscon、tcsrcc clkref、mutex、secure IO；clkref 归属逐代翻转，SM8735 不可类推 | 转达；本地 tcsrcc-tuna 样本级已知、草案 compatible 仅 PROPOSAL、clkref 归属未登记 |
| syscon 描述/clkref 内建 | 整块 syscon 后置先描述确认子窗口；clkref 与 UFS 同内建/initramfs 否则 rootfs 挂载失败 | 转达；本地未实施、子窗口未采集、未定版不改 v4 |
| dload 位 | 双系统共享，偏移确认前禁用 download mode | 转达；本地偏移未登记、未实施、探针纪律同向 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 PMIC temp-alarm 线，PON、ADC 两线在跑（ADC 已另行回传），回传后另行落盘核对；本文档待下批批量记账入包（现 613 条目）。
