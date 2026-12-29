# 伊蕾娜补线结论落盘：Snapdragon mainline PMIC PON/按键与重启原因现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。PON 主线化不改 L0 分级（按键 L0 IN、走 vendor 闭包），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）PON 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 框架三件套齐；近代模板 PON 管按键、SDAM 管 reboot reason

- 框架三件套齐，近代模板 PON 管按键、SDAM 管 reboot reason；写错通道不报错、只普通重启（转达）。
- 本地对照（口径修正）：onyx 样本 PON 形态已实测登记、不得称未知——基底 `spmi@c42d000/pmk8550@0/pon_hlos@1300/pwrkey`，`qcom,pmk8350-pwrkey`、`linux,code=116`（KEY_POWER），父节点 `qcom,pm8998-pon`（reg-names `pon_hlos/pon_pbs`），另有 pwrkey-bark/resin-bark/resin 节点，vendor 件 `pm8941-pwrkey`（`docs/hardware/INPUT_MISC_2026-12-24.md`、`L0_RUNTIME_PREREQ_2026-12-25.md`）。但样本 compatible 是下游形态、U1 本机等同未证，主线驱动匹配未验；SDAM reboot reason 通道本地未登记、未采集，不得预设 onyx 已走 SDAM 模板。「写错只普通重启」意味着通道错误无报错信号，本地未实施任何写入、不构成试写授权。

## 2. reboot reason 三路径只留一个权威写入者

- reboot reason 三路径（SDAM/PON spare/PSCI）只留一个权威写入者，以固件实际读取位置为准，onyx 通道查不到（转达）。
- 本地对照：onyx 固件实际读取位置本地同样未知——采集包为 SUSFS spoof 值、本机真实 cmdline 未采集，ABL 判供方式未知（`docs/hardware/PANEL_SELECTION_RECHECK_2026-12-25.md`），reboot reason 通道无本地登记。双系统共存下 HyperOS 与 Linux 若各写一路，重启落点不可预测；权威写入者未定版前，本地不写任何一路。探针回退不依赖 reboot reason（`panic=`+人工在场，`ELAINA_WATCHDOG_2026-12-25.md` 同口径），dload 位双系统共享、偏移确认前禁用（`ELAINA_TCSR_2026-12-25.md`）与本项同属重启/下载模式共享写面。

## 3. 按键混合接线逐键确认；验收看下一次启动实际落点

- 按键混合接线现实存在（pwrkey/resin/PMIC GPIO），逐键确认；验收看下一次启动实际落点，不看命令退出码（转达）。
- 本地对照：样本已见混合形态——pwrkey 在 PON 下、resin 节点并存（见 §1），音量键等其余按键接线本地未逐键登记，不得按单通道预设全机按键。L0 按键 IN 走 vendor 闭包、运行时绑定未验；主线化时逐键确认归属（PON/TLMM/PMIC GPIO，`ELAINA_PINCTRL_TLMM_2026-12-25.md`、`ELAINA_SPMI_2026-12-25.md` APID 所有权同口径）。验收看实际落点与本地判读纪律一致——`Booting OKAY`/退出码类弱信号判 INCONCLUSIVE（探针执行包 §4），reboot reason 同理只认下一次启动实际进入的模式。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 框架/模板 | 三件套齐，近代 PON 管按键、SDAM 管 reboot reason；写错通道不报错只普通重启 | 转达；本地 `pon_hlos@1300/pwrkey` 样本级已知、主线匹配未验，SDAM 通道未登记 |
| reboot reason | 三路径只留一个权威写入者，以固件实际读取位置为准，onyx 通道查不到 | 转达；本地读取位置未知、权威写入者未定版、未实施 |
| 按键/验收 | 混合接线逐键确认；验收看下一次启动实际落点不看退出码 | 转达；本地 pwrkey/resin 并存已登记、其余按键未逐键登记 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 PMIC LED/闪光灯线，PMIC GPIO、SDAM 两线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 616 条目）。
