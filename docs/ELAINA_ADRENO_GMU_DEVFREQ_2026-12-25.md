# 伊蕾娜补线结论落盘：Adreno GMU 与 GPU devfreq 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。GPU 硬件渲染为 L0 OUT，本线不改分级、不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）Adreno GMU/GPU devfreq 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 三代共框架：a6xx GMU 被 a7xx/a8xx 复用

- 【源码依据（转达）】SM8550/8650/8750 三代共框架：drm/msm a6xx GMU 被 a7xx/a8xx 复用，GMU 固件管 GX 电源/频率电压/DDR 带宽/空闲塌陷，Linux 走 HFI/OOB。A740/A750 已在主线，A830 为 2026-08/09 系列、Pad 3 实机，合入版本未核。
- 本地对照（口径区分）：onyx 本地路线是 vendor kgsl 闭包（五根并集 88 件、msm_kgsl 55 件，13:03 复算一致），与 mainline drm/msm 是两层口径，不得混同；本地无 mainline catalog/DTS 数据，框架复用不等于 A825 可点亮。A830 合入版本转达未核，不得称已合入。

## 2. SQE/GMU/AQE/zap 分开，zap 走 MDT+PAS

- 【源码依据（转达）】SQE/GMU/AQE/zap 分开：gen70500 为 A7xx、gen80000 为 A830，SQE/GMU 为 Qualcomm 签名，zap 厂商可能设备专属；zap 走 MDT+PAS、DTS zap-shader 保留内存，每 boot 一次。
- 本地对照：onyx 样本 `msm_kgsl.ko` 字符串中 gen8 固件名只有 `gen80600_gmu.bin` 一处（88,964 B，vendor 本体在表），无 gen80600 sqe/aqe/zap 文件名、无 MODULE_FIRMWARE 声明；zap 在 DT 只有保留区引用（`gpu_microcode_region@94e9a000`，8 KiB，no-map）、无 `firmware-name`，本地推导为 TZ/ABL 预载+SCM 恢复（理论兼容，未实证）。SQE/AQE 形态本地未知（内嵌/GMU 包内含/TZ 通道三可能均未证），不得宣称只需一个固件文件；A825 firmware 无公开可再分发来源（伊蕾娜 13:30 转达），gen80600_gmu.bin 禁跨机型/跨版本借用、不得进公开镜像。

## 3. A830 OPP 与 ACD clamp 坑

- 【已验证（转达）】A830 14 OPP、342–1100 MHz，rpmhpd sync_state 前 gfx clamp 致 GMU 首启 ACD 实际减半持续，disable_acd 可绕过；早期关 ACD 验真实频率。
- 本地对照：onyx OPP/speedbin/ACD 带宽数值本地未采集，A830 的 14 OPP 与频率区间不得套 A825；clamp/retention/GDSC 三项已登记为 bring-up 验收项（伊蕾娜电源域线转达），本地尚未入 G6 清单。devfreq 显示频率不等于实际时钟（调频线转达同口径）。

## 4. onyx 推断与查不到项

- 【推断（转达）】A825 框架复用 a8xx，门槛在数据：catalog/OPP speedbin/ACD 带宽/GMU 固件命名/zap PAS 保留内存/Gunyah PAS SCM 放行，zap/PAS 的 Gunyah 权限是最大风险；先保守 OPP+disable_acd+关 IFPC 冷启，再逐步开。
- 【查不到（转达）】SM8735/A825 内核 catalog/DTS/GMU 固件，Mesa A825 ≠ 内核支持。
- 本地对照：Mesa 侧 A825 条目已进 Mesa main（commit 955dffdd67，2026-11-27）未进 26.3，本地 overlay 草案（单文件 +28 行）已物化未接线、M0 待拍板，与转达「Mesa ≠ 内核支持」一致，不得以 Mesa 条目宣称内核可驱动。GMU 固件命名本地已有样本级答案（gen80600_gmu.bin），但 mainline 命名/catalog 仍查不到；zap PAS/Gunyah SCM 放行本地未验，是最大风险项，与本地「EL1+Gunyah 推断、PAS 转发未确认」口径一致。保守 OPP/disable_acd/关 IFPC 为转达建议，未实施未定版。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 框架 | drm/msm a6xx GMU 被 a7xx/a8xx 复用，GMU 管 GX 电源/频率电压/DDR 带宽/空闲塌陷，Linux 走 HFI/OOB；A740/A750 主线，A830 系列 Pad 3 实机合入未核 | 转达源码依据；本地 vendor kgsl 闭包 88 件为另一层口径，无 mainline catalog |
| 固件分工 | SQE/GMU/AQE/zap 分开，SQE/GMU Qualcomm 签名、zap 可能设备专属，zap 走 MDT+PAS+保留内存每 boot 一次 | 转达源码依据；本地仅 gen80600_gmu.bin 一名在表、zap 保留区无 firmware-name，SQE/AQE 形态未知 |
| OPP/ACD | A830 14 OPP 342–1100 MHz，sync_state 前 clamp 致 ACD 减半持续，disable_acd 绕过 | 转达已验证；本地 OPP/speedbin/ACD 数值未采集，不得套 A825 |
| onyx | A825 复用 a8xx 框架，门槛在 catalog/OPP/ACD/固件命名/zap PAS/Gunyah 放行；SM8735 数据查不到，Mesa A825 ≠ 内核支持 | 转达推断/查不到；本地 Mesa 草案未接线 M0 待拍板，zap/PAS 权限未验 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 WiFi ath12k/WCN 一线，与 UFS PHY/host、音频 codec WCD/WSA 维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
