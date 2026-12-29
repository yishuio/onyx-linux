# 伊蕾娜补线结论落盘：Snapdragon mainline 时钟子系统现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。时钟主线化不进 L0 分级（L0 走 vendor 闭包），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）时钟子系统线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。伊蕾娜只核查、未提交任何东西。

## 1. 框架成熟，每代时钟表数据量极大

- 框架成熟但每代时钟表数据量极大：SM8550/8650/8750 的 GCC/RPMh/TCSR 与 dispcc/videocc/camcc/gpucc 已先后上游（SM8750 到 2026 年初才补齐子控制器）（转达）。
- 成本在寄存器偏移、PLL 类型、父时钟映射、频率表、GDSC 标志，错一项可能 probe 失败、suspend 恢复不了甚至硬复位（转达）。与本地「同 SoC 不得机械移植、compatible 不得冒充」纪律一致；SM8750 时钟表不得套 SM8735。
- 本地对照：vendor 侧时钟供应商已登记——`gcc_tuna`、`dispcc_tuna`（显示时钟，L1 真增量供应商）、`gpucc-tuna`（19 件闭包，`gpucc-tuna.ko` 只在 vendor_boot）（`docs/kernel/L0_RUNTIME_PREREQ_2026-12-25.md`、`L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md`、`docs/hardware/GPU_KGSL_CLOSURE_RECHECK_2026-12-25.md`）。即 onyx 时钟形态样本级已知（tuna 代号），缺的是 mainline 驱动数据表，不是形态未知；不得称时钟完全未知，也不得称有现成主线驱动。

## 2. 顺序建议与 bring-up 坑

- 顺序建议：GCC/RPMh/TCSR 与 pinctrl/interconnect 同批第一，dispcc/gpucc 第二，videocc/camcc 第三（转达建议）。与本地主线缺整个 SM8735 平台层（时钟、pinctrl、互连、电源域、remoteproc、SMMU、PHY）的登记一致，第一批 SoC DTS 同批定位与 `ELAINA_PCIE_SMMU_2026-12-25.md` 的 SMMU/LLCC 定位同口径。
- bring-up 可用 `clk_ignore_unused` 保开机，但不进长期方案；splash 显示时钟 parking 是 UEFI 交接实坑（转达）。本地 L0 framebuffer IN、显示时钟供应商 dispcc_tuna 为真增量，探针/UKI cmdline 现未加 `clk_ignore_unused`，是否加须单独定版、不得默认沿用转达建议改 v4 绑定。
- 频率-corner 映射未被时钟驱动完整建模（clk-dvfs RFC 未合入），照抄下游频率不带 corner 会欠压（转达）。与 `ELAINA_CPUFREQ_THERMAL_2026-12-25.md`「默认可能固定频率、校准/LMH 阈值未知」同向；本地 EPSS 四频率域已登记、无 DT OPP 表，corner 映射本地未采集，不得按 SM8750 假设。

## 3. SM8735 未知项

- SM8735 时钟 compatible/PLL/频率表公开查不到，不要用 SM8750 表冒充（转达；查不到 ≠ 不存在）。本地 tuna 供应商模块在册只证 vendor 形态，不构成 mainline compatible/PLL/频率表依据。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 框架 | GCC/RPMh/TCSR+dispcc/videocc/camcc/gpucc SM8550–8750 先后上游 | 转达 |
| 成本/风险 | 偏移/PLL/父时钟/频率表/GDSC 数据量极大，错一项可硬复位 | 转达 |
| onyx 形态 | gcc_tuna/dispcc_tuna/gpucc-tuna vendor 供应商已登记 | 本地样本；非主线驱动 |
| 顺序 | GCC/RPMh/TCSR+pinctrl/interconnect 第一，dispcc/gpucc 第二，videocc/camcc 第三 | 转达建议 |
| bring-up | clk_ignore_unused 只保开机不进长期；splash parking 是 UEFI 交接坑 | 转达；本地未定版、不改 v4 |
| corner 映射 | clk-dvfs RFC 未合入，照抄频率不带 corner 会欠压 | 转达；本地未采集 |
| SM8735 数据 | compatible/PLL/频率表公开查不到，不得用 SM8750 表冒充 | 转达 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补电源域/regulator 线，pinctrl/TLMM、中断两线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 596 条目）。
