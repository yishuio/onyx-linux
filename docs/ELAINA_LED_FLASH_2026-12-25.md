# 伊蕾娜补线结论落盘：Snapdragon mainline PMIC LED/闪光灯现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。LED/flash 主线化不改 L0 分级（LED L2、OUT of L0/L1，本地 `docs/hardware/INPUT_MISC_2026-12-24.md` §4），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）LED/闪光灯线回传结论，2026-12-25 下午经连接对话转达（她以 618 条目版研究包为基准），**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. flash 驱动成熟、PM8550 有 compatible；flash/LPG/WLED 三模块勿混

- flash 驱动成熟、PM8550 有 compatible；flash/LPG/WLED 三模块勿混，WLED 对 AMOLED 非目标（转达）。
- 本地对照（口径修正）：onyx flash 形态样本级有登记、不得称完全未知——基底节点 `/soc/qcom,spmi@c42d000/qcom,pmxr2230@1/qcom,flash_led@ee00`，compatible `qcom,qti-pm8350c-flash-led`，`status=ok`，中断 `led-fault-irq/all-ramp-down-done-irq/all-ramp-up-done-irq`（INPUT_MISC §4.3）；vendor 模块 `leds-qti-flash.ko`（depends `mca_qcom_subpmic_proxy` 全链，加载会拉起 MCA/ADSP glink 全栈），另有 `leds-qcom-flash.ko`（alias `qcom,spmi-flash-led`）在 DT 中无对应节点、为超集残留。本地三组 LED 已分开登记（AW21024 RGB 板级明确、PMIC LPG RGB 装配未证、PMIC flash/torch dtbo 降流），与「三模块勿混」同口径；面板背光为 DCS 控制（`bl_ctrl_dcs`，max 16383），不走 LPG/PWM/WLED，WLED 对本机 AMOLED 非目标本地已登记一致。PM8550 compatible 与本地 pmxr2230/pm8350c 命名的主线匹配本地未验，不得预设 mainline 驱动可直接绑定。

## 2. 电流/timeout 上限必须来自本机规格/downstream DT，他机参数不可移植

- 电流/timeout 上限必须来自本机 LED 规格/downstream DT，他机参数不可移植；首 bring-up 保守 torch、保留硬件 safety timer（转达）。
- 本地对照：与本地安全口径完全一致且本地已有具体数值——安全电流口径完全由 dtbo overlay 定义：实际通道 0+3 并联（switch_0 mask 9），flash 300 mA / 300 ms（`xiaomi,max-duration-ms=300`），torch 300 mA、5 s 后降 150 mA；基底 1500 mA / 1280 ms（flash）、500 mA（torch）是 SoC 参考值、不是 onyx LED 额定值。本地既有纪律：任何只透传基底 FDT、丢 overlay 的启动形态下禁止加载 `leds-qti-flash` 或点亮 torch/flash；手电筒即使在 L2 也须以合并后 DT + 300 mA 上限 + 5 s 降流为验收口径，禁止 sysfs 直写绕过 duration/降流。flash_1/2、torch_1/2 为未引用残留、保持基底值，不得因节点存在就描述启用。硬件 safety timer 本地形态未登记未验，首 bring-up 保守 torch 的顺序本地未实施、不构成点亮授权。

## 3. 风险在 SPMI ownership、charger/热联动、双系统残留；启用顺序

- 风险在 SPMI ownership、charger/热联动、双系统残留；顺序只读识别→保守 torch→短 strobe→最后 V4L2 同步（转达）。
- 本地对照：SPMI ownership 与 SPMI 线「APID 写错外设整机崩、子节点逐个确认所有权」同类，本地 flash 节点 SID/APID/EL1 可见性未采集未验；热联动本地已有登记——dtbo `flash_therm` 热区（pmxr2230 ADC 通道 328，trip 125 °C passive 两档）与基底 `qcom,thermal-derate-current=<200 500>`，与充电 `charger_therm` 同为 PMIC 侧阈值、不得与电池温度混用，charger 联动细节本地未登记。双系统残留与 LPG pattern 跨交接存活同类，本地未划分未定版。启用顺序本地未实施：相机排除首发/L1 不变（本地 camera-flash 引用全指向 flash_0/torch_0/switch_0，V4L2 同步属相机后置范围），手电筒独立于相机栈的可行性待 L2 单独评估；LED 点亮实验须单独授权并满足备份/恢复门禁。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 驱动/模块划分 | flash 驱动成熟、PM8550 有 compatible；flash/LPG/WLED 勿混，WLED 对 AMOLED 非目标 | 转达；本地 `qcom,qti-pm8350c-flash-led` 节点样本级已知、主线匹配未验，背光 DCS 不走 WLED 已登记 |
| 电流/timeout 上限 | 须来自本机规格/downstream DT，他机参数不可移植；首 bring-up 保守 torch、保留硬件 safety timer | 转达；本地 dtbo 口径 flash/torch 均 300 mA、丢 overlay 禁止点亮已登记，safety timer 形态未验 |
| 风险/顺序 | SPMI ownership、charger/热联动、双系统残留；只读识别→保守 torch→短 strobe→V4L2 同步 | 转达；本地 SID/APID/EL1 未采集，`flash_therm` 已登记，顺序未实施、点亮须单独授权 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 PMIC charger/fuel gauge 线，MPP、WLED 两线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 620 条目）。
