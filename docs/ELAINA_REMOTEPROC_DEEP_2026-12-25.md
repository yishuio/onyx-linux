# 伊蕾娜补线结论落盘：remoteproc 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。remoteproc 主线化不进 L0 分级（L0 走 vendor 闭包），不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_REMOTEPROC_SCM_2026-12-25.md` §1 的 remoteproc 深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）remoteproc 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 684 条目版为基准核对；只核查、未提交任何东西。

## 1. PAS ID 通用表与三代差异面

- 【源码依据（转达）】PAS ID 通用表：ADSP 1、CDSP 18、MPSS 4，DTB co-firmware 36/37/38；8550/8650/8750 差异在 memory-region/assign/power-domain/IOMMU stream/carveout。
- 【已验证（转达）】8550 DTB co-firmware 成熟，memory-region 与 DTB assign ABI 写错 EINVAL。
- 本地对照：本地 vendor 加载链样本级已登记（`qcom_q6v5_pas`+`qcom_q6v5`+`mdt_loader`+`qcom-scm`(PAS)+`rproc_qcom_common`，固件名 adsp/cdsp/modem/wcnss/wpss/slpi 及各自 dtb 段集在册），形态已知、不得称完全未知；但 PAS ID/carveout/memory-region/power-domain/iommus 本地同样未采集，转达通用表数值只登记、不套写 onyx 草案为定版（SCM 深查同口径）。DTB assign 写错 EINVAL 是失败模式登记，不构成真机试探授权。

## 2. SMP2P entry 状态机与 late-attach

- 【已验证（转达）】SMP2P entry 状态机（ready/handover/stop-ack/sysmon-ack/ping），SMP2P v2 + irqchip-state 2026-03-15，late-attach probe 2026-10 系列。
- 本地对照：与概览线「early-attach 漏边沿事件」坑同向，深查补状态机与版本时点。本地 UEFI 交接时 ADSP 未启动/已被固件启动/可复位登记为未知（ADSP_CHAIN 交接时状态），正是 attach 语义的本地对应不确定点；探针前不得假设冷启动、early-attach 或 late-attach 任一成立，SMP2P 边表本地未采集。

## 3. 零售先例：ADSP 先行，CDSP/MPSS 整链查不到

- 【已验证（转达）】零售先例：ishtar（8550）ADSP+modem、Pad 3（8750）ADSP stop/attach/restart（Gunyah 下）；8650/8750 CDSP/MPSS 零售整链查不到。
- 本地对照：与概览「Pad 3 只启用 ADSP，顺序 ADSP→CDSP→MPSS，MPSS 最后」一致；ishtar modem 先例不改变本地口径——基带只读枚举六门、移动数据后置、语音/IMS 排除不变，`rmtfs` 本地命中 0（NV 写面未定版），转达先例不构成引入授权。Gunyah 下 attach 先例为转达，本地 EL1 为推断非实测、Mu 是否保留 HLOS VM 配置/PAS 转发仍未确认。

## 4. SM8735 数据面全查不到与推断顺序

- 【查不到（转达）】SM8735/tuna compatible、PAS ID 实测、carveout、iommus、power-domain、Gunyah VM 配置。
- 【推断（转达）】onyx 先 carveout/binding/driver data 骨架，ADSP→CDSP→MPSS，attach/lite shutdown/SoCCP attach 分步。
- 本地对照：推断只登记、非实施授权。平台代号本地口径优先：vendor 命名 tuna 系且 gpucc-tuna 另有 kera/sun 变体，tuna/kera/sun 并存关系未判别，不改本地 tuna 登记、不认定代号定版，onyx-v-oss 未核未采用。H-PD-2 仍 BLOCKED（pd-mapper/adsprpcd 有件、无 onyx 数据）、音频 L2 OUT、传感器 L2 可预备（等 H-PD-2）、固件只能本机提取本地 squash 不进公开镜像（R-070 供给未满足）不变；remoteproc 主线化不立项、不阻塞真机三步。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| PAS ID 通用表 | ADSP 1/CDSP 18/MPSS 4，DTB co-firmware 36/37/38 | 转达源码依据；本地 PAS ID 未采集、数值不套写定版 |
| 三代差异面 | memory-region/assign/power-domain/IOMMU stream/carveout；8550 DTB co-firmware 成熟、assign 写错 EINVAL | 转达已验证；本地 carveout/region 未采集 |
| SMP2P | entry 状态机、v2+irqchip-state、late-attach probe 系列 | 转达已验证；本地交接状态未知、边表未采集 |
| 零售先例 | ishtar ADSP+modem、Pad 3 ADSP attach/restart；8650/8750 CDSP/MPSS 整链查不到 | 转达已验证；本地基带六门/rmtfs 命中 0 不变 |
| SM8735 数据 | compatible/PAS ID/carveout/iommus/power-domain/Gunyah VM 配置查不到 | 转达查不到；本地同样未采集，推断顺序只登记 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 SMEM/IPCC/SMP2P 深查一线，与 RPMh 深查、cpuidle/AOSS 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
