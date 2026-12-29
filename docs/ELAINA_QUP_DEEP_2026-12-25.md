# 伊蕾娜补线结论落盘：QUP I2C/SPI/UART 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。QUP 主线化不进 L0 分级（L0 走 vendor 闭包，触控 L0 OUT/L1 预备），不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_INTERCONNECT_QUP_2026-12-25.md` §2 与 DMA 深查的 QUP 深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）QUP I2C/SPI/UART 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 682 条目版为基准核对；只核查、未提交任何东西。

## 1. QUPv3 wrapper 与 GENI SE 驱动形态

- 【源码依据（转达）】QUPv3 wrapper `qcom,geni-se-qup`，每 wrapper 8 SE，驱动 `qcom-geni-se` + `i2c-qcom-geni`/`spi-geni-qcom`/`qcom_geni_serial`；SE firmware 决定协议，I2C Master Hub 例外。
- 本地对照：与概览线「GENI SE + I2C/SPI/UART 长期 mainline、框架非阻塞」一致，深查补 wrapper/SE 数与驱动名。本地 vendor 路线为 `spi_msm_geni`（L1 显示/触控 DT 供应商待补闭包），与主线 `spi-geni-qcom` 不是同一驱动、不得混同或据主线形态改 vendor 闭包；本地 wrapper 数/SE 总数未采集，不得据「每 wrapper 8 SE」推断 onyx SE 总数。

## 2. SE 所有权由 TZ QUPAC policy 决定

- 【已验证（转达）】SE 所有权由 TZ QUPAC policy 决定，DT status/compatible/pinctrl 不能改归属；non-AP SE 访问 external abort/TZ panic。
- 本地对照：与 DMA 深查 QUPAC 字段（PeriphID/ProtocolID/NsOwner/bAllowFifo）同向。本地样本级已知仅 SE4 SPI 触控（NT38771，GPI-only）与 SE11 I2C 两点，eSE 占用哪个 SE 未判明、避让清单未采集；不得设计运行时探测 SE 所有权的路径，不得假设任一 SE 可由 DT 改协议/owner，触碰 non-AP SE 的后果等级只登记、不做真机试探。

## 3. FIFO/DMA 分界、ICC 投票与 UART/偏置细节

- 【源码依据（转达）】FIFO PIO 与 GPI/GSI DMA 分开，I2C 32B 阈值切 DMA；ICC 投票 qup-core/config/memory，UART console deep idle RX 坑，TLMM I2C13 bias-pull-up 2200。
- 本地对照：本地 SE4 为 GPI-only、写 FIFO 与固件冲突（DMA 深查已登记），转达 FIFO/DMA 分界与 32B 阈值须逐 SE 核 bAllowFifo、不得默认全 SE 可 FIFO 兜底。ICC 投票名与本地 interconnect 深查同族，但 onyx consumer 数值未采集。本地无 debug UART/earlycon 登记，探针判读不依赖串口（gadget+SSH 强标记、console 中标记），UART deep idle RX 坑只登记；I2C13 偏置数值与 pinctrl 深查 i2c_pull bit13 同向、本地未采集不套写。

## 4. 重要更正（转达）：onyx SoC 代号 kera 而非 tuna——本地口径优先

- 【源码依据/重要更正（转达）】onyx SoC 代号是 kera 不是 tuna：`kera-qupv3.dtsi` + `build.config.msm.kera.le`，tuna 与 SM8735 对应查不到；kera 2 wrapper 16 SE（SE0-7/SE8-15）、2 GPI DMA，Debug UART SE13 `0x894000`、HS UART SE5 `0xa94000`，compatible `qcom,i2c-geni` 需 probe 确认。
- 本地对照（本地口径优先，不采信为定版）：本地样本级登记的 vendor 供应商命名为 tuna 系（`gcc_tuna`/`dispcc_tuna`/`gpucc-tuna`/`tcsrcc-tuna`、`qnoc-tuna`、`pinctrl-msm/tuna`），且 `gpucc-tuna` 另有 kera/sun 同族变体须精确取件——即本地证据里 tuna 与 kera 并存、关系未判别。转达「代号是 kera 不是 tuna」与本地 tuna 命名登记冲突，在本地独立核实 onyx-v-oss 原文前**不改本地 tuna 登记、不把 kera 认定为 SM8735 代号定版**，kera/tuna/SM8735 三者对应关系维持未判别。kera 的 2 wrapper/16 SE、UART SE13/SE5 地址均为转达下游数值，本地未采集、不得套写 onyx SE 表或据此启用 debug UART；`qcom,i2c-geni` probe 确认未做。onyx-v-oss 本地未核未采用，目录/文件线索不构成 fetch/提取或实施授权。

## 5. onyx SE 表与归属查不到

- 【查不到（转达）】onyx SE 表 overlay、Debug UART GPIO、QUPAC 表、ABL/Gunyah 下 SE 归属。
- 本地对照：与概览/DMA 深查「SM8735 QUP/SE 映射公开查不到」一致。本地仅 SE4/SE11 两样本点，不得称 QUP 形态完全未知，也不得据两点或 kera 下游表外推全 SE 映射；ABL/Gunyah 下 SE 归属未证，EL1 为推断非实测、探针未假设 EL2，QUP 主线化不立项、不阻塞真机三步。

## 6. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| wrapper/驱动 | `qcom,geni-se-qup` 每 wrapper 8 SE；geni-se + i2c/spi/serial 驱动，SE firmware 定协议 | 转达源码依据；本地 vendor `spi_msm_geni` 不同驱动、wrapper 数未采集 |
| SE 所有权 | TZ QUPAC policy 定归属，DT 不能改；non-AP 访问 abort/TZ panic | 转达已验证；本地仅 SE4/SE11 样本点、eSE 占用未判明 |
| FIFO/DMA/ICC | FIFO 与 GPI/GSI 分开、I2C 32B 切 DMA；ICC qup-core/config/memory | 转达源码依据；本地 SE4 GPI-only 须逐 SE 核、数值未采集 |
| kera 更正 | 转达称代号 kera 非 tuna，kera 2 wrapper/16 SE、UART SE13/SE5 | 转达更正未本地复核；本地 tuna 命名登记优先、关系未判别不改名 |
| onyx 数据 | SE 表 overlay/Debug UART GPIO/QUPAC 表/ABL·Gunyah 归属查不到 | 转达查不到；本地未核未采用、非实施授权 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 RPMh RSC/cmd-db 深查一线，与 remoteproc 深查、SCM 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
