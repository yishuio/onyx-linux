# 伊蕾娜补线结论落盘：pinctrl sleep-state/wakeup 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。sleep/wakeup 属 suspend 面，本地 suspend L2/G6 默认禁用不变；本结论不改分级、不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_PINCTRL_TLMM_2026-12-25.md` 与深查 `docs/ELAINA_PINCTRL_DEEP_2026-12-25.md` 的 sleep/wakeup 专项互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）pinctrl sleep-state/wakeup 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 700 条目版为基准核对；只核查、未提交任何东西。

## 1. 近代 mainline 不是每外设 default+sleep 成对

- 【已验证（转达）】近代 mainline 不是每外设 default+sleep：SoC 绝大多数单 default，成对主要 CCI 与 SDC2；定义 sleep ≠ 切换，须驱动调 `pinctrl_pm_select_sleep_state()`，缺 sleep 只漏电悬空。
- 本地对照：与 pinctrl 深查「sleep state 写法 default/sleep + drive/bias/pull-down/disable」互补——写法存在不等于 suspend 时自动切换，切换责任在驱动。本地 vendor 侧双态形态（见 §5）与 mainline 单 default 为主的形态不同层，不得把 vendor 双态完整直接当 mainline 移植清单逐项照搬；suspend 默认禁用、s2idle pin 形态未采集，只登记不实施。

## 2. TLMM hog 双态 suspend 不自动切（推断）

- 【推断（转达）】8550/8650/8750 TLMM 大概率未挂 `msm_pinctrl_dev_pm_ops`，hog 双态 suspend 不自动切；`.pm` 原文查不到。
- 本地对照：此为转达推断且原文查不到，不得写成已验证事实或据此定版 onyx 行为。本地未采集 tuna TLMM 驱动 PM ops 形态；即便 vendor 树有双态节点定义（§5），也不能推断 suspend 时真被切换。验收须看实测漏电/唤醒行为，本地无此数据，suspend 门禁（L2/G6）不变。

## 3. TLMM wake 经 dedicated SPI+PDC，summary 非 wake

- 【已验证（转达）】TLMM wake 经 dedicated SPI+PDC，summary 非 wake；PDC 8550 v3.0、8650/8750 v3.2 secondary mode；egpio enable1=APPS/0=remote，remote-owned 未合入。
- 本地对照：与中断深查「wake DT 写 pdc、现代唤醒路径是 PDC 不是 qcom-mpm」同口径。本地样本 PDC 为 `qcom,tuna-pdc`/`qcom,pdc`（`interrupt-controller@b220000`，reg `0x0b220000+0x10000` 与第二窗 `0x174000f0+0x64` 疑 GICR 唤醒窗未证，`qcom,pdc-ranges` 长表未转录，见 `docs/kernel/mainline/CPU_PSCI_GIC_AUDIT_KS_2026-12-24.md`），版本（v3.0/v3.2）与 secondary mode 本地未登记、不得套写。egpio/remote-owned 与 pinctrl 深查、PON 深查同口径：远程归属清单未采集、留空未定版，reserved-ranges 为当前手段。

## 4. onyx tuna TLMM/PDC 形态（转达 onyx 原文）

- 【已验证·onyx（转达）】tuna TLMM `qcom,tuna-tlmm` reg `0x0f000000` irq SPI208 wakeup-parent pdc，`gpios-reserved <54 4 5 6 7 82 83>` 与 QUP 重叠在用，语义 ≠ 不可用、不可直译 ranges；PDC `qcom,tuna-pdc` ranges 36 三元组 port≠GPIO。
- 本地对照：本地样本侧 `qcom,tuna-tlmm` 形态已知（BT SW_CTRL GPIO80 挂 tlmm 等样本登记），`qcom,tuna-pdc` compatible 与 reg 本地已登记（见 §3），但 TLMM reg/SPI208/wakeup-parent、`gpios-reserved` 清单与 PDC ranges 36 三元组本地未逐项转录复核，数值以转达登记、不套写定版。特别注意口径：`gpios-reserved` 与 QUP 在用 pin 重叠，语义不是「不可用」，不得直译为 `gpio-reserved-ranges` 或保留清单；本地保留清单仍未明，碰 reserved pin 为 XPU crash/hang 级（pinctrl 深查先例）不变。PDC ranges port≠GPIO，唤醒映射须逐项核对、本地未采集。

## 5. vendor 双态完整；NFC 无 wakeup-source；PMIC GPIO 只有 default

- 【已验证·onyx（转达）】vendor 双态完整 active/sleep；NFC gpio55/114/115 无 wakeup-source 不能宣称唤醒；PMIC GPIO 只有 default。
- 本地对照：NFC 三线与本地离线样本一致——dtbo fragment@36 `nq@28`（`qcom,sn-nci`）irq GPIO55、ven GPIO114、clkreq GPIO115，fragment@13 tlmm `nfc_int_active/suspend`（gpio55 下拉）+ `nfc_enable_active/suspend`（gpio114/115）（`docs/hardware/SENSORS_OFFLINE_2026-12-24.md`），即 vendor 双态节点本地样本级在册；但 wakeup-source 本地未登记，与转达「无 wakeup-source、不能宣称唤醒」不冲突。且本地口径不变：`stm_nfc_i2c.ko` 为 ST21NFC 字符设备、与 dtbo 节点 `qcom,sn-nci` 不匹配绑不上，装配未知，NFC 单独立项后置、L0 OUT——双态 pinctrl 存在不构成 NFC 可用或可唤醒的证据。PMIC GPIO 只有 default 与本地 `pinctrl-spmi-gpio/mpp` 样本形态并存登记不冲突，SID/APID/EL1 未采集不变。

## 6. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| mainline 双态 | SoC 绝大多数单 default，成对主要 CCI 与 SDC2；定义 sleep ≠ 切换，须驱动调 pinctrl_pm_select_sleep_state()，缺 sleep 只漏电悬空 | 转达已验证；本地 suspend 默认禁用，只登记不实施 |
| TLMM PM ops | 8550/8650/8750 大概率未挂 msm_pinctrl_dev_pm_ops，hog 双态 suspend 不自动切，.pm 原文查不到 | 转达推断；不得定版 onyx 行为 |
| wake 路径 | TLMM wake 经 dedicated SPI+PDC，summary 非 wake；PDC 8550 v3.0、8650/8750 v3.2 secondary；egpio enable1=APPS/0=remote，remote-owned 未合入 | 转达已验证；本地 tuna-pdc 形态已登记，版本/mode 不套写 |
| tuna TLMM/PDC | qcom,tuna-tlmm reg 0x0f000000、SPI208、wakeup-parent pdc；gpios-reserved <54 4 5 6 7 82 83> 与 QUP 重叠在用、不可直译 ranges；PDC ranges 36 三元组 port≠GPIO | 转达 onyx 原文；本地未逐项转录复核，保留清单仍未明 |
| vendor 双态/NFC | vendor active/sleep 双态完整；NFC gpio55/114/115 无 wakeup-source 不能宣称唤醒；PMIC GPIO 只有 default | 转达已验证；本地 NFC 双态样本级一致，ST21NFC 不匹配、NFC 后置不变 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 USB gadget/configfs 深查一线，与 CMA/ION heap、timer/clocksource 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
