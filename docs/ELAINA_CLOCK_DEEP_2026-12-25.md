# 伊蕾娜补线结论落盘：时钟深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。时钟主线化不进 L0 分级（L0 走 vendor 闭包），不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_CLOCK_2026-12-25.md` 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）时钟深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 674 条目版为基准核对；只核查、未提交任何东西。

## 1. compatible 与 dispcc PLL 代际

- 【已验证（转达）】SM8550/8650/8750 GCC/RPMh/TCSR/dispcc/gpucc compatible 齐；dispcc PLL 代际不同：8550/8650 Lucid OLE，8750 Taycan ELU（pll0/1）+ Pongo（pll2）、双 MDSS，先判 PLL 类型再谈表。
- 本地对照：vendor 时钟供应商 `gcc_tuna`/`dispcc_tuna`/`gpucc-tuna`/`tcsrcc-tuna` 样本级已登记（概览线），但 onyx dispcc PLL 类型本地未登记、未判别；不得按 8550/8650 Lucid OLE 或 8750 Taycan/Pongo 任一代假设，更不得套其时钟表。先判 PLL 类型与本地「不得机械移植他机驱动/DT」纪律一致。

## 2. corner 坑

- 【已验证（转达）】MDSS/DSI/DP required-opps MMCX，GPU opp-level RPMH + ACD peak，DTS 缺 LOW_SVS_D1，PLL corner/OPP 未满足时 clk-dvfs 欠压。
- 本地对照：本地 EPSS 四频率域、无 DT OPP 表已登记，corner 映射未采集；GPU 侧 ACD/clamp 坑与 GMU 深查线同向（本地 kgsl 闭包 88 件、OPP 数值未采集）。required-opps/LOW_SVS_D1 本地未登记，不得照抄相邻代 DTS；欠压风险不改变 L0 只读遥测+guard、不改 trip 口径。

## 3. splash 交接与 clk_ignore_unused

- 【已验证（转达）】shared RCG park 导致 underrun，command DMA/PLL 锁定/INT2 reset 相关；`clk_ignore_unused` 能保显示 PLL 但掩盖 parking 问题，GPU rpmhpd clamp 另算。
- 本地对照：概览线已登记 splash parking 为 UEFI 交接实坑、本地未定版；本深查细化到 RCG park/underrun 机制（转达）。探针/UKI v4 cmdline 现未加 `clk_ignore_unused`，加与否须单独定版、不得默认沿用转达建议改 v4 绑定；显示不作探针判据、L0 framebuffer IN 不变。GOP 类型本地未知，交接状态未实测。

## 4. 下游入口与提取推断

- 【已验证（转达）】下游入口 onyx-v-oss base，tuna DT 有 `qcom,tuna-wpss` 等，XO 76.8MHz；但 tuna 与 SM8735 对应关系查不到。
- 【推断（转达）】从 onyx-v-oss tuna kernel/devicetree DTB 提取，顺序 XO→GCC/RPMh→dispcc/gpucc→corner；speedbin 学 8650 截断、不全掩码；不挂 8750 fallback。
- 本地对照：tuna 代号与本地 vendor 供应商命名（gcc_tuna 等）同名，但对应关系转达亦称查不到，本地未独立核实 onyx-v-oss，未采用、未提取；提取顺序与 speedbin 截断均为转达推断，不构成本地实施授权。XO 76.8MHz 为转达值，本地未采集复核。`qcom,tuna-wpss` 与本地 WPSS/icnss2 集成登记同向，但不得据此认定 DT 节点可直接搬用。

## 5. SM8735 未知项

- 【查不到（转达）】SM8735/onyx gcc/dispcc/gpucc compatible/寄存器/PLL/corner、A825 OPP、转换工具。查不到 ≠ 不存在；本地 tuna 供应商在册只证 vendor 形态，不构成 mainline compatible/PLL/corner 依据。

## 6. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| compatible | 8550/8650/8750 GCC/RPMh/TCSR/dispcc/gpucc 齐 | 转达已验证 |
| dispcc PLL | 8550/8650 Lucid OLE；8750 Taycan ELU+Pongo、双 MDSS | 转达已验证；onyx 类型本地未判别 |
| corner | required-opps MMCX、GPU RPMH+ACD peak、缺 LOW_SVS_D1、clk-dvfs 欠压 | 转达已验证；本地未采集 |
| splash 交接 | shared RCG park→underrun；clk_ignore_unused 掩盖 parking | 转达已验证；本地未定版、不改 v4 |
| 下游入口 | onyx-v-oss tuna DT、XO 76.8MHz；tuna↔SM8735 对应查不到 | 转达；本地未核未采用 |
| 提取路径 | XO→GCC/RPMh→dispcc/gpucc→corner、speedbin 学 8650 截断、不挂 8750 fallback | 转达推断；非实施授权 |
| SM8735 数据 | compatible/寄存器/PLL/corner/A825 OPP 查不到 | 转达查不到；不得套相邻代 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补电源域/regulator 深查一线，与 SMMU 深查、pinctrl 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
