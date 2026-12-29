# 伊蕾娜补线结论落盘：Snapdragon mainline PMIC LPG/PWM 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。LPG 主线化不改 L0 分级（LED L2、OUT of L0/L1，本地 `docs/hardware/INPUT_MISC_2026-12-24.md` §4），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）LPG 线回传结论，2026-12-25 下午经连接对话转达（她以 617 条目版研究包为基准），**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 驱动成熟、compatible fallback 先例多，大概率只需 DTS 数据

- 驱动成熟、compatible fallback 先例多，大概率只需 DTS 数据；onyx PMIC/通道接线查不到（转达）。
- 本地对照（口径修正）：onyx LPG 形态样本级有登记、不得称完全未知——基底节点 `/soc/qcom,spmi@c42d000/qcom,pmxr2230@1/led-controller`，compatible `qcom,pm8350c-pwm`，子节点 `led@1/2/3` label `red/green/blue`，nvmem `lpg_chan_sdam/lut_sdam`，无 status（默认启用），dtbo 无 fragment 修改；vendor 模块 `leds-qcom-lpg.ko` alias 含 `qcom,pm8350c-pwm` 与 `qcom,pmk8550-pwm`（INPUT_MISC §4.2）。但该节点是基底 SoC 参考节点，是否真有 LED 接在 LPG 通道上本地判读为`未知`（装配未证），与板级明确的 AW21024 RGB（dtbo 注入、status ok、参数齐全，§4.1）功能重叠，二选一或并存离线不能定版；样本≠本机等同（U1 未证），不得按「只需 DTS」预设通道已接线，验收以 sysfs LED 枚举+点亮实测为准，在此之前不为 LPG 设计通知灯路径（本地既有纪律不变）。

## 2. 呼吸灯 pattern 活在 PMIC、跨固件交接存活；按通道划分所有权

- 呼吸灯 pattern 活在 PMIC、跨固件交接存活，双系统按通道划分所有权、归 HyperOS 的不描述；PPG 变体走 SDAM/PBS，缺一 pattern 静默不可用（转达）。
- 本地对照：与 SDAM 线「跨重启跨 OS 共享状态不能当私有 scratch、先只读诊断」同类——LPG 通道 nvmem 本地即登记为 `lpg_chan_sdam/lut_sdam`，pattern 状态落点与 SDAM 共享状态问题同源。本地通道所有权未划分未定版：装配本身未证（见 §1），更不得预设任一通道归 NixOS 描述；将来若装配证实，归 HyperOS 的通道不描述、只描述本系统实际使用通道，与 PMIC GPIO 线「只初始化实际使用引脚」同口径。PPG/SDAM/PBS 三件本地均未登记未采集，pattern 静默不可用属静默失效模式，验收须看实际点亮/呼吸效果不看 probe 成功；本地未实施任何 LPG 写入、不构成试写授权。

## 3. 2026-12-11 RGB 颜色缩放等修复合入未确认，基线应含或 cherry-pick 再评估

- 2026-12-11 RGB 颜色缩放等修复合入未确认，基线应含或 cherry-pick 再评估 RGB（转达）。
- 本地对照：本地候选内核基线（ACK r15 + fragment）是否含该修复本地未核，不得预设已含；且本地 RGB 实际装配证据更强的一组是 AW21024（白平衡 `led_wbr/wbg/wbb=255/200/175` 编码语义`未知`原样登记），LPG RGB 本身装配未证，颜色缩放修复对 onyx 的相关性须待装配判别后评估。将来 L2 评估 RGB 时先核基线是否含修复、缺失再评估 cherry-pick，未实施、不改 UKI v4 绑定。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 驱动/接线 | 驱动成熟、compatible fallback 先例多，大概率只需 DTS 数据；onyx PMIC/通道接线查不到 | 转达；本地基底 `qcom,pm8350c-pwm` 节点样本级已知、装配未证，与 AW21024 功能重叠未判别 |
| pattern/所有权 | pattern 活在 PMIC 跨交接存活，按通道划分所有权、归 HyperOS 的不描述；PPG 走 SDAM/PBS 缺一静默不可用 | 转达；本地 nvmem `lpg_chan_sdam/lut_sdam` 已登记，通道所有权未划分未定版，未实施写入 |
| RGB 修复 | 2026-12-11 颜色缩放等修复合入未确认，基线应含或 cherry-pick 再评估 RGB | 转达；本地基线是否含修复未核，相关性待装配判别后评估 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 PMIC MPP/AMUX 与 PMIC WLED/背光线，LED、MPP、WLED 三线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 619 条目）。
