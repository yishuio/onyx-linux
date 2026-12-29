# 伊蕾娜补线结论落盘：VPN 与代理用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针已停、第二段未授权）。VPN 与代理用户态不进 L0/L1 分级不变。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）VPN 与代理用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。

## 1. 结论先行

- 【推断（转达）】系统 VPN 骨架成熟：NetworkManager 原生 WireGuard、其余插件，NixOS 声明式四条路径；缺移动语义，常开/断网保护/分应用/瓷砖需自拼。
- 本地对照：本地 WiFi L1 预备（WCN7750+icnss2）、基带只读枚举前置口径不变，VPN 骨架成熟不等于 onyx 网络通路已通。

## 2. 分应用与 kill switch

- 【推断（转达）】分应用无 Android per-UID 等价，只有 netns、cgroup mark、透明 TUN、profile 拼装；NM 无 kill switch，掉线默认直连，lockdown 需独立 nftables 规则集。
- 本地对照：本地 LSM bpf-only 已定版口径不变，分应用与断网保护不得按 HyperOS/Android 语义承诺。

## 3. 风险与先行路线

- 【推断（转达）】DNS/IPv6 泄漏与开机窗口是主要风险；NixOS 先 WireGuard 全隧道+DNS+独立 kill switch。
- 本地对照：本地 NixOS minimal 求值通未构建、全构建等 aarch64 builder 口径不变，先行路线仅设计、未实施不得称已防护。
