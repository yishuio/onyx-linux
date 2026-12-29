# 伊蕾娜补线结论落盘：蓝牙 hci_qca/WCN 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。蓝牙为 L2 预备（L0 未通过前不进 L1/L2），本线不改分级、不阻塞真机三步。伊蕾娜以研究包 655 条目版为基准核对。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）蓝牙 hci_qca/WCN 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 相邻平台 hci_qca 现状

- 【已验证（转达）】SM8550/8650 为 WCN7850 UART hci_qca serdev H4 IBS 路径，与 WLAN PCIe ath12k 共 PMU pwrseq；ishtar 固件加载后设公开地址，bootloader 不给地址、需用户态 `btmgmt public-addr`。
- 本地对照（口径修正）：onyx 本地样本已定 **WCN7750**（BTFM 版本串 `PF=WCN7750ROM=0100`、dtbo compatible `qcom,wcn7750-bt` 实测、btqca WCN7750 草案，样本实测级、非本机运行时等价证明），与 WCN7850/786x 均不同型号；且 onyx WiFi 不是 PCIe ath12k、走 icnss2 集成（PCIe disabled），转达的「与 ath12k 共 PMU pwrseq」形态只作参考，onyx 电源序列以本地八轨 DT 实测为准。BD 地址来源本地仍待只读采集（persist `bluetooth/.bt_nv.bin` 类候选），ishtar 的 btmgmt 设地址先例只作备选路径登记，未定版。

## 2. onyx 料号推断与查不到项

- 【推断（转达）】onyx BT 5.4 很可能 WCN786x：7861 同 UART、2026-12 已有 `qcom,wcn7861-bt` fallback `wcn7850-bt` bring-up hci0 UP，但固件名须自己写 `firmware-name`，错/缺会静默回退 7850 失败；两件固件 `brhbtnv20.bin` + `brhbtfw20.tlv` 缺一即失败。固件不在 linux-firmware、本机私有不可再分发，NVM 板级 RF 抄别机不保证指标。
- 【查不到（转达）】onyx 料号/UART/enable/rails/固件/地址/coex/Gunyah 关系、零售 s2idle 保持连接唤醒。
- 本地对照（口径修正）：料号本地已定 WCN7750，转达的 WCN786x 推断以本地样本为准、不得采信，也不得称 onyx 蓝牙芯片未知；7861 的 compatible/fallback/`brh*20` 固件名不适用于 onyx。本地固件供给已闭：BTFM orn*10（`ornbtfw10.tlv` 121,827 B、`ornnv10.bin` 9,928 B，btqca TLV 路径用 `.tlv` 件勿混 `.mbn`），hmt*20（WCN7850/Hamilton）并存但 onyx 禁用；btqca 草案新增 `QCA_WCN7750=11` + orn 模板 `qca/ornbtfw%02x.tlv`/`qca/ornnv%02x.bin`，独立 worktree 编译/modpost/binding 全过（btqca.ko 470,736 B、hci_uart.ko 2,112,952 B，CRC 零 mismatch），未进主候选。转达「错固件名静默回退失败」与本地「hmt*20 使芯片复位」警告同向，固件名映射须显式定版、禁止试错。NVM 板级 RF 本地同为 orn 本机件、不可再分发口径一致（R-070 供给面）。UART/enable/八轨 rails 本地 DT 实测在册（LR），oper speed、BD 地址来源未采集；load_uA 维持 0+TODO、阻塞已降为 L2 功能定版（L2 先查八轨 DT 是否带 `regulator-allow-set-load`）。coex/Gunyah/s2idle 保持连接本地未采集未验，suspend 默认禁用不变。

## 3. IBS 残留与波特率坑

- 【已验证（转达）】IBS 残留坑：`qca_power_off` 不清 IBS 状态、2 s 内快速上电/设地址首帧 -84/-110 crash，v3 修复合入未确认；波特率表无 8 Mbps，DT 写 8000000 会静默回落 115200 失配，7861 用 3200000。
- 本地对照：onyx UART oper speed 未采集定版，转达的 3200000 是 7861 数值、不得套 WCN7750；本地 DT max-speed 须以本机采集为准，且须核对 hci_qca 波特率表是否含该值、防静默回落失配，此点采纳为 L2 验收口径（未实施）。IBS 快速重上电 crash 本地未验，L2 实测须含快速 power cycle 用例；候选自建 btqca/hci_uart 绕开原厂 bluetooth 54 protected 面（签名 (a) 下即可推进），但 IBS 行为差异须实测、不得预设等价。

## 4. coex 与音频编码

- 【已验证（转达）】coex 板级无 mainline 通道（ath12k 无 WMI_COEX 下发），Pad 3 2.4 GHz 满载 A2DP 断续、原厂正常；验收须 2.4 GHz 满载测 A2DP，不用 5/6 GHz 掩盖。
- 【推断（转达）】aptX/LHDC5 HyperOS ≠ NixOS：aptX/HD 为软件路径，LHDC/Adaptive Lossless 走 ADSP offload 无通道，SBC/aptX/LDAC 为验收基线。
- 本地对照：onyx WiFi 走 icnss2 非 ath12k，coex 通道本地同样未采集无评估，转达的 2.4 GHz 满载 A2DP 验收口径采纳登记（未实施，L2 前不承诺）。音频侧本地 H-PD-2 BLOCKED、音频 L2 OUT，ADSP offload 无通道与本地口径一致；编码基线 SBC/aptX/LDAC 只作 L2 验收登记，未立项未定版。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 相邻平台 | 8550/8650 WCN7850 UART hci_qca H4 IBS、与 ath12k 共 pwrseq；ishtar 需 btmgmt 设公开地址 | 转达已验证；本地 onyx 为 WCN7750+icnss2、BD 地址来源未采集，btmgmt 仅备选登记 |
| onyx 料号 | BT 5.4 推断 WCN786x，7861 fallback bring-up、固件名须显式写、brh 两件缺一失败 | 转达推断；本地口径修正为 WCN7750（样本级），786x 不采信，orn*10 供给已闭、hmt*20 禁用，btqca 草案构建全过未进主候选，load_uA 0+TODO |
| IBS/波特率 | power_off 不清 IBS、2 s 快速上电 crash、修复合入未确认；8 Mbps 静默回落 115200 | 转达已验证；本地 oper speed 未采集、7861 数值不套，快速 power cycle 与波特率表核对入 L2 验收（未实施） |
| coex/编码 | coex 无 mainline 通道、2.4 GHz 满载 A2DP 断续；LHDC 走 ADSP offload 无通道，SBC/aptX/LDAC 基线 | 转达已验证+推断；本地 coex 未采集、H-PD-2 BLOCKED/音频 L2 OUT 不变，验收口径登记未实施 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 modem IPA 数据面一线，与触控、相机 CAMSS 维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
