# 伊蕾娜补线结论落盘：Snapdragon mainline RPMh RSC/cmd-db 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。RPMh 主线化不进 L0 分级（L0 走 vendor 闭包），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）RPMh RSC/cmd-db 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 第一层地基：框架成熟，只需 DTS 描述

- rpmhpd/regulator/clk-rpmh/interconnect BCM 全经 RPMh 投票；框架成熟无需新驱动，只需 DTS 描述（转达）。与 `ELAINA_CLOCK_2026-12-25.md`、`ELAINA_POWERDOMAIN_IRQ_2026-12-25.md`、`ELAINA_INTERCONNECT_QUP_2026-12-25.md` 同口径：上层框架齐备，阻塞在 SM8735 每代数据。
- 本地对照：vendor 供应商 `clk-rpmh`、`rpmh-regulator`、`icc-rpmh`/`qnoc-tuna` 已登记（`docs/kernel/L0_RUNTIME_PREREQ_2026-12-25.md`，样本级），形态已知、缺 mainline 数据表，不得称完全未知或有现成主线数据；RPMh 资源 ID 本地仍未采集（电源域文档已记），与转达「资源名来自固件 cmd-db、bring-up 先 dump 核对」一致。

## 2. 风险在数据：cmd-db 保留与 TCS 配置

- cmd-db 区域须与 AOP 填充位置一致且 UEFI 路径保留不覆盖；TCS 配置写错不 probe 失败而是 sleep/wake 投票失效；资源名来自固件 cmd-db 本身，bring-up 先 dump 核对（转达）。
- 本地对照：UEFI 路径下 cmd-db 区域是否被 FD/UKI 内存图覆盖本地未核（运行时 FDT 与 FD 内存布局未验），不得假设已保留；探针判读不依赖 RPMh 投票，FD/UKI 静态验收不得当 cmd-db 已通。TCS/sleep-wake 与本地 suspend L2/G6 默认禁用口径一致，L0 不依赖 sleep 投票。

## 3. 坑：readback 与映射属性

- RPMh 读请求非全平台支持，XOB 类读永不完成占住 ACTIVE TCS 致挂死，默认不依赖 readback；cmd-db 映射属性 XPU 违例；VRM in-flight 乱序（转达）。
- 本地对照：本地无 RPMh readback 设计登记，不得默认引入依赖 readback 的投票核对；XPU 违例先查内存描述与 `ELAINA_REMOTEPROC_SCM_2026-12-25.md` §2 同口径。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 框架 | rpmhpd/regulator/clk-rpmh/BCM 全经 RPMh 投票，框架成熟只需 DTS | 转达；本地供应商样本级已知 |
| cmd-db 保留 | 区域须与 AOP 填充一致、UEFI 路径保留不覆盖，资源名 bring-up 先 dump | 转达；本地 UEFI 覆盖未核 |
| TCS 配置 | 写错不 probe 失败、sleep/wake 投票失效 | 转达；本地 suspend 默认禁用 |
| readback | 读请求非全平台支持、XOB 读可挂死，默认不依赖 | 转达；本地无此设计 |
| 映射/乱序 | cmd-db 映射属性 XPU 违例、VRM in-flight 乱序 | 转达 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 cpuidle/CPU 低功耗线，SMEM/IPCC/SMP2P、AOSS/QMP 两线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 605 条目）。
