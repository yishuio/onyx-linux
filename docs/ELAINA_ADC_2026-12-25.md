# 伊蕾娜补线结论落盘：Snapdragon mainline PMIC ADC/VADC 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。ADC 主线化不改 L0 分级（遥测+guard L0 IN 待标定、走 vendor 闭包），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）ADC 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 近代 Gen3 SDAM+PBS 模型主驱动已合入；Gen4 仍在评审是关键不确定项

- 近代是 Gen3 SDAM+PBS 模型，主驱动已合入；SM8750 混合 Gen4 从属，Gen4 仍在评审未确认合并，是关键不确定项（转达）。
- 本地对照（口径修正）：onyx 样本 provider 已实测登记为基底 `/soc/qcom,spmi@c42d000/qcom,pmk8550@0/vadc@9000`、`qcom,spmi-adc5-gen3`（`#thermal-sensor-cells=1`），模块 `qcom-spmi-adc5-gen3.ko`/`qcom-vadc-common.ko` 双份于 vendor_boot+vendor_dlkm（`docs/hardware/THERMAL_DTBO_2026-12-24.md` §2/§3），即本地形态是 Gen3、不得称 ADC 代际完全未知；但样本 compatible 是下游形态、U1 本机等同未证，主线 Gen3 驱动能否直接匹配 pmk8550 未验。Gen4 从属是否存在于 onyx 本地未登记，不得按 SM8750 混合形态预设，也不得称无 Gen4。

## 2. SDAM 数量是 SoC 固件数据不可跨 SoC 抄；downstream DTS 逐通道清洗

- SDAM 数量是 SoC 固件数据不可跨 SoC 抄；downstream DTS 必须逐通道清洗，一个坏通道整 ADC 不 probe（转达）。
- 本地对照：通道面样本级已登记——基底 pmk8550 通道 0–68（含 `sys-therm-0` channel 68，`docs/hardware/THERMAL_2026-12-24.md`）、pmxr2230 256–398、pm8550vs_d 771、pm8550ve_f 1283、pm8550vs_g 1539，dtbo fragment@44 另注入 12 通道（324–333、1860–1869，均为 `qcom,ratiometric`/`qcom,adc-tm-type=<1>`，`THERMAL_DTBO` §2），高位段编码来源 PMIC；但 SDAM 数量/映射本地未登记未采集，不得由通道号段反推 SDAM 拓扑或抄 SM8750 数值。逐通道清洗与本地口径同向：12 板级 NTC 区 trip 全为 125 °C 占位、无 cooling-maps，纯 Linux 不构成自动保护（`THERMAL_DTBO` §2），主线化重写时占位 trip 与厂商私有属性须逐通道剔除/定版，不得整表搬运；一个坏通道整 ADC 不 probe 意味着清洗是 bring-up 前置而非优化项，本地未实施。

## 3. 先即时读验证换算，ADC_TM 最后启用；双系统阈值互相覆盖

- 先即时读验证换算，ADC_TM 最后启用；双系统阈值会互相覆盖（转达）。
- 本地对照：与本地标定口径一致——`batt_therm`（VADC 1860）为主、`charger_therm`（1865）为充电侧、125 °C 占位禁止混用（`docs/hardware/BATTERY_GUARD_THRESHOLDS_2026-12-24.md`），G-C2/G-C3 标定未做、battery-guard 未武装（`POWER_TELEMETRY_CALIB_RECHECK_2026-12-25.md`），即时读换算验证正是标定前置，本地未验。ADC_TM（`qcom,adc-tm-type` 通道属性样本已登记）阈值写面本地未实施、未定版，与 `ELAINA_RTC_2026-12-25.md` alarm 所有权、`ELAINA_SPMI_2026-12-25.md` APID 所有权同属双系统共享写面：HyperOS thermal-engine 会改写占位 trip（`THERMAL_DTBO` §2），共存时阈值所有权未定版前不得启用 ADC_TM 写阈值，不构成试写授权。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 模型/代际 | Gen3 SDAM+PBS 主驱动已合入；SM8750 混合 Gen4 从属仍在评审未确认合并 | 转达；本地 `qcom,spmi-adc5-gen3` 样本级已知、主线匹配未验、Gen4 有无未登记 |
| SDAM/DTS 清洗 | SDAM 数量为 SoC 固件数据不可跨 SoC 抄；downstream DTS 逐通道清洗，坏通道整 ADC 不 probe | 转达；本地通道面已登记、SDAM 拓扑未采集、清洗未实施 |
| 启用顺序/阈值 | 先即时读验证换算，ADC_TM 最后启用；双系统阈值互相覆盖 | 转达；本地标定未做、guard 未武装、阈值所有权未定版 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 PMIC GPIO/pinctrl 线，PON、temp-alarm 两线在跑（temp-alarm 已另行回传），回传后另行落盘核对；本文档待下批批量记账入包（现 614 条目）。
