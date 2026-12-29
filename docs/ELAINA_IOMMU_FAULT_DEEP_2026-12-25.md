# 伊蕾娜补线结论落盘：IOMMU/SMMU fault 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。IOMMU fault 路径不进 L0 分级（L0 走 vendor 闭包），不改 UKI v4 绑定、不阻塞真机三步。本文为既有 `docs/ELAINA_SMMU_DEEP_2026-12-25.md` 的 fault 侧深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）IOMMU/SMMU fault 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 719 条目版为基准核对；只核查、未提交任何东西。已补 RAS/SError 深查一线，与 Secure Boot、TPM 深查维持三线并行。

## 1. onyx 形态推断：arm-smmu + MMU-500/v2，非 v3

- 【推断（转达）】onyx 为 arm-smmu + qcom MMU-500（SMMUv2），非 SMMUv3。
- 本地对照：与 SMMU 深查线同向。本地主线草案 `docs/kernel/mainline/sm8735.dtsi` 已写 `compatible = "qcom,sm8735-smmu-500", "arm,mmu-500"`（草案，未上游、stream/时钟/电源域仍 TODO）；原厂样本 GPU SMMU 为 `qcom,qsmmu-v500 qcom,adreno-smmu`（`kgsl-smmu@3da0000`，基底 DTB 样本级在册）。草案 compatible 为自拟、未经上游认可，onyx 形态仍是推断非实测，不得当已定版绑定；apps/Adreno 两套形态样本级已知，CB/SID 数值本地未采集。

## 2. fault 可见性：无 SMR 打印、secure fatal 不可见

- 【源码依据（转达）】context handler / global fault 路径无 SMR 打印；secure 侧 TZ fatal 对 Linux 不可见。
- 本地对照：本地未采集 fault 日志、未复核 handler 源码，转达口径只登记。含义是 bring-up 期 fault 诊断面薄：无 SMR 打印则 stream 归属难定位，secure fatal 可能只表现为整机挂死/重启、无 oops 可读——与 SMMU 深查「Iris pixel unidentified→TZ fatal」转达案例同向。探针判读本就不以 fault/console 为成功信号（强标记=gadget 枚举+SSH），此项不改变探针判读与回退；不得为看 fault 去试写 SID/secure 配置。

## 3. Adreno stall 与 GMU wedge

- 【已验证（转达）】Adreno stall 关冷却（cooling）可防 GMU wedge。
- 本地对照：本地 GPU 走 vendor kgsl 闭包（88 件）、硬件渲染 L0 OUT，Mesa 825 overlay 草案未接线、M0 待拍板；stall/冷却/GMU wedge 的本地数值与开关均未采集未定版，转达做法不直接套写 onyx。thermal cooling 线已登记 GPU 为唯一 Linux 限频对象、GMU 不管温，与本项不冲突但亦未互证；GPU 启用前须单独评审，不因本结论提前立项。

## 4. CB 表与 tuna 数值查不到

- 【查不到（转达）】三代（8550/8650/8750）CB 表与 tuna 数值均查不到。
- 本地对照：本地 SID/slice/CB 表同样未采集，与转达「查不到」一致；查不到 ≠ 不存在。CB/SID 数值不得照抄相邻代（SMMU 深查已登记写错=fatal/reset 级后果），onyx-v-oss 本地未核未采用，提取推断不构成实施授权。

## 5. 优先级推断：SID 完整性居首

- 【推断（转达）】优先级 SID 完整 > global/secure > stall；缺 SID 常 fatal。
- 本地对照：推断只登记、不定版。本地 SID 清单未采集、完整性无从核对，global/secure/stall 三项本地均未实施未试写；该排序与本地「SID/slice 不得照抄、写错 fatal 级」纪律同向，但不构成采集/试写授权，EL1 可见性仍为推断非实测（Gunyah 占 EL2、stage1 CB 归 Linux 前提未证）。

## 6. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| onyx 形态 | arm-smmu + MMU-500/v2，非 v3 | 转达推断；本地草案/样本同向未定版 |
| fault 可见性 | context/global 无 SMR 打印，secure TZ fatal 不可见 | 转达源码依据；本地未采集 |
| Adreno stall | 关冷却防 GMU wedge | 转达已验证；本地数值未采集不套写 |
| CB/tuna 数值 | 三代 CB 表、tuna 数值查不到 | 转达查不到；本地同样未采集 |
| 优先级 | SID 完整 > global/secure > stall，缺 SID 常 fatal | 转达推断；本地只登记不定版 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜 RAS/SError、Secure Boot、TPM 三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
