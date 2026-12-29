# 伊蕾娜补线结论落盘：Snapdragon mainline interconnect/NoC 与 QUP 串行总线现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。interconnect/QUP 主线化不进 L0 分级（L0 走 vendor 闭包），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）interconnect/NoC 与 QUP 两线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西；研究包 600 条目版已分享待她核对。

## 1. interconnect/NoC：框架成熟，拓扑表不可抄

- 框架成熟（icc-rpmh + bcm-voter），每代一张拓扑表（SM8750 量级 14 NoCs/120 nodes）；SM8735 拓扑/节点/BCM 地址全查不到，抄错投错 BCM 不报错（转达；查不到 ≠ 不存在）。
- 本地对照：vendor 供应商已登记 `icc-rpmh`/`qnoc-tuna`（`docs/kernel/L0_RUNTIME_PREREQ_2026-12-25.md`，样本级），形态已知、缺 mainline 拓扑表，不得称完全未知或有现成主线数据；SM8750 节点数/BCM 地址不得写入 onyx DT 设计。与 `ELAINA_PCIE_SMMU_2026-12-25.md`「SMMU/LLCC/interconnect 随第一批 SoC DTS 做、带宽缩放可后置」同口径。
- 坑（转达）：sync_state 前满投票后零投票，消费者没接全就开会投零；PCIe/Adreno SMMU TCU/camnoc 零投票实证需 1 KBps 保活；显示分段建模误用；CPU 路径与 OPP 带宽表同批。本地 PCIe disabled（WiFi 走 icnss2 集成路径），PCIe 保活项不阻塞 L1；Adreno SMMU/camnoc 保活与 CPU 带宽表均未采集、未立项，数值不得套 SM8750。

## 2. QUP 串行总线：框架非阻塞，SE 所有权是阻塞

- GENI SE 框架与 I2C/SPI/UART 驱动长期 mainline，不是首要阻塞；阻塞在 SE 所有权——TZ 加载固件并配置分配，Linux 侧加载只面向开发套件、非零售方案（转达）。与 `ELAINA_DMA_2026-12-25.md`「TZ 定协议/owner/模式、GSI 固件只 TZ 加载」同口径。
- onyx 只能用 TZ 已分配给 AP 且协议一致的 SE；shared SE 只能 GPI；debug UART 物理可达未确认，earlycon 依赖前级固件已初始化（转达）。
- 本地对照：样本级已知仅触控 NT38771 挂 QUPv3 SE4 SPI（GPI-only、无 FIFO 兜底）与 `qupv3_se11_i2c` fragment 注入两点（`ELAINA_DMA_2026-12-25.md` §1），恰与「shared SE 只能 GPI、按 TZ 预配置使用」形态同向（样本级推断，非实测）；eSE 占用哪个 SE 未判明（NFC 双栈未知），避让清单未采集。本地无 debug UART/earlycon 登记，探针判读本就不依赖串口（gadget+SSH 强标记、console 中标记），不因 earlycon 未确认改判读。SM8735 QUP/SE 全部映射公开查不到（转达），不得据两样本点外推映射表或抄 SM8750。

## 3. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| interconnect 框架 | icc-rpmh + bcm-voter 成熟，每代一张拓扑表 | 转达；本地 qnoc-tuna 样本级已知 |
| SM8735 拓扑 | 拓扑/节点/BCM 地址全查不到，投错 BCM 不报错 | 转达；数值不得套 SM8750 |
| interconnect 坑 | sync_state 零投票、TCU/camnoc 需 1 KBps 保活、CPU 带宽表同批 | 转达；本地未采集未立项 |
| QUP 框架 | GENI SE + I2C/SPI/UART 长期 mainline，非首要阻塞 | 转达 |
| SE 所有权 | TZ 加载配置，Linux 侧加载非零售方案，只用已分配给 AP 的 SE | 转达；本地 SE4/SE11 样本点同向 |
| debug UART | 物理可达未确认，earlycon 依赖前级固件 | 转达；本地探针判读不依赖串口 |
| SM8735 映射 | QUP/SE 全部映射公开查不到 | 转达；不得外推/照抄 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 SCM/secure monitor、RPMh RSC/cmd-db 两线，remoteproc 线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 601 条目）。
