# 伊蕾娜补线结论落盘：eSIM/UIM 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。本地分级不变：基带 L0/L1 OUT、只读枚举前置、移动数据后置、语音/IMS/紧急呼叫排除，本线不改分级、不立项、不阻塞真机三步。伊蕾娜以研究包 671 条目版为基准核对。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）eSIM/UIM 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. lpac 与 ModemManager 分工

- 【已验证（转达）】lpac 支持 SGP.22 v2.2.2/v2.3，QMI QRTR 后端自 v2.0.2，Alpine/pmOS 有包，lpa-gtk 做 profile/SM-DS/notification。
- 【已验证（转达）】ModemManager 有 Eid/SimType/EsimStatus/primary slot，但无 profile 管理；lpac 经 QRTR QMI UIM 绕 MM（Pixel 3a mmcli+lpac 先例）。
- 本地对照：pin 求值 modemmanager 1.24.2、libqmi 1.38.0 在 pin（求值级，未构建未运行）；lpac 是否在 pin 本地未核，不得称开箱可用。本地纪律不发 UIM 身份类请求、不读 IMEI/IMSI/ICCID，profile 管理属写面，未定版前不接入、不枚举。

## 2. 双卡形态与同代先例

- 【已验证（转达）】MM Multi SIM 是 Single Standby 切换 reprobe，非 DSDS/DSDA；8550/8650/8750 DSDA 与 Linux 落差明显。
- 【查不到（转达）】8550/8650/8750 上 lpac qmi_qrtr eUICC 实测；remoteproc mainline SIM 8650 自报、8550 查不到、8750 参考/平板。相邻代状态仅作先例，不得推断 SM8735 已有对应支持。
- 本地对照：本地此前口径为先单卡单 APN、UIM 双卡/DSDA 复杂（modem IPA 线），与转达一致；双卡验收形态本地未定版，不因 MM 有 primary slot 就称 DSDS/DSDA 可用。

## 3. onyx 规格与验收目标

- 【已验证（转达）】onyx 中国版 `25053RT47C` 与国际版均双 Nano、无 eSIM（Notebookcheck 亦 no）。
- 【推断（转达）】双实体卡是验收目标；可拆 eUICC 卡可用 lpac，板载 iSIM 非验收、原生 eSIM 非目标。X75 DSDA/iSIM 是硅能力，整机未证。
- 本地对照：**口径更新**——此前本地登记「国行大概率无 eUICC（推断，未本地证实）」「eSIM 有无待核对」，本线转达双版本均无 eSIM，后续引用以「转达已核查无 eSIM、本地未独立复核」为准，不得再称完全未知，也不得当本地实测。双实体卡为转达推断的验收目标，本地未定版、未立项；基带只读枚举六门（通路裁决、NV 只读策略、射频不发射证明、脱敏口径、崩溃/回滚、config/DT 前置）未满足，SIM/UIM 形态本地未采集。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| lpac | SGP.22 v2.2.2/v2.3、QMI QRTR 后端、lpa-gtk | 转达已验证；pin 内有无本地未核 |
| MM | 有 Eid/SimType/EsimStatus/primary slot，无 profile 管理 | 转达已验证；本地 pin 求值级 |
| 双卡 | MM Multi SIM 为 Single Standby 切换，非 DSDS/DSDA | 转达已验证；本地先单卡口径不变 |
| 同代先例 | 8550/8650/8750 lpac eUICC 实测查不到 | 转达查不到；不得推断 SM8735 |
| onyx | 双版本双 Nano、无 eSIM | 转达已验证；本地未独立复核、未采集 |
| 分级 | 基带 L0/L1 OUT、移动数据后置不变 | 本地口径；不立项、不阻塞真机三步 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 pinctrl 深查一线，与 SMMU 深查、时钟深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
