# 伊蕾娜补线结论落盘：Snapdragon mainline DMA（GPI/QUP）现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。DMA 主线化不进 L0 分级（L0 走 vendor 闭包，触控 L0 OUT），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）DMA 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西；研究包 599 条目版她已核对。

## 1. 驱动成熟，三条路径须分清

- GPI DMA 驱动在 mainline 多年，每代通常只加 compatible+节点。需分清三条路径：GPI DMA（I2C/SPI 高吞吐）、SE DMA/FIFO（GENI 内建兜底）、音频 DMA（LPASS 侧）（转达）。
- 本地对照：onyx 触控 NT38771 挂 QUPv3 SE4 SPI（`spi@a90000`，dtbo fragment target `qupv3_se4_spi`），且 SE4 为 GPI-only——写 FIFO 状态会与固件冲突、未上时钟的串行引擎被触碰会复位整机，GENI/GPI 时钟与 DMA 配置必须先于 SPI 访问就绪（`docs/hardware/PANEL_TOUCH_DEEPDIVE.md`、`DTBO_PANEL_TOUCH_2026-12-24.md`，样本/第三方记录级）。即本地至少一个 SE 无 FIFO 兜底可用，与转达「有 FIFO 兜底先跑通」须逐 SE 核对，不得默认全 SE 可兜底；L1 显示/触控 DT 供应商含 `spi_msm_geni`（`docs/kernel/L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md`），vendor 路线不受主线 DMA 状态影响。本地另登记 `qupv3_se11_i2c` fragment 注入（L0_RUNTIME_PREREQ），SE 编号/用途仅样本级。
- 音频 DMA 属 LPASS 侧，与本地 H-PD-2 BLOCKED、音频 L2 OUT 同口径，不因 DMA 驱动成熟而解封。

## 2. 真正变量：SE 固件所有权（TZ 决定）

- TZ 决定每个 SE 的协议/owner/模式，Linux 侧动态加载 SE 固件系列合并未确认，GSI 固件仍只能 TZ 加载。共存下默认按 TZ 预配置使用、避开 eSE 占用的 SE（转达）。
- 本地对照：与 `ELAINA_TEE_NPU_VIRT_2026-12-25.md`「保留原厂 QTEE、NixOS 只做 EL1 客户端」及 `ELAINA_FINGERPRINT_NFC_HAPTICS_2026-12-25.md` NFC 双栈判别未知（ST21NFC 与 `qcom,sn-nci` 节点不匹配）同向——eSE 占用哪个 SE 本地未判明，避让清单未采集，不得假设任一 SE 可自由改协议/owner。SE4 GPI-only 形态亦提示该 SE 已被固件预配置（样本级推断，非实测）。
- 通道映射写错症状是超时/串外设；UART GPI、QSPI、多 owner I2C 均投稿中未确认合并（转达）。本地无 UART/QSPI 需求登记，不立项。

## 3. SM8735 映射数据公开查不到

- SM8735 GPI/QUP 全部映射数据公开查不到（转达；查不到 ≠ 不存在）。本地样本级已知仅 SE4 SPI 触控、SE11 I2C 两点（见 §1），不得称 QUP 形态完全未知，也不得据两点外推全 SE 映射表或抄 SM8750 通道表。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| GPI DMA 驱动 | mainline 多年，每代加 compatible+节点 | 转达 |
| 三条路径 | GPI DMA / SE DMA-FIFO 兜底 / LPASS 音频 DMA 分清 | 转达；本地 SE4 GPI-only 无兜底须逐 SE 核 |
| SE 固件所有权 | TZ 定协议/owner/模式，GSI 固件只 TZ 加载，共存按预配置避 eSE | 转达；本地 eSE 占用 SE 未判明 |
| 投稿中未合并 | UART GPI、QSPI、多 owner I2C | 转达；本地不立项 |
| SM8735 映射 | GPI/QUP 映射数据公开查不到 | 转达；本地仅 SE4/SE11 样本点 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 remoteproc 线，QUP、interconnect/NoC 两线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 600 条目）。
