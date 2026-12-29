# 伊蕾娜补线结论落盘：Snapdragon mainline PMIC temp-alarm 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。temp-alarm 主线化不改 L0 分级（只读遥测+guard L0 IN 待标定、走 vendor 闭包，不改 trip），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）temp-alarm 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 节点形态固定、报告型 zone 为主；无 ADC 时只是阶段估计

- 节点形态固定、报告型 zone 为主，无 ADC 时温度只是阶段估计，适合兜底不适合精细热管理（转达）。
- 本地对照（口径修正）：onyx 样本 temp-alarm 形态已实测登记、不得称未知——基底 14 个 PMIC die 区（`pmxr2230_tz`、`pm8550vs_{c,d,e,f,g,j}_tz`、`pmr735d_tz`、`pm8550ve_{d,f,g,i}_tz`、`pm8010{m,n}_tz`）各挂 `qcom,spmi-temp-alarm`（`#thermal-sensor-cells=0`），trip 95 passive / 115 hot / 145 critical、step_wise、polling-passive 100 ms（`docs/hardware/THERMAL_2026-12-24.md` §1）；dtbo 另注入 `pm7550ba_tz`/`pmd802x_tz` 两区同 trip（`THERMAL_DTBO_2026-12-24.md` §3），模块 `qcom-spmi-temp-alarm.ko` 双份于 vendor_boot+vendor_dlkm。但样本 compatible 是下游形态、U1 本机等同未证，主线驱动匹配未验；「阶段估计」与本地口径同向——精细热管理本地靠 VADC NTC 通道（`batt_therm` 1860/`charger_therm` 1865 等，见 `ELAINA_ADC_2026-12-25.md`）与 TSENS，temp-alarm 只作 PMIC die 兜底，125 °C 占位 trip 禁止混用口径不变。

## 2. 父 PMIC 节点 disabled 时 zone 静默缺失，须逐颗核对启用

- 父 PMIC 节点 disabled 时 zone 静默缺失，须逐颗核对启用（转达）。
- 本地对照：与本地实测同构——基底 64 区中 7 区 disabled（`pm8550vs_{c,e,f,j}_tz`、`pm8550ve_{d,g,i}_tz`），是公共超集形态，PMIC 实际装配以本机枚举为准、不得据基底节点宣称某颗 PMIC 已装配（`THERMAL_2026-12-24.md` §1）；dtbo 注入的 pm7550ba/pmd802x provider 在丢 overlay 时整体缺失、守护须 fail-closed（`THERMAL_DTBO` §4）。逐颗核对本地未完成：本机 zone `type` 全集与 45/64+23 对账仍待只读采集，在对账前不得宣称任一 temp-alarm 区在 Linux 下可读；静默缺失意味着 bring-up 验收须逐区点名，不能只看驱动 probe 成功。

## 3. 某些 GEN2 revision 强制保留 stage2 硬件关机；早期只报告不改阈值

- 某些 GEN2 revision 强制保留 stage2 硬件关机，DTS 无法覆盖，子类型/revision 先确认；早期只报告不改阈值（转达）。
- 本地对照：onyx 各 PMIC 的子类型/revision 本地未登记未采集（pm7550ba 身份本身未定版，`THERMAL_2026-12-24.md` §1/§7），不得预设 stage2 是否强制保留、也不得预设 DTS 可覆盖；145 °C critical trip 是样本 DT 值、与硬件 stage2 关机阈值关系未验，不得等同。早期只报告不改阈值与本地纪律一致——L0 只读遥测+guard、禁止改 trip/关 cooling/thermal 模拟实验（`THERMAL_2026-12-24.md` 结论），阈值写面与 `ELAINA_ADC_2026-12-25.md` ADC_TM、`ELAINA_RTC_2026-12-25.md` alarm 所有权同属双系统共享写面，未定版前不构成试写授权。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 形态/定位 | 节点形态固定、报告型 zone 为主，无 ADC 时阶段估计，适合兜底不适合精细热管理 | 转达；本地 `qcom,spmi-temp-alarm` 14+2 区样本级已知、主线匹配未验 |
| 父节点 disabled | zone 静默缺失，须逐颗核对启用 | 转达；本地 7 区 disabled 超集形态已登记、本机对账未完成 |
| GEN2 stage2 | 某些 revision 强制保留硬件关机、DTS 无法覆盖，先确认子类型/revision；早期只报告不改阈值 | 转达；本地 revision 未登记、145 °C trip 与 stage2 关系未验、未实施 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 PMIC SDAM/nvmem 线，PON、PMIC GPIO 两线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 615 条目）。
