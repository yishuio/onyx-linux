# 伊蕾娜补线结论落盘：指纹（屏下光学）现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。本地分级不变：**指纹排除不立项**，本线不改分级、不阻塞真机三步。回传未注明所核研究包基准版。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）指纹线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。本文件是此前指纹/NFC/震动合并落盘（ELAINA_FINGERPRINT_NFC_HAPTICS）之后指纹单线的细化，不覆盖旧文件。

## 1. 主线先例与阻塞

- 【查不到（转达）】SM8550/8650/8750 主线屏下光学录入/验证可用先例。阻塞：传感器 QSEE 独占、缺 QSEECOM 用户态 TA ABI、无生物识别子系统、libfprint 无手机 QSEE 驱动。
- 本地对照：与本地「TEE+闭源算法栈、Linux 无供给路径」登记同向；查不到先例不得称绝对不存在，也不得把树外栈当主线支持。

## 2. onyx 形态与供应商

- 【已验证（转达）】onyx 屏下光学非超声，厂商/型号公开查不到，不能认定 Goodix（8550/8650 小米 goodix_fp、8750 OnePlus 13/小米 15 Goodix 超声均非 onyx 证据）。PixelOS onyx-v-oss 有 DTS compatible/GPIO/供电/LHBM 入口可审阅。
- **本地口径修正**：本地样本供给面已收窄为 Goodix FOD + jiiov 双 HAL 并存（`fingerprint.goodix_fod.so`、`fingerprint.jiiov.so`，另有 `Goodix_FactoryTest_O10U`），与 dtbo 单供声明 `O10U_n2_113_311` 的关系未裁决、**本机装配未知**；故不得称供应商完全未知，也不得认定本机就是 Goodix。PixelOS DTS 入口本地未核，只作转达线索，不构成驱动/TA 通路证据。本地闭包 `mi_fp` 5 件/237,512 B 全 vendor_boot，运行时零验证。

## 3. Android 路径与主线接口缺口

- 【已验证（转达）】Android 路径：HAL → QTEE 签名 TA 采集/特征/模板/匹配全在 TEE，普通世界只得成功/失败/finger ID/HAT；模板加密存 SFS/RPMB，Gatekeeper/KeyMint HAT 非模板。主线 qseecom 只有 uefisecapp、无 `/dev/qseecom` TA invoke；qcomtee/SMCInvoke 6.18 与旧 QSEE TA 不兼容。OP-TEE 不能替代 QTEE TA。
- 本地对照：本地无传感器固件供给件、数据通路不在 dtbo、推定 TEE 安全通路，与转达同向；模板存储位置（SFS/RPMB）、TA transport 命令本地未采集，不得当本机实证。OP-TEE 替代排除与本地 TEE 落盘口径一致。

## 4. 社区参照与定位

- 【已验证（转达）】社区 goodix-fp-spi-linux 树外（SM8450 电容布局、光学全零、listener/HBM 未完），Fairphone 5 电容 Broken，OnePlus 6T 光学不可用。
- 【推断（转达）】onyx 是独立子项目：签名 TA + HAL 协议 + transport/listener + 电源/IRQ + LHBM + libfprint；短期不可、中期研究、上游高难度，不与主线捆绑。验收不等 Class 3 生物识别等级。
- 本地对照：树外/Broken/不可用参照均不改变本地排除不立项；即使将来单独立项，上限亦只是 fprintd 本地解锁、模板不与 HyperOS 互通、无支付级认证（承合并落盘），密码/PIN 不阻塞可用性。
- 【查不到（转达）】onyx 厂商/型号/坐标、TA transport 命令、Gunyah 策略、模板 SFS/RPMB、DRM LHBM 标准。本地同样未采集（供应商面修正见 §2）。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 主线先例 | 8550/8650/8750 屏下光学录入/验证可用先例查不到 | 转达查不到；阻塞在 QSEE 独占/无 TA ABI/无生物识别子系统 |
| onyx 形态 | 屏下光学非超声，厂商/型号公开查不到 | 转达已验证；**本地修正**：Goodix/jiiov 双 HAL、本机装配未知 |
| Android 路径 | 采集/模板/匹配全在 QTEE 签名 TA，普通世界只得结果/HAT | 转达已验证；本地推定 TEE 通路、无供给件同向 |
| 主线接口 | qseecom 只有 uefisecapp，qcomtee 与旧 TA 不兼容，OP-TEE 不替代 | 转达已验证 |
| 社区参照 | goodix-fp-spi 树外光学全零，FP5 Broken，6T 光学不可用 | 转达已验证；不构成可用路径 |
| 定位 | 独立子项目，短期不可、中期研究、不与主线捆绑 | 转达推断；本地排除不立项不变 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补视频 Iris 一线，与 NFC、震动维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
