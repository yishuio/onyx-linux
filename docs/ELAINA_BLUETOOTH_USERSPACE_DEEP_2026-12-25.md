# 伊蕾娜补线结论落盘：蓝牙用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。蓝牙维持 L2 预备，不进 L0/L1，不改 UKI v4 绑定、不阻塞真机三步。本文与既有蓝牙 hci_qca/WCN 深查、音频用户态深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）蓝牙用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。芯片/固件/BD 地址/UART/coex【查不到】为转达侧口径，本地口径优先（见本地对照）。

## 1. 结论先行

- 【已验证（转达）】BlueZ + PipeWire 用户态成熟：hci 通路一通，配对/A2DP/HFP 用户态无结构性缺口。
- 【已验证（转达）】墙在下层：hci 驱动、固件供给、BD 地址来源、IBS 低功耗、WiFi coex，任一未通用户态无从发力。
- 【已验证（转达）】LE Audio 仍 experimental，首期以 A2DP/HFP 为验收目标，不把 LE Audio 列首期门槛。
- 【已验证（转达）】公开宣称蓝牙版本 6.0/5.4 不一致，不得据宣称版本反推芯片型号。
- 【查不到（转达）】芯片型号、固件名、BD 地址来源、UART 接法、coex 通道。
- 本地对照：本地样本已定 **WCN7750**（BTFM 版本串、`qcom,wcn7750-bt` 实测登记），转达「芯片查不到」不覆盖本地登记；786x 推断不采信。蓝牙固件 BTFM **orn\*10 供给已闭、hmt\*20 禁用**。候选自建 btqca 草案（WCN7750）编译/modpost/binding 全过、CRC 零 mismatch，但 **load_uA=0 TODO 仍阻塞启用、未进主候选**；自建路线绕开原厂 bluetooth 54 protected 面。蓝牙维持 L2 预备、L0/L1 OUT 不变。

## 2. BlueZ / PipeWire 用户态

- 【已验证（转达）】BlueZ（bluetoothd）+ PipeWire/WirePlumber 为 mainline 常规组合，A2DP/HFP 桌面集成成熟。
- 【已验证（转达）】LE Audio（BAP/广播音频）仍 experimental，控制器与用户态双侧均未到默认可用。
- 本地对照：与音频用户态深查口径一致——HCI 起后 BlueZ+PipeWire 非 A2DP 阻塞，风险在控制器、HFP、LE 实验与 offload 无等价；音频整体仍 H-PD-2 BLOCKED、L2 OUT，蓝牙音频不单独提前立项。LHDC 走 ADSP offload、无 mainline 通道（既有 hci_qca 深查口径）。

## 3. 下层墙：hci / 固件 / BD / IBS / coex

- 【已验证（转达）】hci 驱动与固件供给是第一道墙：固件名/选份错则控制器起不来，用户态只能看到无适配器。
- 【已验证（转达）】BD 地址来源（固件/NV/DT 注入）未明时可能出现随机/全零地址，配对记录跨重启失效。
- 【已验证（转达）】IBS 低功耗与 coex（2.4 GHz 与 WiFi 共存）无 mainline 通道时，症状为断续与唤醒异常而非明确报错。
- 本地对照：本地 hci_qca 深查已登记 8550/8650 WCN7850 UART H4 IBS 先例、IBS 残留快速上电 crash、8 Mbps 静默回落 115200、coex 无 mainline 通道 2.4 GHz 满载 A2DP 断续；onyx 侧 orn\*10 供给已闭，但 btqca 草案 load_uA=0 未定版、BD 地址来源与 UART 数值未采集，不得套写先例数值。WiFi 侧 WCN7750+icnss2、固件五件未决、R-070 未满足，coex 验收须与 WiFi 同批。

## 4. 版本宣称与芯片判别

- 【已验证（转达）】onyx/POCO F7 公开规格蓝牙版本宣称 6.0 与 5.4 并存、不一致。
- 【推断（转达）】宣称版本是营销口径，不构成芯片判别证据，不得反推无线芯片型号或 LE Audio 能力。
- 本地对照：本地芯片判别以样本实测为准（WCN7750，BTFM 版本串与 `qcom,wcn7750-bt`），不以宣称版本改登记；LE Audio 是否可用须以控制器能力实测为准，首期不立项。

## 5. onyx 迁移与验收

- 【推断（转达）】顺序：hci 枚举与固件加载 → BD 地址稳定 → 配对/A2DP → HFP → IBS/coex 长稳；LE Audio 后置实验。
- 本地对照：蓝牙维持 **L2 预备**，前置为 btqca load_uA 定版（现维持 0+TODO）、固件选份 orn\*10、BD/UART/coex 采集；不进 L0/L1、不阻塞真机三步。验收不得以「能配对」代替 IBS/coex 长稳，不得称蓝牙可用。
- 来源（转达，未本地复核原文）：BlueZ/PipeWire 项目文档与公开规格页。引用时标转达，不得当本地实测。
