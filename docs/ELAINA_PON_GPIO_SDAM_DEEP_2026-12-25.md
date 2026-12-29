# 伊蕾娜补线结论落盘：PMIC PON/GPIO/SDAM 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。PON/GPIO/SDAM 主线化不改 L0 分级（按键 L0 IN、走 vendor 闭包），不阻塞真机三步。本文为既有概览 `docs/ELAINA_PON_2026-12-25.md`、`docs/ELAINA_PMIC_GPIO_2026-12-25.md`、`docs/ELAINA_SDAM_2026-12-25.md` 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）PMIC PON/GPIO/SDAM 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 695 条目版为基准核对；只核查、未提交任何东西。

## 1. reboot reason 现代路径 SDAM nvmem cell；PON spare 为旧路径别双写

- 【已验证（转达）】reboot reason 现代路径 PMK8550 SDAM nvmem cell（`pmk8550_sdam_2 @0x7100 reboot-reason@48 bits1-7`）+ nvmem-reboot-mode；PON spare 是旧路径，两者别双写。
- 本地对照：与概览线「近代模板 PON 管按键、SDAM 管 reboot reason；三路径只留一个权威写入者」同口径，本次补具体 cell 形态（SDAM 实例/偏移/bits）。onyx 样本 PON 形态已实测登记——`spmi@c42d000/pmk8550@0/pon_hlos@1300/pwrkey`（`qcom,pmk8350-pwrkey`、`linux,code=116`）、父节点 `qcom,pm8998-pon`，另有 `qcom,pmic-pon-log` nvmem `pon_log0/pon_log1` 与 LED 控制器 nvmem `lpg_chan_sdam/lut_sdam` 样本级在册，不得称完全未知；但 SDAM 实例清单/分配、reboot-reason cell 落点本地均未登记未采集，转达的 `@0x7100`/`@48 bits1-7` 数值不得套写定版，样本≠本机等同（U1 未证）。固件实际读取位置本地未知、权威写入者未定版前不写任何一路；探针回退不依赖 reboot reason（`panic=`+人工在场），「别双写」与本地纪律一致、不构成试写授权。

## 2. mode-* 写错探针 -17/sysfs 重复；lemans PSCRR 与 nvmem 冲突需 CONFIG 同步

- 【已验证（转达）】mode-* 写错 PON 探针 -17/sysfs 重复先例；lemans PSCI PSCRR 与 nvmem 冲突需 CONFIG 同步。
- 本地对照：与 SDAM 概览线「lemans PSCRR 未启用时 reboot-mode 永久 deferred 静默普通重启，配置须同步」、PON 概览线「写错通道不报错只普通重启、验收看下一次启动实际落点不看退出码」同属静默失效模式，本次补 mode-* 命名写错的探针失败形态（-17 即 EEXIST 类冲突）。本地 PSCRR/reboot-mode/mode-* 配置状态未登记未采集，不得预设 onyx 配置已同步；将来启用 reboot-mode 时 CONFIG 同步须入验收清单并以下一次启动落点验证。本地未实施任何 reboot reason 写入，探针回退不依赖本项。

## 3. PMIC GPIO6 音量键混合接法；egpio 为 TLMM 所有权、reserved-ranges 为当前手段

- 【已验证（转达）】PMIC GPIO6 音量键混合接法（ishtar/erhai 互换），egpio 为 TLMM 所有权、remote-owned 未合入、reserved-ranges 为当前手段。
- 本地对照：与 PON 概览线「按键混合接线逐键确认」、PMIC GPIO 概览线「egpio 是 TLMM 引脚所有权机制与 PMIC 无关、远程归属引脚早期留空」、pinctrl 深查「`qcom,remote-owned` 提案未合入、现行靠 `gpio-reserved-ranges`」同口径，本次补音量键走 PMIC GPIO6 的零售先例与两机互换形态。onyx 本地 pwrkey 在 PON 下、resin 节点并存已登记，但音量键等其余按键接线本地未逐键登记，PMIC GPIO6 数值不得套写 onyx；`pinctrl-spmi-gpio/mpp` 与 tuna TLMM 并存样本级已知，SID/APID/EL1 未采集、写错中断静默失效口径不变。远程归属清单未采集、留空策略未定版未实施，reserved-ranges 不得写进草案当已定版；L0 按键 IN 走 vendor 闭包、运行时绑定未验。

## 4. SDAM cell 跨 OS 共享状态；只读诊断先行

- 【已验证（转达）】SDAM cell 跨 OS 共享（reboot/RTC offset/charge limit），只读诊断先行。
- 本地对照：与 SDAM 概览线「跨重启跨 OS 共享状态不能当 NixOS 私有 scratch；先只读诊断，写路径待协议确认」同口径；reboot、RTC offset、charge-limit 三例本地所有权均未定版（reboot 权威写入者未定、RTC offset 策略未定、快充 L0/L1 OUT 且充电阈值写面未定版），「同名混淆」须逐实例确认用途、不得按名字推断。本地未实施任何 SDAM 写入、不构成试写授权，写路径须协议确认+单独定版后才开。

## 5. 查不到项

- 【查不到（转达）】tuna PON/SDAM cell 细节、onyx reboot reason 实际落点。
- 本地对照：本地同样未登记未采集——PON 样本形态与 pon-log/LPG nvmem 名称面在册，但 SDAM cell 细节与 reboot reason 实际落点未知；tuna 为 onyx base DT 的更正口径见 RPMh/cpuidle/SMEM 三深查落盘，与本地 tuna 命名同向、登记不改，onyx-v-oss 本地未核未采用。查不到不等于不存在，实际落点只能以下一次启动实际进入模式验收、不得以命令退出码代替。

## 6. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| reboot reason 路径 | 现代路径 PMK8550 SDAM nvmem cell（`pmk8550_sdam_2 @0x7100 reboot-reason@48 bits1-7`）+ nvmem-reboot-mode；PON spare 旧路径别双写 | 转达已验证；本地 PON/pon-log 样本级已知、SDAM cell 落点未登记、数值不套写、权威写入者未定版 |
| mode-*/CONFIG | mode-* 写错 PON 探针 -17/sysfs 重复先例；lemans PSCRR 与 nvmem 冲突需 CONFIG 同步 | 转达已验证；本地配置状态未采集、未实施、验收看启动落点 |
| 音量键/egpio | PMIC GPIO6 音量键混合接法（ishtar/erhai 互换）；egpio TLMM 所有权、remote-owned 未合入、reserved-ranges 当前手段 | 转达已验证；本地按键未逐键登记、GPIO6 不套写、远程清单未采集、留空未定版 |
| SDAM 共享 | cell 跨 OS 共享（reboot/RTC offset/charge limit），只读诊断先行 | 转达已验证；本地三例所有权均未定版、未实施写入 |
| 查不到 | tuna PON/SDAM cell 细节、onyx reboot reason 实际落点 | 转达；本地同样未登记 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 reserved-memory/carveout 深查一线，与 LPG/LED、MPP/WLED/charger 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
