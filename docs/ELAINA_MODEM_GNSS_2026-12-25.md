# 伊蕾娜补线结论落盘：Snapdragon mainline modem/GNSS 支持现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。本地分级不变：基带 L0/L1 OUT、只读枚举单独立项前置、移动数据后置、语音/IMS/紧急呼叫排除。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）补线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断/排序项已标注。伊蕾娜只核查、未提交任何东西。

## 1. 断点在中间：IPA 未上游、固件不可再分发

- 栈上下两端成熟（QRTR/QMI/ModemManager/LOC/lpac），断点在中间：SM8650 以后 IPA 未上游（上游只到 v5.5/SM8550）、modem 固件不可再分发、VoLTE 音频/IMS 缺口（转达）。相邻代状态仅作先例，不得推断 SM8735 已有对应支持；SM8735 IPA 版本伊蕾娜公开查不到。
- modem 固件必须是 OEM 签名原厂镜像经 PAS 认证，只能自有设备提取 staging，NixOS 镜像不能内置；还需 pd-mapper/tqftpserv/rmtfs 守护进程集成（转达）。与 HyperOS 共存时 modem NV/persist 共享先例查不到——查不到 ≠ 不存在，共存写面在本地定版前不得假设安全。
- OnePlus 13 树外矩阵 modem 仅 testing（LTE 数据 opt-in，通话/短信未测），无上游内核蜂窝可用记录（转达）；树外先例不得当 mainline 可用证据。

## 2. 本地对照

- 本地闭包并集 77 件 / 14,788,664 B 复算一致，MODEM-FW 530 文件 / 112,090,096 B 在册（`modem.bNN` 34 件），供给存在 ≠ 可打包：分段完整性/PAS 认证/carveout 未证，与伊蕾娜「OEM 签名+PAS、自有提取 staging、镜像不内置」口径一致。`rmtfs` 三清单命中仍为 0，NV 远程文件服务形态未知，是只读枚举立项前必查项；引入 rmtfs 即新设 NV 写面须先定版。
- pin 求值：modemmanager 1.24.2、libqmi 1.38.0、libmbim 1.34.0、qrtr 1.2、rmtfs 1.3、tqftpserv 在 pin，仅 pd-mapper 不在 pin——与伊蕾娜「上端成熟、守护进程需集成」一致（求值级，未构建未运行）。候选 config 中 `CONFIG_QRTR/MHI_BUS/RMNET` 均未设，入镜像前须补 config 并走 fragment/KMI 复核。
- 只读枚举六门（通路裁决、NV 只读策略、射频不发射证明、脱敏口径、崩溃/回滚、config/DT 前置）缺一不开，不读身份信息、不枚举 SIM/IMEI/IMSI，本地口径不变。

## 3. 排序（伊蕾娜推断）

- GNSS 先行（modem 起后 LOC 路径现成）、数据次之（卡 IPA 版本数据，SM8735 IPA 版本查不到）、语音最后（libqmi 缺 IMSA/IMSS、ADSP 通话音频未打通，不应列入近期目标）。
- eSIM 靠 lpac 现成，但 onyx 国行大概率无 eUICC（推断，未本地证实，不得据此立项或排除）。
- 与本地分级一致：只读枚举前置、移动数据后置、语音/IMS 排除；GNSS 先行仅在 modem 通路裁决与六门满足后才谈，不提前立项。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 栈两端 | QRTR/QMI/ModemManager/LOC/lpac 成熟 | 转达；本地 pin 求值一致 |
| IPA | SM8650 以后未上游，上游只到 v5.5/SM8550；SM8735 版本查不到 | 转达 |
| modem 固件 | OEM 签名原厂镜像经 PAS，自有提取 staging，镜像不内置 | 转达；本地供给口径一致 |
| 守护进程 | pd-mapper/tqftpserv/rmtfs 需集成 | 转达；本地仅 pd-mapper 不在 pin |
| NV/persist 共存 | 与 HyperOS 共享先例查不到 | 转达；本地 NV 写面未定版 |
| OnePlus 13 先例 | 树外 modem 仅 testing，通话/短信未测 | 转达，不得当 mainline 证据 |
| 排序 | GNSS 先行、数据次之、语音最后不列近期目标 | 伊蕾娜推断；本地分级一致 |
| eSIM | lpac 现成，国行大概率无 eUICC | 推断，未本地证实 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜其余补线（指纹/NFC/震动、CPU 调频/热管理、TEE/TrustZone 主线现状）回传后另行落盘核对；本文档待下批批量记账入包。
