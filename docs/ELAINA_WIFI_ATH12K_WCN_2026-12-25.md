# 伊蕾娜补线结论落盘：WiFi ath12k/WCN 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。WiFi 为 L1 预备（L0 未通过前不进 L1），本线不改分级、不阻塞真机三步。伊蕾娜以研究包 654 条目版为基准核对。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）WiFi ath12k/WCN 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 相邻平台 ath12k 现状

- 【已验证（转达）】SM8550/8650 为 WCN7850 + ath12k PCIe 路径，ishtar 2026-12 WiFi/BT 已工作（带 rfkill quirk）；SM8750 的 Pad 3 用 WCN7880，ath-next 不支持、树外当 7850 衍生型驱动。
- 本地对照（口径修正）：onyx 本地样本已定 **WCN7750**（`qca_cld3_wcn7750.ko`、NON-HLOS `image/wcn7750/`、btqca WCN7750 草案，样本实测级、非本机运行时等价证明），与 WCN7850/786x/7880 均不同型号，ath12k 无 WCN7750 条目；且 onyx 不是 PCIe 路径——DT 实证 PCIe disabled、走 **icnss2 集成路径**（WPSS remoteproc `qcom,tuna-wpss-pas` + PAS/glink），cnss2/PCI 六件已按 DT 裁出推荐基线。转达的 ath12k PCIe 先例与 onyx 形态不同层，只作主线成熟度参考，不得据此预设 onyx 可走 ath12k。本地路线仍是 vendor 模块闭包（推荐基线 75 件/38,573,538 B，CRC mismatch 0，protected 仅 rfkill 15 + libarc4 2 待签名替代件）。

## 2. onyx 料号推断与查不到项

- 【推断（转达）】onyx 不默认 7850：规格 WiFi 7/BT 5.4，论坛有 Poco F7/Xiaomi 15 WCN7861 线索但证据低、很可能 WCN786x，先确认 PCI ID/固件/board；WCN7861 蓝牙 2026-12 已有 `qcom,wcn7861-bt`/hci_qca，786x 的 ath12k WiFi 查不到。
- 【查不到（转达）】onyx WCN 料号/PCI/固件 board/SAR/coex/Gunyah 关系。
- 本地对照（口径修正）：料号本地已定 WCN7750，转达的 WCN7861/786x 推断以本地样本为准、不得采信，也不得称 onyx 无线芯片未知；PCI ID 不适用（icnss2 集成、无 PCIe 枚举面）。固件供给本地已清单化：NON-HLOS `image/wcn7750/` 内 `bd_o10u.elf`（本机预期仍为推断）、`bdwlan.elf/.bin`、`phy_ucode.elf`、`aux_ucode.elf`、`regdb_xiaomi.bin`、`wpss.mdt`+12 分段等在场，但五件未决（athwlan/athsetup 潜在阻塞、wifi_module_param.ini 可能可选、config.ini 已降为日志文案残留、qdss 推断拼名取变体），R-070 供给未满足；`regdb.bin` 与 `regdb_xiaomi.bin` 同大小异哈希、取舍未定。SAR/coex 本地未采集、Gunyah 下 WPSS/PAS 接受度未验，与转达「查不到」同向。蓝牙侧本地为 btqca WCN7750 草案自建绕行（load_uA 阻塞已降为 L2 功能定版），7861 的 hci_qca 条目不适用。

## 3. 固件/board 匹配与 SAR/coex 坑

- 【已验证（转达）】固件/board 匹配坑：旧 board 配新内核丢 5 GHz、regulatory 拒载；SAR/coex 板级无 mainline 通道（ath12k 无 `set_sar_specs`），SAR 缺失时连上可能超认证功率，验收不能只看吞吐。
- 本地对照：onyx vendor 路线下 board/regdb 等价风险在 `bd_o10u.elf` 选份（推断未证）与 regdb 双件取舍，选错同样可能丢频段或 regulatory 异常，本地已登记未定版、禁止试错选份。SAR/coex 本地无下发通道评估、无参数采集，转达的合规风险成立且本地无解法登记；L1 验收须含功率/regulatory 面、不得只验连通与吞吐，此点采纳为验收口径（未实施）。

## 4. suspend / WoWLAN

- 【已验证（转达）】Pad 3 s2idle 下 WiFi 断电、无 WoWLAN，resume 冷启偶崩，崩溃恢复未收尾；推断 onyx 先按无 WoWLAN、断电重连规划。
- 本地对照：onyx suspend 本就 L2/G6 默认禁用，WoWLAN 未立项、不预设；转达的断电重连姿势与本地分级一致。WPSS 崩溃/SSR 恢复本地未验，L1 前不承诺 suspend 行为。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 相邻平台 | 8550/8650 WCN7850+ath12k PCIe、ishtar WiFi/BT 工作；8750 WCN7880 ath-next 不支持、树外衍生 | 转达已验证；本地 onyx 为 WCN7750+icnss2 集成、PCIe disabled，ath12k 先例不同层不可套 |
| onyx 料号 | 不默认 7850，论坛 WCN7861 线索证据低、推断 786x，先确认 PCI/固件/board | 转达推断；本地口径修正为 WCN7750（样本级），786x 推断不采信，固件五件未决、R-070 未满足 |
| board/SAR | 旧 board 丢 5 GHz、regulatory 拒；SAR 无 mainline 通道，缺失可能超认证功率，验收非只吞吐 | 转达已验证；本地等价风险在 bd 选份/regdb 取舍未定版，SAR/coex 未采集无通道 |
| suspend | Pad 3 s2idle 断电无 WoWLAN、resume 冷启偶崩；onyx 先无 WoWLAN 断电重连 | 转达已验证+推断；本地 suspend 默认禁用、WoWLAN 未立项，分级不变 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已接蓝牙 hci_qca/WCN 一线、已补触控一线，与 UFS PHY/host 维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
