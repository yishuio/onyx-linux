# 伊蕾娜补线结论落盘：PMIC MPP/WLED/charger 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。MPP/WLED/charger 不改分级（遥测+guard L0 IN 待标定，快充/suspend OUT，LED L2/OUT of L0/L1），不阻塞真机三步。本文为既有概览 `docs/ELAINA_MPP_AMUX_2026-12-25.md`、`docs/ELAINA_WLED_2026-12-25.md`、`docs/ELAINA_CHARGER_FG_2026-12-25.md` 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）PMIC MPP/WLED/charger 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 697 条目版为基准核对；只核查、未提交任何东西。

## 1. MPP 否定维持；AMUX 正道 ADC5 Gen3，坏通道拖垮 VADC probe

- 【源码依据（转达）】MPP 否定维持：binding 停旧 8xxx，无 PM8550 家族 compatible，不预留；AMUX 正道 ADC5 Gen3，坏通道拖垮 VADC probe，Gen4 合并查不到。
- 本地对照：与概览口径一致。本地样本级已登记 vendor 供应商 `pinctrl-spmi-gpio/mpp`（L0 闭包供应商表，`docs/kernel/L0_SUPPLIER_CLOSURE_V3_2026-12-25.md`）与 `pmk8550@0` 形态——vendor 形态存在 ≠ mainline 有 MPP 节点，不得据此预留 mainline MPP，mainline 节点有无本地未验。ADC 侧本地 provider `qcom,spmi-adc5-gen3`（pmk8550 `vadc@9000`）样本级已登记、Gen4 有无未登记，与「AMUX 正道 Gen3」同向；本地通道面已登记（基底分段 + dtbo 12 通道，`docs/hardware/THERMAL_DTBO_2026-12-24.md`），但通道清洗未实施、io-channels 未核——转达「坏通道拖垮 VADC probe」意味着清洗是 probe 前置而非优化项，本地未实施、不构成试写授权。SDAM 所有权未定版，AMUX 经 SDAM 路由不接管。

## 2. WLED 非目标；AMOLED regulator 两套最终都禁用

- 【推断（转达）】WLED 非目标：binding 止 PM8150L，onyx 链内无 wled，AMOLED regulator 两套最终都禁用，面板电源未明前不启用。
- 本地对照：与本地登记一致——面板背光为 DCS 控制（`bl_ctrl_dcs`，max 16383），不走 LPG/PWM/WLED（`docs/hardware/INPUT_MISC_2026-12-24.md` §4、`docs/hardware/DTBO_PANEL_TOUCH_2026-12-24.md`），WLED 对本机 AMOLED 非目标本地已定。转达「AMOLED regulator 两套最终都禁用」本地未登记：面板电源轨（regulator 供给/时序）本地未采集未定版，不得据转达认定任一 regulator 可启用或必须禁用；面板已闭合（`mdss_dsi_o10u_42_02_0a_dsc_vid`）但 DDIC/strap 未知，L0 framebuffer IN、显示不作探针判据不变。本地未实施任何 WLED/regulator 启用，点亮须单独授权。

## 3. charger/battmgr 是固件状态机；property 语义漂移禁止跨机型抄 ID 表

- 【已验证（转达）】charger/battmgr=固件状态机+pmic-glink，AP 只是客户端；固件 property 语义漂移禁止跨机型抄 ID 表。
- 本地对照：方向与本地登记同向——PD 协商经 ADSP charger_pd、MCA↔ADSP glink 启用（`docs/hardware/POWER_PREP_2026-12-25.md`），charger_pd 为 ADSP 固件内 PDR 服务、消费方 pmic_glink/UCSI。本地 H-PD-2 仍 BLOCKED（有件、无 onyx 数据），ADSP 拉起与 PDR UP 时序未验。property 语义本地同样未核：厂商驱动 power_supply 属性集/`current_now` 符号/`capacity` raw vs fake 全部未知（`docs/hardware/AUDIO_CHARGING_DEEPDIVE.md`），须上机只读枚举后判定（G-C2）；转达禁令与本地纪律一致，他机 ID 表不得套写。

## 4. onyx vendor 不用 battmgr：MCA+SC8581+BQ27Z561+SMB1500 双路；第一阶段只读

- 【已验证（转达）】onyx vendor 不用 battmgr：battery_charger disabled，走 Xiaomi MCA+SC8581 电荷泵+BQ27Z561+SMB1500 双路；主线 battmgr 与 MCA 互斥，第一阶段只读，90W 非目标。
- 本地对照：主体与本地样本登记一致——`qcom,battery_charger` disabled、充电策略由 Xiaomi MCA 主导，MCA 策略栈约 24 件、单电荷泵 sc8581 master、bq27z561 电量计（FDT compatible `ti,bq27z561_master` 与主线 `ti,bq27z561` 不匹配）、无线充平台 disabled（AUDIO_CHARGING_DEEPDIVE、POWER_PREP、POWER_SUSPEND，均为离线样本口径、样本≠本机 U1 未证）。差异点：转达「SMB1500 双路」本地未登记——本地 buck 充电 IC 本体（PMIC 内置还是独立 IC）仍登记未知，SMB1500 不得据转达写入本地拓扑定版，待本地样本/上机只读枚举核对。sc8581 精确角色本地仍未知（电荷泵本体/协议 IC/二合一未判别，同族规格禁止套用）。「主线 battmgr 与 MCA 互斥」与本地「qcom_battmgr 在 onyx 能否读到遥测未知、不得假设」同向且更强：第一阶段只读与本地分级一致（遥测+guard L0 IN 待标定、快充 L2 末单独评审 L0/L1 OUT、battery-guard 未武装、关机不停充唯一可靠动作拔线、yupei MCA 过放 2.5 V 教训默认假设存在）。本地未实施任何充电控制，不构成试写授权。

## 5. PM8010_M 最终 disabled，PM8010_N 未见禁用（修正）

- 【已验证·修正（转达）】PM8010_M onyx 最终 disabled，PM8010_N 未见禁用。
- 本地对照：本地样本登记有 `pm8010{m,n}_tz` temp-alarm 热区（14 区之一，`docs/hardware/THERMAL_2026-12-24.md`），但 M/N 两颗的最终 status 本地未逐颗登记——转达修正不得直接改写本地热区对账（zone 对账未完成、7 区 disabled 超集装配未逐颗核，见 ADC/temp 深查落盘）。PM8010 与 pmk8550 等 PMIC 关系未判别，SID 未采集不套写。本地未实施节点启停。

## 6. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| MPP/AMUX | MPP binding 停旧 8xxx、无 PM8550 家族 compatible 不预留；AMUX 正道 ADC5 Gen3，坏通道拖垮 VADC probe，Gen4 合并查不到 | 转达源码依据；本地 vendor mpp 形态样本级已知、mainline 节点未验，adc5-gen3 已登记、通道清洗未实施 |
| WLED/面板电源 | WLED 非目标，binding 止 PM8150L、onyx 链内无 wled；AMOLED regulator 两套最终都禁用，面板电源未明前不启用 | 转达推断；本地 DCS 背光已登记，面板电源轨未采集未定版，未实施启用 |
| battmgr 形态 | 固件状态机+pmic-glink、AP 只是客户端；property 语义漂移禁止跨机型抄 ID 表 | 转达已验证；本地 charger_pd/PDR 已登记、H-PD-2 BLOCKED，属性语义未知待只读枚举 |
| onyx 充电拓扑 | vendor 不用 battmgr，battery_charger disabled，MCA+SC8581+BQ27Z561+SMB1500 双路；主线 battmgr 与 MCA 互斥，第一阶段只读，90W 非目标 | 转达已验证；本地 MCA/sc8581/bq27z561 样本级一致，SMB1500 本地未登记、buck 本体未知不套写 |
| PM8010 | PM8010_M 最终 disabled，PM8010_N 未见禁用 | 转达修正；本地 pm8010{m,n}_tz 已登记、M/N status 未逐颗核，zone 对账未完成 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 pinctrl sleep/wakeup 深查一线，与 reserved-memory、CMA/ION heap 深查维持三线并行（CMA 线她已确认接下），回传后另行落盘核对；本文档待下批批量记账入包。
