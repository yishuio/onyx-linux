# 伊蕾娜补线结论落盘：mobile-nixos 与 NixOS aarch64 设备支持/cache 覆盖（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）补线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断/判断项已标注。伊蕾娜只核查、未提交任何东西。
- 研究包对账：伊蕾娜确认已收到核对 580 条目版研究包。

## 1. mobile-nixos：无 SM8735/onyx 条目

- mobile-nixos Snapdragon 方向已转向 mainline 内核（NLnet 资助 SDM845、SM8150、SC7280/QCS6490），无 SM8735/`onyx` 条目。此为「未查到公开记录」，**不能证明不存在**未公开或未索引的工作。
- 只保证对 Nixpkgs unstable 构建、无发布制品；即便将来做 device port，也没有现成镜像可借。
- 未见 uefi-aarch64 mobile-nixos generic target。

## 2. NixOS aarch64 binary cache：用户态不是瓶颈

- NixOS aarch64 有官方 binary cache，stable 与 unstable 均 full set——用户态不是 onyx 瓶颈。
- 瓶颈在内核/DT/firmware：自定义内核/DT/firmware 不在 cache，须自建（与本地等 aarch64 builder、R-070 供给未满足登记一致）。
- 即 cache 覆盖解决的是 stage2 用户态构建成本，不解决 L0/L1 的内核与固件面。

## 3. 判断与对本地路线的影响

- 伊蕾娜判断（推断）：onyx UEFI 路径更贴合通用 NixOS aarch64 UEFI 镜像＋自备内核/DT（systemd-boot/UKI），不必先做 mobile-nixos device port；与本地路线（Mu-Silicium/EDK2 UEFI → ACK/GKI 内核 → NixOS minimal、UKI v4）一致，路线不变。
- mobile-nixos 价值在 stage-1 思路与 Snapdragon mainline 先例，仅作参考，不得按其 SDM845 等先例推断 onyx 可移植性（与本项目「不得仅凭 SoC 相同认定驱动兼容」一致）。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| mobile-nixos onyx 支持 | Snapdragon 转 mainline（SDM845/SM8150/SC7280），无 SM8735/onyx 条目 | 未查到≠不存在；无发布制品 |
| NixOS aarch64 cache | stable/unstable 均 full set | 用户态非瓶颈 |
| 瓶颈 | 内核/DT/firmware 不在 cache 须自建 | 与 builder/R-070 登记一致 |
| 路线 | 通用 aarch64 UEFI 镜像＋自备内核/DT，不必先做 device port | 推断，与本地路线一致、不变 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜其余补线（ABL/fastboot 公开约束、Snapdragon 上游化流程、UKI/EDK2 已知坑）回传后另行落盘核对；本文档待下批批量记账入包。
