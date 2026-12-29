# 伊蕾娜补线结论落盘：GNSS/定位 LOC 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。基带 L0/L1 OUT、只读枚举前置、移动数据后置、语音/IMS/紧急呼叫排除，本线不改分级、不阻塞真机三步。伊蕾娜以研究包 660 条目版为基准核对。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）GNSS/定位 LOC 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 链路形态：modem 固件内、AP 无内核驱动

- 【已验证（转达）】GNSS 在 modem 固件，AP 无内核驱动：MPSS → QRTR → QMI LOC (ID16) → libqmi → ModemManager `qcom-soc` → D-Bus → GeoClue。LOC 不依赖 IPA，standalone 可先于数据面。ModemManager 1.10 起支持 LOC、SUPL/MSB、gps-raw/NMEA、AGPS MSA/MSB；1.24 无 SIM/suspend 低功耗。
- 【查不到（转达）】SM8550/8650/8750 零售/参考主线 GNSS 实测；先例是 Fairphone 5（QCM6490）、FP6 2026-06 pmOS（MM/libqmi 补丁未打时 QMI error 46，新固件拒旧 LOC）、SDM845 OnePlus 6 Partial（户外 15 分首定位）。相邻/旧代先例不得推断 SM8735 LOC 可用。
- 本地对照：pin 求值 modemmanager 1.24.2、libqmi 1.38.0 在 pin（求值级，未构建未运行），与转达「MM 1.24 无 SIM/suspend 低功耗」版本口径相容；nixpkgs geoclue2 `enableModemGPS` 本地未核，不得称已接线。候选 config `CONFIG_QRTR/MHI_BUS/RMNET` 未设，modem 通路未裁决、只读枚举六门未满足，GNSS 不提前立项；LOC 不依赖 IPA 不等于可绕过 modem PAS/守护进程/NV 写面门禁。

## 2. 频段、XTRA/SUPL 与版本对齐

- 【已验证（转达）】SM8735 宣称三频 L1/L2C/L5 + Sensor-Assisted 6.0，onyx 整机双频 L1+L5、无气压计，SoC 三频 ≠ 整机。
- 【已验证（转达）】XTRA/SUPL 注入竞态（indication 先于 response）2026-12-23 MR 仍 open；lock 全开时 Start 成功却无 NMEA，版本须对齐。NI-SUPL TLS 证书 Linux 缺失查不到，不假设 Google。
- 本地对照：onyx 频段/气压计本地样本未登记，转达的整机双频 L1+L5、无气压计只作待核线索，不得当本机实测或验收基线；本地 dtbo 无气压计 AP 侧节点、传感器推定在 ADSP SSC（样本级），与「无气压计」不构成互证。XTRA/SUPL 注入、证书与版本对齐本地未实施未验，Start 成功不得当定位可用证据，验收须看 NMEA/定位输出。

## 3. 推断与查不到项

- 【推断（转达）】协议可复用、固件板级决定：modem PAS/pd-mapper/rmtfs/EFS → LOC → lock/XTRA/SUPL → 天线 RF → suspend；传感器死推算主线无接口，Android Sensor-Assisted ≠ 主线。默认链 modem QRTR LOC → MM → GeoClue2 modem-gps，gpsd 非必经；nixpkgs geoclue2 有 `enableModemGPS`。
- 【查不到（转达）】SM8735 LOC 消息/版本 TLV、TTFF/L2/天线、suspend 功耗、Mobile NixOS 自动化。
- 本地对照：默认链与本地既有「GNSS 先行仅在 modem 通路裁决与六门满足后才谈」一致（ELAINA_MODEM_GNSS），不构成接线授权；`rmtfs` 本地命中 0、引入即新设 NV 写面须先定版，pd-mapper 不在 pin。传感器 L2 可预备（等 H-PD-2），死推算不预设；suspend 默认禁用，定位低功耗/唤醒不列验收。紧急呼叫与定位合规未立项，Linux 侧不得宣传定位/通话替代能力。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 链路 | MPSS→QRTR→QMI LOC→libqmi→MM→D-Bus→GeoClue，AP 无内核驱动，LOC 不依赖 IPA | 转达已验证；本地 MM/libqmi 在 pin、通路未裁决 |
| 先例 | 8550/8650/8750 零售/参考实测查不到，FP5/FP6/SDM845 为先例 | 转达；不得推断 SM8735 可用 |
| 频段 | SM8735 宣称三频，onyx 整机双频 L1+L5、无气压计 | 转达已验证；本地未登记、只作待核线索 |
| XTRA/SUPL | 注入竞态 MR open，lock 全开 Start 成功可无 NMEA，NI-SUPL 证书查不到 | 转达已验证；本地未实施，Start≠可用 |
| 默认链 | QRTR LOC→MM→GeoClue2 modem-gps，gpsd 非必经 | 转达推断；本地不构成接线授权 |
| 查不到 | SM8735 LOC TLV/TTFF/L2/天线/suspend 功耗 | 转达查不到 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补指纹一线，与相机 CAMSS、NFC 维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
