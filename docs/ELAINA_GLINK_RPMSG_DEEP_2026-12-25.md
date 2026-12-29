# 伊蕾娜补线结论落盘：GLINK/RPMsg 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。GLINK 是子系统传输面，本结论不改分级、不改 UKI v4 绑定、不授权真机启停子系统。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）GLINK/RPMsg 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 713 条目版为基准核对；caveat：tuna 四 PAS 数值沿用其 QRTR 线原文、本线未独立复核不升级。只核查、未提交任何东西。

## 1. 结论先行：传输成熟，墙在固件与 suspend

- 【已验证（转达）】PAS 通道为 glink-edge + SMEM native/smem/ssr，不是 smd-edge；smd 是老平台形态。
- 【已验证（转达）】pmic_glink 是 ADSP 客户端、一条通道多路复用 aux/battmgr/UCSI/altmode，owner/opcode 分发；ADC 走 SPMI 不走 GLINK。
- 【已验证（转达）】intent 用 `qcom,intents` size/amount 表达；`glink-intents` 属性查不到；pmic 默认 5×1K、写 platform 无效为推断。
- 【查不到（转达）】8550–8750 retail modem GLINK 稳定实测，OP11 有 13.6 s 崩先例；pmic_glink 三代均有。
- 【已验证（转达）】suspend 下 NO_SUSPEND 不唤醒；Pad 3 插拔 5/5 reset、v3 修复 2026-12-11 未合入，wakeup RFC 未合入。
- 【推断（转达）】工作量在 DTS/固件 PD，风险序 modem > ADSP stop > suspend > intent。
- 本地对照：本地样本 `pmic_glink/mca,adsp_glink` okay、`qcom,ucsi`/`qcom,altmode` 在册（驱动可行性登记），与转达通道形态同向；但本地走 MCA 拓扑、battery_charger disabled，主线 battmgr 与 MCA 互斥、第一阶段只读不变（MPP/charger 深查线）。H-PD-2 BLOCKED、suspend 默认禁用、modem 默认关只读枚举六门不变。

## 2. glink/smd 机制

- 【已验证（转达）】native/smem/rpm/ssr/smd 多 transport，Kconfig SMD 依赖 SMEM，bgcom/spi/spss 非此链；RPM 2017 协议、2020 ssr、2024 intent。【源码依据】descriptor 478、FIFO 479/480，remote-pid 是索引非 memory。
- 【已验证（转达）】remoteproc interrupts 为 PDC+smp2p0-3、memory 为 smem-states；glink-edge 无 compatible、靠节点名，interrupts/mboxes IPCC、label、pid，子节点 channels/intents；8650 内存数、8750 CDSP/MPSS 2025 形态，SMP2P 父门铃为 IPCC。
- 【源码依据（转达）】通道名 32 字节、OPEN 5 s、announce intent 默认 1K×5；无 intent 时 RX_REQ 超时/ECANCELLED/EAGAIN/INTENTLESS 成功多态；SSR cleanup 与 sysmon 并行停启、DOWN+UP 状态机。
- 【查不到（转达）】8650/8750 label/pid/IPCC 全表（仅 ADSP 有），retail MPSS/CDSP 实测、wakeup 合入。
- 本地对照：本地 vendor qrtr/qrtr-smd/qmi_helpers 件齐但 CONFIG_QRTR 未设（QRTR 深查线本地对照），GLINK 本地 config/通道清单未逐项登记；pid/label/IPCC 数值本地未转录，不套写三代数值。SMEM 2 MiB no-map 本地样本在册，EL1 可见性未验不变。

## 3. pmic_glink 与 intent 摩擦

- 【已验证（转达）】pmic-glink.yaml SoC+fallback、orientation、nvmem、connector、dwc3/DP 6.3 形态；thermal/battmgr/quirk 评审未合入。battmgr 固件代际未知、通知 vendor17/24，ucsi mux/otg 在 caihong 失败，altmode mux/HPD，GIO/RTC/ULOG 同通道。
- 【已验证（转达）】intent 预分配 best-fit、REUSE 动态；pmic 固件不支持动态、宣告前拒（2024-10），ECANCELED/EAGAIN 重试 5 s，pd 入核 -125。三代摩擦：8550 salami quirk、8650 caihong 5V0.5 UCSI 失败、8750 Pad 3 suspend，摩擦在固件为推断。
- 【已验证（转达）】charger_pd 在 ADSP UP 时初始化、不起则全无；SOCCP 是新代形态、三代仍 ADSP；warm HELLO 在 X1E 有先例、三代风险为推断。
- 本地对照：本地 UDC 是否依赖 ADSP charger_pd PDR 仍未知（D-USB-1，USB gadget 审计），转达「不起全无」不平移成 onyx 定论、也不得称 onyx 无依赖；强制 peripheral 节点路径本地未知不照抄 yupei。intent 数值本地未采集，pmic 默认值不写进草案定版。快充 L0/L1 OUT、battery-guard 未武装不变。

## 4. onyx 迁移与门序

- 【已验证（转达）】TUNA base、tuna7、kera 独立 Makefile。【源码依据·上原文】四 PAS ADSP2/CDSP5/modem1/wpss13，intents 800/2000/4400、modem 4000，pmic channel charger、overlay 零覆写；通道全集/CDSP/WPSS intents/SMD 形态查不到，禁填。
- 【推断（转达）】迁移只搬 edge 结构、通道、PD、intents 表达：SoC dtsi + 板 connector，不抄 kera/vendor/近邻 compatible 与 intents，新 compatible 须论证。【源码依据】glink-edge IPCC/pid/channels/intents、PD 服务子节点、pmic 顶层通道、PDR 驱动、QRTR IPCRTR；intents 远端不全表为推断。
- 【推断（转达）】门序：0 原文冻结、1 静态、2 ADSP HELLO、3 intent EAGAIN、4 charger UP 扩、5 SSR/suspend/warm。双 OS 单 owner、FIFO/cid 复位边界、QRTR/PDR 不继承，charger 定 owner。非目标：fallback/接管/DS/GPR。
- 本地对照：四 PAS pid/intents 本地未转录复核（QRTR 线 caveat 延续），数值只作转达登记；onyx-v-oss 本地未核未采用。双 OS 单 owner 与本地 SDAM/hwspinlock 所有权未定版同类问题，未定版前不默认接管。门 0–5 未立项未实施，ADSP 启停须单独授权不变。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| transport | PAS glink-edge+SMEM，非 smd-edge | 转达已验证；本地通道清单未登记 |
| pmic_glink | ADSP 客户端单通道多路，ADC 走 SPMI | 转达已验证；本地样本同向、MCA 互斥只读 |
| intent | qcom,intents size/amount，pmic 默认 5×1K | 转达已验证+推断；本地未采集不写定版 |
| suspend | NO_SUSPEND 不唤醒，修复未合入 | 转达已验证；本地 suspend 默认禁用 |
| onyx/门序 | 四 PAS 数值沿用 QRTR 原文，门 0–5 推断 | 转达源码依据+推断；本地未转录、未立项 |

明确查不到（转达）：retail MPSS 实测、8750 CDSP、edge 全表、wakeup/v3/GIO/SOCCP 合入、glink-intents 属性、ADC owner、tuna 通道全集。

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜 simpledrm/framebuffer、ACPI/DT 双轨、IOMMU fault 三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
