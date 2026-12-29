# 伊蕾娜补线结论落盘：电源用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。遥测+guard L0 IN 待标定、suspend 默认禁用、快充 L0/L1 OUT 不变，不改 UKI v4 绑定、不阻塞真机三步。本文与既有电源/充电总览互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）电源用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 797 条目版为基准核对；只核查、未提交任何东西。前提 pmic_glink/battmgr、vendor MCA、90W 非目标只读，tuna/kera 不套。

## 1. 结论先行

- 【推断（转达）】用户态三件套（UPower/ppd/充电阈值）非瓶颈，墙在固件供数、停充管辖与 SC8581。
- 【已验证（转达）】UPower 与平台无关可用；battmgr 实测含内阻、健康、阈值，SM8750 `power_now` 语义错（报 89W 级）。
- 【已验证（转达）】power-profiles-daemon 在 ARM 无后端、placeholder，切了无效果；社区有 qcom/tuned 后端。
- 【推断（转达）】schedutil+EAS+balanced 封顶 `scaling_max`，TuneD 或 ppd 后端二选一，performance 解封。
- 【查不到（转达）】实测、compatible、停充阈值、MCA、PD 旁路。
- 本地对照：本地 battery-guard 服务草案已物化未接线、双重防误武装（`currentSignCalibrated` 断言+`dryRun` 默认 true），**未武装**；H-PD-2 BLOCKED、快充 L0/L1 OUT、suspend 默认禁用不变。转达 ppd placeholder 口径只登记，不构成接线授权。

## 2. UPower

- 【已验证（转达）】sysfs 单位 charge/energy/capacity 不可混，DisplayDevice 聚合。
- 【已验证（转达）】Capacity 是健康度非电量，state_of_health 桌面暴露【查不到】。
- 【源码依据（转达）】battmgr 四接口 charge 系，DT 裁剪，PD 不可见。
- 【已验证（转达）】SM8450 离线 ENODATA 全 0，百分比≠遥测。
- 【已验证（转达）】SM8750 `power_now` maximum 须屏蔽，【推断（转达）】对照 voltage×current。
- 【已验证（转达）】history 写盘、阈值递减、HybridSleep 与 logind 双链。
- 【推断（转达）】PowerOff/Ignore 5%、line_power、s2idle 须实测。
- 【已验证（转达）】NixOS 选项回读 hwdb，状态回滚不一致。
- 本地对照：本地遥测阈值口径未漂移、标定未做，`power_now` 语义本机未采集，不得套 8750 屏蔽结论；guard 未武装前只读遥测。

## 3. ppd / 调度

- 【已验证（转达）】ppd 意图层后端只有 x86/apple，Snapdragon placeholder，社区 qcom 后端。
- 【已验证（转达）】tuned-ppd 翻译层、Fedora 默认抢名，二选一。
- 【源码依据（转达）】TuneD x86 stock 会选错，须自定义 schedutil、禁插件、封顶。
- 【已验证（转达）】GNOME/KDE 走 ppd API，Phosh 无，pmOS【查不到】须自研封顶。
- 【已验证（转达）】NixOS ppd/tuned 互斥，【推断（转达）】须查求值。
- 【推断（转达）】EAS 是内核/用户边界，无小核比例须实测不抄。
- 本地对照：本地 EPSS 四频率域、capacity cpu0–6=1024/cpu7=1157 样本级在册，coeff 未登记；封顶策略未定版，不改 UKI v4 绑定。

## 4. 充电与验收

- 【已验证（转达）】7550 mAh、90W、反向充电；POCO 口径不混，PD 旁路【查不到】。
- 【已验证（转达）】停充阈值滞回由固件执行、behaviour 持久性须实测，轮询挂则失效。
- 【源码依据（转达）】battmgr variant 固件钳制、start bug、nvmem。
- 【已验证（转达）】UPower hwdb、GNOME/KDE 直写，DMI 自定义【推断】。
- 【已验证（转达）】手机非开箱（Fairphone/Pine/OnePlus 先例），笔记本成熟。
- 【已验证（转达）】HyperOS 私有硬 80 旁路【查不到】，非目标。
- 【推断（转达）】双 OS 覆盖、关机漂移风险。
- 【推断（转达）】验收 L0 只读差≤3%+power → L1 保守 PD → L2 限流跟随 → L3 阈值两周期跨 OS → L4 旁路/90W/反向非目标。
- 明确查不到（转达）：实测、compatible、charger、MCA、阈值、PD 旁路、关机、nvmem 原语、ppd 后端、policy、TuneD、Phosh、upower 记录。成败在供数、管辖、封顶。
- 本地对照：本地 vendor 不用 battmgr（battery_charger disabled，走 Xiaomi MCA+SC8581+BQ27Z561 双路，SMB1500 本地未登记不套写），主线 battmgr 与 MCA 互斥、第一阶段只读；90W 非目标、快充 OUT、battery-guard 未武装不变。验收阶梯只登记不定版。
- 来源（转达，未本地复核原文）：lore.kernel.org linux-pm、docs.kernel.org power_supply_class、github.com/omnipha/linux-qualcomm-sm8450、vdwaa.nl UPower 阈值、fedoraproject.org TuneD、tuned-project.org、dragonwingdocs.qualcomm.com 调度、spinics.net linux-pm、xnux.eu 电池。
