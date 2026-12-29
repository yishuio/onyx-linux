# 伊蕾娜补线结论落盘：DMA 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。DMA 主线化不进 L0 分级（L0 走 vendor 闭包，触控 L0 OUT/L1 预备），不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_DMA_2026-12-25.md` 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）DMA 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 680 条目版为基准核对；只核查、未提交任何东西。

## 1. GPI 驱动与 QUP SE 节点形态

- 【已验证（转达）】GPI 驱动 drivers/dma/qcom/gpi.c，compatible qcom,sm8x50-gpi-dma fallback sm6350，ee_offset 0x10000、dma-coherent；QUP SE 用 gpi_dma0/1 + seid，dma-names tx/rx，board 层 enable。
- 本地对照：与概览线「GPI DMA 驱动 mainline 多年、每代加 compatible+节点」一致，深查补 compatible/fallback/ee_offset 与 SE 节点写法。本地 onyx 触控 NT38771 挂 QUPv3 SE4 SPI（`spi@a90000`，样本/dtbo 级）且 SE4 为 GPI-only，vendor 闭包路线不受主线节点形态影响；本地 SE 的 gpi_dma/seid/dma-names 数值未采集，转达形态只登记、不套写 onyx 节点。

## 2. SE 所有权：TZ QUPAC 决定，DT 不能改

- 【已验证（转达）】SE 所有权由 TZ QUPAC access-control 决定（PeriphID/ProtocolID/NsOwner/bAllowFifo），Linux DT 不能改；Linux 侧动态加载 SE firmware 合入查不到，零售只能用 TZ 预配置。
- 本地对照：与概览线「TZ 定协议/owner/模式、共存按预配置避 eSE」一致，深查补 QUPAC 字段名。本地 eSE 占用哪个 SE 未判明、避让清单未采集，NFC 双栈判别未知（ST21NFC 与 `qcom,sn-nci` 节点不匹配）不变；不得假设任一 SE 可由 DT 改协议/owner，SE4 GPI-only 形态提示该 SE 已被固件预配置（样本级推断，非实测）。

## 3. FIFO 兜底与 GPI channel 分离

- 【已验证（转达）】FIFO 兜底：无 qcom,enable-gsi-dma/dmas 即 FIFO PIO；GPI channel 与 SE DMA 分开，lock/unlock TRE。
- 本地对照：概览线已修正——本地 SE4 为 GPI-only，写 FIFO 状态会与固件冲突、未上时钟的串行引擎被触碰会复位整机，GENI/GPI 时钟与 DMA 配置必须先于 SPI 访问就绪；即至少一个 SE 无 FIFO 兜底可用，转达「无 dmas 即 FIFO」须逐 SE 核对 bAllowFifo，不得默认全 SE 可兜底、不得据此删 SE4 的 DMA 描述。

## 4. QUPAC SE 表与 owner 查询查不到

- 【查不到（转达）】8550/8650/8750 QUPAC SE 表、CDSP owner SE、non-secure Linux SE owner 查询 API。
- 本地对照：与概览线「SM8735 GPI/QUP 映射数据公开查不到」一致。本地样本级已知仅 SE4 SPI 触控、SE11 I2C 两点，不得称 QUP 形态完全未知，也不得据两点外推全 SE 映射表；owner 查询 API 查不到意味着本地只能靠样本/DT 静态登记判别，不得设计运行时探测 SE 所有权的路径。

## 5. SM8735/tuna 数据与 onyx-v-oss 线索

- 【查不到（转达）】sm8735.dtsi/tuna.dtsi、qcom,sm8735/tuna compatible、8735 GPI IRQ/QUP wrapper/SE 表；onyx-v-oss kernel_devicetree 有 tuna/onyx/kera 目录，kera-qupv3 待 fetch 对照。
- 本地对照：与时钟/中断深查「tuna 对应关系与 dtsi 数据查不到」一致。onyx-v-oss 本地未核未采用，目录线索为转达信息、不构成 fetch/提取或实施授权；kera-qupv3 对照未做、不得据相邻机型 wrapper 推断 onyx SE 表。

## 6. 推断：骨架先行、SE 默认 FIFO、DMA 后开

- 【推断（转达）】onyx 先 DT wrapper/SE/GPI 骨架、SE 默认 FIFO、DMA 后开；SE8 SCRATCH_0 4-bit SE ID 需内核支持（2026-07 系列）。
- 本地对照：推断不采信为本地定版——SE 默认 FIFO 与本地 SE4 GPI-only 直接冲突，骨架写法须逐 SE 按预配置判别；SE8 SCRATCH_0 本地未登记、2026-07 系列未核，不进草案。L0 vendor 闭包与 L1 显示/触控 93 件闭包路线不变，DMA 主线化不立项、不阻塞真机三步。

## 7. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| GPI 驱动 | gpi.c，qcom,sm8x50-gpi-dma fallback sm6350，ee_offset 0x10000、dma-coherent；SE 用 gpi_dma0/1+seid、dma-names tx/rx | 转达已验证；本地 SE 数值未采集不套写 |
| SE 所有权 | TZ QUPAC 定 PeriphID/ProtocolID/NsOwner/bAllowFifo，DT 不能改；动态加载 SE firmware 合入查不到 | 转达已验证；本地 eSE 占用 SE 未判明 |
| FIFO 兜底 | 无 enable-gsi-dma/dmas 即 FIFO PIO；GPI channel 与 SE DMA 分开、lock/unlock TRE | 转达已验证；本地 SE4 GPI-only 无兜底须逐 SE 核 |
| SE 表/owner API | 三代 QUPAC SE 表、CDSP owner SE、owner 查询 API 查不到 | 转达查不到；本地仅 SE4/SE11 样本点 |
| SM8735 数据 | sm8735/tuna dtsi、compatible、GPI IRQ/wrapper/SE 表查不到；onyx-v-oss 有 tuna/onyx/kera 目录 | 转达查不到；本地未核未采用 |
| bring-up 推断 | 先骨架、SE 默认 FIFO、DMA 后开；SE8 SCRATCH_0 需内核支持 | 转达推断；与 SE4 GPI-only 冲突不采信 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 remoteproc 深查一线，与 interconnect 深查、QUP 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
