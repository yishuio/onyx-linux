# 伊蕾娜补线结论落盘：Snapdragon mainline thermal cooling 分工现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。thermal cooling 不改热分级（L0 只读遥测+guard、不改 trip/不关 cooling），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）thermal cooling 线回传结论，2026-12-25 下午经连接对话转达（她以研究包 651 条目版为基准），**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 分工模型：CPU 交 LMH、GPU 交 Linux、其余 hot/critical

- 【已验证（转达）】分工模型：CPU 交 LMH 硬件闭环、GPU 交 Linux devfreq cooling、其余 hot/critical。SM8650 2025-02 删 CPU passive 只留 critical，GPU trip 下游上调（85/90/110→95/115/125），其余 hot110/critical115 去 polling。
- 本地对照（口径区分）：这是 mainline DTSI 姿势，与 onyx vendor 下游形态不同层——本地样本基底 DTB 温控骨架完整（64 个 thermal zone、TSENS×4、PMIC temp-alarm、BCL、cooling provider 全集、cooling-maps 87 条），CPU 侧有 cpufreq cooling provider（cpu@0..700）+`qcom-cpufreq-thermal`、cpu-pause、sys-therm-0 绑 apc pause/cpu3-7 hotplug 等下游绑定。不得据转达在 vendor 闭包路线（L0）删改这些绑定，也不得把 SM8650 的 GPU trip 数值（95/115/125）抄作 onyx 阈值；L0 只读遥测+guard、不改 trip 不变。LMH 阈值本地未知（TSENS 线口径）。

## 2. cpufreq cooling 框架在、mainline DTSI 不声明

- 【已验证（转达）】cpufreq cooling 框架在但近代手机 DTSI CPU 未声明 cooling，维护者刻意不写死 SoC profile；GPU 是唯一 Linux 限频对象，GMU 不管温。副作用先例：GPU 不重负载被压最低 OPP，疑 CPU 温触发 GPU TSENS 替罪。
- 本地对照：stock/fragment config 框架面在册（`CPU_THERMAL/CPU_FREQ_THERMAL/DEVFREQ_THERMAL=y`、默认 governor step_wise），与转达「框架在」同向；但 onyx mainline DTS 尚无 CPU/GPU cooling 声明（草案未定版），A825 OPP/GMU vote 本地无登记、Mesa M0 待拍板，GPU devfreq cooling 在 onyx 上无数据可绑，不得称已具备。GPU 被误压最低 OPP 的替罪先例提示：将来绑 GPU cooling 前须先核 trip 传感器归属，本地未实施。

## 3. power_allocator 无前提

- 【查不到（转达）】8550/8650/8750 power_allocator 使用，EM 不可信、sustainable_power 无来源，onyx 短期无前提，不上 power_allocator、不抄 HyperOS 多级表。
- 本地对照：stock/fragment 虽编入 `THERMAL_GOV_POWER_ALLOCATOR=y`（默认仍 step_wise），编入≠可用——本地 EM dynamic-power-coefficient 未登记（CPU 拓扑/能效线口径：capacity 样本值只作锚点、coeff 未登记），sustainable_power 本地亦无来源，与转达「无前提」一致。HyperOS/thermal-engine 运行时改写 trip 的多级表本地未采集，不得抄；125 °C 占位 trip 须逐通道剔除、清洗未实施。

## 4. onyx 推断与 skin 缺口

- 【推断（转达）】onyx 采用 CPU critical+LMH、GPU devfreq+step_wise、其余 hot/critical；缺口是 skin/整机表面温策略无人管，需单独测。
- 本地对照：skin 缺口本地已登记同向——基底 DTB 无 vbat/skin/电池 NTC 区，板级区由 dtbo overlay 注入，UEFI DT 透传丢 overlay 时板级热区整体缺失、battery-guard 须 fail-closed；display-fps 为 userspace cooling，纯 Linux 无执行者时空转，桌面须自备限帧/亮度上限。skin 策略本地未立项、未测；critical+LMH / GPU step_wise 姿势本地未定版未实施，不构成改 trip/绑 cooling 授权。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 分工模型 | CPU 交 LMH 硬件闭环、GPU 交 Linux devfreq cooling、其余 hot/critical；8650 删 CPU passive、GPU trip 上调 95/115/125 | 转达已验证；本地 vendor 骨架完整（64 zone/87 maps），数值不得抄，L0 不改 trip |
| cpufreq cooling | 框架在、mainline DTSI CPU 未声明，维护者不写死 profile；GPU 唯一 Linux 限频对象、GMU 不管温；GPU 误压最低 OPP 先例 | 转达已验证；本地框架 config 在册，onyx mainline 声明/OPP/GMU vote 无登记 |
| power_allocator | 三代查不到使用，EM 不可信、sustainable_power 无来源，onyx 不上、不抄 HyperOS 多级表 | 转达查不到；本地仅编入非默认，coeff/sustainable_power 无来源 |
| onyx 姿势/skin | CPU critical+LMH、GPU devfreq+step_wise、其余 hot/critical；skin 策略无人管需单独测 | 转达推断；本地 skin 在 dtbo、丢 overlay 缺失 fail-closed，未立项未定版 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 UFS PHY/host 一线，与 USB PHY、Adreno GMU/GPU devfreq 维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包（现 651 条目）。
