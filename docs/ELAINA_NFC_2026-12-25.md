# 伊蕾娜补线结论落盘：NFC 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。本地分级不变：**NFC 单独立项后置、L0 OUT**，本线不改分级、不阻塞真机三步。她已核对研究包 663 条目版为基准。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）NFC 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。本文件是此前指纹/NFC/震动合并落盘（ELAINA_FINGERPRINT_NFC_HAPTICS）之后 NFC 单线的细化，不覆盖旧文件。

## 1. 料号前提与他机参照

- 【已验证（转达）】相对容易的前提是料号：Xiaomi 13 Ultra ishtar（SM8550）ST54K、POCO F7 Pro（SM8650）SN220T（非 F7），SoC 不能推 onyx 料号。onyx 只确认 NFC Yes，料号/总线/eSE 公开查不到。
- **本地口径修正**：本地样本已收窄到双栈并存、装配判别未知（见 §2），不得称料号完全未知，也不得凭他机料号认定本机是 ST54K/SN220T 任一。

## 2. 主线驱动家族与本地绑定张力

- 【源码依据（转达）】mainline 驱动家族 nxp-nci（PN553/PN557）、st-nci（ST21NFCB/C/NDLC）、pn544/st21nfca/s3fwrn5，core NCI/HCI；SN100/110/220/300、ST54J/K/L 无 binding，走厂商 HAL。PN553/PN557 近代零售完整先例非 8550 后；Fairphone 5 ST21NFCD raw 路径改造中、合入未确认。
- **本地对照（样本实测）**：`stm_nfc_i2c.ko` 为 ST ST21NFC vendor 字符设备驱动，OF alias 仅 `st,st21nfc`，不走内核 NCI 子系统；stock `CONFIG_NFC=m` 但 `NFC_NCI/HCI/DIGITAL` 全未设，通路是 HAL 直开字符设备。dtbo 节点 compatible `qcom,sn-nci`（离线样本、本机 dtbo 本体不在本地、U1 未证）与该 alias **不匹配、绑不上**。odm 双栈并存：NXP 栈（`nqnfc-service.nxp`、`nfc_nci.nqx.default.hw.so`）与 ST 栈（`nfc_nci.st21nfc.st.so`、`libstnfc-*`），装配判别未知；`qsn*.bin` 18 件/1,069,412 B 选份规则未知，libnfc 配置 SN100/SN220/SN300 超集并存、型号不得定版。闭包 26 件/1,942,730 B，唯一拒载面原厂 rfkill（候选替代件已证覆盖）。故转达「st-nci 有驱动」的前提在本机未成立：先裁决装配与绑定，才谈得上选驱动。

## 3. 目标定位：读卡而非支付

- 【推断（转达）】第一目标读卡 NDEF/LLCP，非支付：eSE/UICC AID/GlobalPlatform applet/密钥、neard 无链、HCE 不支持，公交/门禁/支付在 NixOS 无 HAL+applet+密钥不可达，eSE 按不可用。
- 本地对照：pin 内 neard 0.20/libnfc 1.8.0 有件（求值级），但 neard 依赖内核 NCI 设备、stock 未开且 vendor 驱动为字符设备形态，有件不可用，与转达同向。本地通路二选一（补开 NFC_NCI+主线驱动 / 复刻字符设备 ioctl 桥）均未立项；szone/eSE 策略未定版，支付/门禁模拟不列目标不变。

## 4. 固件与板级参数

- 【已验证（转达）】PN5xx 签名固件私有下载，nxp 固件 linux-firmware 再分发查不到；ST54K 时钟 19.2–76.8 MHz、RF/天线/TX/轮询板级，息屏/关机/低电 CE 远期。
- 本地对照：qsn 固件选份（型号/时钟对应）未知即本地同类阻塞，供给清单存在性非可用性；时钟/RF 参数不得套 ST54K 数值。息屏/关机 CE 本地未立项。
- 【查不到（转达）】onyx 料号/总线/eSE 路由/固件、8550 后零售主线 NFC、SN2xx/ST54 binding、ST21NFCD 合入。本地同样未采集（双栈修正见 §2）。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 料号前提 | ishtar ST54K、F7 Pro SN220T，SoC 不能推 onyx | 转达已验证；**本地修正**：双栈并存、装配未知 |
| 主线驱动 | nxp-nci/st-nci 等家族在，SN2xx/ST54 无 binding 走厂商 HAL | 转达源码依据；本地 ST21NFC 字符设备与 `qcom,sn-nci` 不匹配 |
| 目标定位 | 第一目标读卡 NDEF/LLCP，支付/eSE 不可达 | 转达推断；本地 neard 有件不可用、通路二选一未立项 |
| 固件 | PN5xx 签名固件私有、再分发查不到，板级参数逐机 | 转达已验证；本地 qsn 18 件选份未知 |
| 定位 | 后置单独立项，前置缺一不开 | 本地分级不变，L0 OUT |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。开工前置：本机装配判别、绑定裁决、固件选份、szone/eSE 策略、通路二选一定版、rfkill 替代件衔接。伊蕾娜已补传感器 SSC 一线，与震动、视频 Iris 维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
