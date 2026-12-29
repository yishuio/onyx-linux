# 伊蕾娜补线结论落盘：PMIC ADC/temp-alarm 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。PMIC ADC/temp-alarm 主线化不改 L0 分级（只读遥测+guard L0 IN 待标定、走 vendor 闭包，不改 trip），不阻塞真机三步。本文为既有概览 `docs/ELAINA_ADC_2026-12-25.md`、`docs/ELAINA_TEMP_ALARM_2026-12-25.md` 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）PMIC ADC/temp-alarm 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 693 条目版为基准核对；只核查、未提交任何东西。

## 1. Gen3 ADC+ADC_TM 主线；Gen4 v2 未合入，8750 混合形态

- 【已验证（转达）】Gen3 ADC（`qcom-spmi-adc5-gen3`）+ ADC_TM 主线，SDAM+PBS immediate read；Gen4 2026-11 v2 未合入，8750 Gen3 master + Gen4 slave 混合。
- 本地对照：与概览线「Gen3 SDAM+PBS 主驱动已合入、SM8750 混合 Gen4 从属仍在评审」同口径，本次补 Gen4 v2 时间点与 master/slave 分工。onyx 样本 provider 已实测登记为基底 `qcom,pmk8550@0/vadc@9000`、`qcom,spmi-adc5-gen3`，本地形态是 Gen3、不得称代际完全未知；但样本 compatible 是下游形态、U1 本机等同未证，主线 Gen3 驱动能否直接匹配 pmk8550 未验。Gen4 从属是否存在于 onyx 本地未登记，不得按 8750 混合形态预设，也不得称无 Gen4。immediate read 即时读正是本地标定前置（G-C2/G-C3 未做、battery-guard 未武装），本地未验。

## 2. temp-alarm stage2 部分 revision 强制保留；父节点 disabled 静默缺席

- 【已验证（转达）】temp-alarm stage2 部分 revision 强制保留，DT critical 不能覆盖；父节点 disabled 则 zone 静默缺席。
- 本地对照：与概览线同口径。onyx 样本 temp-alarm 基底 14 区 + dtbo 2 区（`pm7550ba_tz`/`pmd802x_tz`）各挂 `qcom,spmi-temp-alarm`、trip 95 passive / 115 hot / 145 critical 样本级已登记；基底 64 区中 7 区 disabled（`pm8550vs_{c,e,f,j}_tz`、`pm8550ve_{d,g,i}_tz`）是公共超集形态，静默缺席意味着 bring-up 验收须逐区点名、本机 zone 对账未完成前不得宣称任一区在 Linux 下可读。各 PMIC 子类型/revision 本地未登记，不得预设 stage2 是否强制保留；145 °C critical trip 是样本 DT 值、与硬件 stage2 关机阈值关系未验，不得等同。早期只报告不改阈值与本地纪律一致，阈值写面未定版不构成试写授权。

## 3. io-channels 缺失 deferred probe；report-only 95/115 trip 姿势

- 【已验证（转达）】io-channels 缺失 deferred probe 先例；report-only 95/115 trip 姿势。
- 本地对照：deferred probe 先例与概览线「一个坏通道整 ADC 不 probe、逐通道清洗是 bring-up 前置」同向——本地通道面样本级已登记（pmk8550 通道 0–68、pmxr2230 256–398、pm8550vs_d 771、pm8550ve_f 1283、pm8550vs_g 1539、dtbo 注入 12 通道），但 io-channels 引用完整性本地未核、清洗未实施，12 板级 NTC 区 125 °C 占位 trip 与厂商私有属性主线化时须逐通道剔除/定版。report-only 95/115 与本地样本 trip 前两档数值一致（样本级），但本地姿势是只读遥测+guard、不改 trip，report-only 定版未实施；不得据数值一致宣称主线姿势已在 onyx 成立。

## 4. tuna PMIC 全表（SID/vadc）与 tuna-thermal trip

- 【源码依据（转达）】onyx tuna PMIC 全表：PMK8550 SID0 `vadc@9000` Gen3、PMXR2230 SID1、PM8550VS_D3/VE_F5/VS_G6、PMD802X4、PM7550BA7、PMR735D10、PM8010 12/13；tuna-thermal trip 95/115/145。
- 本地对照：PMIC 名称面与本地样本登记同向——`pmxr2230`、`pm8550vs_{c,d,e,f,g,j}`、`pm8550ve_{d,f,g,i}`、`pmr735d`、`pm8010{m,n}`、`pm7550ba`、`pmd802x` 均见于样本 temp-alarm 区名，`vadc@9000` Gen3 与样本 provider 一致，trip 95/115/145 与样本 DT 值一致。但 SID 数值本地未采集未验（SPMI 深查口径：SID/APID/EL1 未采集、逐板不同不可照抄），名称同向不等于 SID 表或装配已核；7 区 disabled 的超集形态意味着表中 PMIC 不得逐颗宣称已装配，实际装配以本机枚举为准。tuna 为 onyx base DT 的更正口径见 RPMh/cpuidle/SMEM 三深查落盘，与本地 tuna 命名同向、登记不改，onyx-v-oss 本地未核未采用，SID 表不套写定版。

## 5. 查不到项

- 【查不到（转达）】PMXR2230/PMD802X compatible、8735 PBS SDAM 数、onyx thermistor 表。
- 本地对照：PMXR2230/PMD802X 本地仅有区名/通道段样本登记、compatible 未登记；SDAM 数量/映射本地未采集，不得由通道号段反推 SDAM 拓扑或抄 8750 数值。thermistor 表本地同样未定版——NTC 通道（`batt_therm` 1860、`charger_therm` 1865 等）样本级已登记，但换算表/标定未做，125 °C 占位禁止混用口径不变；查不到不等于不存在。

## 6. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| ADC 代际 | Gen3+ADC_TM 主线、SDAM+PBS immediate read；Gen4 2026-11 v2 未合入，8750 Gen3 master+Gen4 slave | 转达已验证；本地 Gen3 样本级已知、主线匹配未验、Gen4 有无未登记、标定未做 |
| temp-alarm | stage2 部分 revision 强制保留、DT critical 不能覆盖；父节点 disabled zone 静默缺席 | 转达已验证；本地 14+2 区样本级已知、7 区 disabled 超集、revision 未登记、对账未完成 |
| probe/trip 姿势 | io-channels 缺失 deferred probe 先例；report-only 95/115 | 转达已验证；本地通道面已登记、io-channels 未核、清洗未实施、report-only 未定版 |
| tuna PMIC 表 | PMK8550 SID0 vadc@9000 Gen3、PMXR2230 SID1、VS_D3/VE_F5/VS_G6、PMD802X4、PM7550BA7、PMR735D10、PM8010 12/13；trip 95/115/145 | 转达源码依据；本地名称/vadc/trip 样本级同向，SID 未采集不套写、装配未逐颗核 |
| 查不到 | PMXR2230/PMD802X compatible、8735 PBS SDAM 数、onyx thermistor 表 | 转达；本地同样未登记/未定版 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 PMIC MPP/WLED/charger 深查一线，与 PON/GPIO/SDAM、LPG/LED 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
