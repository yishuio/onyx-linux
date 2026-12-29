# 伊蕾娜补线结论落盘：PMIC LPG/LED/flash 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。LPG/LED/flash 主线化不改分级（LED L2、OUT of L0/L1，本地 `docs/hardware/INPUT_MISC_2026-12-24.md` §4），不阻塞真机三步。本文为既有概览 `docs/ELAINA_LPG_2026-12-25.md`、`docs/ELAINA_LED_FLASH_2026-12-25.md` 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）PMIC LPG/LED/flash 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 697 条目版为基准核对；只核查、未提交任何东西。

## 1. tuna flash 在 PMXR2230；LPG 入口与本地样本节点不一致、装配仍未证

- 【已验证·onyx 原文（转达）】tuna flash 不在 PM8550 本体，而在 PMXR2230（SID1，`flash_led@ee00`，4 通道）；LPG 入口 PMK8550 两通道 PWM，无 LED 子节点、无 pattern 描述；tuna 三文件无 pwm/lpg 节点。
- 本地对照：flash 落点与本地样本同向——基底节点 `/soc/qcom,spmi@c42d000/qcom,pmxr2230@1/qcom,flash_led@ee00`，compatible `qcom,qti-pm8350c-flash-led`，`status=ok`（INPUT_MISC §4.3）；但本地 SID 未采集，`@1` 不等于 SID1 已验、转达 SID 不套写定版。LPG 一侧不一致：本地样本基底节点为 `qcom,pmxr2230@1/led-controller`，compatible `qcom,pm8350c-pwm`，子节点 `led@1/2/3` label `red/green/blue`，nvmem `lpg_chan_sdam/lut_sdam`（INPUT_MISC §4.2），与转达「PMK8550 两通道 PWM、无 LED 子节点、tuna 三文件无 pwm/lpg 节点」对不上——两说并存、不离线裁决；无论哪说，本地判读不变：基底参考节点、是否真有 LED 接在 LPG 通道上装配未证，与板级明确的 AW21024 RGB 功能重叠未判别，不为 LPG 设计通知灯路径，验收以 sysfs 枚举+点亮实测为准。onyx-v-oss 未核未采用。

## 2. pattern 为 PMIC 自治播放；UEFI 交接残留、probe 不清已启用通道

- 【已验证（转达）】pattern 为 PMIC 自治播放；UEFI 交接 PWM 通道残留运行有实测，probe 不清已启用通道；跨重启存活查不到。
- 本地对照：与既有概览「pattern 活在 PMIC、跨固件交接存活、按通道划分所有权」同向；本地 LPG nvmem `lpg_chan_sdam/lut_sdam` 已登记，pattern 状态落点与 SDAM 跨 OS 共享状态同源。本地通道所有权未划分未定版、装配本身未证，不得预设任一通道归 NixOS 描述；probe 不清残留意味着「驱动加载成功」不等于通道状态已知，验收须看实际点亮/呼吸效果。跨重启存活本地同样未验。本地未实施任何 LPG 写入、不构成试写授权。

## 3. 电流三层取最小；tuna 基础值是模块上限、不得当零售值

- 【源码依据（转达）】电流三层取最小：驱动硬钳位 torch 500 mA/通道、flash 1.5 A/通道单 LED ≤2 A、timeout ≤1.28 s；tuna 基础值是模块上限，onyx 板级覆写查不到，不得当零售值。
- 本地对照：与本地安全口径一致且本地样本已有板级覆写登记（转达称查不到，本地以样本登记为准、样本≠本机 U1 未证）：dtbo 把实际通道收窄到 0+3 并联（switch_0 mask 9），flash 300 mA / 300 ms，torch 300 mA、5 s 后降 150 mA；基底 1500 mA / 1280 ms（flash）、500 mA（torch）与转达硬钳位数值同量级，本地判读为 SoC 参考值、不是 onyx LED 额定值。本地纪律不变：任何丢 overlay 的启动形态下禁止加载 `leds-qti-flash` 或点亮 torch/flash；L2 手电筒验收以合并后 DT + 300 mA 上限 + 5 s 降流为准，禁止 sysfs 直写绕过 duration/降流。热保护 `flash_therm`（pmxr2230 ADC 通道 328，trip 125 °C passive 两档）本地已登记。点亮实验须单独授权。

## 4. 零售启用滞后；板级覆写/颗数/channel 映射查不到

- 【已验证（转达）】零售启用滞后：ishtar/erhai 无 pwm/flash 未描述；Tab S9 只测 torch 未合入。
- 【查不到（转达）】onyx 板级电流覆写、LED 颗数/channel 映射、PMK8550 pattern。
- 本地对照：零售滞后与本地「主线匹配未验」同向，PM8550/pm8350c compatible 能否直接绑定本地未验、不得预设。板级覆写本地样本 dtbo 已登记（见 §3）；channel 映射本地样本为实际通道 0+3、flash_1/2 与 torch_1/2 为未引用残留保持基底值，不得因节点存在就描述启用；LED 颗数本地未登记。PMK8550 pattern 与本地 pmxr2230 LPG 节点关系未判别（见 §1）。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| flash/LPG 落点 | flash 在 PMXR2230 SID1 `flash_led@ee00` 4 通道；LPG 入口 PMK8550 两通道 PWM 无 LED 子节点，tuna 三文件无 pwm/lpg 节点 | 转达；本地 flash 节点样本级同向、SID 未采集，LPG 本地样本为 pmxr2230 led-controller RGB 与转达不一致、装配未证 |
| pattern/残留 | pattern PMIC 自治播放，UEFI 交接残留运行、probe 不清已启用通道，跨重启存活查不到 | 转达；本地 nvmem 已登记，通道所有权未划分，未实施写入 |
| 电流上限 | 三层取最小，硬钳位 torch 500 mA/通道、flash 1.5 A/通道单 LED ≤2 A、timeout ≤1.28 s；tuna 基础值不得当零售值 | 转达；本地样本 dtbo 覆写 300 mA 已登记，丢 overlay 禁止点亮不变 |
| 零售/未知 | ishtar/erhai 未描述、Tab S9 只测 torch 未合入；板级覆写/颗数/channel 映射/PMK8550 pattern 查不到 | 转达；本地 channel 0+3 已登记、颗数未登记，主线匹配未验 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 CMA/ION heap 深查一线，与 MPP/WLED/charger、reserved-memory 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
