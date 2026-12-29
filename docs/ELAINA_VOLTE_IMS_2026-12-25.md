# 伊蕾娜补线结论落盘：VoLTE/IMS 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。本地分级不变：基带 L0/L1 OUT、只读枚举前置、移动数据后置、**语音/IMS/紧急呼叫排除**，本线不改分级、不立项、不阻塞真机三步。伊蕾娜以研究包 670 条目版为基准核对。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）VoLTE/IMS 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 两条路线与同代先例

- 【已验证（转达）】两条路：用户态 Catcrafts imsd（Linux SIP/IPsec/RTP/PipeWire，Fairphone 6 SM7635 欧洲多运营商通话实测）；modem 内 81voltd/OpenIMSd（QMI IMS PDN/SIP/RTP/编解码在 modem，ADSP 音频缺）。
- 【查不到（转达）】SM8550/8650/8750 VoLTE 实测；8650 RedMagic 9S 数据+短信、3G、无 VoLTE；8750 OnePlus 13 LTE data、calls/SMS untested；ishtar modem 未描述。相邻代状态仅作先例，不得推断 SM8735 已有对应支持。
- 本地对照：本地此前口径为「语音最后（libqmi 缺 IMSA/IMSS、ADSP 通话音频未打通，不应列入近期目标）」；imsd 用户态路线是新增转达信息，只登记为远期候选，不改变语音/IMS 排除分级，也不绕过基带只读枚举六门（通路裁决、NV 只读策略、射频不发射证明、脱敏口径、崩溃/回滚、config/DT 前置）。

## 2. imsd 链路形态与打包缺口

- 【已验证（转达）】imsd 用 ModemManager ims PDN + qmicli QRTR UIM AKA/ISIM + P-CSCF PCO + `ip xfrm` IPsec + PipeWire；RTP AMR-WB/AMR/G711，EVS/VoWiFi/VoNR 查不到。nixpkgs/Debian 无 imsd，C++26 需自打包。
- 【推断（转达）】onyx 走 imsd + PipeWire 可避 ADSP voice/ACDB/QMI Voice，前置链长：remoteproc/IPA/rmnet/ModemManager ims bearer/QRTR UIM AKA/ESP XFRM/AMR。
- 本地对照：pin 求值 modemmanager 1.24.2、libqmi 1.38.0 在 pin（求值级，未构建未运行），imsd 不在 pin 与转达一致、本地未独立核 nixpkgs 全量。音频侧 H-PD-2 仍 BLOCKED、音频 L2 OUT，PipeWire 听筒/麦克风 UCM 未立项；「避 ADSP voice」不等于音频链已通，前置链每一环（MPSS PAS、IPA 数据面、ims bearer）本地均未证。

## 3. onyx 规格与查不到项

- 【已验证（转达）】onyx 中国双 Nano、三网、双 VoLTE，第三方称无 eSIM、官方查不到；mbn/EFS/IMS profile 本机绑定不跨机。
- 【查不到（转达）】中国三网 imsd 注册日志、voice PD/Fluence、听筒 UCM、SM8735 MPSS PAS/carveout、DSDA 整机。
- 本地对照：双卡/三网/双 VoLTE 为转达规格信息，本地未采集 SIM/UIM/运营商 profile，且本地纪律不读身份信息、不枚举 SIM/IMEI/IMSI；mbn/EFS 本机绑定与 B 集已加密上云（口令待抄存）口径一致，不得跨机套用、不得因此放宽 NV 写面。eSIM 有无本地未证实，待 eSIM/UIM 线回传再核对，不在此预判。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 路线 | 用户态 imsd（FP6 实测）与 modem 内 81voltd/OpenIMSd 两条 | 转达已验证；本地仅登记远期候选 |
| 同代先例 | 8550/8650/8750 VoLTE 实测查不到，零售多为 data-only | 转达查不到；不得推断 SM8735 |
| imsd 链 | MM ims PDN+UIM AKA+P-CSCF+IPsec+PipeWire，AMR 系 | 转达已验证；本地前置链全未证、imsd 需自打包 |
| onyx | 双 Nano/三网/双 VoLTE，mbn/EFS 本机绑定 | 转达已验证；本地未采集、不读身份信息 |
| 分级 | 语音/IMS/紧急呼叫排除不变 | 本地口径；不立项、不阻塞真机三步 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 SMMU 深查一线，与 eSIM/UIM、panel/DDIC 维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
