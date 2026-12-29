# 伊蕾娜补线结论落盘：SMMU 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。SMMU 主线化不进 L0 分级（L0 走 vendor 闭包），不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_PCIE_SMMU_2026-12-25.md` §2 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）SMMU 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 675 条目版为基准核对；只核查、未提交任何东西。

## 1. MMU-500（SMMUv2），非 SMMUv3

- 【已验证（转达）】SM8550/8650/8750 apps/Adreno 均为 MMU-500 SMMUv2（STE/CD/CMDQ/SMR/S2CR/CB），写 SMMUv3 是错的。compatible `qcom,sm8550-smmu-500` 等三代齐，Adreno `qcom,adreno-smmu`。
- 本地对照：与概览线一致。本地主线草案 `docs/kernel/mainline/sm8735.dtsi` 已写 `compatible = "qcom,sm8735-smmu-500", "arm,mmu-500"`（草案，未上游、stream/时钟/电源域仍 TODO），方向同向但未经上游认可，不得当已定版绑定；原厂 FDT 登记 GPU SMMU `qcom,qsmmu-v500 qcom,adreno-smmu`，apps/adreno 两套形态本地样本级在册。STE/CD/CMDQ 等寄存器级细节本地未采集、未复核。

## 2. compute-cb 与 LLCC 实例查不到

- 【查不到（转达）】`qcom,compute-cb` 的 stream-id-mask/slice-id 属性、LLCC `llcc-qcom.c` DTS 实例——compute-cb 靠 reg/session SID 编码。
- 本地对照：compute-cb 本地未登记，属性缺失为转达查不到，不得据此设计 onyx 节点；reg/session SID 编码方式本地未核。查不到 ≠ 不存在。

## 3. SID/LLCC 写错后果

- 【已验证（转达）】SID/LLCC 写错后果重：零售 Iris pixel unidentified 触发 TZ fatal；8750 ISLAND1 bonus/res 写错 Pad8Pro suspend reset。
- 本地对照：概览线已登记 LLCC slice 抄错致 suspend reset（SM8750 ISLAND1 案例），本深查补 Iris TZ fatal 一例（转达案例，均非 onyx 本机）。本地 suspend 本就 L2/G6 默认禁用、视频未立项，两例不改变分级；但印证 SID/slice 表不得照抄相邻代——写错不是降级而是 fatal/reset 级。本地 SID/slice 表未采集。

## 4. llcc-qcom.c 数据表

- 【源码依据（转达）】`llcc-qcom.c` 三代 data 齐，slice SCID/priority/fixed/bonus/res 逐 SoC 表；8750 ISLAND1 SCID12 7936KB 等不可抄。
- 本地对照：本地 vendor `llcc-qcom` 样本级在册（DDR devfreq 线），但 slice 表数值未采集；8750 数值不得写入 onyx DT 设计。逐 SoC 表与本地「不得机械移植他机驱动/DT」纪律一致。

## 5. Gunyah EL1 所有权

- 【已验证（转达）】Gunyah EL2 + Linux EL1：stage1 CB 归 Linux，secure VMID/stage2 归 Gunyah；`qcom,skip-init` 主线查不到。
- 本地对照：与概览线及 TEE/NPU/虚拟化线同口径（Mu 启动 EL1 仍为推断非实测，零售 Gunyah 占 EL2、无原生 /dev/kvm）。本地探针设计未假设 EL2，不受影响；`qcom,skip-init` 本地未登记、未采用，不得默认写入草案。stage1 CB 归 Linux 的前提是 EL1 映射实际放行，本地未证。

## 6. onyx 推断与未知项

- 【推断（转达）】onyx 框架绑定可复用，compatible/基址/SID/slice 须从 onyx-v-oss DT 提取，UEFI IORT 与 fault 路径单独验。
- 【查不到（转达）】`sm8735-smmu`/`sm8735-llcc`/`sm8735.dtsi`、SID/LLCC slice 全表。
- 本地对照：onyx-v-oss 本地未核未采用，提取为转达推断、不构成实施授权；本地草案 compatible 为自拟、与转达「查不到」不冲突（草案非上游）。UEFI IORT/fault 路径本地未验，显示不作探针判据、fault 不作成功信号。查不到 ≠ 不存在；SM8735 数据表/stream 不得照抄 SM8750 不变。

## 7. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| SMMU 形态 | 8550/8650/8750 apps/Adreno 均 MMU-500 SMMUv2，写 SMMUv3 为错 | 转达已验证；本地草案同向未定版 |
| compatible | `qcom,sm8550-smmu-500` 等三代齐，Adreno `qcom,adreno-smmu` | 转达已验证；sm8735 查不到 |
| compute-cb | stream-id-mask/slice-id 属性与 LLCC DTS 实例查不到，靠 reg/session SID 编码 | 转达查不到；本地未登记 |
| 写错后果 | Iris pixel unidentified→TZ fatal；ISLAND1 bonus/res 写错→suspend reset | 转达案例；非 onyx 本机 |
| LLCC 表 | llcc-qcom.c 三代 data 齐，slice 逐 SoC 表，8750 数值不可抄 | 转达源码依据；本地表未采集 |
| 所有权 | Gunyah EL2+Linux EL1，stage1 CB 归 Linux、stage2 归 Gunyah；skip-init 查不到 | 转达已验证；EL1 为推断非实测 |
| onyx 路径 | 框架绑定可复用，compatible/基址/SID/slice 从 onyx-v-oss 提取，IORT/fault 单独验 | 转达推断；本地未核未采用 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补中断深查一线，与 pinctrl 深查、电源域深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
