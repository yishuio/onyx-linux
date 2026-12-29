# 伊蕾娜补线结论落盘：Snapdragon mainline PMIC SDAM/nvmem 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。SDAM 主线化不改 L0 分级（L0 走 vendor 闭包），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）SDAM 线回传结论，2026-12-25 下午经连接对话转达（她已核对 617 条目版研究包为基准），**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 驱动/binding/PMK8550 先例成熟，不需新驱动；风险在实例分配与固件协议

- 驱动/binding/PMK8550 先例成熟，不需新驱动；风险在实例分配与固件协议，onyx 布局查不到（转达）。
- 本地对照（口径修正）：onyx SDAM 相关形态样本级有登记、不得称完全未知——基底 PMIC 为 `spmi@c42d000/pmk8550@0`（`ELAINA_SPMI_2026-12-25.md`、`ELAINA_PMIC_GPIO_2026-12-25.md` 同口径），样本另有 `qcom,pmic-pon-log`（nvmem `pon_log0/pon_log1`，Linux 侧可读性未知）与 LED 控制器 nvmem `lpg_chan_sdam/lut_sdam`（`docs/hardware/INPUT_MISC_2026-12-24.md`）。但 SDAM 实例清单/分配、每实例用途与固件协议本地均未登记未采集，样本≠本机等同（U1 未证），不得称布局已就绪；与 ADC 线「SDAM 数量为 SoC 固件数据不可跨 SoC 抄、本地拓扑未采集」同口径。

## 2. SDAM 是跨重启跨 OS 共享状态，不能当 NixOS 私有 scratch；先只读诊断

- SDAM 是跨重启跨 OS 共享状态（reboot-mode/charge-limit/RTC offset/ADC PBS 同名混淆），不能当 NixOS 私有 scratch；先只读诊断，写路径待协议确认（转达）。
- 本地对照：与 PON 线「reboot reason 三路径只留一个权威写入者、本地读取位置未知未定版」、RTC 线「offset 策略决定双系统一致性、本地未定版」、ADC 线「双系统阈值互相覆盖、阈值所有权未定版」同类——均为跨 OS 共享状态的所有权问题。charge-limit 与本地电源分级同向（快充 L2 末单独评审、L0/L1 OUT，充电阈值写面未定版）。「同名混淆」须逐实例确认用途，不得按名字推断；本地未实施任何 SDAM 写入、不构成试写授权，写路径须协议确认+单独定版后才开。

## 3. lemans 案例：PSCRR 未启用时 reboot-mode 永久 deferred 静默普通重启

- lemans 案例：PSCRR 未启用时 reboot-mode 永久 deferred 静默普通重启，配置须同步（转达）。
- 本地对照：与 PON 线「写错通道不报错、只普通重启」「验收看下一次启动实际落点不看退出码」同属静默失效模式——配置缺一环无报错信号。本地 PSCRR/reboot-mode 配置状态未登记未采集，不得预设 onyx 配置已同步；将来启用 reboot-mode 时配置同步须入验收清单并以下一次启动落点验证，本地未实施、探针回退不依赖。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 驱动/布局 | 驱动/binding/PMK8550 先例成熟不需新驱动；风险在实例分配与固件协议，onyx 布局查不到 | 转达；本地 `pmk8550@0` 与 pon-log/LPG nvmem 样本级已知，SDAM 实例清单未登记 |
| 共享状态 | 跨重启跨 OS 共享状态不能当私有 scratch；先只读诊断，写路径待协议确认 | 转达；本地 reboot/RTC offset/阈值所有权均未定版，未实施写入 |
| lemans 案例 | PSCRR 未启用时 reboot-mode 永久 deferred 静默普通重启，配置须同步 | 转达；本地配置状态未采集，验收须看启动落点 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 PMIC MPP/AMUX 线，LED、LPG 两线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 618 条目）。
