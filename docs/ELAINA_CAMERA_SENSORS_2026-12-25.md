# 伊蕾娜补线结论落盘：Snapdragon mainline 相机/传感器支持现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。本地分级不变：相机 RAW 后置、可用相机排除，传感器 L2 可预备（等 H-PD-2）、L0 OUT，指纹排除不立项，NFC 单独立项后置。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）补线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断/判断项已标注。伊蕾娜只核查、未提交任何东西。研究包 586 条目版她已收到核对（本线转达时点）。

## 1. 相机：近代 Snapdragon mainline 最靠后的子系统之一

- SM8550/8650 CAMSS raw 采集已进主线但整机启用/tuning 还在补，SM8750 CAMSS 到 2026-12 仍是 v8 评审未见合入；IFE YUV/stats 是 74 patch RFC，ICP 只有 loose RFC，EVA/CVP 无上游工作（转达）。相邻代节奏仅作先例，不得推断 SM8735 已有对应支持。
- 现实路径是 raw＋libcamera soft ISP（转达）；tuning 缺失时只能算能出图，不得称可用相机。
- onyx 三颗 sensor 均未查到 mainline 驱动，大概率都要新写（转达）。**口径修正**：伊蕾娜转达的第三方规格称国行主摄 LYT-600、Poco F7 主摄 IMX882；本地样本登记为主摄 IMX882、超广 OV08F、前摄 OV20B40 双供，且本地公开检索同样无主线驱动命中（主线 `ov08x40` 与 OV08F 不同传感器不得混同）。国行主摄型号以本地样本登记为准，LYT-600 说法未本地证实、不得据此立项；双供意味着前摄选份还须个体判别。

## 2. 传感器：ADSP SSC 后面，基础项已打通

- 传感器在 ADSP SSC 后面：hexagonrpcd＋libssc＋iio-sensor-proxy 3.9 已打通加速度/指南针/光感/距离，依赖本机提取的 registry/config 文件；陀螺与低功耗常开缺口更大（转达）。他机打通不迁移 onyx，registry/config 提取与再分发口径须单独定版。
- 本地对照：pin 求值 libssc 0.4.4、iio-sensor-proxy 3.9 且 `-Dssc-support=enabled`，桥接开箱可用（求值级，未构建未运行）；hexagonrpc 0.5.0 在 pin，pd-mapper/fastrpc 不在 pin。odm sensors/config 实数 64 件（vendor 3 件）。传感器 L2 可预备、等 H-PD-2（有件、无 onyx 数据），与伊蕾娜现状方向一致，本地分级不变。

## 3. 指纹/NFC

- 屏下光学指纹基本无 mainline 路径，伊蕾娜建议直接列为不支持——与本地「指纹排除不立项」一致，不变。
- NFC 若是 NXP/ST NCI 芯片读卡大概率可通，eSE/支付不要期待；onyx NFC 芯片型号伊蕾娜公开查不到（转达）。**本地对照**：样本 `stm_nfc_i2c.ko` 为 ST ST21NFC 字符设备驱动，OF alias 仅 `st,st21nfc`，与 dtbo 节点 `qcom,sn-nci` 不匹配、绑不上（样本形态，本机 dtbo 本体不在本地）；stock `CONFIG_NFC_NCI/HCI/DIGITAL` 全未设，通路是 HAL 直开字符设备；odm 双栈（NXP 与 ST）装配判别未知，qsn*.bin 选份未知。故「NCI 芯片读卡可通」前提在 onyx 未成立，NFC 维持单独立项后置、L0 OUT，前置缺一不开。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| SM8550/8650 CAMSS | raw 采集进主线，整机启用/tuning 在补 | 转达 |
| SM8750 CAMSS | 2026-12 仍 v8 评审未见合入 | 转达 |
| IFE/ICP/EVA | IFE YUV/stats 74 patch RFC，ICP loose RFC，EVA/CVP 无上游工作 | 转达 |
| 相机现实路径 | raw＋libcamera soft ISP，tuning 缺失只能算能出图 | 转达；本地 RAW 后置不变 |
| onyx 三颗 sensor | 均无 mainline 驱动，大概率新写 | 转达与本地检索一致；主摄型号口径见 §1 修正 |
| 传感器 SSC 链 | hexagonrpcd＋libssc＋iio-sensor-proxy 3.9 打通基础项，依赖本机 registry/config | 转达；本地 pin 求值一致，L2 等 H-PD-2 |
| 屏下指纹 | 基本无 mainline 路径，列不支持 | 伊蕾娜建议；本地排除不立项一致 |
| NFC | NCI 读卡或可通、eSE/支付勿期待，芯片型号公开查不到 | 转达；本地样本 ST21NFC 与节点不匹配，后置不变 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜其余补线（modem/GNSS、指纹/NFC/震动、CPU 调频/热管理主线现状）回传后另行落盘核对；本文档待下批批量记账入包。
