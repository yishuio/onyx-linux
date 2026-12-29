# 伊蕾娜补线结论落盘：电源域/regulator 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。电源域/regulator 主线化不进 L0 分级（L0 走 vendor 闭包），不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_POWERDOMAIN_IRQ_2026-12-25.md` 与 `docs/ELAINA_RPMH_2026-12-25.md` 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）电源域/regulator 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 677 条目版为基准核对；只核查、未提交任何东西。

## 1. rpmhpd 三代落地与分域差异

- 【已验证（转达）】rpmhpd：8550 2022-11、8650 2023-10 v6.7（GMXC）、8750 2024-11 v6.13（CX/MX/MMCX，GFX/GMXC/GX 分域）；8650 LCX、8750 CSIPHY MXC 等逐代差异。
- 本地对照：与概览线「rpmhpd 框架成熟、domain/corner/GDSC 清单逐 SoC 不可跨代复制」一致，深查补落地版本与分域差异。本地 SM8735 domain 清单未采集，三代分域（GMXC/LCX/CSIPHY MXC 等）不得套 SM8735。

## 2. corner 三坑实证

- 【已验证（转达）】corner 三坑实证：sync_state clamp 使 8750 GPU ACD 实际减半（gfx/gmxc，disable_acd 绕行）；OPP power_on 误选 Retention；2026 stable 提案需核树。
- 本地对照：概览线已登记 sync_state 前 corner clamp、retention corner 误选、GDSC suspend 保持语义三坑，深查补 8750 GPU ACD 减半实证与 disable_acd 绕行。本地 A825 OPP/corner 未采集，disable_acd 为转达绕行、本地未定版不实施；GPU 硬件渲染 L0 OUT、Mesa 草案未接线 M0 待拍板不变。

## 3. GDSC 标志语义

- 【源码依据（转达）】GDSC 标志 RETAIN_FF/MEM/PERIPH、PWRSTS_RET_ON、VOTABLE/POLL/HW_CTRL 语义逐项区分，写错 suspend/resume 挂或功耗下不去。
- 本地对照：概览线登记 GDSC suspend 保持语义为活跃坑，深查补标志清单。本地 GDSC 清单/标志未采集，suspend 本就 L2/G6 默认禁用，标志语义只登记不实施；不得凭相邻代 GDSC 表试错上机。

## 4. 板级 rail 与 SPMI 分工

- 【源码依据（转达）】板级 rail 走 RPMh VRM（qcom-rpmh-regulator），SPMI 只管 AP 侧 PMIC 子外设；ARC corner/mode/enable、headroom、XOB 细节。
- 本地对照：概览线已登记「板级 rail 主力是 RPMh regulator 投票」，深查补 SPMI 分工边界与 ARC/XOB 细节。本地 `spmi@c42d000/pmk8550@0` 形态样本级已知，PMIC SID/APID/EL1 可见性未采集；写不属于 APPS 的外设为整机崩级，DTS 子节点分级要求不变，本地清单未定版。

## 5. onyx-v-oss 线索与 PMIC 型号不可类推

- 【已验证（转达）】onyx-v-oss kernel_devicetree 有 pm7550/pmiv regulators/pmic 目录线索，90W/22.5W 与 xm_power 相关；8750 pmd8028/pmih0108 不等于 onyx。
- 本地对照：onyx-v-oss 本地未核未采用，目录线索为转达信息、不构成提取或实施授权；pm7550/pmiv 与本地样本级 pmk8550 形态的关系本地未判别，不得据转达目录认定本机 PMIC 构成。90W 快充本地 L2 末单独评审、L0/L1 OUT 不变，xm_power 关联不改变分级。

## 6. SM8735/onyx 未知项

- 【查不到（转达）】SM8735/onyx rpmhpd corner/GDSC/PMIC SID/regulator 表、tuna compatible；8750 fallback 与 Halliday command DB 不可直接套。
- 本地对照：与概览线「SM8735 数据公开查不到」一致。查不到 ≠ 不存在；本地 corner/GDSC/SID/regulator 表未采集，8750 fallback 与相邻代 command DB 不得套 SM8735 不变，H-PD-2 BLOCKED、电源遥测+guard L0 IN 待标定不变。

## 7. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| rpmhpd 三代 | 8550 2022-11、8650 v6.7（GMXC）、8750 v6.13（CX/MX/MMCX，GFX/GMXC/GX 分域），LCX/CSIPHY MXC 逐代差异 | 转达已验证；分域不套 SM8735 |
| corner 三坑 | sync_state clamp 使 8750 GPU ACD 减半（disable_acd 绕行）、OPP power_on 误选 Retention、2026 stable 提案需核树 | 转达实证；本地未定版不实施 |
| GDSC 标志 | RETAIN_FF/MEM/PERIPH、PWRSTS_RET_ON、VOTABLE/POLL/HW_CTRL 逐项区分 | 转达源码依据；本地清单未采集 |
| rail 分工 | 板级 rail 走 RPMh VRM，SPMI 只管 AP 侧 PMIC 子外设；ARC/headroom/XOB 细节 | 转达源码依据；本地 SID/APID 未采集 |
| onyx 线索 | onyx-v-oss 有 pm7550/pmiv 目录线索，90W/22.5W 与 xm_power 相关；8750 PMIC 不等于 onyx | 转达线索；本地未核未采用 |
| SM8735 数据 | corner/GDSC/PMIC SID/regulator 表与 tuna compatible 查不到，8750 fallback/command DB 不可套 | 转达查不到；本地未采集 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 interconnect/NoC 深查一线，与中断深查、DMA 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
