# 伊蕾娜补线结论落盘：RTC/TCSR 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。RTC/TCSR 主线化不进 L0 分级（L0 走 vendor 闭包），不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_RTC_2026-12-25.md`、`docs/ELAINA_TCSR_2026-12-25.md` 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）RTC/TCSR 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 690 条目版为基准核对；只核查、未提交任何东西。

## 1. PMK8550 RTC 形态（8550/8650）；8750 查不到

- 【源码依据（转达）】8550/8650 PMK8550 RTC `rtc@6100`（`qcom,pmk8350-rtc` fallback），alarm `0x6200` IRQ wakeup-source；8750 PMIC RTC 查不到。
- 本地对照：本地样本形态 `spmi@c42d000/pmk8550@0` 已登记（`ELAINA_SPMI_2026-12-25.md`），与转达 PMK8550 同名同向；但 RTC 节点/SID/IRQ/offset 本地均未登记，RTC 可读性仍登记为未知（`docs/hardware/POWER_SUSPEND_2026-12-24.md` G6 前置未知、`docs/nixos/INITRAMFS_USB_DESIGN.md` A11 未知），不得据 8550/8650 的 `rtc@6100`/`0x6200` 套写 onyx 节点或称读时间已通；样本≠本机等同（U1 未证）。8750 查不到不等于 8750 无 RTC，更不构成 SM8735 类推依据。

## 2. alarm 所有权分化；offset 三路

- 【已验证（转达）】alarm 所有权分化：X1E ADSP 占 alarm 需 `qcom,no-alarm`，Glymur 走 pmic_glink relay；ishtar alarm 未验。
- 【已验证（转达）】offset 三路：SDAM nvmem cell、UEFI RTCInfo、allow-set-time，写错双系统时间漂移。
- 本地对照：与概览线同口径——alarm 所有权由固件配置决定、onyx 归属未采集未验，`qcom,no-alarm` 只读退路本地未实施，不构成试写 alarm 寄存器的授权；suspend 默认禁用、定时唤醒不预设、关机闹钟未立项不变，pmic_glink relay 不改变分级（H-PD-2 BLOCKED 不变）。offset 策略本地未定版，三路中哪条适用于 onyx 未判别；闭源 DXE 写面落点（PMIC 寄存器/RTC/SMEM）未知未排除（`docs/boot-chain/CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md`），定 offset 策略前须一并考虑，不得预设任一路可直接写。

## 3. clkref 归属逐代翻转；dload 偏移逐代不同

- 【已验证（转达）】clkref 归属逐代翻转：8550/8650 TCSRCC，8750 TLMM；dload syscon/SCM，offset 逐代不同。
- 本地对照：与概览线同口径——下游 `drivers/clk/qcom/tcsrcc-tuna.c` 形态样本级已知，但主线无 SM8735/tuna 支持，本地草案 `qcom,sm8735-tcsrcc` 仅 PROPOSAL compatible；clkref 归属（TCSRCC 还是 TLMM）本地未登记未采集，不得按 8550/8650 或 8750 任一侧预设。dload 偏移本地未登记，偏移确认前禁用 download mode 功能不变，与探针纪律（永不选 FFU/Mass Storage）同向；不构成试写 dload 位的授权。

## 4. onyx tuna PMIC 线索；tuna/onyx 数据查不到

- 【已验证（转达）】onyx tuna PMIC 线索：`tuna-pm7550ba`/`tuna-pmic-overlay`/`tuna-pmiv0108`、`pm8550ve_f`/`pmk8550_sdam`。
- 【查不到（转达）】tuna/onyx RTC compatible/SID/IRQ/offset、TCSR compatible/clkref。
- 本地对照：tuna 为 onyx base DT 的更正口径见 RPMh/cpuidle/SMEM 三深查落盘，与本地 tuna 命名同向、登记不改；但 pm7550/pmiv0108/pm8550ve 与本地样本级 pmk8550 形态的关系本地未判别，onyx-v-oss 本地未核未采用，不得据转达目录认定本机 PMIC 构成或套写 RTC/TCSR 数值。`pmk8550_sdam` 与本地 SDAM 样本级登记同向，实例分配/offset cell 本地未登记。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| RTC 形态 | 8550/8650 PMK8550 `rtc@6100`、alarm `0x6200` wakeup-source；8750 查不到 | 转达源码依据；本地 pmk8550 形态样本级已知，RTC 节点/SID/IRQ/offset 未登记、可读性未知 |
| alarm/offset | 所有权分化（ADSP 占需 `qcom,no-alarm`、pmic_glink relay）；offset 三路写错漂移 | 转达已验证；本地归属未验、退路未实施、offset 策略未定版、DXE 写面未排除 |
| clkref/dload | clkref 8550/8650 TCSRCC、8750 TLMM；dload offset 逐代不同 | 转达已验证；本地 tcsrcc-tuna 样本级已知、clkref/dload 偏移未登记、download mode 禁用不变 |
| tuna PMIC 线索 | pm7550ba/pmic-overlay/pmiv0108、pm8550ve_f/pmk8550_sdam；RTC/TCSR 数据查不到 | 转达；本地关系未判别、onyx-v-oss 未核未采用 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 PMIC ADC/temp-alarm 深查一线，与 watchdog/hwspinlock、SPMI 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
