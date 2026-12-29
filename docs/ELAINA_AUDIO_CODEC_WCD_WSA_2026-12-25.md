# 伊蕾娜补线结论落盘：音频 codec WCD/WSA 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。音频为 L2 OUT（H-PD-2 BLOCKED），本线不改分级、不阻塞真机三步。伊蕾娜以研究包 653 条目版为基准核对。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）音频 codec WCD/WSA 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 框架成熟，零售出声卡在板级逐机项

- 【已验证（转达）】框架成熟：LPASS RX/TX/VA/WSA macro、SoundWire、WCD/WSA、ADSP AudioReach GPR q6apm/q6prm 均有主线基础；零售出声卡在板级型号/port/topology/校准逐机。先例：SM8550 MTP WCD9385+WSA8845、SM8650 WCD9390/9395、SM8750 MTP/QRD SoundWire speakers/headset/DMIC 均有先例，但录音/零售验收不完整。
- 本地对照（口径修正）：onyx 样本拓扑已本地枚举定版——**WCD9378 codec + 2× AW882xx smart PA + 2× SIA91xx**（FDT 节点 okay 枚举），WCD939x/WSA macro 节点为 `disabled`、疑 vendor_dlkm 公共超集未装配，**不得认定 onyx 有 WSA 功放**；tfa98xx/fs19xx/wcd938x 同理不得据模块清单宣称装有。即 onyx 不是 WCD939x+WSA 形态，转达的 MTP/QRD 先例只作框架参考、板级项零可复用。本地音频闭包 63 件、H-PD-2 仍 BLOCKED（主阻塞用户态 pd-mapper+adsprpcd，12:46 复核：有件、无 onyx 数据），与转达「卡在逐机项」同向。

## 2. 扬声器保护：能出声 ≠ 有保护

- 【源码依据（转达）】扬声器保护为 WSA V/I + ADSP SP/SP_VI/control link/tuning/R0/T0；2026-12 WSA88xx 系列合入未确认、零售验收查不到；能出声 ≠ 有保护，先低音量限增益。
- 本地对照：onyx 功放是 AW882xx/SIA91xx 第三方 smart PA、非 WSA，WSA 保护链不适用；本地等价风险是 AW882xx ACF 调音固件与扬声器单元一一对应、错配同 ACDB 风险，且 AW882xx/SIA91xx 分工未知（音频第一未知）——分工未明前任何「先点亮一颗功放」实验可能把信号送进错误负载，本地门禁已定低增益、单通道、限时（G-A5），与转达「先低音量限增益」一致。AW882xx 具体 PID 未知（下游家族名覆盖多 PID），SIA91xx 无主线驱动、寄存器表未知。

## 3. onyx 推断与查不到项

- 【推断（转达）】onyx 不预设 WCD9395+WSA8845：规格立体声无 3.5mm，小米有 WCD+Cirrus CS35L41 先例，先确认 codec/功放/DMIC/USB-C mux/听筒；ACDB ≠ mainline .tplg，HyperOS ACDB 不推导可复用/再分发。
- 【查不到（转达）】onyx WCD/WSA/第三方 codec、SoundWire port、topology/UCM/校准、Gunyah ADSP 所有权。
- 本地对照（口径修正）：codec/功放型号本地已确认（WCD9378+AW882xx×2+SIA91xx×2，样本级枚举），转达「查不到」以本地为准、不得称型号未知；但 SoundWire port 细节、topology/UCM/校准、DMIC/USB-C mux/听筒路径、Gunyah ADSP 所有权本地同样未定版。WCD9378 疑 non-SDCA mobile 熔丝（理论兼容、FDT 属性待枚举），主线只有 SDCA 形态已合并、mobile 形态 v3 系列（2026-11）未合并且 MBHC/EAR 未实现；无 tuna 声卡机器驱动。ACDB/mixer overlay/ACF 清单待离线枚举（C-011），ACDB 不可再分发、不得进公开镜像，与转达一致。厂商 AudioReach 路线难度高、主线路线极高，桌面期先蓝牙音频替代（绕过 ADSP 音频图），分级不变。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 框架 | LPASS macro/SoundWire/WCD/WSA/q6apm/q6prm 成熟，零售卡板级型号/port/topology/校准；8550/8650/8750 MTP/QRD 有先例、录音/零售验收不完整 | 转达已验证；本地 onyx 为 WCD9378+AW882xx/SIA91xx、WSA 节点 disabled 超集，先例零可复用 |
| 扬声器保护 | WSA V/I+ADSP SP 链，WSA88xx 合入未确认、零售验收查不到，能出声≠有保护，先低音量限增益 | 转达源码依据；本地非 WSA 功放，等价风险在 ACF 错配与双功放分工未知，门禁低增益单通道限时 |
| onyx | 不预设 WCD9395+WSA8845，先确认 codec/功放/DMIC/mux/听筒；ACDB≠.tplg、不可推导复用/再分发 | 转达推断；本地型号已定（样本级），port/topology/校准/ADSP 所有权未定版，H-PD-2 BLOCKED、音频 L2 OUT |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补蓝牙 hci_qca/WCN 一线，与 UFS PHY/host、WiFi ath12k/WCN 维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
