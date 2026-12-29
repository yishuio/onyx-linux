# 伊蕾娜补线结论落盘：USB gadget/configfs 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。gadget 是 L0 强标记（枚举+SSH）所在面，本结论不改分级、不改 UKI v4 绑定、不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）USB gadget/configfs 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 703 条目版为基准核对；只核查、未提交任何东西。

## 1. gadget 非障碍，分水岭在 role/glue/VBUS；HS peripheral 先行

- 【已验证（转达）】三代 DWC3+HS eUSB2+SS QMP+PMIC-GLINK/UCSI role；gadget 非障碍，分水岭 role/glue/VBUS quirk。peripheral 或 otg 无 role-switch 落 peripheral 最稳，8750 参考如此。
- 【已验证（转达）】零售 8550 13 Ultra peripheral、一加 11 恢复、8650 Pad Pro Working、8750 Y700 HS 网络；SS gadget 实测查不到，明确 HS。
- 本地对照：与本地 L0 路线同向——L0 闭包含 `dwc3-msm`（89 件内），基底 `/soc/ssusb@a600000` `qcom,dwc-usb3-msm`、子节点 `dwc3@a600000 snps,dwc3`，核心 dwc3/gadget/NCM/ACM 在候选 config 为 `=y`（`docs/kernel/L0_RUNTIME_PREREQ_2026-12-25.md`）；探针第二段强标记即 gadget 枚举+SSH。本地运行时零验证，role/VBUS 行为未实测，不得据零售先例宣称 onyx gadget 可用。

## 2. configfs 复合面；MTP 走 FunctionFS

- 【源码依据（转达）】configfs ACM/ECM/NCM/RNDIS/mass/FunctionFS，MTP 无 f_mtp、走 ffs+umtprd；pmOS/Mobian NCM 常用。链 configuration→UDC 可见清断，endpoint 16 含 ep0，全组合零售查不到；function≠system，ECM remote host 武装；pullup 须 bind/VBUS/soft role 先 bind 不可见。
- 本地对照：本地 L0 只登记 NCM/ACM 核心为 GKI 内建面，未定版 configfs 复合清单，MTP/mass/RNDIS 未立项；探针只以 NCM/ACM 枚举+SSH 为强标记，不扩大到复合功能验收。endpoint 数、Windows RNDIS 顺序等本地未核，不套写。

## 3. suspend 插拔与 GLINK/UCSI 时序

- 【已验证（转达）】suspend 插拔 pmic_glink/UCSI 时钟前 role，Pad 3 s2idle 拔 reset，2026-12-11 v3 拔 6 插 4 无、无补丁 5/5，合入查不到。链 PMIC ADSP glink→ucsi→connector→role→dwc3 UDC→configfs→altmode mux，GLINK 竞态顺序 wake resume UCSI peripheral pullup 枚举。
- 本地对照：本地 suspend 默认禁用，suspend 插拔只登记不实施；H-PD-2 BLOCKED 不变，pmic_glink/UCSI 本地通路未裁决。探针 RAM-only、不依赖 suspend 恢复，插拔时序不构成探针判据。

## 4. onyx 是 HS peripheral/OTG，非 SS/DP

- 【已验证·onyx（转达）】HS peripheral/OTG 非 SS/DP：SoC USB 3.1 Gen2、整机 USB2 OTG，overlay high-speed 禁 QMP；kera 数值不可抄（rail L7K vs tuna L3B+L2B）。
- 【源码依据（转达）】ssusb `a600000` dwc-usb3-msm、dwc3 snps、eusb2 `88e3000` snps、qmp `88e8000` combo；onyx phy eusb2+nop high-speed、qmp disabled，repeater 四组 host/factory/peripheral/ms；SS 走线相反、打开不成立（推断）。pmic_glink channel ADSP charger_pd/ucsi/connector/altmode，battery/mca disabled，downstream 非 upstream，wcd SBU 后置。
- 本地对照：与本地实机 FDT 登记一致——HS PHY `hsphy@88e3000`（eUSB2）okay、SS PHY `ssphy@88e8000`（QMP USB3/DP combo）disabled，L0 NCM 跑 USB2 高速、不依赖 SS PHY，DP altmode 原厂未启用、L0/L1 不得写进降级预案（`docs/hardware/USB_ROLE_PD_2026-12-24.md`）。本地 dtbo repeater 节点 `eusb2-repeater@fd00` 样本级在册，repeater 四组映射、rail 数值本地未逐项转录复核，不套写；kera 数值不采信，onyx-v-oss 未核未采用。SS/DP 非目标不变。

## 5. 迁移门序 G0–G6

- 【推断（转达）】HS peripheral 高、host 中高、PD 中、SS/DP 不可；flatten tuna compatible 查不到，clock/reset/GDSC 不等 8750，repeater 查不到，前置保持 HS。门 G0 QMP disabled→G1 映射→G2 ACM+NCM HS20→G3 UCSI repeater→G4 host VBUS→G5 s2idle→G6 非目标；Windows RNDIS 双、mass 只读、MTP 互斥；非 SS/DP/audio/EUD/factory/charger/kera。
- 本地对照：门序只登记未实施；本地 L0 已按 HS/NCM+ACM 备料（闭包+config `=y`），host/PD/s2idle 均后置，flatten 形态与 tuna compatible 本地未核。G2 与探针强标记同向但运行时零验证，不得提前宣称通过。

## 6. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| gadget 分水岭 | DWC3+HS eUSB2+SS QMP+GLINK/UCSI role，障碍在 role/glue/VBUS，peripheral 最稳 | 转达已验证；本地 L0 闭包同向，运行时零验证 |
| 零售先例 | 8550/8650/8750 peripheral/HS 网络先例，SS gadget 实测查不到 | 转达已验证；不推断 onyx 可用 |
| configfs | ACM/ECM/NCM/RNDIS/mass/ffs，MTP 走 ffs+umtprd，pullup 先 bind | 转达源码依据；本地只登记 NCM/ACM，未定版复合清单 |
| suspend 插拔 | GLINK/UCSI 时钟前 role、s2idle 拔 reset，修复合入查不到 | 转达已验证；本地 suspend 默认禁用，只登记 |
| onyx 形态 | HS peripheral/OTG 非 SS/DP，overlay high-speed 禁 QMP，kera 数值不可抄 | 转达 onyx 原文；本地实机 FDT hsphy okay/ssphy disabled 一致 |
| 迁移门序 | G0 QMP disabled→G2 ACM+NCM HS→G3 UCSI→G4 host→G5 s2idle，SS/DP 非目标 | 转达推断；本地未实施，HS 先行不变 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 I3C、QRTR/QMI 两线，与 SDC/microSD 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
