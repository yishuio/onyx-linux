# 伊蕾娜补线结论落盘：earlycon/debug UART 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。串口是调试观测面，本结论不改分级、不改 UKI v4 绑定、不授权拆机/引出试探。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）earlycon/debug UART 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 713 条目版为基准核对；只核查、未提交任何东西。

## 1. 结论先行：DT 就绪，引出未决

- 【已验证·onyx（转达）】SE7 `qupv3_se7_2uart`、`geni-debug-uart`、基址 a9c000/4000、SPI579、GCC WRAP1_S7、GPIO30/31，serial0/stdout 115200，tuna 形态 okay、onyx overlay 零覆盖；SE14 898000 为 disabled。
- 【已验证（转达）】`qcom_geni_serial` console 与 tty 同驱动、无硬件别名，须 CONSOLE=y + EARLYCON。
- 【已验证（转达）】`earlycon=qcom_geni` 轮询、不初始化前级，setup 显式、无 options 时裸靠 stdout-path。
- 【源码依据（转达）】SPCR 无 GENI 条目，ACPI-only 路径须显式参数，DT 是正道。
- 【查不到（转达）】GPIO30/31 是否引出及电平（最大未知）、QUPAC 表、ABL 改写、Gunyah 分配、Mu SerialDxe 形态。
- 【推断（转达）】复刻 SE7 裸 earlycon 为主、显式参数作对照，引出确认后才观测；并行 GOP/USB/ramoops，SE14 不动。
- 本地对照：本地 SE7/SE14/GPIO30/31 均未登记，本地仅 SE4 SPI 触控（GPI-only）/SE11 I2C 两样本点，数值不套写定版；onyx-v-oss 本地未核未采用。UKI v4 cmdline 为 `console=tty0`、无 earlycon/ttyMSM0，绑定不变；探针强标记仍 gadget 枚举+SSH、屏幕 console 为中标记，串口不进判据。引出未决前不拆机、不猜电平。

## 2. 驱动：compatible 改名与时钟坑

- 【已验证（转达）】debug-uart/geni-uart 有 SoC 前缀形态，新平台手机无前缀、上游专属 fallback，改名须论证；clock 名用 se、勿写 se-clk。【源码依据】GENI M_CMD、FIFO 700/780、过采样 32，协议/固件未配不保证可用。
- 【已验证（转达）】8550 uart7、8650 uart15、8750 Warsaw uart7，编号不套；wrapper/SE 时钟波特表、interconnect 两路，低波特 keepalive 2026 修复「能发不能收」；console 2024、runtime/suspend 系列 2026，`no_console_suspend` 相关。
- 本地对照：本地 vendor `spi_msm_geni` 与主线 geni 串口驱动不同实现不得混同（QUP 深查线）；候选 config 的 GENI serial/earlycon 状态本地未逐项登记，不得据转达称本地已具备。suspend 本地 L2/G6 默认禁用，串口 suspend 语义只登记不实施。

## 3. earlycon 与 UEFI 交接

- 【已验证（转达）】配方为 GENI CONSOLE + ttyMSM0 + 裸 earlycon，DB845c a84000 options/stdout 先例；显式参数有 bengal 先例，写错 SError。【源码依据】SPCR 无 GENI、DT 正道，Mu 生成形态查不到。
- 【推断（转达）】UEFI 有输出 ≠ 交接后可用，SerialDxe 在 BootServices 退出后停；四条件须同 SE、固件 115200、时钟 sweep、clk/pd_ignore 与 QUPAC/引脚对齐，ABL/DT 须一致。Gunyah RM 分配查不到、未授权 fault 试探。替代通道 GOP（有 PLL 关先例）、USB ttyGS0、ramoops，console 组合 tty0+GS0。
- 本地对照：本地 `U_SERIAL_CONSOLE` 未设、`console=ttyGS0` gadget serial console 不可用（R15 复核），转达 ttyGS0 替代在本地候选上不成立，降级链不得依赖；ACM getty 不受影响。本地 GOP 类型未知、显示不作探针判据不变；ramoops/pstore 双 guard 已定版，是现行取证面。earlycon 加入 cmdline 属改绑定，须新哈希+授权，未实施。

## 4. QUPAC 所有权

- 【已验证（转达）】QUP 协议/owner/FIFO/bLoad 由 TZ 预配置，debug UART_2W、FIFO、HLOS=FALSE 属前级配置；预留不得改派，TZ/image 加载，Linux 侧加载救不了 earlycon。
- 【推断（转达）】DT 节点不断定所有权，须 UART+HLOS+FIFO 三者齐；SE7 无孪生、专用 stdout 有利，但 QUPAC 表查不到。
- 本地对照：与本地 SE4 GPI-only 实证同向——SE 所有权由 TZ QUPAC 决定、DT 不能改（DMA/QUP 深查线），写错可整机复位；SE7 owner 本地未采集，不得因 stdout 指向就默认 HLOS 可用。eSE 占用 SE 本地未判明不变。

## 5. onyx 原文与门序

- 【已验证（转达）】TUNA base、kera 不用，tuna7 一致零覆盖；wrapper ac0000、interconnect 三路、无 dmas、pinctrl default/sleep、IRQ579（禁修正为 364 的说法），bootargs 无 console 新增、验收看原文。
- 【已验证（转达）】SE14 `msm-geni-hs` 898000、SPI461、GPIO43 四线 40–43、FD hsuart disabled，BT 形态为推断，不启用、不与 SE7 互换。SE7 TX30 l2/RX31 l3、drive2、bias sleep pulldown、无流控，与 NFC/触控/LED/红外/mi_t1 零重叠；板占用与引出查不到。
- 【推断（转达）】SoC SE7 板级 okay、pinctrl TLMM function 查不到，serial/stdout built-in，A 裸/B 显式对照，SE14 disabled 回退。门 G1 静态、G2 构建、G3 引出电平禁猜、G4 A/B、G5 RX、G6 无回归、G7 suspend。非目标：SE14 启用、拆机、ABL 借数值。风险序：引出 > ABL > QUPAC/Gunyah > GCC > 改名 > IRQ > SE14。
- 本地对照：本地 dtbo SE14 fragment 形态样本级在册（BT vreg 线），与转达 disabled 同向但装配未逐项核；GPIO27 触控选名等本地引脚个例不构成 SE7 引出依据。G1–G7 未立项未实施，探针回退不依赖串口。

## 6. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| SE7 节点 | geni-debug-uart、serial0/stdout 115200、overlay 零覆盖 | 转达已验证·onyx；本地未登记、数值不套写 |
| earlycon | qcom_geni 轮询、裸靠 stdout、SPCR 无 GENI | 转达已验证/源码依据；本地 cmdline 无 earlycon、绑定不变 |
| 交接 | UEFI 输出≠交接可用，四条件对齐 | 转达推断；本地 GOP 未知、ttyGS0 不可用 |
| QUPAC | owner/FIFO 前级预配置，DT 不断定 | 转达已验证+推断；本地 SE4 同向、SE7 未采集 |
| 引出/门序 | GPIO30/31 引出最大未知，G1–G7 | 转达查不到+推断；本地未立项、不拆机不猜电平 |

明确查不到（转达）：引出电平、QUPAC 表、ABL 改写、Gunyah 分配、Mu SerialDxe、TLMM function、8750 MTP 形态、零售 console 实测。

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜 simpledrm/framebuffer、ACPI/DT 双轨、IOMMU fault 三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
