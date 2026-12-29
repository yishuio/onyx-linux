# 伊蕾娜补线结论落盘：Snapdragon mainline RTC/PMIC RTC 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。RTC 主线化不进 L0 分级（L0 走 vendor 闭包，日志时间以单调时钟+主机对齐为准），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）RTC 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 驱动成熟，读时间可随基础平台；offset 策略决定双系统一致性

- 驱动成熟，读时间可随基础平台落地；时间寄存器常只读、靠 offset 校正，共存时 offset 策略决定双系统时间一致性（转达）。
- 本地对照：RTC 可读性本地仍登记为`未知`——`docs/hardware/POWER_SUSPEND_2026-12-24.md` 列 RTC 可读性为 G6 前置未知，`docs/nixos/INITRAMFS_USB_DESIGN.md` A11「RTC/时间可读或可由主机侧校时」为`未知`、日志时间戳以单调时钟+主机侧对齐为准。PMIC 形态样本级已知（`spmi@c42d000/pmk8550@0`，见 `ELAINA_SPMI_2026-12-25.md`），但 RTC 节点/SID/offset 寄存器本地均未登记，不得称节点已知或读时间已通；样本≠本机等同（U1 未证）。offset 策略本地未定版；另闭源 DXE 写面落点（PMIC 寄存器/RTC/SMEM）未知（`docs/boot-chain/CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md`），固件侧是否改写 RTC/offset 未排除，定 offset 策略前须一并考虑。

## 2. suspend alarm 链路齐；关机闹钟 mainline 无等价机制

- suspend alarm wakeup 驱动链路齐；关机闹钟 mainline 无等价机制，需 PON/bootloader/用户态三件套自备，单 alarm 寄存器双系统无法同时排队（转达）。
- 本地对照：与本地分级一致——RTC 定时唤醒「不预设」（`POWER_SUSPEND_2026-12-24.md`），suspend 为 L2/G6 单独立项、默认禁用（`docs/hardware/POWER_PREP_2026-12-25.md`），suspend alarm 不进 L0/L1。关机闹钟本地未立项、无登记；单 alarm 寄存器双系统排队冲突与共存 offset 策略同属未定版事项，不得预设 HyperOS 与 NixOS 可各自排关机闹钟。

## 3. alarm 所有权由固件配置决定，onyx 归属须实测

- alarm 所有权由固件配置决定，onyx 归属查不到、须实测，退路是 `qcom,no-alarm` 只读（转达）。
- 本地对照：alarm 所有权/onyx 归属本地未采集未验，与 `ELAINA_WATCHDOG_2026-12-25.md`「节点默认 reserved、归属须实测」、`ELAINA_SPMI_2026-12-25.md`「APID 所有权逐个确认」同属所有权类风险；`qcom,no-alarm` 只读退路本地未实施，不构成提前试写 alarm 寄存器的授权，实测须探针后单独授权。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 读时间/offset | 驱动成熟可随基础平台；寄存器常只读靠 offset 校正，offset 策略决定双系统一致性 | 转达；本地 RTC 可读性未知、节点/SID 未登记、offset 策略未定版 |
| alarm 唤醒 | suspend alarm 链路齐；关机闹钟无 mainline 等价机制，单 alarm 双系统无法同时排队 | 转达；本地定时唤醒不预设、suspend 默认禁用、关机闹钟未立项 |
| alarm 所有权 | 固件配置决定，onyx 归属查不到须实测，退路 `qcom,no-alarm` 只读 | 转达；本地未采集未验、未实施 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 PMIC ADC/VADC 线，TCSR、PON 两线在跑（TCSR 已另行回传），回传后另行落盘核对；本文档待下批批量记账入包（现 612 条目）。
