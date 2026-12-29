# 伊蕾娜补线结论落盘：timer/clocksource 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。timer 属基础时钟面，本结论不改分级、不改 UKI v4 绑定、不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）timer/clocksource 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 703 条目版为基准核对；只核查、未提交任何东西。

## 1. 三代 arch timer 四 PPI；tuna 第 4 位是 12 不是 10

- 【已验证（转达）】8550/8650/8750 `arm,armv8-timer` 四 PPI 13/14/11/10、level-low、INTID 29/30/27/26，无 clock-frequency/always-on/no-tick/names/label。
- 【已验证·tuna（转达）】tuna arch_timer 同 compatible，PPI 13/14/11/**12**（第 4 位 12 非 10）、mask 8、clock 19200000；memtimer `armv7-mem@17420000` frame0 启用；onyx 零覆写，由 tuna 决定。
- 【推断·头号（转达）】PPI12 按顺序当 hyp-phys，但标准序列 12 是 hyp-virt；sun 下游标准 10 证明 tuna/kera 特有。不可照抄 12 语义、不可未测改 10；EL1 virt11 不影响，KVM/EL2 必踩。
- 本地对照：与本地样本逐项一致——`docs/kernel/mainline/CPU_PSCI_GIC_AUDIT_KS_2026-12-24.md` 样本 timer `arm,armv8-timer`、interrupts `<1 13/14/11/12 0xf08>`、`clock-frequency=<0x124f800>`=19.2 MHz，草案按样本写 12 并标注、禁止无证据「修正」回 10，与转达同向。本地 mem 帧登记 frame0 启用、1–5 disabled（转达称 frame1-6 disabled，帧数口径小异、未裁决），主线 M1 不需要、未入草案。PPI12 语义本地同样未证；EL1 为推断非实测、探针未假设 EL2/KVM。

## 2. 19.2 MHz QTimer；CNTFRQ/CNTVOFF 查不到

- 【已验证（转达）】19.2 MHz QTimer 56 位、DSP 不停，tuna 明写；mainline 靠 CNTFRQ，不写 clock binding、不鼓励 workaround。Gunyah Virtual=Physical-CNTVOFF，EL1 PPI11 勿假设相等，数值查不到。
- 本地对照：本地样本 clock-frequency 19.2 MHz 已登记（§1），但 CNTFRQ 实际值、CNTVOFF 策略本地未采集，不得默认 0、不得假设 virt=phys。clock-frequency 去留未定版，不改现草案/UKI v4 绑定。

## 3. suspend 冻结/offset/wakeup 查不到；分工 PDC/RTC/PPI

- 【查不到（转达）】retail suspend CNTPCT 冻结/offset/wakeup/Gunyah CNTVOFF，不能默认 0、不能宣称深 suspend 唤醒；三代实测为最大缺口。
- 【源码依据（转达）】PDC/QTimer monotonic 短时、RTC wall 长时、PPI tick；local-timer-stop 本地不能自唤醒，须 PDC/firmware，只 PPI 有缺口。8550/tuna gold idle local-timer-stop psci 数值与 8750 ret 不同勿抄；RTC wakealarm 非全平台、retail 查不到。
- 本地对照：本地 suspend L2/G6 默认禁用、深 idle 关闭，只登记不实施；cpuidle OSI/suspend-param 样本原值已登记（U1 未证），但 timer 冻结/offset、PDC wakeup 实测本地均未采集。RTC offset 策略未定版（RTC 深查），双 OS 时间一致性仍开；不得宣称 suspend 唤醒可用。

## 4. onyx 原文零覆写；迁移门序

- 【源码依据（转达）】tuna base（tuna/tuna7）+ onyx overlay，tuna7 不覆 timer；arch 13/14/11/12、mask、19.2、无 always/no-tick/wakeup，mem frame0、xo 76.8/sleep 32k，wakeup 仅 tlmm pdc、无 pmic-rtc；onyx timer/wakeup 无匹配、零覆写只 tuna；kera 逐字同、sun 标准 10。
- 【源码依据/推断（转达）】可迁移 compatible/PPI13/14/11 去 mask/19.2 核对/local-stop psci/PDC 前提/tlmm parent；不可 PPI12 hyp 语义、clock 无条件、mem 整块（消费者未明抢固件）、xo/sleep SoC 数值、8750 ret、label 指望。门序 validate→CNTFRQ 19.2 去留→PPI10/12 实测 tick→SMP CNTVOFF→idle 逐级→suspend 补偿 RTC/PDC→双 OS offset。
- 本地对照：tuna base + onyx overlay 与本地命名登记同向，onyx-v-oss 未核未采用、不认定代号定版；本地 PDC `qcom,tuna-pdc` 形态/reg 已登记但 ranges 未转录、唤醒路径列未知。门序只登记未实施，真机 tick/CNTVOFF 实测须探针后另行授权，不构成提前上机依据。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| arch timer PPI | 三代 13/14/11/10；tuna 13/14/11/12、mask 8、19.2 MHz，onyx 零覆写 | 转达已验证；本地样本逐项一致，草案写 12 标注 |
| PPI12 语义 | 按顺序 hyp-phys 与标准 hyp-virt 冲突，不可照抄、不可未测改 10 | 转达推断；本地语义未证，EL1 推断非实测 |
| QTimer/CNTFRQ | 19.2 MHz 56 位 DSP 不停；CNTFRQ/CNTVOFF 查不到勿默认 0 | 转达已验证/查不到；本地未采集，去留未定版 |
| suspend timer | 冻结/offset/wakeup 查不到；PDC 短时、RTC 长时、PPI tick 分工 | 转达查不到/源码依据；本地 suspend 默认禁用，只登记 |
| 迁移 | compatible/PPI 前三位可迁移，mem 整块/xo/sleep/ret 不可抄，门序七步 | 转达源码依据/推断；本地未实施，onyx-v-oss 未核 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 I3C、QRTR/QMI 两线，与 SDC/microSD 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
