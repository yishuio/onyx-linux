# 伊蕾娜补线结论落盘：SPMI/PMIC arbiter 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。SPMI 主线化不进 L0 分级（L0 走 vendor 闭包），不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_SPMI_2026-12-25.md` 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）SPMI/PMIC arbiter 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 690 条目版为基准核对；只核查、未提交任何东西。

## 1. arbiter 版本与 APID/PPID 映射由固件表决定

- 【已验证（转达）】spmi-pmic-arb v3/v5/v7/v8，APID/PPID 映射由固件表决定，DT 只给 compatible/reg/ee/channel/SID。
- 本地对照：本地样本形态 `spmi@c42d000/pmk8550@0/pon_hlos@1300/pwrkey` 已登记，DT 供应商缺口含 `qcom-spmi-pmic`、`spmi-pmic-arb`（概览线口径）；但 onyx arbiter 版本、ee/channel、APID/PPID 映射本地均未采集，固件表内容未知，不得据 v3/v5/v7/v8 任一版本预设或套写 DT；样本≠本机等同（U1 未证）。

## 2. 写非 APPS 外设整机崩；IRQ owner 不对 ENODEV

- 【已验证（转达）】写非 APPS EE 所有 peripheral 不是报错而是整机 access permission violation 崩溃；IRQ owner 不对 ENODEV。
- 本地对照：与概览线「APID 写错外设整机崩、DTS 子节点分级逐个确认」同口径，本次补 IRQ owner 维度（ENODEV 是可判读的软失败，与写违例的整机崩不同）。本地 DTS 子节点分级/所有权确认仍未实施，探针/L0 不依赖 SPMI 主线节点；不构成提前试写外设或试探 IRQ owner 的授权。所有权逐个确认前，不得把样本子节点（pon/vadc/temp-alarm/pwm/flash 等）整表照抄进主线 DTS 并置为可用。

## 3. EL1 零售先例三代齐；SID 逐板不同不可照抄

- 【已验证（转达）】EL1 零售先例：ishtar8550、caihong8650、erhai8750 SPMI 子设备 probe（PON/GPIO/VADC/temp-alarm/eUSB2 repeater）。
- 【源码依据（转达）】SID 逐板不同：PMK8550 SID0、PM8550VE ishtar5/MTP8、PMIH0108 SID7，不可照抄。
- 本地对照：本地样本级子节点形态与先例同类——`pon_hlos@1300/pwrkey`、`pinctrl-spmi-gpio/mpp`、`qcom,spmi-adc5-gen3`（pmk8550 `vadc@9000`）、`qcom,spmi-temp-alarm` 基底 14 区+dtbo 2 区、`qcom,pm8350c-pwm`、`qcom,qti-pm8350c-flash-led` 均样本级在册；但 SID/APID/EL1 可见性本地未采集未验，零售先例不构成 onyx EL1 可见性证明，不得据 PMK8550 SID0 等数值套写 onyx SID。eUSB2 repeater 本地仅 dtbo 节点样本级登记，归属未判别。

## 4. onyx PMIC 线索；SID/EE/版本与 Gunyah assignment 查不到

- 【已验证（转达）】onyx PMIC 线索：PMK8550/PM8550VE/PM7550BA/PMIV0108，tuna-pmic-overlay。
- 【查不到（转达）】onyx SID/EE/arbiter 版本、Gunyah SPMI MMIO assignment。
- 本地对照：tuna 为 onyx base DT 的更正口径见 RPMh/cpuidle/SMEM 三深查落盘，与本地 tuna 命名同向、登记不改；但 PM7550BA/PMIV0108/PM8550VE 与本地样本级 pmk8550 形态的关系本地未判别（装配未知），onyx-v-oss 本地未核未采用，不得据转达线索认定本机 PMIC 构成。Gunyah assignment 查不到与本地 EL1 推断非实测同口径，探针未假设 EL2、SPMI MMIO 在 UEFI 路径下的可见性未验。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| arbiter/APID | v3/v5/v7/v8，APID/PPID 由固件表决定，DT 只给 compatible/reg/ee/channel/SID | 转达已验证；本地 pmk8550 形态样本级已知，版本/ee/APID 未采集 |
| 所有权风险 | 写非 APPS 外设整机崩；IRQ owner 不对 ENODEV | 转达已验证；本地分级未实施、未试写 |
| 零售先例/SID | ishtar/caihong/erhai 子设备 probe；SID 逐板不同不可照抄 | 转达；本地子节点形态样本级在册，SID/APID/EL1 未采集未验 |
| onyx 线索 | PMK8550/PM8550VE/PM7550BA/PMIV0108、tuna-pmic-overlay；SID/EE/版本/Gunyah assignment 查不到 | 转达；本地关系未判别、onyx-v-oss 未核未采用 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 PMIC PON/GPIO/SDAM 深查一线，与 watchdog/hwspinlock、PMIC ADC/temp 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
