# 伊蕾娜补线结论落盘：触控现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。触控 L0 OUT、L1 预备（L0 未通过前不进 L1），本线不改分级、不阻塞真机三步。伊蕾娜以研究包 657 条目版为基准核对。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）触控线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 零售先例与驱动家族

- 【已验证（转达）】零售先例薄：SM8550 ishtar 2026-12 DTS 明确 panel/touch/audio 驱动未上游、列为后续，SM8750 Pad 3 panel/touch 同为后续；最具体的是 Y700 Gen4（SM8750）Novatek NT36536 SPI no-flash，panel-novatek 已上游、touch 补丁在审。
- 【已验证（转达）】驱动家族：Goodix Berlin GT9916（SM8550 MTP/QRD，SPI/I2C/I3C，10 指/stylus/手势）与 Novatek NT36xxx（2026-12 v5 transport core I2C/SPI，NT36536 no-flash 合入未确认）是现代两家；FocalTech/Synaptics/Himax/Ilitek 近代零售查不到，确认型号才有意义。
- 本地对照（口径修正）：onyx 触控 IC 本地已定 **Novatek NT38771，SPI + Xiaomi THP**（样本/dtbo 级：QUPv3 SE4 SPI `spi@a90000`、上限 19.2 MHz、irq GPIO78、互容矩阵 18×39 由 dtbo MP criteria 证实），不得称 IC/总线未知，也不得套 NT36536/GT9916 驱动或参数。主线 `novatek-nvt-ts` 仅 NT11205/NT36672A I2C 形态，无 NT38771、无 THP、无 `xiaomi_touch` 接口；转达的 NT36xxx SPI transport core 即使合入也只解决传输抽象，不解决 NT38771 THP 原始帧解码（坐标须用户态自写解码并按 onyx 几何标定）。旁置 `st_fts@49` 节点疑安全触摸/备选形态、是否启用未知，不得与 NT38771 混同。SE4 为 GPI-only（写 FIFO 与固件冲突、未上时钟触碰复位整机），GENI/GPI 时钟与 DMA 配置须先于 SPI 访问就绪。

## 2. no-flash 固件模式

- 【已验证（转达）】no-flash 模式：NT36536 上电 reset 后经 SPI 下载 4 分区 SRAM（253,952 字节），blob 不随内核、缺失沉默；linux-firmware 无触控固件，须自备原厂提取、不可再分发。Berlin 已刷/未刷则 bail，更新不在驱动。
- 本地对照：onyx 同为 flashless 形态（SRAM 下载、每次上电/resume 重载，样本+第三方记录级），但固件为双供两份 `novatek_nt38771_o10u_fw_tm.bin` / `..._csot.bin`（MP 同理）+ THP 配置 `o10u_nova_{tm,csot}_thp_config.ini`，NT36536 的 253,952 字节/4 分区数值不得套 NT38771。选份机制本地已静态解明（样本模块反汇编）：`lcd_id-gpio1`（GPIO27）=value1、`lcd_id-gpio2`（GPIO46）=value2，日志 (0,1)=TM、(1,0)=CSOT、其余 Unknown；**实际选名只看 value1**（0→tm fw/ini，非 0→csot fw/ini），Unknown 不停机仍按 value1 选、复刻须保留并告警，禁止试错/双份轮试。残余仅本机 GPIO27 电平一采即定（只读电平或 dmesg `this panel is` 行，GPIO46 反相校验）；采到前不得反推已闭合的 42 面板 ↔ tm/csot。ini 内容与语义未知（自写解码可忽略、跑原厂 HAL 则必须），固件本体供给/再分发口径与转达一致（原厂提取、不可再分发，R-070 面）。

## 3. 推断与查不到项

- 【推断（转达）】onyx 第一步确认 IC/总线/flash 而非选驱动，最大风险是固件配置所有权：no-flash 每上电下载、suspend 断电 resume 重上传；息屏手势与 suspend 恢复、AOD 分开，先恢复后双击。
- 【查不到（转达）】onyx IC/总线/flash/blob、Berlin-A GT9897 与 NT36536/FT5452 合入、SM8650 零售触控。
- 本地对照：IC/总线/flash 形态本地已定（见上），转达「先确认」对 onyx 已完成到样本级，剩余是 GPIO27 电平、THP 接口形态（`/dev/xiaomi-touch` vs `/proc/nvt_thp_*` 未知）、ini 语义与运行时帧流验证。固件每上电/resume 重载与本地登记一致；`nt38771_touch` depends `msm_drm`、panel notifier 在 DPMS off 时挂起触摸（第三方记录），熄屏手势与显示电源强耦合，本地采纳「先恢复后双击、手势与 suspend/AOD 分开」为 L1 验收口径（未实施，suspend 默认禁用不变）。vendor 路线闭包已备：显示/触控 93 件/14.5 MB，CRC/protected 双向 0，DT 供应商 dispcc_tuna+spi_msm_geni 待补闭包；运行时加载/绑定/帧流零验证。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 零售先例 | ishtar/Pad 3 panel/touch 均列后续；Y700 Gen4 NT36536 SPI no-flash 最具体、touch 补丁在审 | 转达已验证；本地 onyx 为 NT38771+THP，NT36536 参数不套 |
| 驱动家族 | Goodix Berlin GT9916 与 Novatek NT36xxx 现代两家，其余近代零售查不到 | 转达已验证；本地主线无 NT38771/THP，SPI transport 不解 THP 解码 |
| no-flash | 上电 SPI 下载 SRAM、blob 不随内核、linux-firmware 无触控固件须原厂提取 | 转达已验证；本地 flashless 双供 tm/csot，选名只看 GPIO27、Unknown 仍选并告警，电平一采即定、禁止试错 |
| 风险顺序 | 先确认 IC/总线/flash，固件所有权最大风险，先恢复后双击 | 转达推断；本地已定到样本级，残余电平/THP 接口/ini/帧流，93 件闭包已备、运行时零验证，L0 OUT/L1 预备不变 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 GNSS/定位一线，与相机 CAMSS、modem IPA 数据面维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
