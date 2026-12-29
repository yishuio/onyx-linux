# 伊蕾娜补线结论落盘：蓝牙配对与连接管理用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针已停、第二段未授权）。蓝牙配对与连接管理用户态不进 L0/L1 分级不变。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）蓝牙配对与连接管理用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。

## 1. 结论先行

- 【推断（转达）】用户态与 SoC 解耦，HCI 起来后 BlueZ+PipeWire 提供配对、A2DP/AVRCP/HFP/HID；门槛是控制器料号、传输、固件、BD_ADDR。
- 本地对照：本地无线 WCN7750+icnss2 样本级、蓝牙 btqca 草案 load_uA=0 TODO 阻塞启用口径不变，BlueZ 骨架现成不等于 onyx 蓝牙已通。

## 2. 双系统 bond

- 【推断（转达）】双系统同 BD_ADDR 的 bond 会互顶需重配，密钥不共享、不进 Nix store，/var/lib/bluetooth 持久化。
- 本地对照：本地分区仅设计 PL-01..09 未满足、密钥不进构建输入口径不变，bond 持久化仅设计、未实施不得称已可用。

## 3. 缺口与先行路线

- 【推断（转达）】LE Audio/Auracast 实验缺 UI，aptX Adaptive/Lossless 查不到、LHDC v5 开发中，MAP/PBAP 为 dummy，手表无等价；NixOS 先经典蓝牙+HID。
- 本地对照：本地蓝牙 L2 预备、音频 L2 OUT/H-PD-2 BLOCKED 口径不变，先经典+HID 仅路线、LE Audio 与手表等价不得承诺。
