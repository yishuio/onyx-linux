# 伊蕾娜补线结论落盘：PCIe 与 SMMU/LLCC 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。PCIe/SMMU/LLCC 本地未立项为独立线，不进 L0 分级，不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）PCIe 线与 SMMU/LLCC 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。伊蕾娜只核查、未提交任何东西。

## 1. PCIe：控制器成熟，手机上价值等同无线链路

- 控制器相对成熟：pcie-qcom+QMP PHY 在 SM8550/8650 早已上游，SM8750 在 6.18 补齐（MTP 参考板结论，非零售验证）（转达）。
- 手机上 PCIe 价值基本等同 WiFi/BT 无线链路，NVMe 无意义（转达判断）。
- 缺口在板级描述与无线芯片：PERST#/WAKE# GPIO、pwrctrl 电源时序、校准 variant；WCN7880 仍未进 ath-next（Pad 3 靠树外衍生补丁），SAR/coex 下发通道在 DT 平台缺失（转达）。
- **口径修正**：伊蕾娜称 onyx 无线芯片型号公开查不到；本地样本已定 **WCN7750**（`qca_cld3_wcn7750`+icnss2，ath12k 无 WCN7750 条目，`docs/hardware/DRIVER_FEASIBILITY_PHASE2.md` §2.5），不得称芯片未知，也不得称 ath12k 现成可用；WCN7880/Pad 3 衍生补丁不得套 WCN7750。
- 本地对照（关键差异）：onyx WiFi 不是 PCIe 路径——基座 `pcie@1c00000` 为 **disabled**，走 **icnss2 集成路径**（WPSS），cnss2/PCI 根已裁剪（`docs/kernel/L1_WIFI_DT_WPSS_2026-12-25.md`、`L1_WIFI_PAS_TRIM_2026-12-25.md`，样本实证+推断）。故 PCIe 板级缺口对本地 L1 WiFi 闭包不构成阻塞；PERST#/pwrctrl 等描述本地未采集，不得按 SM8750 参考板假设。
- suspend 功耗是长尾：现行保守设计保持活跃链路资源开启，深度待机功耗高于厂商栈；ath12k resume 固件崩溃恢复还在补（转达）。本地 suspend 本就 L2/G6 默认禁用，口径一致。

## 2. SMMU/LLCC：MMU-500 而非 smmu-v3，数据表不可照抄

- 关键纠正：SM8550/8650/8750 主线 IOMMU 不是 arm-smmu-v3，而是 ARM MMU-500（SMMUv2）+ arm-smmu-qcom，apps/adreno 两套（转达）。框架成熟，缺口是每代数据表与 stream 分配，SM8735 公开记录基本为零，不能照抄 SM8750（转达；查不到 ≠ 不存在）。
- 本地对照：本地主线草案 `docs/kernel/mainline/sm8735.dtsi` 已写 `compatible = "qcom,sm8735-smmu-500", "arm,mmu-500"`（草案，未上游、stream/时钟/电源域仍 TODO），与转达纠正方向一致；原厂 FDT 登记 GPU SMMU `qcom,qsmmu-v500 qcom,adreno-smmu`（`DRIVER_FEASIBILITY_PHASE2.md`），apps/adreno 两套形态本地有登记。草案 compatible 未经上游认可，不得当已定版绑定。
- EL1+Gunyah 是简化条件：remoteproc IOMMU 翻译由 hypervisor 拥有，Linux 只需描述 apps/adreno SMMU 与各客户端 SID；EL2 才要补 PIL/shmbridge/assign 等整套（转达）。与 `ELAINA_TEE_NPU_VIRT_2026-12-25.md` §3 同口径（Mu 启动 EL1 仍为推断非实测）；本地探针设计未假设 EL2，不受影响。
- LLCC slice 表抄错症状是 suspend reset（SM8750 ISLAND1 reserved/bonus 实测案例）；CPU OPP 带宽表与 interconnect 路径必须同进，只加路径会 zero-vote 压性能；Adreno SMMU 漏 GEM_NOC 投票会间歇性寄存器访问失败（转达案例，均非 onyx 本机；SM8750 slice/带宽数值不得写入 onyx DT 设计）。
- 定位：SMMU/LLCC/interconnect 随第一批 SoC DTS 做，带宽缩放可后置（转达建议）。本地主线路线本就缺整个 SM8735 平台层（时钟、pinctrl、互连、电源域、remoteproc、SMMU、PHY，`DRIVER_FEASIBILITY_PHASE2.md`），与此定位一致；vendor 闭包+UEFI 探针路线不变。

## 3. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| PCIe 控制器 | pcie-qcom+QMP PHY SM8550/8650 已上游，SM8750 6.18 补齐（参考板） | 转达；非零售验证 |
| PCIe 价值 | 手机上基本等同无线链路，NVMe 无意义 | 转达判断 |
| onyx 无线路径 | WCN7750 已定，icnss2 集成、PCIe disabled，非 PCIe 路径 | 本地样本；修正转达「芯片查不到」 |
| PCIe 板级缺口 | PERST#/WAKE#/pwrctrl/校准 variant，SAR/coex 通道缺失 | 转达；本地未采集、不阻塞 L1 |
| SMMU 形态 | MMU-500（SMMUv2）+arm-smmu-qcom，apps/adreno 两套，非 smmu-v3 | 转达；本地草案同向未定版 |
| SM8735 数据 | 公开记录基本为零，数据表/stream 不得照抄 SM8750 | 转达 |
| EL1+Gunyah | remoteproc 翻译归 hypervisor，Linux 只描述 apps/adreno+SID | 转达；EL1 为推断非实测 |
| LLCC/interconnect | slice 抄错致 suspend reset，带宽表与路径须同进，缩放可后置 | 转达案例；数值不得套 onyx |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 pinctrl/TLMM、中断子系统两线，时钟线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 595 条目）。
