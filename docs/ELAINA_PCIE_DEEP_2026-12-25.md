# 伊蕾娜补线结论落盘：PCIe 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。PCIe 本地未立项为独立线，不进 L0 分级，不阻塞真机三步。伊蕾娜以研究包 667 条目版为基准核对。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）PCIe 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。伊蕾娜只核查、未提交任何东西。与既有 `ELAINA_PCIE_SMMU_2026-12-25.md` 的 PCIe 概览互补，本份为 RC/PHY/WCN 上电深查。

## 1. 相邻平台 RC 形态与 binding

- 【已验证（转达）】SM8550/8650 双 RC：pcie0 Gen3x2 接 WiFi、pcie1 Gen4x2 接 NVMe；SM8750 单 pcie0，PHY Gen3x2、DTS 只描述 x1，MTP 参考板接 WCN7850。
- 【源码依据（转达）】三代共用 `qcom,pcie-sm8550` binding + pcie-qcom/DW 驱动，8650/8750 以 fallback 表达；差异在 PHY、GCC、GDSC、interconnect、ITS SID、GPIO 与电源描述。PHY 初始化/校准表逐 SoC，compatible 可 fallback 不等于校准表可抄。
- 本地对照：onyx 本地样本 WiFi 已定 **WCN7750**、走 **icnss2 集成路径**（WPSS remoteproc），基座 `pcie@1c00000` 为 **disabled**，cnss2/PCI 根已按 DT 裁出 L1 推荐基线（75 件）。相邻平台双 RC/单 RC 形态与 onyx 不同层，只作主线成熟度参考；本地无 NVMe 需求，PCIe 板级缺口不阻塞 L1 WiFi 闭包。SM8735 的 `pcie-sm8735` compatible、PHY 表、GCC/GDSC/ITS SID 数值本地未采集、公开查不到，不得照抄 8550/8650/8750。

## 2. WCN 芯片与 ath12k 支持面

- 【已验证（转达）】WCN7850（PCI `17cb:1107`）PCIe ath12k + pwrseq-qcom-wcn/pwrctrl 有 SM8550/8650 参考；WCN786x 的 PCI ID 查不到；WCN7880（`17cb:110e`）2026-11 ath-next 仍无支持，零售机靠树外补丁。
- 【推断（转达）】onyx 单 RC 接 WiFi，先确认芯片与 PHY；若是 7850 可复用板级 DTS/board/SAR/coex 思路，786x/7880 则需新增 ath12k 支持。
- 本地对照（口径修正）：onyx 料号本地已定 WCN7750（`qca_cld3_wcn7750.ko`、NON-HLOS `image/wcn7750/`、btqca 草案，样本实测级），ath12k 无 WCN7750 条目，且根本不走 PCIe 枚举——转达的「单 RC WiFi / 7850 复用 / 786x 新增支持」推断以本地样本为准、不得采信，也不得称 onyx 无线芯片未知。本地路线仍是 vendor icnss2 闭包，固件五件未决、R-070 未满足不变。

## 3. 上电顺序与板级参数

- 【源码依据（转达）】上电顺序：PMU ref → common → WLAN LDO/enable → PHY/RC/PERST → 链路训练枚举 → MHI/QRTR/QMI 固件与 board 加载；PERST/WAKE 极性、CLKREQ、PMU 电压均为板级参数、不可跨机抄。
- 【查不到（转达）】onyx 的 WCN 芯片/PCI ID/PERST/WAKE/CLKREQ/PMU/board 参数。
- 本地对照：onyx 无 PCIe 上电面，PERST#/WAKE#/CLKREQ/PMU 等本地未采集、也不构成 L1 前置；等价风险在 WPSS/PAS 上电与固件选份（`bd_o10u.elf` 选份为推断、regdb 双件取舍未定版），已登记、禁止试错。MHI 为外置 SDX 路线、与 onyx 集成 WPSS 不同层，不得套用。

## 4. SAR/coex 与 suspend

- 【已验证（转达）】SAR/coex 无 mainline 下发通道，能扫描/连上不等于功率合规；suspend 时 PCIe 断电、resume 冷恢复，无 WoWLAN。
- 本地对照：SAR/coex 本地未采集、无下发通道评估，与转达同向，L1 验收须含功率/regulatory 面、不得只验连通吞吐（口径已在 WiFi 落盘采纳，未实施）。onyx suspend 本就 L2/G6 默认禁用、WoWLAN 未立项，断电冷恢复姿势与本地分级一致。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| RC 形态 | 8550/8650 双 RC（WiFi+NVMe），8750 单 pcie0、PHY Gen3x2/DTS x1、MTP WCN7850 | 转达已验证；本地 onyx PCIe disabled、icnss2 集成，不同层不可套 |
| binding/PHY | 共用 `qcom,pcie-sm8550`+pcie-qcom/DW、8650/8750 fallback，PHY 表逐 SoC 不可抄 | 转达源码依据；SM8735 compatible/PHY 表查不到、本地未采集 |
| WCN/ath12k | 7850 有参考，786x PCI 查不到，7880 ath-next 无、零售树外 | 转达已验证；本地 WCN7750 已定、ath12k 无条目，786x 推断不采信 |
| 上电/板级 | PMU→LDO→PHY/RC/PERST→枚举→固件/board，极性/CLKREQ/PMU 不可抄 | 转达源码依据；onyx 无 PCIe 上电面，等价风险在 WPSS/PAS 与固件选份 |
| SAR/suspend | SAR/coex 无通道、扫描≠合规；suspend 断电冷恢复、无 WoWLAN | 转达已验证；本地 SAR 未采集，suspend 默认禁用、WoWLAN 未立项 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 panel/DDIC 一线，与 VoLTE/IMS、eSIM/UIM 维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
