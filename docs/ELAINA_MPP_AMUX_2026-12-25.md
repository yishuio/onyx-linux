# 伊蕾娜补线结论落盘：Snapdragon mainline PMIC MPP/AMUX 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。MPP/AMUX 不改 L0 分级（遥测+guard L0 IN 待标定），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）PMIC MPP/AMUX 线回传结论，2026-12-25 下午经连接对话转达（她已核对 640 条目版研究包为基准），**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 近代 PMIC 无 MPP 节点，替代是 ADC AMUX

- 【已验证（转达）】近代 PM8550 家族/PMK8550/PMIH0108 无 MPP 节点，MPP compatible 停老代；替代是 ADC Gen3/Gen4 AMUX，AMUX_THM/GPIO 编码进 ADC channel、主 PMIC PBS 经 SDAM 路由，AP 不直写开关。
- 本地对照（口径修正）：onyx 样本级已登记 `pinctrl-spmi-gpio/mpp` 供应商与 `pmk8550@0` 形态（L0_RUNTIME_PREREQ、PMIC_GPIO 线），不得称 MPP 形态完全未知；但本地登记的是 vendor 供应商名/节点形态，mainline 是否有对应 MPP 节点、与转达「近代无 MPP 节点」是否冲突，本地未验——vendor 形态存在 ≠ mainline 有节点，不得据此预留 mainline MPP。ADC 侧本地样本 provider `qcom,spmi-adc5-gen3`（pmk8550 `vadc@9000`）已登记、Gen4 有无未登记（ADC 线），与「AMUX 编码进 ADC channel」方向同向；AMUX_THM/GPIO 映射、PBS/SDAM 路由细节本地未登记。

## 2. onyx 不预留 MPP，先确认代际/映射/所有权

- 【推断（转达）】onyx 不预留 MPP，先确认 PMIC/ADC 代际、AMUX 映射、SDAM 所有权。
- 本地对照：与本地纪律一致——SDAM 为跨重启跨 OS 共享状态、实例清单未登记、写路径未实施（SDAM 线），AMUX 经 SDAM 路由即落入同一所有权问题，未定版前不接管、不直写。本地 ADC 通道面已登记（基底 0–68 等分段 + dtbo 12 通道）、SDAM 拓扑未采集、通道清洗未实施；标定未做、battery-guard 未武装。确认顺序本地未实施，不构成采集/试写授权。

## 3. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| MPP 节点 | 近代 PM8550 家族/PMK8550/PMIH0108 无 MPP 节点，compatible 停老代 | 转达已验证；本地 vendor `pinctrl-spmi-gpio/mpp` 形态样本级已知，mainline 节点有无未验 |
| AMUX 替代 | ADC Gen3/Gen4 AMUX，AMUX_THM/GPIO 编码进 ADC channel，PBS 经 SDAM 路由，AP 不直写 | 转达已验证；本地 adc5-gen3 已登记、Gen4/映射/SDAM 路由未登记 |
| onyx 姿势 | 不预留 MPP，先确认 PMIC/ADC 代际/AMUX 映射/SDAM 所有权 | 转达推断；本地未实施，SDAM 所有权未定版 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已接补线 USB Type-C/PD、TSENS 热传感器、DDR devfreq/bwmon 三线并行，回传后另行落盘核对；本文档待下批批量记账入包（现 640 条目）。
