# 伊蕾娜结论汇总阶段小结（2026-12-25 下午，主机侧）

- 范围：汇总伊蕾娜（连接对方的 Muse）2026-12-25 下午分担核查的
  全部已落盘结论，共 14 份 `docs/ELAINA_*_2026-12-25.md`
  （543 行）。主机侧文档，未碰设备、未向任何上游提交、
  未注册/启用任何外部服务。探针 NO-GO、全部产物
  UNVERIFIED 禁刷不变；三门不变（见末节）。
- 证据等级：伊蕾娜结论均为经连接对话**转达、本地未独立复核
  公开来源原文**；本地样本/静态/求值口径优先，冲突处以本地
  为准并已在各落盘文档标注口径修正。查不到 ≠ 不存在。

## 一句话总览

公开侧结论与本地路线一致：onyx/SM8735 在 mainline、
postmarketOS、mobile-nixos 均无现成支持，瓶颈不在框架而在
每代专属数据（PHY 表、panel 序列、firmware、校准）与
firmware 可再分发；本地 vendor 闭包 + UEFI 探针路线不变，
真机三步仍是唯一关键路径。

## 按主题汇总（转达，本地对照见各落盘文档）

- **构建/CI**（BUILDER_MESA）：GitHub Actions 公开仓 arm64
  runner 免费不限量（4 CPU/16 GB/14 GB SSD）；nixbuild.net
  25 CPU 小时为不绑卡一次性额度，续用须绑卡。builder 与
  CI 公开边界待用户拍板，未注册未上传。
- **GPU/Mesa**（同上+FIRMWARE）：A825 条目已进 Mesa main
  （2026-11-27），未进 26.3；推荐最小适配 backport（与本地
  overlay 草案形态一致），赶 26.3.5（2027-01-13）更现实，
  M0 待拍板。A825/SM8735 firmware 无公开可再分发来源，
  A830 firmware 不得替代；R-070 不变。
- **UEFI/引导**（MU_SILICIUM、ABL_UKI）：Mu-Silicium 仍列
  Poco F7（onyx）Inactive、Linux Boot ❌，卡点推断在 OS
  引导层而非 ABL 签名拒绝（国行覆盖未确认）；贡献规范
  BSD-2-Clause、已测/未测须明说，U2 草稿无冲突、发送须
  逐项批准。UKI `.dtb` 无条件注入为建议路径，未实施、
  不改 v4 绑定；显示不作早期成功判据。
- **生态/上游化**（POSTMARKETOS、MOBILE_NIXOS、
  UPSTREAMING）：pmOS 与 mobile-nixos 对 onyx 均白纸；
  通用 NixOS aarch64 UEFI + 自备内核/DT 更贴合，瓶颈在
  内核/DT/firmware 不在用户态。SM8735 上游化须按子系统
  拆分、bindings 先行、不得冒用 SM8750 compatible，
  外设上游化以年计；未提交任何 patch。
- **存储/接口**（UFS_USB）：SM8750 UFS/USB 仅参考板层面，
  Pad 3 为最强零售先例（未确认合入）；PHY 初始化表为
  最高风险，SM8750 表不得套 SM8735。L0 vendor 闭包不变。
- **显示/电源**（DISPLAY_POWER）：SoC DPU/DSI 非瓶颈，
  panel+触控才是；本地面板含 `dsc_vid`，「不强制 DSC」
  前提须按 DSC 路径核实。电源骨架主线完整，90W 私有
  快充无 mainline 路径、deep sleep 不可靠（推断），与
  本地分级一致。
- **无线/音频**（AUDIO_WIRELESS）：ath/hci_qca 基础成熟
  但新一代未入主线；本地无线芯片样本级 WCN7750，
  固件五件未决不变。音频框架在 mainline、整机逐设备
  工程，本地 H-PD-2 BLOCKED、音频 L2 OUT 不变。
- **相机/传感器**（CAMERA_SENSORS）：相机为最靠后子系统，
  现实路径 raw+soft ISP，三颗 sensor 无主线驱动；主摄
  以本地 IMX882 为准，LYT-600 未证实不得立项。传感器
  SSC 链基础项已打通，与本地 pin 求值一致，L2 等 H-PD-2。
- **基带**（MODEM_GNSS）：断点在 IPA 未上游与固件不可
  再分发；GNSS 先行、数据次之、语音不列近期目标，
  与本地分级一致；只读枚举六门不变。
- **指纹/NFC/震动**（FINGERPRINT_NFC_HAPTICS）：震动最易、
  NFC 中等、指纹最难（卡 TEE）；本地 AW8697/SIH6887
  双供、ST21NFC 节点不匹配，不得称芯片未知。指纹排除、
  NFC 后置不变。
- **调频/热管理**（CPUFREQ_THERMAL）：框架齐备、策略靠
  固件；本地已登记 `qcom,cpufreq-epss` 四域，不得称
  路径未知，校准/LMH/A825 OPP 仍未知。默认可能固定
  频率，与 M1 口径一致。

## 本地口径修正清单（引用时必须带）

无线 WCN7750（样本级）；面板
`mdss_dsi_o10u_42_02_0a_dsc_vid`、触控 NT38771；
主摄 IMX882；震动 AW8697/SIH6887 双供；NFC ST21NFC
与 `qcom,sn-nci` 不匹配；DVFS 为 EPSS 四域。以上均为
「公开查不到、本地样本已登记」，两层口径分开写。

## 在跑与待记账

伊蕾娜 TEE/TrustZone、虚拟化/EL2/KVM、NPU/Hexagon
CDSP 三线核查中，结论回来后核对、落盘、批量记账，
并为她补下一条同类公开研究线。研究包最新 591 条目
（2026-12-25 13:44 前后），本小结待下批批量记账入包。

## 三门与待拍板（不变）

1. KMI CRC 闭合+签名 (a) 定版，残余运行时/CFI，R-064
   不得称全关闭。
2. ★A 集+B 集+异地完成，残余 userdata 核心集（等
   WiFi/USB）；恢复骨干仍未成立。
3. 探针第一段 FD 已授权待主机执行；第二段 UKI v4
   未授权，须绑哈希+`panic=` 秒数，v5 不得沿用授权。

待用户拍板：builder（推荐 nixbuild.net 一次性额度首验）、
Mesa M0（2027-02 前推荐 A 最小适配）、CI 公开边界
（推荐暂不公开）、上游 U2 逐项批准（推荐先行）、
口令/备用私钥抄存与双钥启用。等拍板只挂该项，
主机侧自动补线不停工。

## 更新（2026-12-25 下午续，append-only）

- 本节取代上文「14 份/543 行」与「TEE/虚拟化/NPU 三线
  核查中、研究包 591 条目」口径：新增 5 份落盘结论，
  合计 **19 份 `ELAINA_*` 结论（720 行）**；研究包现
  **599 条目**（本更新待下批批量记账入包）。证据等级
  不变：转达、本地未独立复核原文，本地口径优先。
- **TEE/NPU/虚拟化**（TEE_NPU_VIRT）：保留原厂 QTEE、
  NixOS 只做 EL1 客户端，KeyMint/Gatekeeper/StrongBox/
  RPMB 直用/Widevine L1 列不支持，OP-TEE 与共存互斥
  排除；NPU 链路成形卡固件再分发，定位平台稳定后
  可选增强，不得按 SM8750 v79 假设；Gunyah 占 EL2、
  无原生 KVM（Mu 启动 EL1 为推断），虚拟化不列近期
  目标。本地指纹排除、探针设计不受影响。
- **视频编解码**（VIDEO_CODEC）：iris 覆盖至 SM8750、
  stateful V4L2 路径成形，门槛在零售固件签名，建议
  节点默认禁用+staging 设备固件后启用；SM8735 VPU
  参数未知，SM8750 IOVA 边界不得照抄。
- **PCIe/SMMU**（PCIE_SMMU）：PCIe 控制器成熟、手机
  价值等同无线链路，本地 WCN7750/icnss2、PCIe
  disabled 不阻塞 L1；SMMU 为 MMU-500（SMMUv2）非
  smmu-v3，SM8735 数据表/stream/LLCC 数值不得照抄
  SM8750。
- **时钟**（CLOCK）：GCC/RPMh/TCSR 与子控制器先后
  上游，每代时钟表数据量极大、错一项可硬复位；本地
  gcc_tuna/dispcc_tuna/gpucc-tuna 样本级已知、缺
  mainline 数据表；`clk_ignore_unused` 本地未定版、
  不改 v4 绑定。
- **pinctrl/TLMM**（PINCTRL_TLMM）：pinctrl-msm 通用
  框架、适合基础平台第一批上游；本地 tuna 供应商
  样本级已知、缺主线数据表；保留 pin/XPU 与远程
  所有权共存风险，SM8735 数据不得套 SM8750。
- 总览不变：公开侧与本地路线一致，瓶颈在每代专属
  数据与 firmware 再分发；vendor 闭包+UEFI 探针路线、
  三门、探针 NO-GO、UNVERIFIED 禁刷均不变。伊蕾娜
  中断、电源域/regulator、QUP 串行总线三线在跑，
  结论回来后核对、落盘、批量记账并补下一条。

## 更新二（2026-12-25 14:00 前后，append-only）

- 本节取代上节「19 份/720 行、研究包 599 条目、中断/
  电源域/QUP 三线在跑」口径：新增 3 份落盘结论，
  合计 **22 份 `ELAINA_*` 结论（815 行）**；研究包现
  **603 条目**（本更新待下批批量记账入包）。证据等级
  不变：转达、本地未独立复核原文，本地口径优先。
- **电源域/中断**（POWERDOMAIN_IRQ）：rpmhpd/perf-state
  框架成熟、板级 rail 靠 RPMh 投票非 SPMI 直控，
  domain/corner/GDSC 数据表不可跨代复制，三坑
  （corner clamp、retention 误选、GDSC suspend/GMU
  所有权）建议验收单列、本地尚未入 G6 清单；本地
  `pmk8550@0`/spmi 形态样本级已知，RPMh 资源 ID
  未采集。中断框架有主线基础，阻塞是 SM8735 数据表
  不可抄 SM8750，PDC 模式未采集。
- **DMA**（DMA）：GPI DMA 驱动成熟、三条路径
  （GPI DMA/SE FIFO 兜底/LPASS 音频 DMA）须分清；
  本地 SE4 GPI-only 无 FIFO 兜底、须逐 SE 核，
  SE4/SE11 仅样本点不得外推；SE 固件所有权 TZ
  决定，本地 eSE 占用 SE 未判明。
- **interconnect/QUP**（INTERCONNECT_QUP）：
  icc-rpmh+bcm-voter 框架成熟、SM8735 拓扑表查不到
  投错不报错，本地 qnoc-tuna 样本级已知、缺主线
  拓扑表，PCIe disabled 不阻塞 L1；QUP 框架非阻塞，
  阻塞在 SE 所有权（TZ 加载配置），本地 SE4/SE11
  样本点同向。
- 总览不变：公开侧与本地路线一致，瓶颈在每代专属
  数据与 firmware 再分发、SE/TZ 所有权；vendor 闭包+
  UEFI 探针路线、三门、探针 NO-GO、UNVERIFIED 禁刷
  均不变。伊蕾娜 remoteproc、SCM/secure monitor、
  RPMh RSC/cmd-db 三线在跑，结论回来后核对、落盘、
  批量记账并补下一条。

## 更新三（2026-12-25 14:00 后，append-only）

- 本节取代上节「22 份/815 行、研究包 603 条目、
  remoteproc/SCM/RPMh 三线在跑」口径：新增 2 份落盘
  结论，合计 **24 份 `ELAINA_*` 结论（878 行）**；
  研究包现 **606 条目**（本更新待下批批量记账入包）。
  证据等级不变：转达、本地未独立复核原文，本地口径
  优先。
- **remoteproc/SCM**（REMOTEPROC_SCM）：remoteproc
  框架三代成熟，阻塞是 SM8735 平台数据（PAS ID/
  carveout/边表/PD 查不到）与 UEFI 下 Gunyah
  预启动状态（冷启动 vs early-attach，最大不确定点）；
  零售顺序 ADSP→CDSP→MPSS，固件本机 squash 不进
  公开镜像。本地 vendor 加载链样本级已知、ADSP 交接
  状态同为未知，`rmtfs` 命中 0、转达「必需」不构成
  引入授权，H-PD-2/六门不变。SCM 接口长期 mainline、
  缺平台数据，驱动存在 ≠ secure-world 权限，保留
  原厂 QTEE/Gunyah、OP-TEE 不默认；本地 vendor
  `qcom-scm` 在 L0 闭包内，Mu PAS 转发未确认、
  探针不依赖。
- **RPMh**（RPMH）：rpmhpd/regulator/clk-rpmh/BCM
  全经 RPMh 投票，框架成熟只需 DTS；本地供应商
  样本级已知、资源 ID 未采集。风险在 cmd-db 区域
  UEFI 路径保留不覆盖（本地覆盖未核、探针不依赖）、
  TCS 写错 sleep/wake 投票失效（本地 suspend 默认
  禁用）；readback 非全平台支持、XOB 读可挂死，
  默认不依赖。
- 总览不变：公开侧与本地路线一致，瓶颈在每代专属
  数据、firmware 再分发与 TZ/Gunyah 所有权；vendor
  闭包+UEFI 探针路线、三门、探针 NO-GO、UNVERIFIED
  禁刷均不变。伊蕾娜 SMEM/IPCC/SMP2P、AOSS/QMP、
  cpuidle/CPU 低功耗三线在跑，结论回来后核对、
  落盘、批量记账并补下一条。

## 更新四（2026-12-25 14:25 前后，append-only）

- 本节取代上节「24 份/878 行、研究包 606 条目、
  SMEM/AOSS/cpuidle 三线在跑」口径：新增 15 份落盘
  结论，合计 **39 份 `ELAINA_*` 结论（1318 行）**；
  研究包现 **622 条目**（本更新待下批批量记账入包）。
  证据等级不变：转达、本地未独立复核原文，本地口径
  优先；各主题均不进/不改 L0 分级、不阻塞真机三步。
- **低功耗与共享状态**（CPUIDLE、AOSS_QMP、
  SMEM_IPCC_SMP2P、WATCHDOG、HWSPINLOCK）：框架
  普遍成熟、缺 SM8735 平台数据，阻塞转到固件契约与
  所有权。cpuidle 本地 OSI 层次/suspend-param 样本级
  已登记、不得称完全未知，启用分级 WFI→单核→
  cluster→s2idle，L0 深 idle 关、suspend 默认禁用
  不变。AOSS/QMP 本地 `aoss-qmp@c300000` 样本级
  已知，深睡为 RPMh 投票清零后硬件自动进入、验收
  看 residency（本地未采集未入 G6）。SMEM 本地
  `smem_region@81d00000` 已登记，门槛在 EL1 stage-2
  映射与 outbound 单写者所有权。watchdog 为所有权
  问题：DTS 写 `reserved` 让 SMC 版注册、写可用致
  external abort，本地全未知、实测须单独授权。
  hwspinlock 本地 vendor 件在 L0 闭包、锁号未登记，
  双 OS 同身份互相释放锁、所有权未定版。
- **SPMI/PMIC 基础面**（SPMI、RTC、TCSR、
  PMIC_GPIO、SDAM）：驱动框架成熟，门槛在 SID/
  APID/EL1 所有权与板级数据。本地 `pmk8550@0`
  形态样本级已知，SID/APID/EL1 未采集未验；APID
  写错外设整机崩、SID 写错中断静默失效，两类失效
  模式须分开验收。RTC 本地可读性仍未知、offset
  策略未定版，关机闹钟 mainline 无等价机制。TCSR
  clkref 归属逐代翻转不可类推，本地 `tcsrcc-tuna`
  样本级已知、归属未登记。egpio 远程归属引脚早期
  留空，本地清单未采集。SDAM 为跨重启跨 OS 共享
  状态、不能当私有 scratch，本地实例清单未登记、
  写路径未实施。
- **热/ADC**（ADC、TEMP_ALARM）：Gen3 主驱动已
  合入、Gen4 仍在评审；本地 `spmi-adc5-gen3`
  样本级已知、Gen4 有无未登记，DTS 逐通道清洗、
  坏通道整 ADC 不 probe，标定未做、guard 未武装。
  temp-alarm 报告型兜底，本地 14+2 区样本级已知、
  本机对账未完成，早期只报告不改阈值。
- **PON/LED**（PON、LPG、LED_FLASH）：PON 写错
  reboot reason 通道只普通重启、须单权威写入者，
  本地 pwrkey 样本级已知、SDAM 通道未登记。LPG
  本地基底节点样本级已知、装配未证、与 AW21024
  重叠未判别，不为 LPG 设计通知灯路径。flash 本地
  节点样本级已知，电流上限以 dtbo 300 mA 口径为
  准、丢 overlay 禁止点亮，点亮须单独授权；LED
  L2/OUT of L0/L1 不变。
- 总览不变：公开侧与本地路线一致，瓶颈在每代专属
  数据、firmware 再分发与 TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针路线、三门、探针 NO-GO、
  UNVERIFIED 禁刷均不变。伊蕾娜 PMIC MPP/AMUX、
  WLED/背光、charger/fuel gauge 三线在跑，结论
  回来后核对、落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，MPP/AMUX、WLED、charger/FG 三线回传）

- 范围：伊蕾娜三线结论已落盘（MPP_AMUX、WLED、
  CHARGER_FG），结论总数 39→42 份；均为转达、本地未
  独立复核原文，她已核对 640 条目版研究包为基准。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变；下批批量
  记账入包。
- **MPP/AMUX**：近代 PM8550 家族/PMK8550/PMIH0108
  无 MPP 节点、compatible 停老代，替代是 ADC
  Gen3/Gen4 AMUX（AMUX_THM/GPIO 编码进 ADC
  channel、PBS 经 SDAM 路由、AP 不直写）；onyx
  不预留 MPP，先确认代际/映射/SDAM 所有权。
  本地口径修正：vendor `pinctrl-spmi-gpio/mpp`
  形态样本级已知、mainline 节点有无未验，adc5-gen3
  已登记、Gen4/映射未登记，SDAM 所有权未定版。
- **WLED/背光**：qcom-wled 停 PM8150L、未见
  pm8550 家族 WLED；近代背光多 LPG/PWM 信号，
  onyx AMOLED 走 DDIC，默认不 bring-up WLED、
  盲启有 OVP/short/残留冲突风险。本地 DCS 背光
  已登记一致，LPG 节点装配未证不得混同，点亮
  须单独授权。
- **charger/fuel gauge**：近代手机无 SPMI 直驱
  charger/FG，走 pmic-glink + qcom_battmgr，
  逻辑在 ADSP charger_pd/QBG，ishtar 有零售
  先例（他机、不得冒充 onyx）；90W 非 mainline
  目标、先 PD 9/15V，最大风险是状态机所有权
  （guest 只观测 vs 主 VM 自拉全链）、残留限流
  与插电 suspend。本地 charger_pd/PDR 形态已
  登记、H-PD-2 BLOCKED，快充/suspend OUT
  不变，所有权未定版。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已接补线
  USB Type-C/PD、TSENS 热传感器、DDR
  devfreq/bwmon 三线并行，回传后核对、落盘、
  批量记账并补下一条。

## 增补（2026-12-25 下午，TSENS、USB Type-C/PD 两线回传）

- 范围：伊蕾娜两线结论已落盘（TSENS、
  USB_TYPEC_PD），结论总数 42→44 份；均为转达、
  本地未独立复核原文，她已核对 644 条目版研究包
  为基准。三门、探针 NO-GO、UNVERIFIED 禁刷
  不变；下批批量记账入包。
- **TSENS 热传感器**：qcom-tsens 成熟、近代
  TSENS v2 靠 fallback，新 SoC 多为
  compatible+DTS 数据工程；v2 自校准不需 qfprom
  cell，CPU DCVS 闭环在 LMH+EPSS，Linux 只留
  critical（SM8650 删 CPU passive、SM8750 trip
  仅 warning）；onyx 直接采用 critical-only、
  不抄下游降频表，实例/映射/SPI/max-reset 必须
  下游 DT。本地 TSENS×4/39 区映射与 EPSS 四域
  样本级在册，校准/LMH 阈值与 SPI/max-reset
  未知/未登记，L0 不改 trip 不变。
- **USB Type-C/PD**：近代手机非 AP tcpm 直驱，
  而是 PMIC GLINK+ucsi_glink+altmode+battmgr，
  PD 状态机在固件（SM8650 明写 aDSP 提供）；
  ishtar 真机 ADSP 后 battery/USB/UCSI 出现、
  peripheral 可用（他机先例、不得冒充 onyx）。
  suspend 插拔 GLINK 中断致 dwc3 reset，
  freezable wq 系列 2026-12 对照 5/5 无复位但
  合入未确认；onyx 顺序固件可见→UCSI→
  peripheral→保守 PD sink→普通 OTG，不先
  90W/反向/DP。本地 charger_pd/UCSI 形态已
  登记、H-PD-2 BLOCKED，快充/suspend/DP 后置
  不变，所有权未定版。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜 DDR
  devfreq/bwmon 线在跑，已补 perf PMU/
  CoreSight、CPU 拓扑与能效模型两线维持三线
  并行，回传后核对、落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，DDR devfreq/bwmon 线回传）

- 范围：伊蕾娜 DDR devfreq/bwmon 线结论已落盘
  （DDR_DEVFREQ_BWMON），结论总数 44→45 份；
  转达、本地未独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；下批批量记账入包。
- **DDR devfreq/bwmon**：SM8550/8650/8750 主线
  无 DDR 控制器/PHY 驱动、无经典 devfreq DDR
  设备，初始化归 XBL 固件，Linux 只经
  interconnect→RPMh BCM 向 AOSS 带宽投票决定
  DDR/LLCC 频率。两条投票路径：CPU OPP 静态
  聚合 opp-peak-kBps（SM8650 2025-02 合入、
  SM8750 OPP 表 2026-12-13 应用）与 icc-bwmon
  硬件监测 zone 阈值动态投票（SM8750 v6.18）；
  下游 memlat/bw_hwmon devfreq 不在主线、数值
  换算机制不同勿搬。坑：投票不回落（8750 停
  高档 3s+）、fallback sdm845 参数封顶、bwmon
  未 probe/CONFIG 关时 INT_MAX 满速阻止 AOSS
  睡眠。SM8735 不需新驱动需数据（拓扑/BCM、
  OPP 带宽表、bwmon 参数、LLCC），门槛是 EL1
  投票 AOSS 是否接受与 HyperOS 所有权划分，
  双系统同投残留可能钉死频率、破坏 suspend。
  本地对照：qnoc-tuna/icc-rpmh 与 vendor
  qcom-dcvs/dcvs_fp、llcc-qcom 样本级在册，
  memlat 表仅投票锚点非 OPP 定义，拓扑/BCM/
  OPP 带宽表/bwmon 参数/LLCC slice 表未采集，
  suspend 默认禁用、所有权未定版，探针
  RAM-only 不受影响。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已确认
  接 perf PMU/CoreSight、CPU 拓扑与能效模型
  两线，已补 DSI PHY/MDSS/DPU 一线维持三线
  并行，回传后核对、落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，CPU 拓扑与能效模型线回传）

- 范围：伊蕾娜 CPU 拓扑与能效模型线结论已落盘
  （CPU_TOPOLOGY_EM，她以 645 条目版为基准），
  结论总数 45→46 份；转达、本地未独立复核
  原文。三门、探针 NO-GO、UNVERIFIED 禁刷
  不变；下批批量记账入包。
- **CPU 拓扑与能效模型**：框架成熟、数值是
  难点（capacity-dmips-mhz +
  dynamic-power-coefficient + cpufreq OPP，
  EAS EM+PELT 选核、schedutil 选频，capacity
  归一 1024 全有全无漏一核回落）。厂商初始值
  不可信：SM8550 原始值致游戏误派 A510、
  2026-01 Odin2 功率计实测修正已 Applied
  （cap 326/693/1024、coeff 低估约 2.5 倍）；
  SM8650 capacity 2026-06 基准推翻（A720
  1792→2909、X4 1894→3591，v3 合入未确认）。
  SM8735 推断无小核四档（1×X4@3.2 +
  3×A720@3.0 + 2×@2.8 + 2×@2.0），梯度平缓、
  EAS 收益/误派代价小，域划分先于数值、勿抄
  相邻表；SM8735 DTS/capacity/power/域/
  cpu-map 数值公开查不到。本地对照：cpu-map
  2+3+2+1、四频率域与 capacity（cpu0–6=1024、
  cpu7=1157、prime 3.2064 GHz）样本级在册，
  样本值近拉平只作锚点，coeff 未登记、各档
  未逐核实测，L0 不依赖 EAS 数值不变。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已补
  thermal cooling 一线，与 perf PMU/
  CoreSight、DSI PHY/MDSS/DPU 维持三线并行，
  回传后核对、落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，DSI PHY/MDSS/DPU 线回传）

- 范围：伊蕾娜 DSI 显示 PHY 与 MDSS/DPU 线
  结论已落盘（DSI_MDSS_DPU，她以 647 条目版
  为基准），结论总数 46→47 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、UNVERIFIED
  禁刷不变；下批批量记账入包。
- **DSI PHY/MDSS/DPU**：SM8550/8650/8750 同
  drm/msm 框架（MDSS 容器、DPU 合成、DSI
  controller、dsi-phy-7nm 家族 PHY 配置扩展），
  但 8750 PHY 与 8650 quite different、不能只
  改 compatible，PLL parent/digital top 上电坑
  致黑屏无错。零售验证薄弱：ishtar 上游只
  bootloader fb、panel 未上游，Pad3 初始无
  panel，8750 MTP blank/PLL/RCG 坑，catalog
  合入不等于点亮。DSC 拓扑选 LM/DSC/INTF、
  command TE tear-check、单 slice 除零修复
  须在基线，LTPO self-refresh 非通用上游。
  onyx 难点推断在 catalog/PHY PLL/DDIC 时序/
  DSC/TE/电源，先固定 60/120+UEFI GOP 保底；
  SM8735 显示数据公开查不到。本地对照：面板
  mdss_dsi_o10u_42_02_0a_dsc_vid 已闭合、
  含 dsc_vid 按 DSC 核实，选供为 ABL cmdline
  静态解码，vendor 闭包样本级在册；DDIC/
  lane/TE/LTPO 未定版，GOP 类型未知、显示
  不作探针判据，L0 framebuffer IN/触控 OUT
  不变。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已补
  USB PHY（QMP/eUSB2/HS）一线，与 perf PMU/
  CoreSight、thermal cooling 维持三线并行，
  回传后核对、落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，perf PMU/CoreSight 线回传）

- 范围：伊蕾娜 perf PMU 与 CoreSight 线结论
  已落盘（PERF_PMU_CORESIGHT，她以 648 条目版
  为基准），结论总数 47→48 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、UNVERIFIED
  禁刷不变；下批批量记账入包。
- **perf PMU/CoreSight**：CPU PMU 通用
  arm,armv8-pmuv3+arm_pmuv3、DTS 基本只中断，
  8650 GIC 4 cells PPI partitions 异构坑；
  私有事件表查不到、SPE VM 通常不可用勿预设。
  L2/LLCC mainline 无专用 PMU（qcom_l2/l3 属
  Centriq），靠 CPU architected 间接。CoreSight
  缺 DTS 拓扑与电源域非驱动（8650 ETE+funnel+
  ETF、8750 ETM sysreg+replicator+funnel+TMC
  v4），cluster LPM 时 funnel 不可达头号坑。
  onyx 推断 CPU PMU 先行、CoreSight 后置默认
  不描述，EL1 MMIO 未证盲描会 probe 未映射/
  未上电，Gunyah 策略查不到。本地对照：
  stock/fragment ARM_PMUV3=y 在册、节点/中断
  未登记未验；vendor qcom_llcc_pmu 样本级在册
  非 mainline 就绪；CORESIGHT 未启用、拓扑/
  电源域/EL1 未验，未定版不描述不盲 probe。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已补
  Adreno GMU/GPU devfreq 一线，与 thermal
  cooling、USB PHY 维持三线并行，回传后
  核对、落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，thermal cooling 线回传）

- 范围：伊蕾娜 thermal cooling 线结论已落盘
  （THERMAL_COOLING，她以 651 条目版为基准），
  结论总数 48→49 份；转达、本地未独立复核
  原文。三门、探针 NO-GO、UNVERIFIED 禁刷
  不变；下批批量记账入包。
- **thermal cooling**：分工模型 CPU 交 LMH
  硬件闭环、GPU 交 Linux devfreq cooling、
  其余 hot/critical；8650 删 CPU passive 只留
  critical、GPU trip 下游上调 95/115/125、
  其余 hot110/critical115 去 polling。
  cpufreq cooling 框架在但 mainline DTSI CPU
  未声明、维护者不写死 SoC profile，GPU 是
  唯一 Linux 限频对象、GMU 不管温，GPU 不重
  负载被压最低 OPP 疑 CPU 温触发 TSENS 替罪
  先例。power_allocator 三代查不到使用、EM
  不可信、sustainable_power 无来源，onyx 不上、
  不抄 HyperOS 多级表。推断 onyx CPU
  critical+LMH、GPU devfreq+step_wise、其余
  hot/critical，skin/整机表面温策略无人管需
  单独测。本地对照：vendor 骨架完整（64 zone、
  cooling-maps 87 条、cpufreq/cpu-pause/BCL
  绑定在册）与 mainline 姿势不同层，L0 不删改
  绑定、不改 trip、数值不抄；框架 config 在册
  （step_wise 默认、power_allocator 仅编入），
  coeff/sustainable_power 无来源；skin 区在
  dtbo、丢 overlay 缺失 fail-closed，未立项
  未定版。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已补
  UFS PHY/host 一线，与 USB PHY、Adreno
  GMU/GPU devfreq 维持三线并行，回传后核对、
  落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，USB PHY 线回传）

- 范围：伊蕾娜 USB PHY（QMP/eUSB2/HS）线结论
  已落盘（USB_PHY），结论总数 49→50 份；转达、
  本地未独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；下批批量记账入包。
- **USB PHY**：8550/8650 SNPS eUSB2+PMIC
  repeater+QMP combo，8750 M31 eUSB2+repeater+
  QMP v8；框架成熟但 init/tuning/swing 表逐
  SoC/PMIC 不可跨代复制，probe 出链路≠模拟
  正确。现代 HS 非经典 D+/D- PHY，SoC eUSB2→
  PMIC repeater 转 USB2 电气，qusb2 不套 8550
  后，枚举≠眼图裕量。坑：warm reboot repeater
  残留不重枚举（2026-12-11 补丁合入查不到）、
  OTG CM.Lx 编程时序、suspend 插拔 dwc3 关
  时钟访问 reset、QMP suspend 时钟泄漏。推断
  onyx 标称 USB2，首确认 SNPS/M31、repeater
  PMIC、Gunyah EL1 可见性，QMP SS 表非第一
  阻塞，规格不能证明无 QMP/DP 布线；SM8735
  compatible/IP/repeater/QMP/地址时钟复位电源/
  init 校准全部查不到。本地对照：dtbo
  eusb2-repeater@fd00 qcom,pmic-eusb2-repeater
  节点与 vendor phy-msm-snps-eusb2/
  phy-msm-ssusb-qmp 模块名样本级在册，指向
  SNPS 形态但非 mainline 表就绪证明，表数值
  未采集；L0 闭包 dwc3-msm 根、PHY 供应商
  缺口已登记，repeater.ko≠dtbo repeater 驱动，
  snps-hs 缺失已解释；探针 RAM-only、suspend
  默认禁用，四坑均未实施未验，PMIC 实例/EL1/
  QMP 布线未判明。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已补
  音频 codec WCD/WSA 一线，与 Adreno GMU/GPU
  devfreq、UFS PHY/host 维持三线并行，回传后
  核对、落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，Adreno GMU/devfreq 线回传）

- 范围：伊蕾娜 Adreno GMU/GPU devfreq 线结论
  已落盘（ADRENO_GMU_DEVFREQ），结论总数
  50→51 份；转达、本地未独立复核原文。三门、
  探针 NO-GO、UNVERIFIED 禁刷不变；下批批量
  记账入包。
- **Adreno GMU/devfreq**：三代共框架，drm/msm
  a6xx GMU 被 a7xx/a8xx 复用，GMU 固件管 GX
  电源/频率电压/DDR 带宽/空闲塌陷，Linux 走
  HFI/OOB；A740/A750 主线，A830 2026-08/09
  系列 Pad 3 实机、合入版本未核。SQE/GMU/AQE/
  zap 分开（gen70500 A7xx、gen80000 A830），
  SQE/GMU Qualcomm 签名、zap 可能设备专属，
  zap 走 MDT+PAS、DTS zap-shader 保留内存、
  每 boot 一次。A830 14 OPP 342–1100 MHz，
  rpmhpd sync_state 前 gfx clamp 致 GMU 首启
  ACD 实际减半持续，disable_acd 绕过、早期关
  ACD 验真实频率。推断 A825 框架复用 a8xx，
  门槛在 catalog/OPP speedbin/ACD 带宽/GMU
  固件命名/zap PAS 保留内存/Gunyah PAS SCM
  放行，zap/PAS Gunyah 权限是最大风险，先
  保守 OPP+disable_acd+关 IFPC 冷启再逐步开；
  SM8735/A825 内核 catalog/DTS/GMU 固件查
  不到，Mesa A825 ≠ 内核支持。本地对照：
  vendor kgsl 闭包 88 件与 mainline 不同层，
  msm_kgsl 仅 gen80600_gmu.bin 一名（88,964 B
  vendor 本体在表）、无 sqe/aqe/zap 文件名，
  zap 保留区无 firmware-name、SQE/AQE 形态
  未知；OPP/speedbin/ACD 数值未采集、A830
  数值不套；Mesa overlay 草案未接线、M0 待
  拍板，zap/PAS 权限未验，保守策略未实施
  未定版，GPU 硬件渲染 L0 OUT 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已补
  WiFi ath12k/WCN 一线，与 UFS PHY/host、音频
  codec WCD/WSA 维持三线并行，回传后核对、
  落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，音频 codec WCD/WSA 线回传）

- 范围：伊蕾娜音频 codec WCD/WSA 线结论
  已落盘（AUDIO_CODEC_WCD_WSA），结论总数
  51→52 份；她以研究包 653 条目版为基准
  核对，转达、本地未独立复核原文。三门、
  探针 NO-GO、UNVERIFIED 禁刷不变；下批批量
  记账入包。
- **音频 codec WCD/WSA**：框架成熟，LPASS
  RX/TX/VA/WSA macro、SoundWire、WCD/WSA、
  ADSP AudioReach GPR q6apm/q6prm 均有主线
  基础，零售出声卡在板级型号/port/topology/
  校准逐机；8550 MTP WCD9385+WSA8845、8650
  WCD9390/9395、8750 MTP/QRD SoundWire
  speakers/headset/DMIC 有先例，录音/零售
  验收不完整。扬声器保护为 WSA V/I + ADSP
  SP/SP_VI/control link/tuning/R0/T0，
  2026-12 WSA88xx 系列合入未确认、零售验收
  查不到，能出声 ≠ 有保护，先低音量限增益。
  推断 onyx 不预设 WCD9395+WSA8845（规格
  立体声无 3.5mm，小米有 WCD+Cirrus CS35L41
  先例），先确认 codec/功放/DMIC/USB-C mux/
  听筒；ACDB ≠ mainline .tplg，HyperOS ACDB
  不推导可复用/再分发；onyx 型号/port/
  topology/UCM/校准/Gunyah ADSP 所有权公开
  查不到。本地对照（口径修正）：onyx 样本
  拓扑已枚举定版 WCD9378 + 2× AW882xx +
  2× SIA91xx，WCD939x/WSA 节点 disabled 疑
  公共超集、不得认定有 WSA 功放，型号不得
  称未知；WCD9378 疑 mobile 熔丝、主线仅
  SDCA 已合并、mobile v3 未合并且 MBHC/EAR
  未实现，无 tuna 声卡；AW882xx PID 与双
  功放分工未知、SIA91xx 无主线驱动，ACF
  错配风险与低增益单通道限时门禁在册；
  H-PD-2 BLOCKED、音频 L2 OUT 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已补
  蓝牙 hci_qca/WCN 一线，与 UFS PHY/host、
  WiFi ath12k/WCN 维持三线并行，回传后核对、
  落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，WiFi ath12k/WCN 线回传）

- 范围：伊蕾娜 WiFi ath12k/WCN 线结论
  已落盘（WIFI_ATH12K_WCN），结论总数
  52→53 份；她以研究包 654 条目版为基准
  核对，转达、本地未独立复核原文。三门、
  探针 NO-GO、UNVERIFIED 禁刷不变；下批批量
  记账入包。
- **WiFi ath12k/WCN**：SM8550/8650 为
  WCN7850+ath12k PCIe，ishtar 2026-12
  WiFi/BT 工作（rfkill quirk）；SM8750
  Pad 3 WCN7880 ath-next 不支持、树外当
  7850 衍生。推断 onyx 不默认 7850，
  论坛 Poco F7/Xiaomi 15 WCN7861 线索
  证据低、很可能 WCN786x，先确认 PCI ID/
  固件/board；WCN7861 蓝牙已有
  qcom,wcn7861-bt/hci_qca，786x ath12k
  WiFi 查不到。固件/board 匹配坑：旧
  board 新内核丢 5GHz、regulatory 拒；
  SAR/coex 板级无 mainline 通道
  （ath12k 无 set_sar_specs），SAR 缺失
  连上可能超认证功率，验收非只吞吐。
  suspend：Pad 3 s2idle 断电无 WoWLAN、
  resume 冷启偶崩，onyx 先无 WoWLAN
  断电重连。onyx 料号/PCI/board/SAR/
  coex/Gunyah 公开查不到。本地对照
  （口径修正）：onyx 样本已定 WCN7750
  + icnss2 集成路径、PCIe disabled，
  ath12k 无 7750 条目，786x 推断不采信、
  不得称芯片未知；vendor 闭包推荐基线
  75 件，固件五件未决（athwlan/athsetup
  潜在阻塞）、bd_o10u 选份与 regdb 双件
  取舍未定版，R-070 未满足；SAR/coex
  未采集无通道、验收含功率面口径采纳
  未实施；suspend 默认禁用、WoWLAN
  未立项，WiFi L1 预备不变。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已接
  蓝牙 hci_qca/WCN 一线、已补触控一线，
  与 UFS PHY/host 维持三线并行，回传后核对、
  落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，UFS PHY/host 线回传）

- 范围：伊蕾娜 UFS PHY/host 线结论
  已落盘（UFS_PHY_HOST），结论总数
  53→54 份；转达、本地未独立复核原文。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **UFS PHY/host**：SM8550/8650/8750
  phy-qcom-qmp-ufs 初始化表 + ufs-qcom
  host + UFS core/UniPro/SCSI/runtime/
  ICE 框架成熟，8750 2025-03 主线为新
  寄存器布局表、非改 compatible，Pad 3
  UFS DTS 真机补丁未合入。QMP 表为静态
  寄存器序列逐 SoC：8750 表无条件 Rate B
  破坏 8550-HDK Gear5 Rate A，8650
  Gear4 缺 PLL_CNTL 单项决定启动，Gear
  同 ≠ Rate 同，三时钟错表都 timeout。
  MCQ/LSDBS：8550 legacy single-doorbell
  无 MCQ、LSDBS 错报 quirk；8750 称硬件
  修但 mainline 未默认 MCQ，支持/启用/
  零售稳定分开。ICE/HWKM：8650-HDK ICE
  端到端、HWKM 6.16，TZ 不可用有 v2
  eviction SCM 限。8550/8650 无 PHY
  retention，CX collapse 状态丢、Hibern8
  exit 失败，system suspend 全 power
  down、resume 重初始化。推断 onyx
  UFS4.0 不推复用 8650/8750 表，保守
  Gear legacy 先行，默认无 retention
  全下电全 reinit，ICE 三阶段不用/标准
  key/HWKM，不复用 HyperOS userdata
  密钥。SM8735 PHY/host compatible/表/
  ICE/DTS 公开全查不到。本地对照：L0
  vendor 闭包含 ufs_qcom + phy-qcom-ufs
  + phy-qcom-ufs-qmp-v4-niobe，基底
  ufshc@1d84000 disabled 靠 dtbo 启用、
  qcom_ice 样本在册，运行时零验证；
  表数值/Gear/Rate/MCQ 未采集不得抄
  相邻代，PL-05 FBE 未实测、密钥不共享
  口径一致，suspend 默认禁用按全下电
  验收，UFS L0 IN 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已补
  相机 CAMSS 一线，与蓝牙 hci_qca/WCN、
  触控维持三线并行，回传后核对、落盘、
  批量记账并补下一条。

## 增补（2026-12-25 下午，蓝牙 hci_qca/WCN 线回传）

- 范围：伊蕾娜蓝牙 hci_qca/WCN 线结论
  已落盘（BLUETOOTH_HCI_QCA_WCN），结论
  总数 54→55 份；转达、本地未独立复核
  原文。她以研究包 655 条目版为基准。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **蓝牙 hci_qca/WCN**：SM8550/8650
  WCN7850 UART hci_qca serdev H4 IBS，
  与 WLAN PCIe ath12k 共 PMU pwrseq；
  ishtar 固件加载后设公开地址，bootloader
  不给地址需用户态 btmgmt public-addr。
  推断 onyx BT 5.4 很可能 WCN786x：
  7861 同 UART、2026-12 qcom,wcn7861-bt
  fallback wcn7850-bt bring-up hci0 UP，
  但固件名须自己写 firmware-name，错/缺
  静默回退 7850 失败；brhbtnv20.bin +
  brhbtfw20.tlv 缺一即失败。固件不在
  linux-firmware、本机私有不可再分发，
  NVM 板级 RF 抄别机不保证指标。IBS
  残留坑：qca_power_off 不清、2 s 内
  快速上电/设地址首帧 -84/-110 crash，
  v3 修复合入未确认；波特率表无 8 Mbps，
  DT 写 8000000 静默 115200 失配，
  7861 用 3200000。coex 板级无 mainline
  通道（ath12k 无 WMI_COEX 下发），
  Pad 3 2.4 GHz 满载 A2DP 断续、原厂
  正常，验收须 2.4 GHz 满载测 A2DP。
  aptX/LHDC5 HyperOS ≠ NixOS：aptX/HD
  软件、LHDC/Adaptive Lossless 走 ADSP
  offload 无通道，SBC/aptX/LDAC 为验收
  基线。onyx 料号/UART/enable/rails/
  固件/地址/coex/Gunyah、零售 s2idle
  保持连接唤醒公开查不到。本地对照
  （口径修正）：onyx 样本已定 WCN7750
  （BTFM 版本串 PF=WCN7750ROM=0100、
  qcom,wcn7750-bt compatible 实测），
  786x 推断不采信、不得称芯片未知，
  7861 compatible/brh*20 固件名/3200000
  波特率均不套；WiFi 走 icnss2 非
  ath12k，共 pwrseq 形态只作参考。
  固件供给已闭：BTFM orn*10（.tlv 件
  勿混 .mbn）、hmt*20 禁用，btqca
  WCN7750 草案构建/modpost/binding
  全过未进主候选，候选自建绕开原厂
  bluetooth 54 protected 面；八轨 DT
  实测在册，load_uA 维持 0+TODO 降为
  L2 功能定版，oper speed/BD 地址来源
  未采集，btmgmt 设地址仅备选登记。
  IBS 快速重上电、波特率静默回落、
  2.4 GHz 满载 A2DP 三项入 L2 验收
  口径（未实施）；coex 未采集、H-PD-2
  BLOCKED/音频 L2 OUT/suspend 默认
  禁用不变，蓝牙 L2 预备不变。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已补
  modem IPA 数据面一线，与触控、相机
  CAMSS 维持三线并行，回传后核对、落盘、
  批量记账并补下一条。

## 增补（2026-12-25 下午，触控线回传）

- 范围：伊蕾娜触控线结论已落盘
  （TOUCH），结论总数 55→56 份；转达、
  本地未独立复核原文。她以研究包 657
  条目版为基准。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；下批批量记账入包。
- **触控**：零售先例薄，SM8550 ishtar
  2026-12 DTS 明确 panel/touch/audio
  驱动未上游列后续，SM8750 Pad 3
  panel/touch 同为后续；最具体是
  Y700 Gen4（SM8750）Novatek NT36536
  SPI no-flash，panel-novatek 已上游、
  touch 补丁在审。驱动家族：Goodix
  Berlin GT9916（SM8550 MTP/QRD，
  SPI/I2C/I3C，10 指/stylus/手势）与
  Novatek NT36xxx（2026-12 v5 transport
  core I2C/SPI，NT36536 no-flash 合入
  未确认）是现代两家；FocalTech/
  Synaptics/Himax/Ilitek 近代零售
  查不到，确认型号才有意义。no-flash
  模式：NT36536 上电 reset 后 SPI 下载
  4 分区 SRAM（253,952 字节），blob
  不随内核、缺失沉默；linux-firmware
  无触控固件，须自备原厂提取、不可
  再分发。Berlin 已刷/未刷 bail，更新
  不在驱动。推断 onyx 第一步确认
  IC/总线/flash 而非选驱动，最大风险
  固件配置所有权：no-flash 每上电下载、
  suspend 断电 resume 重上传；息屏手势
  与 suspend 恢复、AOD 分开，先恢复后
  双击。onyx IC/总线/flash/blob、
  Berlin-A GT9897 与 NT36536/FT5452
  合入、SM8650 零售触控公开查不到。
  本地对照（口径修正）：onyx 触控已定
  Novatek NT38771，SPI + Xiaomi THP
  （QUPv3 SE4 GPI-only、spi@a90000、
  19.2 MHz、irq GPIO78、18×39 矩阵
  dtbo 证实），不得称 IC/总线未知，
  NT36536/GT9916 参数不套；主线
  novatek-nvt-ts 仅 NT11205/NT36672A
  I2C，无 NT38771/THP，SPI transport
  不解 THP 原始帧解码（用户态自写+
  onyx 几何标定）；st_fts 旁置节点
  不得混同。flashless 双供 tm/csot
  fw+ini，选名只看 GPIO27 value1
  （0→tm、非 0→csot，GPIO46 校验，
  Unknown 仍选并告警），禁止试错；
  本机 GPIO27 电平一采即定，采到前
  不得反推 42 面板↔tm/csot。ini 语义、
  THP 接口形态未知；nt38771_touch
  depends msm_drm、DPMS off 挂起触摸，
  先恢复后双击入 L1 验收（未实施）。
  vendor 显示/触控闭包 93 件、CRC/
  protected 双向 0，DT 供应商
  dispcc_tuna+spi_msm_geni 待补，
  运行时零验证；L0 触控 OUT、L1 预备、
  suspend 默认禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已补
  GNSS/定位一线，与相机 CAMSS、modem
  IPA 数据面维持三线并行，回传后核对、落盘、
  批量记账并补下一条。

## 增补（2026-12-25 下午，modem IPA 数据面线回传）

- 范围：伊蕾娜 modem 数据面 IPA 线结论
  已落盘（MODEM_IPA），结论总数
  56→57 份；转达、本地未独立复核原文。
  她以研究包 658 条目版为基准。三门、
  探针 NO-GO、UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **modem IPA**：驱动非空白、缺零售整链。
  SM8550 IPA v5.5 compatible/寄存器
  配置（2023-11），SM8650
  `qcom,sm8650-ipa` fallback
  `sm8550-ipa` + QRD DTS；SM8750
  MPSS remoteproc RFC/PAS 有，
  `sm8750-ipa` 节点/零售数据查不到，
  不写支持，ishtar DTS 无 modem/IPA。
  此条细化此前「8650 以后 IPA 未上游」
  口径，仍非零售整链。MHI 是 PCIe
  外置 SDX 路线，内置 modem 走
  remoteproc/rpmsg/SMP2P/rmnet DTS，
  MHI 成熟但错位；控制面 QRTR/QMI
  与数据面 IPA/GSI/rmnet QMAP 分层，
  QRTR 服务 ≠ WDS ≠ IPA 包，有信号
  没数据是典型分层故障。GSI loader
  错则 `rmnet_ipa0` 不出；libqmi QRTR
  + ModemManager `qcom-soc` 可构建，
  qrtr-ns/rmtfs/tqftpserv/pd-mapper
  缺一服务不全/反复重启。UIM 双卡/
  DSDA 复杂，先单卡单 APN；VoLTE
  IMS 另一线，数据 ≠ 电话。suspend/
  SSR 缺口：IPA runtime PM resume
  TX 停滞先例、s2idle 下行推送/来电
  短信唤醒仍 RFC。推断 onyx X75，
  IPA 版本/compatible/地址/IOMMU/
  GSI 全查不到，配置不抄 8650/8750；
  固件本机私有，EFS/NV 唯一须备份。
  SM8735 IPA 全部、8750 IPA 零售、
  8550/8650 零售数据完整链、双卡
  QMI/Gunyah 公开查不到。本地对照：
  闭包 77 件、MODEM-FW 530 文件在册
  供给≠可打包，config
  `QRTR/MHI_BUS/RMNET` 未设；pin 内
  仅 pd-mapper 缺，`rmtfs` 命中 0，
  守护进程齐全要求不构成引入授权，
  NV 写面须先定版、只读枚举六门不变。
  X75 本地未证实不得套配置；B 集
  五分区已加密上云回读一致，不得称
  未备份，口令单副本待抄存。基带
  L0/L1 OUT、移动数据后置、语音/IMS
  排除、suspend 默认禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已补
  NFC 一线，与相机 CAMSS、GNSS/定位
  维持三线并行，回传后核对、落盘、
  批量记账并补下一条。

## 增补（2026-12-25 下午，GNSS/定位 LOC 线回传）

- 范围：伊蕾娜 GNSS/定位 LOC 线结论
  已落盘（GNSS_LOC），结论总数
  57→58 份；转达、本地未独立复核原文。
  她以研究包 660 条目版为基准。三门、
  探针 NO-GO、UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **GNSS/LOC**：GNSS 在 modem 固件、
  AP 无内核驱动，链路 MPSS → QRTR →
  QMI LOC (ID16) → libqmi →
  ModemManager `qcom-soc` → D-Bus →
  GeoClue；LOC 不依赖 IPA、standalone
  可先于数据面。MM 1.10 起 LOC/
  SUPL/MSB/gps-raw/NMEA/AGPS，
  1.24 无 SIM/suspend 低功耗。
  SM8550/8650/8750 零售/参考主线
  GNSS 实测查不到，先例 FP5
  （QCM6490）、FP6 2026-06 pmOS
  （补丁未打 QMI error 46、新固件拒
  旧 LOC）、SDM845 OnePlus 6
  Partial（户外 15 分首定位）。
  SM8735 宣称三频 L1/L2C/L5 +
  Sensor-Assisted 6.0，onyx 整机
  双频 L1+L5、无气压计，SoC 三频
  ≠ 整机。XTRA/SUPL 注入竞态
  （indication 先于 response）
  2026-12-23 MR 仍 open；lock 全开
  Start 成功却可无 NMEA，版本须
  对齐；NI-SUPL TLS 证书 Linux
  缺失查不到，不假设 Google。推断
  协议可复用、固件板级决定
  （PAS/pd-mapper/rmtfs/EFS → LOC
  → lock/XTRA/SUPL → 天线 RF →
  suspend），传感器死推算主线无
  接口，默认链 QRTR LOC → MM →
  GeoClue2 modem-gps、gpsd 非必经，
  nixpkgs geoclue2 有
  `enableModemGPS`。SM8735 LOC
  消息/版本 TLV、TTFF/L2/天线、
  suspend 功耗、Mobile NixOS
  自动化公开查不到。本地对照：
  modemmanager 1.24.2/libqmi
  1.38.0 在 pin（求值级），geoclue2
  接线本地未核；config 未设、modem
  通路未裁决、只读枚举六门未满足，
  LOC 不依赖 IPA 不绕过 PAS/守护
  进程/NV 写面门禁，GNSS 不提前
  立项。频段/气压计本地未登记只作
  待核线索，dtbo 无气压计 AP 节点
  不构成互证；Start 成功不得当定位
  可用。`rmtfs` 命中 0、pd-mapper
  不在 pin；suspend 默认禁用，
  紧急呼叫与定位合规未立项，
  基带 L0/L1 OUT 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已补
  指纹一线，与相机 CAMSS、NFC
  维持三线并行，回传后核对、落盘、
  批量记账并补下一条。

## 增补（2026-12-25 下午，相机 CAMSS 线回传）

- 范围：伊蕾娜相机 CAMSS 线结论
  已落盘（CAMERA_CAMSS），结论总数
  58→59 份；转达、本地未独立复核原文。
  她以研究包 661 条目版为基准。三门、
  探针 NO-GO、UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **相机 CAMSS**：SM8550 CAMSS
  v6.15/2026-02 stable（Gen2、
  CSID780/VFE780、raw RDI）；
  SM8650 match 8550、新增 v3
  binding/TPG 2026-11；SM8750
  官方 v8 2026-12-02（CSID980/
  VFE980、6 CSIPHY、CCI/MCLK、
  QRD/MTP S5KJN1）与 Y700 Gen4
  v2（s5kjns+gc08a8 libcamera
  全分辨率 30fps）两路线并行，
  合入/零售验收均未确认。IFE/OPE/
  ICP 全是 2026 RFC/补丁，ICP HFI
  very loose RFC 缺 YAML/uAPI，
  OPE 先例在 Agatti QRB2210
  非手机；不承诺 HDR/MFNR/EIS/
  AI3A/人像调校，CAMX CHI 直通
  专有。推断 onyx 第一阶段
  CSIPHY/CSID/VFE RDI Bayer +
  libcamera Soft ISP，前提 CAMSS
  代际/CCI/sensor 供电复位/MCLK/
  OIS/VCM/EEPROM/Gunyah EL1
  可见，sensor 是第一关，
  uncalibrated tuning 只是
  bring-up。SM8735 compatible/
  代际/CCI、供电/OIS/EEPROM、
  ICP 固件 PAS/Gunyah、8750/8650
  IFE 合入公开查不到。**本地口径
  修正**：onyx 样本登记主摄
  IMX882、超广 OV08F、前摄
  OV20B40 双供，以本地为准；
  转达 LYT-600 未本地证实不得
  立项，超广不得称未确认。三颗
  本地公开检索均无主线驱动命中，
  `ov08x40` 与 OV08F 不得混同；
  闭包 67 件在册、ICP 固件供给
  ≠可加载，RAW 后置、可用相机
  排除、L0/L1 OUT 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已补
  震动马达一线，与 NFC、指纹
  维持三线并行，回传后核对、落盘、
  批量记账并补下一条。

## 增补（2026-12-25 下午，指纹线回传）

- 范围：伊蕾娜指纹线结论
  已落盘（FINGERPRINT），结论总数
  59→60 份；转达、本地未独立复核原文。
  回传未注明所核研究包基准版。三门、
  探针 NO-GO、UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **指纹**：SM8550/8650/8750
  主线屏下光学录入/验证可用先例
  查不到，阻塞在传感器 QSEE 独占、
  缺 QSEECOM 用户态 TA ABI、
  无生物识别子系统、libfprint
  无手机 QSEE 驱动。onyx 屏下
  光学非超声，厂商/型号公开
  查不到、不能凭他机认定 Goodix，
  PixelOS onyx-v-oss 有 DTS
  compatible/GPIO/供电/LHBM
  入口可审阅（本地未核）。
  Android 路径采集/特征/模板/
  匹配全在 QTEE 签名 TA，
  普通世界只得成功/失败/
  finger ID/HAT，模板加密存
  SFS/RPMB；主线 qseecom 只有
  uefisecapp、无 TA invoke，
  qcomtee/SMCInvoke 6.18 与旧
  QSEE TA 不兼容，OP-TEE 不能
  替代。社区 goodix-fp-spi-linux
  树外光学全零，Fairphone 5
  电容 Broken，OnePlus 6T 光学
  不可用。推断 onyx 为独立
  子项目（签名 TA+HAL 协议+
  transport/listener+电源/IRQ+
  LHBM+libfprint），短期不可、
  中期研究、不与主线捆绑，
  验收不等 Class 3。**本地口径
  修正**：样本供给面已收窄为
  Goodix FOD + jiiov 双 HAL，
  与 dtbo 单供声明
  `O10U_n2_113_311` 关系未裁决、
  本机装配未知，不得称供应商
  完全未知、也不得认定本机
  Goodix；`mi_fp` 闭包 5 件在册，
  无传感器固件供给件、数据通路
  推定 TEE，排除不立项不变。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包
  +UEFI 探针路线与真机三步不变。伊蕾娜已补
  视频 Iris 一线，与 NFC、震动
  维持三线并行，回传后核对、落盘、
  批量记账并补下一条。

## 增补（2026-12-25 下午，NFC 线回传）

- 范围：伊蕾娜 NFC 线结论
  已落盘（NFC），结论总数
  60→61 份；转达、本地未独立
  复核原文。她已核对研究包
  663 条目版为基准。三门、
  探针 NO-GO、UNVERIFIED
  禁刷不变；下批批量记账入包。
- **NFC**：相对容易的前提是
  料号，ishtar（SM8550）
  ST54K、POCO F7 Pro
  （SM8650）SN220T（非 F7），
  SoC 不能推 onyx 料号，
  onyx 只确认 NFC Yes。
  mainline 驱动家族
  nxp-nci（PN553/PN557）、
  st-nci（ST21NFCB/C/NDLC）
  等在，SN100/110/220/300、
  ST54J/K/L 无 binding
  走厂商 HAL，8550 后零售
  完整先例查不到。推断第一
  目标读卡 NDEF/LLCP 非
  支付，eSE/UICC applet/
  密钥与 HCE 无通路，
  公交/门禁/支付不可达、
  eSE 按不可用。PN5xx
  签名固件私有、再分发
  查不到，时钟/RF/天线
  板级，息屏/关机 CE 远期。
  **本地口径修正**：样本
  双栈并存、装配判别未知，
  `stm_nfc_i2c.ko` 为
  ST21NFC 字符设备驱动、
  alias 仅 `st,st21nfc`，
  与 dtbo 节点
  `qcom,sn-nci` 不匹配
  绑不上（样本形态、本机
  dtbo 未证）；odm NXP
  nqnfc+nqx 与 ST st21nfc
  双栈，qsn*.bin 18 件
  选份未知，stock 未开
  NFC_NCI、neard 有件
  不可用。NFC 单独立项
  后置、L0 OUT 不变，
  前置缺一不开。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补传感器 SSC
  一线，与震动、视频 Iris
  维持三线并行，回传后
  核对、落盘、批量记账
  并补下一条。

## 增补（2026-12-25 下午，震动马达线回传）

- 范围：伊蕾娜震动马达线结论
  已落盘（HAPTICS），结论总数
  61→62 份；转达、本地未独立
  复核原文。她已核对研究包
  664 条目版为基准。三门、
  探针 NO-GO、UNVERIFIED
  禁刷不变；下批批量记账入包。
- **震动**：8550/8650/8750
  中只有 8750 PMIH0108
  HAP530_HV 有
  qcom-spmi-haptics binding，
  binding 已主线、驱动
  2026-11-04 v7 RESEND、
  DTS v2 撤下，非开箱可用；
  8550 后零售 mainline/pmOS
  震动实测查不到。onyx
  0809 X 轴线性马达，
  供应商/谐振/阻抗/电压/
  驱动 IC 公开查不到，
  通用参数不套；小米
  PMIH 与 AW8697/AW86927
  I2C 两路线并存。
  PMIH0108 DIRECT_PLAY/FIFO、
  无 brake API，period/vmax
  须实测、过压是风险，
  MTP 量级不套。推断先
  确认驱动形态，用户态
  FF 先 memless RUMBLE/GAIN
  再 FIFO/RTP/制动。
  **本地口径修正**：样本
  已登记 AW8697/SIH6887
  双供二选一（同总线、
  同 reset/IRQ）加
  PMIC/SWR 四件与 LDO
  vibrator 节点，装配与
  实际通路判别未知，
  不得称 IC 完全未知；
  NV 来源未知，升压编码
  未知；AW86927 与本地
  AW8697 不同型号不得
  混同套用。震动不进 L0、
  维持 L2/后置不变。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补 PCIe 一线，
  与视频 Iris、传感器 SSC
  维持三线并行，回传后
  核对、落盘、批量记账
  并补下一条。

## 增补（2026-12-25 下午，视频 Iris 深查 + 传感器 SSC 两线回传）

- 范围：伊蕾娜视频 Iris 深查与
  传感器 SSC 两结论已落盘
  （VIDEO_IRIS_DEEP、
  SENSORS_SSC），结论总数
  62→64 份；转达、本地未独立
  复核原文。她已核对研究包
  667 条目版为基准。三门、
  探针 NO-GO、UNVERIFIED
  禁刷不变；下批批量记账入包。
- **视频 Iris 深查**：8550/
  8650/8750 Iris 主线，
  VPU3x HFI Gen2，解
  H264/HEVC/VP9/AV1、编
  H264/HEVC；代际 VPU30/
  33/35，驱动 6.15、8750
  platform data 6.18
  stable。零售滞后 SoC：
  dtsi 默认 disabled，
  板级签名固件齐才启用，
  linux-firmware 通用文件
  ≠ 零售 TZ PAS 接受；
  GStreamer 1.28 解编、
  FFmpeg v4l2m2m 无 AV1、
  qcom-va 实验未主线。
  Gunyah EL2 + Linux EL1
  常规 PAS 可用，EL2/KVM
  旧 PAS 不可用。SM8735
  VPU 代际/pipe/固件签名/
  PAS/HFI/IOMMU 查不到，
  不预选 VPU33/35。本地
  对照：iris compatible 至
  sm8750/milos、无 SM8735
  资源，EVA/VPU 19 件只
  登记不判可加载，R-070
  未满足，视频未立项、
  不进分级不变。
- **传感器 SSC**：非 AP
  I2C/SPI 直连，Hexagon
  LPI/SEE QSH sensor PD
  驱动算法与 registry，
  hexagonrpcd + FastRPC +
  libssc + iio-sensor-proxy
  D-Bus；AP suspend 时
  hypervisor 禁直访。
  proxy 3.9 SSC 支持
  accel/ALS/proximity/
  compass，gyro 无 D-Bus；
  libssc 与 accel/proximity
  默认关须显式启用。8550
  sheng 四类实机，8650
  查不到，8750 手机实机
  查不到。推断 8550 起无
  独立 SLPI、sensor PD
  静态挂 ADSP，onyx 预期
  四类、gyro 直连、无 IIO
  节点；芯片/config/
  registry 与 SM8735
  compatible/PAS 查不到。
  本地对照：stock 链
  sscrpcd/pd-mapper/
  adsprpcd 在册，odm
  config 64 件，pin 内
  libssc 0.4.4/proxy 3.9
  求值级、pd-mapper/
  fastrpc 不在 pin，
  H-PD-2 BLOCKED，传感器
  L2 可预备、L0 OUT 不变。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补 VoLTE/IMS、
  eSIM/UIM 两线，与 PCIe
  维持三线并行，回传后
  核对、落盘、批量记账
  并补下一条。

## 增补（2026-12-25 下午，PCIe 深查线回传）

- 范围：伊蕾娜 PCIe 深查结论
  已落盘（PCIE_DEEP），
  结论总数 64→65 份；
  转达、本地未独立复核原文。
  她以研究包 667 条目版为
  基准。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **PCIe 深查**：8550/8650
  双 RC（pcie0 Gen3x2
  WiFi、pcie1 Gen4x2
  NVMe），8750 单 pcie0、
  PHY Gen3x2、DTS x1、
  MTP WCN7850。共用
  `qcom,pcie-sm8550`
  binding + pcie-qcom/DW，
  8650/8750 fallback；
  差异在 PHY/GCC/GDSC/
  interconnect/ITS SID/
  GPIO/电源，PHY 表逐
  SoC、compatible 可
  fallback ≠ 校准表可抄。
  WCN7850（17cb:1107）
  ath12k+pwrseq 有参考，
  WCN786x PCI 查不到，
  WCN7880（17cb:110e）
  ath-next 无、零售树外。
  上电顺序 PMU ref→
  common→WLAN LDO/
  enable→PHY/RC/PERST→
  训练枚举→MHI/QRTR/QMI
  固件 board；PERST/WAKE
  极性、CLKREQ、PMU
  电压板级不可抄。SAR/
  coex 无 mainline 通道、
  扫描 ≠ 合规；suspend
  断电冷恢复、无 WoWLAN。
  `pcie-sm8735`
  compatible/PHY 表与
  onyx 板级参数查不到。
  本地对照：onyx 已定
  WCN7750+icnss2 集成、
  PCIe disabled、ath12k
  无条目，转达「单 RC
  WiFi、7850 复用/786x
  新增支持」推断不采信，
  不得称芯片未知；无 PCIe
  上电面，等价风险在
  WPSS/PAS 与固件选份，
  SAR 未采集、suspend
  默认禁用、WoWLAN
  未立项，L1 预备不变。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补 panel/DDIC
  一线，与 VoLTE/IMS、
  eSIM/UIM 维持三线并行，
  回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 下午，VoLTE/IMS 线回传）

- 范围：伊蕾娜 VoLTE/IMS 结论
  已落盘（VOLTE_IMS），
  结论总数 65→66 份；
  转达、本地未独立复核原文。
  她以研究包 670 条目版为
  基准。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **VoLTE/IMS**：两条路——
  用户态 Catcrafts imsd
  （Linux SIP/IPsec/RTP/
  PipeWire，Fairphone 6
  SM7635 欧洲多运营商
  通话实测）与 modem 内
  81voltd/OpenIMSd（QMI
  IMS PDN/SIP/RTP/编解码
  在 modem，ADSP 音频缺）。
  SM8550/8650/8750 VoLTE
  实测查不到（8650
  RedMagic 9S 数据+短信、
  无 VoLTE；8750 OnePlus
  13 LTE data、calls/SMS
  untested；ishtar modem
  未描述）。imsd 用
  ModemManager ims PDN +
  qmicli QRTR UIM AKA/ISIM
  + P-CSCF PCO + `ip xfrm`
  IPsec + PipeWire，RTP
  AMR-WB/AMR/G711，EVS/
  VoWiFi/VoNR 查不到；
  nixpkgs/Debian 无 imsd、
  C++26 需自打包。推断
  onyx 走 imsd+PipeWire
  可避 ADSP voice/ACDB/
  QMI Voice，但前置链长
  （remoteproc/IPA/rmnet/
  ims bearer/UIM AKA/ESP
  XFRM/AMR）。onyx 中国
  双 Nano、三网、双
  VoLTE，第三方称无 eSIM、
  官方查不到；mbn/EFS/IMS
  profile 本机绑定不跨机。
  中国三网 imsd 注册日志、
  voice PD/Fluence、听筒
  UCM、SM8735 MPSS PAS/
  carveout、DSDA 整机
  查不到。本地对照：语音/
  IMS/紧急呼叫排除分级
  不变，imsd 只登记远期
  候选、不立项；pin 内
  modemmanager/libqmi
  求值级，H-PD-2 BLOCKED、
  音频 L2 OUT，前置链
  本地全未证；不读身份
  信息、不枚举 SIM，eSIM
  有无待 eSIM/UIM 线核对。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补 SMMU 深查
  一线，与 eSIM/UIM、
  panel/DDIC 维持三线并行，
  回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 下午，panel/DDIC 线回传）

- 范围：伊蕾娜 panel/DDIC 结论
  已落盘（PANEL_DDIC），
  结论总数 66→67 份；
  转达、本地未独立复核原文。
  她以研究包 671 条目版为
  基准。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **panel/DDIC**：无通用
  panel-samsung-drv/xiaomi/
  boe 驱动，DDIC 按 panel
  compatible 独立 drm_panel，
  init/mode/DSC/电源/reset/
  TE/DTS 逐屏识别。先例：
  8750 MTP NT37801/37810
  1440x3200 command、
  Visionox R66451 DSC1.2、
  NT37705 BOE Fairphone 6
  drm-next；ishtar/Pad 3/
  Y700 DTS panel 未启用、
  靠 framebuffer。DSC/DPU：
  8550 单 DSI command，
  8750 bonded dual；拓扑
  slice/vblank/TE 有已知
  bug，单 slice 除零等
  修复在途。LTPO 现实是
  固定 60/90/120 + self
  idle（树外），非 1-120
  QSync/DFPS；vrr_capable/
  TE 查不到。FOD/HBM/DC 的
  UAPI/sysfs/property
  查不到，backlight HBM/
  ELVSS/gamma DCS 逐屏
  私有。onyx 6.83" 天马
  AMOLED 2772x1280、
  447ppi、120Hz、3840Hz
  PWM、DC、12bit、P3、
  峰值 3200；POCO 700/1700
  与中国版 800/1800 不混。
  LTPO 1Hz 未证、疑 LTPS
  离散档。推断走
  onyx-v-oss dtsi + lmdpdg
  工具链，参考 NT37801/
  37705/R66451 per-panel
  写法；先 60Hz 中亮冷启动
  DSC，再多档，FOD/HBM
  后置，splash 交接单独验。
  onyx dtsi 节点/DDIC/
  init/mode/TE/DSC slice/
  PPS/电源/reset 查不到。
  本地对照：面板已闭合
  `mdss_dsi_o10u_42_02_0a_dsc_vid`、
  `panel_id=1`，含 `dsc_vid`
  按 DSC 核实、42 变体不
  全型号硬编码；选供由 ABL
  cmdline `msm_drm.dsi_display0=`
  决定、找不到不回退，
  DDIC/strap/slice/TE/LTPO
  未定版，先例不推断本机；
  分辨率与本地一致，其余
  规格转达未逐项核实，
  onyx-v-oss/lmdpdg 未核
  未采用；L0 framebuffer
  IN/触控 OUT、L1 预备、
  显示不作探针判据不变。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补时钟深查
  一线，与 eSIM/UIM、
  SMMU 深查维持三线并行，
  回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 下午，eSIM/UIM 线回传）

- 范围：伊蕾娜 eSIM/UIM 结论
  已落盘（ESIM_UIM），
  结论总数 67→68 份；
  转达、本地未独立复核原文。
  她以研究包 671 条目版为
  基准。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **eSIM/UIM**：lpac 支持
  SGP.22 v2.2.2/v2.3，
  QMI QRTR 后端自 v2.0.2，
  Alpine/pmOS 有包，
  lpa-gtk 做 profile/
  SM-DS/notification。
  ModemManager 有 Eid/
  SimType/EsimStatus/
  primary slot，但无
  profile 管理；lpac 经
  QRTR QMI UIM 绕 MM
  （Pixel 3a 先例）。
  MM Multi SIM 是 Single
  Standby 切换 reprobe，
  非 DSDS/DSDA；8550/
  8650/8750 DSDA 与 Linux
  落差明显，lpac qmi_qrtr
  eUICC 实测查不到。
  onyx 中国版 25053RT47C
  与国际版均双 Nano、
  无 eSIM。推断双实体卡
  是验收目标，可拆 eUICC
  卡可用 lpac，板载 iSIM
  非验收、原生 eSIM 非
  目标；X75 DSDA/iSIM 是
  硅能力、整机未证。
  本地对照：pin 内 MM
  1.24.2/libqmi 1.38.0
  求值级，lpac 在 pin
  与否未核；不发 UIM
  身份类请求、不读身份
  信息，profile 写面未
  定版不接入。口径更新：
  此前「国行大概率无
  eUICC（推断）」更新为
  转达已核查双版本无
  eSIM、本地未独立复核；
  先单卡单 APN、只读
  枚举六门未满足，基带
  L0/L1 OUT、移动数据
  后置不变。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补 pinctrl 深查
  一线，与 SMMU 深查、
  时钟深查维持三线并行，
  回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 下午，时钟深查线回传）

- 范围：伊蕾娜时钟深查结论
  已落盘（CLOCK_DEEP），
  结论总数 68→69 份；
  转达、本地未独立复核原文。
  她以研究包 674 条目版为
  基准。与既有 CLOCK 概览
  互补、不覆盖原件。三门、
  探针 NO-GO、UNVERIFIED
  禁刷不变；下批批量记账入包。
- **时钟深查**：8550/8650/
  8750 GCC/RPMh/TCSR/
  dispcc/gpucc compatible
  齐；dispcc PLL 代际不同，
  8550/8650 Lucid OLE，
  8750 Taycan ELU（pll0/1）
  +Pongo（pll2）、双 MDSS，
  先判 PLL 类型再谈表。
  corner 坑：MDSS/DSI/DP
  required-opps MMCX，
  GPU opp-level RPMH+ACD
  peak，DTS 缺 LOW_SVS_D1，
  PLL corner/OPP 未满足时
  clk-dvfs 欠压。splash
  交接 shared RCG park
  导致 underrun，command
  DMA/PLL 锁定/INT2 reset
  相关；clk_ignore_unused
  保显示 PLL 但掩盖 parking，
  GPU rpmhpd clamp 另算。
  下游入口 onyx-v-oss base，
  tuna DT 有 qcom,tuna-wpss
  等、XO 76.8MHz，但 tuna
  与 SM8735 对应查不到。
  推断从 tuna DTB 提取，
  顺序 XO→GCC/RPMh→
  dispcc/gpucc→corner，
  speedbin 学 8650 截断、
  不全掩码，不挂 8750
  fallback。SM8735/onyx
  compatible/寄存器/PLL/
  corner、A825 OPP、转换
  工具查不到。本地对照：
  gcc_tuna/dispcc_tuna/
  gpucc-tuna/tcsrcc-tuna
  样本级已登记，但 PLL
  类型未判别、corner 未
  采集，不得套任一代时钟表；
  clk_ignore_unused 本地
  未定版、不改 UKI v4 绑定，
  显示不作探针判据不变；
  onyx-v-oss 未核未采用，
  提取推断非实施授权；
  L0 vendor 闭包路线不变。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补电源域/regulator
  深查一线，与 SMMU 深查、
  pinctrl 深查维持三线并行，
  回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 下午，SMMU 深查线回传）

- 范围：伊蕾娜 SMMU 深查结论
  已落盘（SMMU_DEEP），
  结论总数 69→70 份；
  转达、本地未独立复核原文。
  她以研究包 675 条目版为
  基准。与既有 PCIE_SMMU
  概览 §2 互补、不覆盖原件。
  三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **SMMU 深查**：8550/8650/
  8750 apps/Adreno 均为
  MMU-500 SMMUv2（STE/CD/
  CMDQ/SMR/S2CR/CB），
  写 SMMUv3 是错的；
  compatible
  qcom,sm8550-smmu-500
  等三代齐，Adreno
  qcom,adreno-smmu。
  qcom,compute-cb 的
  stream-id-mask/slice-id
  属性与 LLCC llcc-qcom.c
  DTS 实例查不到，
  compute-cb 靠 reg/session
  SID 编码。SID/LLCC 写错
  后果重：零售 Iris pixel
  unidentified 触发 TZ
  fatal，8750 ISLAND1
  bonus/res 写错 Pad8Pro
  suspend reset。
  llcc-qcom.c 三代 data 齐，
  slice SCID/priority/
  fixed/bonus/res 逐 SoC
  表，8750 ISLAND1 SCID12
  7936KB 等不可抄。
  Gunyah EL2+Linux EL1：
  stage1 CB 归 Linux，
  secure VMID/stage2 归
  Gunyah；qcom,skip-init
  主线查不到。推断 onyx
  框架绑定可复用，
  compatible/基址/SID/
  slice 须从 onyx-v-oss DT
  提取，UEFI IORT 与 fault
  路径单独验。
  sm8735-smmu/sm8735-llcc/
  sm8735.dtsi 与 SID/LLCC
  slice 全表查不到。
  本地对照：草案
  qcom,sm8735-smmu-500
  同向未定版、原厂 GPU
  SMMU qsmmu-v500/
  adreno-smmu 样本级在册，
  compute-cb/SID/slice 表
  未采集，suspend 默认禁用、
  视频未立项不变，EL1 为
  推断非实测、探针未假设
  EL2，onyx-v-oss 未核
  未采用、提取推断非实施
  授权，L0 vendor 闭包
  路线不变。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补中断深查一线，
  与 pinctrl 深查、电源域
  深查维持三线并行，
  回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 下午，pinctrl 深查线回传）

- 范围：伊蕾娜 pinctrl 深查
  结论已落盘（PINCTRL_DEEP），
  结论总数 70→71 份；
  转达、本地未独立复核原文。
  她以研究包 677 条目版为
  基准。与既有 PINCTRL_TLMM
  概览互补、不覆盖原件。
  三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **pinctrl 深查**：pinctrl-msm
  三代表 8550 v6.3、8650
  v6.8（211 pin）、8750
  v6.13（215+4，gpio-ranges
  216），8750 LPASS 用
  sm8650-lpass-lpi 23 pin。
  功能表逐代变：8550 egpio、
  8750 gp_mn（2026-12
  v7.5）、8750 i2c_pull
  bit13（bias-pull-up
  2200）；位定义 pull0/
  mux2/drv6/oe9/
  egpio_present11/enable12/
  i2c_pull13。egpio 是
  remote enable 机制；
  qcom,remote-owned 提案
  查不到合入，bootloader
  gpio-reserved-ranges 才是
  现行 OS 侧手段。reserved
  pin 碰了 XPU crash/hang
  （QCS8550、8750 Y700
  39/74 LPASS freeze
  先例）。sleep state 写法
  default/sleep + drive/
  bias/pull-down/disable。
  sm8735-tlmm/tuna-tlmm
  driver/binding 查不到；
  tuna 在 onyx-v-oss
  kernel_devicetree 有目录，
  pinctrl-tuna dtsi 查不到，
  s2idle pin 实测查不到。
  本地对照：vendor
  pinctrl-msm/tuna 与
  pinctrl-spmi-gpio/mpp
  样本级已登记，但 pin 数/
  功能表/PDC 映射/保留清单
  未采集，三代数值不套
  SM8735；remote-owned
  不得写进草案当已支持，
  远程所有权清单未采集、
  留空策略未定版，GPIO27/
  46 个例不构成保留清单
  依据；suspend 默认禁用、
  sleep 写法只登记不实施；
  onyx-v-oss 未核未采用，
  L0 vendor 闭包路线不变。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补 DMA 深查一线，
  与电源域深查、中断深查
  维持三线并行，回传后
  核对、落盘、批量记账
  并补下一条。

## 增补（2026-12-25 下午，电源域/regulator 深查线回传）

- 范围：伊蕾娜电源域/
  regulator 深查结论已落盘
  （POWERDOMAIN_DEEP），
  结论总数 71→72 份；
  转达、本地未独立复核原文。
  她以研究包 677 条目版为
  基准。与既有
  POWERDOMAIN_IRQ/RPMH
  概览互补、不覆盖原件。
  三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **电源域深查**：rpmhpd
  8550 2022-11、8650
  2023-10 v6.7（GMXC）、
  8750 2024-11 v6.13
  （CX/MX/MMCX，
  GFX/GMXC/GX 分域）；
  8650 LCX、8750 CSIPHY
  MXC 等逐代差异。corner
  三坑实证：sync_state
  clamp 使 8750 GPU ACD
  实际减半（gfx/gmxc，
  disable_acd 绕行）；
  OPP power_on 误选
  Retention；2026 stable
  提案需核树。GDSC 标志
  RETAIN_FF/MEM/PERIPH、
  PWRSTS_RET_ON、
  VOTABLE/POLL/HW_CTRL
  语义逐项区分，写错
  suspend/resume 挂或
  功耗下不去。板级 rail 走
  RPMh VRM
  （qcom-rpmh-regulator），
  SPMI 只管 AP 侧 PMIC
  子外设；ARC corner/
  mode/enable、headroom、
  XOB 细节。onyx-v-oss
  kernel_devicetree 有
  pm7550/pmiv regulators/
  pmic 目录线索，90W/
  22.5W 与 xm_power
  相关；8750 pmd8028/
  pmih0108 不等于 onyx。
  SM8735/onyx rpmhpd
  corner/GDSC/PMIC SID/
  regulator 表与 tuna
  compatible 查不到，
  8750 fallback 与
  Halliday command DB
  不可直接套。本地对照：
  pmk8550 形态样本级已知，
  但 domain/corner/GDSC/
  SID/APID/regulator 表
  未采集、三代分域不套
  SM8735，disable_acd
  未定版不实施，suspend
  默认禁用、快充 L0/L1
  OUT、H-PD-2 BLOCKED
  不变；onyx-v-oss 未核
  未采用，pm7550/pmiv
  与 pmk8550 关系未判别，
  L0 vendor 闭包路线不变。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补 interconnect/
  NoC 深查一线，与中断
  深查、DMA 深查维持三线
  并行，回传后核对、落盘、
  批量记账并补下一条。

## 增补（2026-12-25 下午，中断深查线回传）

- 范围：伊蕾娜中断深查结论
  已落盘（IRQ_DEEP），
  结论总数 72→73 份；
  转达、本地未独立复核原文。
  她以研究包 679 条目版为
  基准。与既有
  POWERDOMAIN_IRQ 概览
  互补、不覆盖原件。
  三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **中断深查**：arm,gic-v3
  + ITS、qcom-pdc
  pass-through、TLMM
  summary/wake 三代框架
  齐；8650 GIC
  0x17100000、8750
  0x16000000，pdc-ranges
  映射 GPIO→PDC。PDC
  版本 8550 v3.0、
  8650/8750 v3.2，
  compatible 三代齐；
  8650 147 个 ranges，
  8550/8750 ranges/
  wakeirq 查不到。MSI
  DeviceID/SID：PCIe0
  0x1400/0x1401、PCIe1
  0x1480/0x1481，
  msi-map-mask 0xff00；
  2024 swapped BDF/SID
  坑，endpoint/Root Port
  PME/AER 绕行。wake
  路径 DT 写 pdc；PMIC
  latched、pmic_glink
  IRQF_NO_SUSPEND、PDC
  hibernation restore
  2026-12 系列。
  SM8735/tuna dtsi 的
  pinctrl/PDC/GIC/TLMM
  数据、onyx DTB/dtbo
  （onyx-v-oss 无）、
  Gunyah 下 PDC/ITS
  归属查不到。本地对照：
  SM8735 GIC 基址/PDC
  版本/ranges/wakeirq
  未采集、三代数值不套
  SM8735；onyx 已定
  WCN7750+icnss2、
  PCIe disabled，MSI
  数值只登记不套用；
  suspend 默认禁用、
  H-PD-2 BLOCKED 不变，
  wake/hibernation 只
  登记不实施；onyx-v-oss
  未核未采用，EL1 为推断
  非实测、PDC/ITS 归属
  未证，L0 vendor 闭包
  路线不变。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补 QUP
  I2C/SPI/UART 深查一线，
  与 DMA 深查、
  interconnect 深查维持
  三线并行，回传后核对、
  落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，DMA 深查线回传）

- 范围：伊蕾娜 DMA 深查结论
  已落盘（DMA_DEEP），
  结论总数 73→74 份；
  转达、本地未独立复核原文。
  她以研究包 680 条目版为
  基准。与既有 DMA 概览
  互补、不覆盖原件。
  三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **DMA 深查**：GPI 驱动
  drivers/dma/qcom/gpi.c，
  compatible
  qcom,sm8x50-gpi-dma
  fallback sm6350，
  ee_offset 0x10000、
  dma-coherent；QUP SE 用
  gpi_dma0/1 + seid，
  dma-names tx/rx，
  board 层 enable。
  SE 所有权由 TZ QUPAC
  access-control 决定
  （PeriphID/ProtocolID/
  NsOwner/bAllowFifo），
  Linux DT 不能改；动态
  加载 SE firmware 合入
  查不到，零售只能用 TZ
  预配置。FIFO 兜底：无
  qcom,enable-gsi-dma/
  dmas 即 FIFO PIO；
  GPI channel 与 SE DMA
  分开，lock/unlock TRE。
  8550/8650/8750 QUPAC
  SE 表、CDSP owner SE、
  owner 查询 API 查不到。
  sm8735.dtsi/tuna.dtsi、
  qcom,sm8735/tuna
  compatible、8735 GPI
  IRQ/QUP wrapper/SE 表
  查不到；onyx-v-oss
  kernel_devicetree 有
  tuna/onyx/kera 目录，
  kera-qupv3 待 fetch
  对照。推断先 DT
  wrapper/SE/GPI 骨架、
  SE 默认 FIFO、DMA 后开，
  SE8 SCRATCH_0 4-bit
  SE ID 需内核支持。
  本地对照：NT38771 挂
  QUPv3 SE4 SPI 且 SE4
  为 GPI-only，写 FIFO
  与固件冲突、未上时钟
  触碰复位整机，GENI/GPI
  时钟与 DMA 配置须先于
  SPI 访问就绪，FIFO
  兜底须逐 SE 核
  bAllowFifo、不得默认
  全 SE 可兜底；eSE 占用
  SE 未判明、避让清单
  未采集，本地仅 SE4/SE11
  两样本点；SE 默认 FIFO
  推断与 SE4 冲突不采信，
  onyx-v-oss 未核未采用，
  L0 vendor 闭包、触控
  L0 OUT/L1 预备不变。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补 remoteproc
  深查一线，与 interconnect
  深查、QUP 深查维持三线
  并行，回传后核对、落盘、
  批量记账并补下一条。

## 增补（2026-12-25 下午，interconnect/NoC 深查线回传）

- 范围：伊蕾娜 interconnect/NoC
  深查结论已落盘
  （INTERCONNECT_DEEP），
  结论总数 74→75 份；
  转达、本地未独立复核原文。
  她以研究包 681 条目版为
  基准。与既有
  interconnect/QUP 概览
  互补、不覆盖原件。
  三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **interconnect 深查**：
  8550/8650/8750 均 RPMh
  NoC + BCM voter，
  icc-rpmh.c/bcm-voter.c
  三代共用；6.19 起
  dynamic node IDs，
  非 dynamic 路径 ID 须
  固定。BCM tag0=
  QCOM_ICC_TAG_ALWAYS
  参与 sleep bucket，
  ACTIVE_ONLY 只投 active、
  sleep BCM 清零，commit
  走 WAKE/SLEEP 两套 TCS。
  sync_state 坑：boot floor
  INT_MAX、sync 后清 floor，
  consumer 未齐零投票，
  GPU TCU/crypto 需
  TAG_ALWAYS 保活
  （v5 合入查不到）。
  拓扑 8650 14 provider、
  8750 14 NoC/120 nodes，
  LLCC 经 gem_noc→
  SLAVE_LLCC→mc_virt→EBI，
  MDP 直连 EBI 防
  underflow，CPU OPP 与
  interconnect 表须同批。
  SM8735/tuna NoC
  compatible/ID/links/
  BCM/LLCC slice 全表
  查不到。推断从
  onyx-v-oss DTS 提取、
  binding/ID/provider 先行
  分步验。
  本地对照：qnoc-tuna/
  icc-rpmh 样本级已知且在
  L0 89 件闭包内，但节点
  ID/links/BCM/LLCC slice
  与 consumer 清单未采集、
  三代数值不套 SM8735；
  suspend 默认禁用，
  sleep bucket/ACTIVE_ONLY
  只登记不实施，
  TAG_ALWAYS/v5 未核
  不得写进草案当已支持；
  onyx-v-oss 未核未采用、
  提取非实施授权，
  L0 vendor 闭包路线不变。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补 SCM/secure
  monitor 深查一线，与 QUP
  深查、remoteproc 深查
  维持三线并行，回传后
  核对、落盘、批量记账
  并补下一条。

## 增补（2026-12-25 下午，QUP I2C/SPI/UART 深查线回传）

- 范围：伊蕾娜 QUP 深查结论
  已落盘（QUP_DEEP），
  结论总数 75→76 份；
  转达、本地未独立复核原文。
  她以研究包 682 条目版为
  基准。与既有 interconnect/
  QUP 概览及 DMA 深查互补、
  不覆盖原件。三门、探针
  NO-GO、UNVERIFIED 禁刷
  不变；下批批量记账入包。
- **QUP 深查**：QUPv3 wrapper
  qcom,geni-se-qup 每 wrapper
  8 SE，qcom-geni-se +
  i2c/spi/serial 驱动，SE
  firmware 定协议（I2C Master
  Hub 例外）。SE 所有权由 TZ
  QUPAC policy 决定，DT
  status/compatible/pinctrl
  不能改归属，non-AP SE 访问
  external abort/TZ panic。
  FIFO PIO 与 GPI/GSI DMA
  分开、I2C 32B 阈值切 DMA，
  ICC 投票 qup-core/config/
  memory，UART console deep
  idle RX 坑，TLMM I2C13
  bias-pull-up 2200。转达
  重要更正称 onyx SoC 代号
  是 kera 不是 tuna
  （kera-qupv3.dtsi、kera
  2 wrapper 16 SE、Debug
  UART SE13/HS UART SE5），
  tuna 与 SM8735 对应查不到；
  onyx SE 表 overlay、Debug
  UART GPIO、QUPAC 表、
  ABL/Gunyah 下 SE 归属
  查不到。
  本地对照（本地口径优先）：
  本地 vendor 供应商命名为
  tuna 系（gcc_tuna/
  dispcc_tuna/gpucc-tuna/
  tcsrcc-tuna、qnoc-tuna、
  pinctrl-msm/tuna），且
  gpucc-tuna 另有 kera/sun
  同族变体，tuna 与 kera
  本地并存、关系未判别；
  转达 kera 更正未本地复核，
  不改本地 tuna 登记、不把
  kera 认定为 SM8735 代号
  定版，kera SE 表/UART
  地址不套写 onyx。本地仅
  SE4 SPI 触控（GPI-only）/
  SE11 I2C 两样本点，eSE
  占用未判明，FIFO 须逐 SE
  核 bAllowFifo；vendor
  spi_msm_geni 与主线
  spi-geni-qcom 不同驱动
  不得混同。onyx-v-oss 未核
  未采用、非实施授权，L0
  vendor 闭包、触控 L0 OUT/
  L1 预备不变。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补 RPMh RSC/
  cmd-db 深查一线，与
  remoteproc 深查、SCM 深查
  维持三线并行，回传后
  核对、落盘、批量记账
  并补下一条。

## 增补（2026-12-25 下午，SCM/secure monitor 深查线回传）

- 范围：伊蕾娜 SCM 深查结论
  已落盘（SCM_DEEP），
  结论总数 76→77 份；
  转达、本地未独立复核原文。
  她以研究包 683 条目版为
  基准。与既有 remoteproc/
  SCM 概览 §2 互补、
  不覆盖原件。三门、探针
  NO-GO、UNVERIFIED 禁刷
  不变；下批批量记账入包。
- **SCM 深查**：SCM binding
  三代齐（8550 2023-02-08、
  8650 2023-12-07、8750
  2024-11-05），compatible
  qcom,scm-sm8550 等 +
  qcom,scm fallback。2026
  generic PAS（qcom_scm_pas/
  qcom_pas，SCM backend 与
  OP-TEE TEE bus 并存），
  assign_mem、qcom_pas_
  is_available probe，SCM
  transport 与 PAS/assign_mem
  分层。assign_mem 做
  HLOS↔子系统 VMID 转移，
  8750 FastRPC remote heap/
  LPASS ADSP_HEAP reusable
  CMA 先例，VMID32 扩展
  2026-12。secure IO 走
  MMIO allowlist，secure-
  boot/debug 受限（QCM2290
  EUD 先例）。SM8735/tuna
  SCM compatible、PAS ID/
  VMID/secure IO allowlist
  查不到；转达称 onyx
  auto-platform 为 sun
  （sun_gki_defconfig，BSP），
  tuna 与 8735 对应查不到。
  推断 DT 先 compatible/
  clocks/dload/reserved-
  memory/vmid，is_available
  逐个探 PAS（modem/VIDEO/
  IPA/ADSP/CDSP/GPU zap/
  WCSS/MPSS），QSEECOM
  单独验。
  本地对照：vendor qcom-scm
  已在 L0 89 件闭包内且
  alias 命中（qcom,scm、
  tee-shared-memory-bridge），
  形态样本级已知；但
  SM8735 compatible、PAS ID/
  VMID/carveout/secure IO
  allowlist 未采集，三代
  数值与 8750 heap 先例
  不套 SM8735。本地 vendor
  q6v5_pas 与主线 generic
  PAS 不同实现不得混同，
  is_available 逐个探 PAS
  未定版、未授权真机探测，
  探针判读不依赖 PAS。
  平台代号本地口径优先：
  vendor 命名 tuna 系且
  gpucc-tuna 另有 kera/sun
  变体，tuna/kera/sun 并存
  关系未判别，转达 sun
  线索不改本地登记、不
  认定代号定版，onyx-v-oss
  未核未采用、非实施授权。
  dload 偏移确认前禁用、
  QSEECOM allowlist、指纹
  排除、H-PD-2 BLOCKED、
  音频 L2 OUT、基带六门
  不变；EL1 推断非实测，
  Mu PAS 转发未确认，
  L0 vendor 闭包不变。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补 cpuidle/AOSS
  深查一线，与 remoteproc
  深查、RPMh 深查维持
  三线并行，回传后核对、
  落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，remoteproc 深查线回传）

- 范围：伊蕾娜 remoteproc
  深查结论已落盘
  （REMOTEPROC_DEEP），
  结论总数 77→78 份；
  转达、本地未独立复核原文。
  她以研究包 684 条目版为
  基准核对。与既有
  remoteproc/SCM 概览 §1
  互补、不覆盖原件。三门、
  探针 NO-GO、UNVERIFIED
  禁刷不变；下批批量记账入包。
- **remoteproc 深查**：
  PAS ID 通用表 ADSP 1/
  CDSP 18/MPSS 4，DTB
  co-firmware 36/37/38
  （源码依据）；8550/8650/
  8750 差异在 memory-
  region/assign/power-
  domain/IOMMU stream/
  carveout，8550 DTB
  co-firmware 成熟、
  assign ABI 写错 EINVAL。
  SMP2P entry 状态机
  （ready/handover/stop-
  ack/sysmon-ack/ping），
  SMP2P v2+irqchip-state
  2026-03-15，late-attach
  probe 2026-10 系列。
  零售先例 ishtar（8550）
  ADSP+modem、Pad 3
  （8750）ADSP stop/
  attach/restart（Gunyah
  下），8650/8750 CDSP/
  MPSS 零售整链查不到。
  SM8735/tuna compatible、
  PAS ID 实测、carveout、
  iommus、power-domain、
  Gunyah VM 配置查不到；
  推断先 carveout/binding/
  driver data 骨架，
  ADSP→CDSP→MPSS，
  attach/lite shutdown/
  SoCCP attach 分步。
  本地对照：vendor 加载链
  q6v5_pas+q6v5+mdt_
  loader+qcom-scm+
  rproc_qcom_common 与
  固件名/dtb 段集样本级
  在册，但 PAS ID/carveout/
  region/power-domain/
  iommus 未采集，通用表
  数值不套写定版；UEFI
  交接 ADSP 状态未知，
  不假设冷启动/early-/
  late-attach 任一。基带
  六门、rmtfs 命中 0、
  H-PD-2 BLOCKED、音频
  L2 OUT、R-070 未满足
  不变，推断只登记非实施
  授权；tuna/kera/sun
  关系未判别、onyx-v-oss
  未核未采用，EL1 推断
  非实测，L0 vendor
  闭包不变。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补 SMEM/IPCC/
  SMP2P 深查一线，与
  RPMh 深查、cpuidle/AOSS
  深查维持三线并行，回传后
  核对、落盘、批量记账
  并补下一条。

## 增补（2026-12-25 下午，RPMh/cpuidle/SMEM 三深查线回传）

- 范围：伊蕾娜 RPMh、cpuidle/
  AOSS、SMEM 三条深查结论
  已落盘（RPMH_DEEP、
  CPUIDLE_AOSS_DEEP、
  SMEM_DEEP），结论总数
  78→81 份；转达、本地未
  独立复核原文。她以研究包
  686 条目版为基准核对。
  与既有 RPMh、cpuidle、
  AOSS/QMP、SMEM/IPCC/
  SMP2P 概览互补、不覆盖
  原件。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **重要更正（转达）**：
  onyx-v-oss Makefile 显示
  tuna 是 onyx base DT
  （tuna.dtb/tuna7.dtb +
  onyx-sm8735-overlay.dtbo，
  CONFIG_ARCH_TUNA），kera
  为 vendor 侧（kera-*
  boards、kera-qupv3.dtsi）。
  此前「kera 非 tuna」修正
  为 tuna base + onyx
  overlay、kera 数据供参考。
  本地对照：与本地 tuna 系
  供应商命名同向、登记不改；
  onyx-v-oss 未核未采用，
  不认定代号定版、不套写
  kera 数值，旧文档「关系
  未判别」以本更正为最新
  转达口径。
- **RPMh 深查**：RSC v3/v4、
  TCS ACTIVE/SLEEP/WAKE、
  cmd-db no-map、readback
  write-only/XOB hang；
  kera cmd-db 0x81c60000
  0x20000；8735/tuna RSC
  compatible/TCS 查不到。
  本地对照：供应商样本级
  已知，资源 ID/RSC/TCS/
  cmd-db 区域未采集，kera
  数值只参考不套写，UEFI
  路径 cmd-db 保留未核，
  suspend 默认禁用不变。
- **cpuidle/AOSS 深查**：
  cpuidle-psci+OSI、
  suspend-param、QMP side
  channel、CXSD/AOSD 深睡
  为投票清零结果、
  qcom_stats residency
  验收；sync_state/xo.lvl/
  LLCC ways 坑；8735
  idle-states/AOSS 数据
  查不到。本地对照：样本
  OSI/suspend-param 原值
  已登记、U1 未证，不得称
  完全未知；qcom_stats 未
  采集、未入 G6 清单，
  L0 深 idle 关、suspend
  默认禁用不变。
- **SMEM 深查**：qcom,smem+
  TCSR hwlock3、IPCC、
  SMP2P v2 irqchip-state
  early-attach、EL1
  stage-2/XPU；kera SMEM
  0x81d00000 2MiB no-map；
  tuna/onyx SMEM/IPCC/
  SMP2P 表、Gunyah
  assignment 查不到。本地
  对照：样本 smem_region@
  81d00000 2MiB no-map
  与 kera 数值一致，样本级
  登记不套写定版；EL1
  可见性未验、交接状态
  未知，边表/assignment
  未采集，单写者所有权
  未定版不默认接管。
- 总览不变：瓶颈仍在每代专属
  数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；
  vendor 闭包+UEFI 探针
  路线与真机三步不变。
  伊蕾娜已补 watchdog/
  hwspinlock、SPMI、RTC/
  TCSR 三线深查维持并行，
  回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 下午，RTC/TCSR 深查线回传）

- 范围：伊蕾娜 RTC/TCSR 深查结论已落盘
  （RTC_TCSR_DEEP），结论总数 81→82 份；
  转达、本地未独立复核原文。她以研究包
  690 条目版为基准核对。与既有 RTC、TCSR
  概览互补、不覆盖原件。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；下批批量记账入包。
- **RTC/TCSR 深查**：8550/8650 PMK8550
  rtc@6100（qcom,pmk8350-rtc fallback）、
  alarm 0x6200 IRQ wakeup-source，8750
  PMIC RTC 查不到；alarm 所有权分化（X1E
  ADSP 占需 qcom,no-alarm、Glymur 走
  pmic_glink relay、ishtar 未验）；offset
  三路 SDAM nvmem cell/UEFI RTCInfo/
  allow-set-time，写错双系统漂移；clkref
  8550/8650 TCSRCC、8750 TLMM，dload
  offset 逐代不同；onyx tuna PMIC 线索
  tuna-pm7550ba/tuna-pmic-overlay/
  tuna-pmiv0108、pm8550ve_f/pmk8550_sdam；
  tuna/onyx RTC compatible/SID/IRQ/offset、
  TCSR compatible/clkref 查不到。本地对照：
  pmk8550 形态样本级已知，但 RTC 节点/SID/
  IRQ/offset 未登记、可读性未知，不得套写
  8550/8650 数值；alarm 归属未验、no-alarm
  退路未实施、offset 策略未定版、DXE 写面
  未排除，suspend 默认禁用、关机闹钟未立项
  不变；tcsrcc-tuna 样本级已知、clkref 与
  dload 偏移未登记、download mode 禁用
  不变；pm7550/pmiv 与 pmk8550 关系未判别，
  onyx-v-oss 未核未采用。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor
  闭包+UEFI 探针路线与真机三步不变。伊蕾娜
  已补 PMIC ADC/temp-alarm 深查一线，与
  watchdog/hwspinlock、SPMI 深查维持三线
  并行，回传后核对、落盘、批量记账并补
  下一条。

## 增补（2026-12-25 下午，SPMI/PMIC arbiter 深查线回传）

- 范围：伊蕾娜 SPMI 深查结论已落盘
  （SPMI_DEEP），结论总数 82→83 份；
  转达、本地未独立复核原文。她以研究包
  690 条目版为基准核对。与既有 SPMI
  概览互补、不覆盖原件。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；下批批量记账入包。
- **SPMI 深查**：spmi-pmic-arb
  v3/v5/v7/v8，APID/PPID 映射由固件表
  决定、DT 只给 compatible/reg/ee/
  channel/SID；写非 APPS EE 外设整机
  access permission violation 崩溃，
  IRQ owner 不对 ENODEV；EL1 零售先例
  ishtar8550/caihong8650/erhai8750
  子设备 probe（PON/GPIO/VADC/
  temp-alarm/eUSB2 repeater）；SID
  逐板不同（PMK8550 SID0、PM8550VE
  ishtar5/MTP8、PMIH0108 SID7）不可
  照抄；onyx PMIC 线索 PMK8550/
  PM8550VE/PM7550BA/PMIV0108、
  tuna-pmic-overlay；onyx SID/EE/
  arbiter 版本、Gunyah SPMI MMIO
  assignment 查不到。本地对照：
  pmk8550 形态与 pon/vadc/temp-alarm/
  pwm/flash 子节点样本级在册，但
  SID/APID/EL1 未采集未验、数值不套写，
  DTS 分级未实施、未试写；PM7550/
  PMIV/PM8550VE 与 pmk8550 关系未
  判别，onyx-v-oss 未核未采用，EL1
  推断非实测、探针未假设 EL2，L0
  vendor 闭包不变。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor
  闭包+UEFI 探针路线与真机三步不变。伊蕾娜
  已补 PMIC PON/GPIO/SDAM 深查一线，与
  watchdog/hwspinlock、PMIC ADC/temp
  深查维持三线并行，回传后核对、落盘、
  批量记账并补下一条。

## 增补（2026-12-25 下午，watchdog/hwspinlock 深查线回传）

- 范围：伊蕾娜 watchdog/hwspinlock 深查
  结论已落盘（WATCHDOG_HWSPINLOCK_DEEP），
  结论总数 83→84 份；转达、本地未独立
  复核原文。她以研究包 692 条目版为基准
  核对。与既有 watchdog、hwspinlock
  概览互补、不覆盖原件。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；下批批量记账入包。
- **watchdog/hwspinlock 深查**：
  8550/8650/8750 Gunyah SMC-only
  watchdog，usable qcom,kpss-wdt 节点
  读 MMIO external abort 且抑制 SMC
  注册，DT 先 status=reserved；
  GUNYAH_WATCHDOG v7.2、UID 判定、
  reserved 节点姿势 2026-10/11 落地
  8650/8750；hwspinlock SMEM lock3、
  TCSR mutex hwlock@1f40000
  （8550/8650），bust 2024 合入，
  owner ID 硬编码 APPS=1、双 OS
  同身份互放风险；推断 onyx 先
  reserved+SMC STATUS 探活再受控
  试 MMIO 不可反序；tuna/onyx
  watchdog compatible/reg/IRQ、TCSR
  mutex、Gunyah UID 查不到。本地
  对照：样本 CONFIG_QCOM_WDT 未设、
  watchdog 状态未知已登记、reserved
  未实施，探针回退不依赖 watchdog、
  第二段 panic= 秒数不变；vendor
  qcom_hwspinlock 在 L0 89 件闭包内、
  HWSPINLOCK_QCOM 未设，TCSR mutex
  未登记、hwlock@1f40000 不套写，
  smem_host_id 未采集、SSR/bust
  未验，单写者所有权未定版不默认
  接管；EL1 推断非实测，顺序推断
  非实施授权，onyx-v-oss 未核未采用。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor
  闭包+UEFI 探针路线与真机三步不变。伊蕾娜
  已补 PMIC LPG/LED/flash 深查一线，与
  PMIC ADC/temp、PON/GPIO/SDAM 深查
  维持三线并行，回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 下午，PMIC ADC/temp-alarm 深查线回传）

- 范围：伊蕾娜 PMIC ADC/temp-alarm 深查
  结论已落盘（PMIC_ADC_TEMP_DEEP），
  结论总数 84→85 份；转达、本地未独立
  复核原文。她以研究包 693 条目版为基准
  核对。与既有 ADC、temp-alarm 概览
  互补、不覆盖原件。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；下批批量记账入包。
- **PMIC ADC/temp-alarm 深查**：
  Gen3 ADC（qcom-spmi-adc5-gen3）+
  ADC_TM 主线、SDAM+PBS immediate
  read，Gen4 2026-11 v2 未合入、
  8750 Gen3 master+Gen4 slave 混合；
  temp-alarm stage2 部分 revision
  强制保留、DT critical 不能覆盖，
  父节点 disabled 则 zone 静默缺席；
  io-channels 缺失 deferred probe
  先例，report-only 95/115 trip 姿势；
  tuna PMIC 全表（源码依据）PMK8550
  SID0 vadc@9000 Gen3、PMXR2230
  SID1、PM8550VS_D3/VE_F5/VS_G6、
  PMD802X4、PM7550BA7、PMR735D10、
  PM8010 12/13，tuna-thermal trip
  95/115/145；PMXR2230/PMD802X
  compatible、8735 PBS SDAM 数、
  onyx thermistor 表查不到。本地
  对照：vadc@9000 Gen3、temp-alarm
  14+2 区与 trip 95/115/145、PMIC
  名称面样本级同向，但 SID 未采集
  不套写、7 区 disabled 超集装配未
  逐颗核、本机 zone 对账未完成，
  revision 未登记、145 °C trip 与
  stage2 关系未验，io-channels 未核
  清洗未实施、report-only 未定版，
  SDAM 拓扑未采集、thermistor 换算
  标定未做，onyx-v-oss 未核未采用。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor
  闭包+UEFI 探针路线与真机三步不变。伊蕾娜
  已补 PMIC MPP/WLED/charger 深查一线，
  与 PON/GPIO/SDAM、LPG/LED 深查
  维持三线并行，回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 下午，PMIC PON/GPIO/SDAM 深查线回传）

- 范围：伊蕾娜 PMIC PON/GPIO/SDAM 深查
  结论已落盘（PON_GPIO_SDAM_DEEP），
  结论总数 85→86 份；转达、本地未独立
  复核原文。她以研究包 695 条目版为基准
  核对。与既有 PON、PMIC GPIO、SDAM
  概览互补、不覆盖原件。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；下批批量记账入包。
- **PMIC PON/GPIO/SDAM 深查**：
  reboot reason 现代路径 PMK8550 SDAM
  nvmem cell（pmk8550_sdam_2 @0x7100
  reboot-reason@48 bits1-7）+
  nvmem-reboot-mode，PON spare 为
  旧路径两者别双写；mode-* 写错 PON
  探针 -17/sysfs 重复先例，lemans
  PSCI PSCRR 与 nvmem 冲突需 CONFIG
  同步；PMIC GPIO6 音量键混合接法
  （ishtar/erhai 互换），egpio 为
  TLMM 所有权、remote-owned 未合入、
  reserved-ranges 为当前手段；SDAM
  cell 跨 OS 共享（reboot/RTC offset/
  charge limit），只读诊断先行；
  tuna PON/SDAM cell 细节、onyx
  reboot reason 实际落点查不到。本地
  对照：pon_hlos@1300/pwrkey 与
  pon-log/LPG nvmem 样本级已知，但
  SDAM cell 落点未登记、转达数值不
  套写，固件读取位置未知、权威写入者
  未定版不写任何一路，探针回退不依赖
  reboot reason；PSCRR/mode-* 配置
  状态未采集、验收看启动落点；按键未
  逐键登记、GPIO6 不套写，远程归属
  清单未采集、留空未定版；reboot/RTC
  offset/charge-limit 所有权均未
  定版、未实施 SDAM 写入，onyx-v-oss
  未核未采用。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor
  闭包+UEFI 探针路线与真机三步不变。伊蕾娜
  已补 reserved-memory/carveout 深查
  一线，与 LPG/LED、MPP/WLED/charger
  深查维持三线并行，回传后核对、落盘、
  批量记账并补下一条。

## 增补（2026-12-25 下午，PMIC LPG/LED/flash 深查线回传）

- 范围：伊蕾娜 PMIC LPG/LED/flash 深查
  结论已落盘（LPG_LED_FLASH_DEEP），
  结论总数 86→87 份；转达、本地未独立
  复核原文。她以研究包 697 条目版为基准
  核对。与既有 LPG、LED/flash 概览
  互补、不覆盖原件。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；下批批量记账入包。
- **PMIC LPG/LED/flash 深查**：
  tuna flash 不在 PM8550 本体而在
  PMXR2230（SID1，flash_led@ee00，
  4 通道），LPG 入口 PMK8550 两通道
  PWM 无 LED 子节点、无 pattern 描述，
  tuna 三文件无 pwm/lpg 节点；pattern
  为 PMIC 自治播放，UEFI 交接 PWM
  通道残留运行有实测、probe 不清已
  启用通道，跨重启存活查不到；电流
  三层取最小（硬钳位 torch 500 mA/
  通道、flash 1.5 A/通道单 LED
  ≤2 A、timeout ≤1.28 s），tuna
  基础值是模块上限、onyx 板级覆写
  查不到不得当零售值；零售启用滞后
  （ishtar/erhai 未描述、Tab S9 只测
  torch 未合入）；LED 颗数/channel
  映射、PMK8550 pattern 查不到。本地
  对照：flash 节点 pmxr2230@1/
  flash_led@ee00 样本级同向但 SID
  未采集不套写；LPG 本地样本为
  pmxr2230 led-controller RGB 子节点
  与转达 PMK8550 入口不一致、两说
  并存不裁决，装配未证、与 AW21024
  重叠未判别；nvmem lpg_chan_sdam/
  lut_sdam 已登记，通道所有权未划分、
  未实施写入；板级覆写本地样本 dtbo
  已登记（通道 0+3、flash/torch 均
  300 mA、torch 5 s 降 150 mA），
  丢 overlay 禁止点亮不变，LED 颗数
  未登记、主线匹配未验，onyx-v-oss
  未核未采用。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor
  闭包+UEFI 探针路线与真机三步不变。伊蕾娜
  已补 CMA/ION heap 深查一线，与
  MPP/WLED/charger、reserved-memory
  深查维持三线并行，回传后核对、落盘、
  批量记账并补下一条。

## 增补（2026-12-25 下午，PMIC MPP/WLED/charger 深查线回传）

- 范围：伊蕾娜 PMIC MPP/WLED/charger 深查
  结论已落盘（MPP_WLED_CHARGER_DEEP），
  结论总数 87→88 份；转达、本地未独立
  复核原文。她以研究包 697 条目版为基准
  核对。与既有 MPP/AMUX、WLED、
  charger/FG 概览互补、不覆盖原件。
  三门、探针 NO-GO、UNVERIFIED 禁刷
  不变；下批批量记账入包。
- **PMIC MPP/WLED/charger 深查**：
  MPP 否定维持（binding 停旧 8xxx、
  无 PM8550 家族 compatible 不预留），
  AMUX 正道 ADC5 Gen3、坏通道拖垮
  VADC probe、Gen4 合并查不到；WLED
  非目标（binding 止 PM8150L、onyx
  链内无 wled），AMOLED regulator
  两套最终都禁用、面板电源未明前不
  启用；charger/battmgr=固件状态机+
  pmic-glink、AP 只是客户端，固件
  property 语义漂移禁止跨机型抄 ID
  表；onyx vendor 不用 battmgr
  （battery_charger disabled，走
  Xiaomi MCA+SC8581 电荷泵+
  BQ27Z561+SMB1500 双路），主线
  battmgr 与 MCA 互斥、第一阶段只读、
  90W 非目标；修正 PM8010_M 最终
  disabled、PM8010_N 未见禁用。本地
  对照：vendor pinctrl-spmi-gpio/mpp
  形态样本级已知但 mainline 节点未验
  不预留，adc5-gen3 已登记、通道清洗
  未实施；DCS 背光已登记、面板电源轨
  未采集未定版；charger_pd/PDR 已
  登记、H-PD-2 BLOCKED，属性语义
  未知待只读枚举；MCA/sc8581/
  bq27z561 样本级一致，SMB1500 本地
  未登记、buck 本体未知不套写，快充
  OUT、battery-guard 未武装不变；
  pm8010{m,n}_tz 已登记、M/N status
  未逐颗核，zone 对账未完成。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor
  闭包+UEFI 探针路线与真机三步不变。伊蕾娜
  已补 pinctrl sleep/wakeup 深查一线，
  与 reserved-memory、CMA/ION heap
  深查维持三线并行（CMA 线她已确认
  接下），回传后核对、落盘、批量记账
  并补下一条。


## 增补（2026-12-25 下午，reserved-memory/carveout 深查线回传）

- 范围：伊蕾娜
  reserved-memory/carveout
  深查结论已落盘（RESERVED_MEMORY_DEEP），结论总数
  88→89 份；转达、本地未独立复核原文。她以研究包
  698 条目版为基准核对。三门、探针
  NO-GO、UNVERIFIED
  禁刷不变；下批批量记账入包。
- **reserved-memory/carveout
  深查**：UEFI 与 DT 两层叠加（UEFI 定
  System RAM 全集、DT
  /reserved-memory 再
  carve，/memory 丢弃、memreserve
  删除）；最危险形态为 UEFI 报
  Conventional+DT
  漏节点，TZ/hypervisor/XPU 段当普通
  RAM、压力下 external abort/挂死无
  oops；reusable+assign_mem
  冲突（ADSP FastRPC remote heap
  reusable，probe 整区 assign 未先摘
  CMA 页触碰 abort/stall，SM8750
  同模式）；tuna 清单完整近 SM8750
  细粒度，三静态
  reusable（qdss/trust_ui/oem_vm）+大批动态
  heap，PIL 平移 mpss
  0x88100000、cdsp
  0x98900000、adspslpi
  0x9a300000 与三代均不同；tuna 无
  splash/rmtfs_mem/spss/spu/hwfence，onyx
  UEFI map 数值查不到不得用 8550/8650
  填空。本地对照：样本基底 /memory
  全零、reserve map 为空同向，运行时 FDT
  未采集；no-map 段已登记但 UEFI
  内存图标记未验（R-055）；reusable
  池形态同类、assign 顺序未采集，H-PD-2
  BLOCKED 不变；三静态 reusable 与
  PIL 三地址与本地样本表逐项一致（含 dtbo
  oem_vm 缩容 56 MiB+shm
  修正），样本≠本机；口径修正 splash 在 dtbo
  fragment@111
  注入（0xfc800000+43
  MiB）、基底无，不得称 onyx 无 splash
  区，其余缺项同向，onyx-v-oss 未核未采用。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC
  所有权；vendor 闭包+UEFI
  探针路线与真机三步不变。伊蕾娜已补
  timer/clocksource 深查一线，与
  CMA/ION heap、pinctrl
  sleep/wakeup
  深查维持三线并行，回传后核对、落盘、批量记账并补下一条。


## 增补（2026-12-25 下午，pinctrl sleep-state/wakeup 深查线回传）

- 范围：伊蕾娜 pinctrl sleep-state/wakeup
  深查结论已落盘（PINCTRL_SLEEP_WAKEUP_DEEP），结论总数
  89→90 份；转达、本地未独立复核原文。她以研究包
  700 条目版为基准核对。三门、探针 NO-GO、UNVERIFIED
  禁刷不变；下批批量记账入包。
- **pinctrl sleep-state/wakeup 深查**：近代 mainline
  不是每外设 default+sleep，SoC 绝大多数单 default，
  成对主要 CCI 与 SDC2，定义 sleep ≠ 切换、须驱动调
  pinctrl_pm_select_sleep_state()，缺 sleep
  只漏电悬空；推断 8550/8650/8750 TLMM 大概率未挂
  msm_pinctrl_dev_pm_ops、hog 双态 suspend
  不自动切（.pm 原文查不到，不得定版 onyx 行为）；
  TLMM wake 经 dedicated SPI+PDC、summary 非
  wake，PDC 8550 v3.0、8650/8750 v3.2
  secondary mode，egpio enable1=APPS/0=remote、
  remote-owned 未合入；onyx 原文 tuna TLMM
  qcom,tuna-tlmm reg 0x0f000000、irq SPI208、
  wakeup-parent pdc，gpios-reserved
  <54 4 5 6 7 82 83> 与 QUP 重叠在用、语义 ≠
  不可用不可直译 ranges，PDC qcom,tuna-pdc
  ranges 36 三元组 port≠GPIO；vendor 双态完整
  active/sleep，NFC gpio55/114/115 无
  wakeup-source 不能宣称唤醒，PMIC GPIO 只有
  default。本地对照：suspend L2/G6 默认禁用、s2idle
  pin 形态未采集，只登记不实施；本地样本 PDC
  qcom,tuna-pdc 形态与 reg 已登记，但版本/mode
  未登记不套写，pdc-ranges 长表未转录；TLMM
  reg/SPI208/gpios-reserved 清单本地未逐项转录复核，
  保留清单仍未明、碰 reserved pin XPU 级不变；
  NFC 三线与双态 pinctrl 本地离线样本一致，但
  ST21NFC 与 qcom,sn-nci 不匹配、装配未知，NFC
  后置、L0 OUT 不变，双态存在不构成可用/可唤醒证据。
- 总览不变：瓶颈仍在每代专属数据、firmware
  再分发与 TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI
  探针路线与真机三步不变。伊蕾娜已补 USB
  gadget/configfs 深查一线，与 CMA/ION heap、
  timer/clocksource 深查维持三线并行，回传后核对、
  落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，CMA/ION/dmabuf heap 深查线回传）

- 范围：伊蕾娜 CMA/ION/dmabuf heap 深查结论已落盘
  （CMA_ION_HEAP_DEEP），结论总数 90→91 份；转达、本地未
  独立复核原文。她以研究包 702 条目版为基准核对。三门、
  探针 NO-GO、UNVERIFIED 禁刷不变；下批批量记账入包。
- **CMA/ION/dmabuf heap 深查**：mainline heap 极简
  system+default_cma_region+每 reusable
  shared-dma-pool 同名 heap，无 system-uncached
  合并、无 qcom,secure-heap、无 gunyah heap，ION
  已移除；camera/GPU/video/display 全 SMMU 后不需
  CMA/secure heap，iris secure stream 不存在、
  Widevine L1 无整链；mainline 无 gunyah driver，
  零售 ACK /dev/gunyah 只 protected VM，RM parcel
  与 SCM assign 两路勿混；onyx 原文 tuna system_cma
  36 MiB default，cdsp_eva4/va_md16/vm_comm8/
  adsp12/cdsp_secure72/display200/qseecom20/ta20
  全 reusable，两 include 原文查不到；reusable
  remote 整区 assign 页仍 allocator 硬锁，改
  no-map 或先 claim，onyx 照抄正中。本地对照：动态池
  数值与本地样本表逐项一致（linux,cma 36 MiB 等八池
  全 shared-dma-pool reusable），样本≠本机、运行时
  落位与 overlay 增量仍开；mainline heap 清单未定版、
  vendor 池不照搬，assign 顺序未采集、claim/no-map
  改法未定版未实施，H-PD-2 BLOCKED 不变，EL1 推断
  非实测，onyx-v-oss 未核未采用。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜已补 SDC/microSD 深查一线，
  与 timer/clocksource、USB gadget 深查维持三线并行，
  回传后核对、落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，timer/clocksource 与 USB gadget/configfs 深查线回传）

- 范围：伊蕾娜 timer/clocksource 与 USB gadget/configfs
  两深查结论已落盘（TIMER_CLOCKSOURCE_DEEP、
  USB_GADGET_CONFIGFS_DEEP），结论总数 91→93 份；转达、
  本地未独立复核原文。她以研究包 703 条目版为基准核对。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变；下批批量记账入包。
- **timer/clocksource 深查**：三代 arm,armv8-timer 四 PPI
  13/14/11/10，tuna 第 4 位 12 非 10、mask 8、clock
  19200000，memtimer frame0 启用，onyx 零覆写；PPI12
  语义异常（顺序 hyp-phys vs 标准 hyp-virt）不可照抄、
  不可未测改 10，EL1 virt11 不影响、KVM/EL2 必踩；
  19.2 MHz QTimer 56 位 DSP 不停，CNTFRQ/CNTVOFF
  查不到勿默认 0；suspend CNTPCT 冻结/offset/wakeup
  查不到，分工 PDC 短时、RTC 长时、PPI tick。本地对照：
  样本 timer PPI 13/14/11/12 与 19.2 MHz 逐项一致、
  草案写 12 标注禁止改 10，mem frame0 启用本地一致
  （帧数口径小异未裁决）；CNTFRQ/CNTVOFF/冻结本地未
  采集，suspend 默认禁用、RTC offset 未定版，EL1 推断
  非实测，onyx-v-oss 未核未采用。
- **USB gadget/configfs 深查**：三代 DWC3+HS eUSB2+SS
  QMP+PMIC-GLINK/UCSI role，gadget 非障碍、分水岭
  role/glue/VBUS，peripheral 最稳，零售 HS 先例、SS
  gadget 实测查不到；configfs ACM/ECM/NCM/RNDIS/mass/
  ffs，MTP 走 ffs+umtprd，pullup 先 bind；suspend
  插拔 GLINK/UCSI 时序、修复合入查不到；onyx HS
  peripheral/OTG 非 SS/DP，overlay high-speed 禁 QMP，
  kera 数值不可抄；门序 G0 QMP disabled→G2 ACM+NCM
  HS→G3 UCSI→G4 host→G5 s2idle。本地对照：L0 闭包
  dwc3-msm 与 gadget/NCM/ACM config =y 同向，探针强
  标记 gadget+SSH 不变，运行时零验证；实机 FDT hsphy
  okay、ssphy disabled 与 HS 形态一致，L0 NCM 跑 USB2
  不依赖 SS PHY，DP 非目标；suspend 默认禁用、H-PD-2
  BLOCKED 不变，repeater 映射未逐项转录，onyx-v-oss
  未核未采用。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜已补 I3C、QRTR/QMI 两线，
  与 SDC/microSD 深查维持三线并行，回传后核对、落盘、
  批量记账并补下一条。

## 增补（2026-12-25 下午，SDC/microSD 深查线回传）

- 范围：伊蕾娜 SDC/microSD 深查结论已落盘
  （SDC_MICROSD_DEEP），结论总数 93→94 份；转达、
  本地未独立复核原文。她以研究包 704 条目版为基准核对。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变；下批批量记账入包。
- **SDC/microSD 深查**：onyx 中国/国际版均无 microSD、
  SDC2 disabled 非目标，规格/DT/引脚三重互证、无改 DT
  路径，tuna sdhc_2 disabled、mtp 启用段注释、onyx 未
  引用；三代 SDCC v5 binding/驱动成熟，差异 DT/板级/
  level，caps 禁 SDR 根源 RCG 取整超频、移除逐版核；
  CQ/HS400 驱动齐零售无落点、supports-cqe 不写
  microSD；UHS/DLL/电源/CD/suspend 坑仅登记。onyx
  原文 sdhc2 reg 0x8804000、IRQ 207/223、OPP 100/202、
  无电源/CD/pinctrl，mtp 注释电源/cd39 不生效，CMD
  gpio51 被 mi_t1 占用。本地对照：fstab 8804000.sdhci
  残留条目与 OPP 100/202 样本同向，残留条目不作有槽
  证据；IRQ/时钟/DLL/引脚未逐项转录，SdccDxe 绑定
  对象仍未知，L0 UFS IN、SDC2 不立项不变，onyx-v-oss
  未核未采用。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜已补 ramoops/pstore 一线，
  与 I3C、QRTR/QMI 深查维持三线并行，回传后核对、落盘、
  批量记账并补下一条。

## 增补（2026-12-25 下午，I3C 深查线回传）

- 范围：伊蕾娜 I3C 深查结论已落盘
  （I3C_DEEP），结论总数 94→95 份；转达、
  本地未独立复核原文。她随后确认研究包 708 条目版为准。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变；下批批量记账入包。
- **I3C 深查**：`i3c-qcom-geni` v8（2026-12-21）未合入、
  binding 质疑未决，master/SDR-only PIO、无 IBI/Hot/HDR，
  legacy I2C 走 SE-DMA、GPI 不支持；QUPv3 GENI SE 固件
  形态、IBI_C 不初始化 SDR 不通，TZ QUPAC 决定 SE 归属、
  onyx 分配查不到；零售触控 SPI 主、I3C 查不到，传感器
  SSC 在 DSP、AP 走 QMI；onyx AP 无 I3C 节点/从/pinctrl，
  vendor binding 示例非实例过不了 validate，QUP 分配
  se4_spi novatek、charger se11、NFC se0。本地对照：
  NT38771 SPI SE4 GPI-only 与 SE11 I2C 两样本点同向，
  NFC gpio55/114/115 一致但 ST21NFC 与 `qcom,sn-nci`
  不匹配、后置不变，H-PD-2 BLOCKED、QUPAC 未采集、
  不默认改派 SE，I3C 非 bring-up 前置、未立项，
  onyx-v-oss 未核未采用。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜已补 kdump/crash 一线，
  与 QRTR/QMI、ramoops/pstore 深查维持三线并行，
  回传后核对、落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，ramoops/pstore 深查线回传）

- 范围：伊蕾娜 ramoops/pstore 深查结论已落盘
  （RAMOOPS_PSTORE_DEEP），结论总数 95→96 份；转达、
  本地未独立复核原文。结论未明示基准版，她随后确认
  研究包 710 条目版为准。三门、探针 NO-GO、UNVERIFIED
  禁刷不变；下批批量记账入包。
- **ramoops/pstore 深查**：tuna 静态固定非 dynamic，
  ramoops 0xa3500000+4MiB console2+pmsg2 无
  record/ftrace/ecc/no-map，onyx mtdoops/bootmonitor
  同址同 2+2 别名、overlay 零覆写；mainline 裸
  ramoops，qcom minidump 非标准；存活 warm/watchdog/
  panic、冷不保、正常 reboot max-reason2 过滤；UEFI
  分类决定成败、DT 单独不保证，efi-pstore 不可靠；
  推断首期同址 2+2 改名 no-map A/B 删私有、PSTORE
  built-in，G0-G7 门序，改址/缩/ECC/ftrace 非目标。
  本地对照：样本同址 2+2 逐项一致、无 record 不误判
  已登记，config 内建非阻塞，pstore 双 guard 已定版
  fail-closed，UEFI 内存图未验、运行时 FDT 未采集、
  warm/冷零实测，改名/no-map/门序未实施未定版，
  onyx-v-oss 未核未采用。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜已补 earlycon/debug UART
  一线，与 QRTR/QMI、kdump/crash 深查维持三线并行，
  回传后核对、落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，QRTR/QMI 深查线回传）

- 范围：伊蕾娜 QRTR/QMI 深查结论已落盘
  （QRTR_QMI_DEEP），结论总数 96→97 份；转达、
  本地未独立复核原文。她以研究包 710 条目版为基准核对。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变；下批批量记账入包。
- **QRTR/QMI 深查**：核心成熟（AF socket/ns/SMD/GLINK/
  MHI/qmi/libqmi/MM），集成 modem 走 GLINK/SMD IPCRTR
  非 MHI；8650/8750 retail 全链查不到、8550 OP11 modem
  crash 先例，差距在 DTS/固件/pd/rmtfs/TFTP/IPA/电源；
  pd-mapper 内核表 8735 查不到不可假设，tqftp/rmtfs
  先于 MPSS/WLAN、rmtfs EFS 最高风险影子不直写；
  suspend HELLO 丢 40s crash、验收 modem 最后；
  tuna 拓扑 overlay 零覆写、四 PAS pid/intents、
  smp2p 五边、rmtfs UIO 动态，kera/downstream 不可抄。
  本地对照：vendor qrtr/qrtr-smd/qmi_helpers 件齐但
  CONFIG_QRTR 未设、WPSS wpss_qrtr 已登记，pin 内
  qrtr/rmtfs/tqftpserv 在、pd-mapper 不在（求值级），
  rmtfs 命中 0、NV 写面未定版不直写，H-PD-2 BLOCKED、
  只读枚举六门未满足、suspend 默认禁用，pid/intents
  数值未转录、onyx-v-oss 未核未采用，modem/rmtfs
  默认关与 L0/L1 OUT 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜已补 GLINK/RPMsg 一线，
  与 kdump/crash、earlycon/debug UART 深查维持三线并行，
  回传后核对、落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，kdump/crash 深查线回传）

- 范围：伊蕾娜 kdump/crash 深查结论已落盘
  （KDUMP_CRASH_DEEP），结论总数 97→98 份；转达、
  本地未独立复核原文。她交付前已确认研究包 711 条目
  版为准。三门、探针 NO-GO、UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **kdump/crash 深查**：arm64 kexec/kdump 机制成熟、
  FILE 优先，墙在平台状态继承（ITS/LPI、SMMU adopt、
  子系统 DMA、Gunyah 所有权）；8550/8650/8750 retail
  完整 kdump 查不到，8750 普通 kexec ITS/LPI 坏，
  EnableLPIs RES1 -EBUSY 正道 EFI persistent/bootloader
  处理；onyx 无 crashkernel 新增、ramoops/dload/
  gh-watchdog 现成，256M,high 预算与 P0 pstore→P1
  dload nodump→P2 kdump 极简→P3 minidump 分期、
  G0–G6 门序为推断。本地对照：本地 kdump/kexec/
  crashkernel 零登记零实施，pstore 双 guard 已定版
  先行一致，dload 偏移未登记、download mode 禁用
  不变，MMU-500 v2 同向不默认 adopt，UEFI 内存图
  未验、运行时 FDT 未采集，256M 数值不写 cmdline、
  UKI v4 绑定不变，P1–P3 未立项，vmcore 明文纪律
  待立项先定。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜已补 simpledrm/framebuffer
  一线，与 earlycon/debug UART、GLINK/RPMsg 深查
  维持三线并行，回传后核对、落盘、批量记账并补
  下一条。

## 增补（2026-12-25 下午，earlycon/debug UART 深查线回传）

- 范围：伊蕾娜 earlycon/debug UART 深查结论已落盘
  （EARLYCON_UART_DEEP），结论总数 98→99 份；转达、
  本地未独立复核原文。她以研究包 713 条目版为基准核对。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变；下批批量记账入包。
- **earlycon/debug UART 深查**：SE7 geni-debug-uart
  serial0/stdout 115200、overlay 零覆盖、SE14 disabled；
  qcom_geni_serial console/tty 同驱动，earlycon=qcom_geni
  轮询裸靠 stdout，SPCR 无 GENI、DT 正道；UEFI 输出
  ≠交接可用、四条件对齐；QUPAC owner/FIFO 前级预配置、
  DT 不断定；GPIO30/31 引出电平最大未知，G1–G7 门序
  为推断。本地对照：SE7/SE14/GPIO30/31 本地未登记、
  仅 SE4/SE11 样本点，数值不套写，onyx-v-oss 未核
  未采用；UKI v4 cmdline console=tty0 无 earlycon、
  绑定不变，U_SERIAL_CONSOLE 未设、ttyGS0 不可用，
  探针强标记 gadget+SSH 不变，引出未决不拆机不猜电平，
  G1–G7 未立项。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜 simpledrm/framebuffer、
  ACPI/DT 双轨、IOMMU fault 三线并行，回传后核对、
  落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，GLINK/RPMsg 深查线回传）

- 范围：伊蕾娜 GLINK/RPMsg 深查结论已落盘
  （GLINK_RPMSG_DEEP），结论总数 99→100 份；转达、
  本地未独立复核原文。她以研究包 713 条目版为基准核对；
  caveat：tuna 四 PAS 数值沿用其 QRTR 线原文、本线
  未独立复核不升级。三门、探针 NO-GO、UNVERIFIED
  禁刷不变；下批批量记账入包。
- **GLINK/RPMsg 深查**：PAS glink-edge+SMEM 非
  smd-edge；pmic_glink ADSP 客户端单通道多路
  aux/battmgr/UCSI/altmode、ADC 走 SPMI；intent
  qcom,intents size/amount、pmic 默认 5×1K；
  retail modem 稳定查不到、OP11 崩先例；suspend
  NO_SUSPEND 不唤醒、修复未合入；迁移只搬 edge
  结构、门 0–5 与双 OS 单 owner 为推断。本地对照：
  pmic_glink/mca adsp_glink 与 ucsi/altmode 样本
  同向，但 MCA 拓扑、battmgr 互斥第一阶段只读，
  H-PD-2 BLOCKED、D-USB-1 未知不平移定论，
  pid/intents 未转录、onyx-v-oss 未核未采用，
  suspend 默认禁用、modem 六门与门序未立项不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜 simpledrm/framebuffer、
  ACPI/DT 双轨、IOMMU fault 三线并行，回传后核对、
  落盘、批量记账并补下一条。

## 增补（2026-12-25 下午，simpledrm/framebuffer 深查线回传）

- 范围：伊蕾娜 simpledrm/framebuffer 深查结论已落盘
  （SIMPLEDRM_FRAMEBUFFER_DEEP），结论总数 100→101 份；
  转达、本地未独立复核原文。她以研究包 714 条目版为
  基准核对。三门、探针 NO-GO、UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **simpledrm/framebuffer 深查**：ishtar ABL simple-fb、
  Pad 8 下游 simpledrm，8650/8735 查不到；mainline 无
  cont-splash、msm reset 黑闪；Mu GOP stub sysfb、DT
  节点盖 GOP；onyx splash FC800000+43M 继承、b800
  禁抄；dispcc park/PLL sweep/SMMU identity 坑；
  sysfb 不写址、G0–G4 门序为推断。本地对照：dtbo
  cont_splash 同址登记但直写非 scanout、GOP 几何/
  交接条件未知，面板已闭合 DSC、DDIC/供应商未定版，
  clk_ignore_unused 未定版、UKI v4 绑定不变，显示不作
  探针判据，onyx-v-oss 未核未采用，G0–G4 未立项。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜 ACPI/DT 双轨、IOMMU fault、
  EFI runtime 三线并行，回传后核对、落盘、批量记账
  并补下一条。

## 增补（2026-12-25 下午，ACPI/DT 双轨深查线回传）

- 范围：伊蕾娜 ACPI/DT 双轨深查结论已落盘
  （ACPI_DT_DEEP），结论总数 101→102 份；转达、
  本地未独立复核原文。交付前她最近明确核对研究包
  718 条目版，结论未明示基准版；caveat：本线只独立
  拉到 Makefile 原文，tuna 内部节点沿用此前各线、
  不升级等级。三门、探针 NO-GO、UNVERIFIED 禁刷
  不变；下批批量记账入包。
- **ACPI/DT 双轨深查**：arm64 DT 优先 ACPI 兜底、
  非空 DT 默认忽略 ACPI，墙在 DT 供给 EFI table；
  Mu ACPI 中心不供给 mainline DT，缺口在表内容与
  驱动绑定非签名，SPCR 不识 GENI 只 PL011/16550/
  SBSA、console 走 DT stdout；必需八表+IORT P0，
  纯 ACPI 可用与 Mu 逐表查不到；推断 Mu 只 UEFI、
  UKI 单 .dtb+acpi=off+裸 earlycon、ACPI 最小静态。
  本地对照（分歧）：本地定版只发布 DT 不发布 ACPI、
  EnableACPIFallback=0、运行时 FDT 唯一生产来源、
  静态 DTB 禁作运行时 DT，探针打包禁 .dtb/.dtbauto
  段、DT 唯一来源固件 EFI_DTB_TABLE_GUID；转达
  UKI .dtb 收口与本地定版冲突，不采信不实施，
  采用须另行评审+重打包+重绑授权，UKI v4 cmdline
  无 acpi= token、绑定不变。onyx 无 ACPI 表源、
  厂商 DXE 是否发 RSDP 未知须探针枚举，表集只登记
  审计参照不立项，onyx-v-oss 未核未采用。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜 IOMMU fault、EFI runtime、
  Secure Boot 三线并行，回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 下午，EFI runtime 深查线回传）

- 范围：伊蕾娜 EFI runtime 深查结论已落盘
  （EFI_RUNTIME_DEEP），结论总数 102→103 份；转达、
  本地未独立复核原文，结论未明示基准版；caveat：
  本线未独立打开 tuna 原文逐项复核，ramoops/splash
  沿用此前结论不升级，Makefile TUNA/KERA 本轮复核。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变；下批批量
  记账入包。
- **EFI runtime 深查**：原厂 variable RPMB/QTEE 与
  Mu Gunyah EL1 自建 DXE runtime 两套分开、Mu 自有
  ≠RPMB；Mu 易失/持久未证，不依赖 BootOrder/Token/
  MOK/db/efi_pstore，ESP fallback/loader/UKI/
  boot-count 文件权威；capsule 非目标、不能更新
  abl/xbl/tz；onyx Mu v3.6 Inactive、release 无 SB；
  G0–G7 门序为推断。本地对照：uefivarstore 只读
  永不写、探针前后 diff，Mu RAM 仿真但闭源 DXE/
  logfs 写面未排除、整机零写未证；pstore 双 guard
  定版入 UKI v4、EFIVAR_FS/BOOTLOADER_CONTROL 未设、
  ESP 文件管理同向但分区仅设计 PL 无一满足；
  capsule 介质禁止未立项，F-4 永不选，onyx-v-oss
  未核未采用，G0–G7 未立项、UKI v4 绑定不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜 IOMMU fault、Secure Boot、
  TPM/measured boot 三线并行，回传后核对、落盘、
  批量记账并补下一条。

## 增补（2026-12-25 下午，IOMMU/SMMU fault 深查线回传）

- 范围：伊蕾娜 IOMMU/SMMU fault 深查结论已落盘
  （IOMMU_FAULT_DEEP），结论总数 103→104 份；转达、
  本地未独立复核原文。她以研究包 719 条目版为基准
  核对。三门、探针 NO-GO、UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **IOMMU fault 深查**：推断 onyx arm-smmu+qcom
  MMU-500/v2、非 v3；context handler/global 无 SMR
  打印，secure TZ fatal 对 Linux 不可见；Adreno
  stall 关冷却防 GMU wedge；三代 CB 表与 tuna 数值
  查不到；推断优先级 SID 完整>global/secure>stall，
  缺 SID 常 fatal。本地对照：草案
  `qcom,sm8735-smmu-500` 与样本 `qcom,qsmmu-v500`
  同向但形态仍推断非实测、compatible 自拟未定版，
  CB/SID/slice 表未采集不照抄相邻代；fault 日志
  未采集，诊断面薄不改变探针判读（强标记 gadget+
  SSH），不为看 fault 试写 SID/secure；GPU vendor
  kgsl 闭包、硬件渲染 L0 OUT，stall/冷却数值未
  采集不套写；优先级只登记不定版，EL1 推断非
  实测，onyx-v-oss 未核未采用。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜 RAS/SError、Secure Boot、
  TPM 三线并行，回传后核对、落盘、批量记账并补
  下一条。

## 增补（2026-12-25 下午，Secure Boot 深查线回传）

- 范围：伊蕾娜 Secure Boot 深查结论已落盘
  （SECUREBOOT_DEEP），结论总数 104→105 份；转达、
  本地未独立复核原文。她以研究包 721 条目版为基准
  核对（722 条目版已分享待核对）。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；下批批量记账入包。
- **Secure Boot 深查**：Mu v4.2 No SB Builds、onyx
  未验收；零售完整 SB PK/shim/MOK 查不到；UKI 单 PE
  覆盖内嵌 dtb、SB 开启时外部 cmdline 被忽略；
  纠偏 SB⇒lockdown 非主线默认、NixOS 须显式；推断
  AVB/Mu SB/UKI 三层、orange 不恢复 green。本地
  对照：Mu Inactive、FD 静态级、SiPolicy 探针期 A
  定版，不假设 SB；本地无 shim/MOK、stub unsigned、
  ESP 文件权威，模块签名 (a) 与 SB PK/db 两套信任
  不混同；探针禁 `.dtb` 段、DT 唯一固件来源，转达
  内嵌 dtb 覆盖面不采信不实施，cmdline 内嵌定版
  同向、UKI v4 绑定不变；本地 lockdown 未设、LSM
  bpf-only，将来启用须显式决策；R-001 已解锁用户
  确认、属性伪装不判锁，绝不为恢复 green 重锁。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜 initramfs/UKI 构建、TPM、
  RAS/SError 三线并行，回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 晚间，RAS/SError 深查线回传）

- 范围：伊蕾娜 RAS/SError 深查结论已落盘
  （RAS_SERROR_DEEP），结论总数 105→106 份；转达、
  本地未独立复核原文。她以研究包 783 条目版为基准
  核对（784 条目版已确认核对为准）。TPM 已完成待
  整理交付、initramfs 仍在跑，已补固件加载深查
  维持三线并行。三门、探针 NO-GO、UNVERIFIED
  禁刷不变；下批批量记账入包。
- **RAS/SError 深查**：推断主敌同步 SEA
  `0x96000010` panic（所有权/电源/时钟/映射，
  EL1 不可恢复，异步除 CE/UEO panic）；推断
  kernel-first DT `arm,ras`、不造 HEST/BERT/GHES
  无 CPER 空表，Qualcomm EVK patch 未 mainline；
  SM8735 大概率 CPU record X4/A720 v9.2，数/FHI/
  Gunyah 查不到禁抄 EVK；三代零售 RAS、onyx
  日志、FEAT、Gunyah 注入、Mu 表、tuna 节点
  查不到；LPDDR ECC 不报、EDAC LLCC 非 DDR、
  inline 查不到；验收 QEMU soft 静态 panic 链、
  不真机注入。本地对照：pstore 双 guard 已定版
  入 UKI v4、探针判读不变（强标记 gadget+SSH，
  弱信号 INCONCLUSIVE），不真机注入/坏址/EINJ；
  watchdog reserved 未实施、转达先例不构成实施
  依据；本地无 RAS record/FHI 采集，不造表/
  compatible、不抄数值，RAS 不进分级。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜 TPM、initramfs/UKI 构建、
  固件加载三线并行，回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 晚间，TPM/measured boot 深查线回传）

- 范围：伊蕾娜 TPM/measured boot 深查结论已落盘
  （TPM_MEASURED_BOOT_DEEP），结论总数 106→107 份；
  转达、本地未独立复核原文。她以研究包 784 条目版
  为基准核对。已补根文件系统深查，与 initramfs/UKI
  构建、固件加载维持三线并行。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；下批批量记账入包。
- **TPM/measured boot 深查**：推断手机按无可用 TPM
  设计、不 PCR sealing，信任锚 QTEE/SPU
  KeyMint/StrongBox 与 AVB/DICE 非 `/dev/tpmrm0`；
  QTEE TPM TA `qcom.tz.tpm` 前置 dTPM/fTPM，
  `tpm_qcom` QCOMTEE UID81 patch v6 合并查不到；
  WoA Zenbook fTPM PCR0-7 密封、service81 零售
  缺席；手机 TPM 接口/Mu Tcg2/XBL PCR/QTEE 日志
  查不到；UKI PCR11/12/13、cryptenroll、pcrlock、
  IMA10 齐，瓶颈接口日志，AVB≠PCR 禁桥；替代
  LUKS 口令恢复＞IMA 日志＞Clevis 窄＞swtpm 无锚。
  本地对照：SiPolicy 探针期 A 已定版不假设 SB/TPM；
  签名 (a) 与 SB PK/db、TPM PCR 三套不混同；ESP
  文件权威；LUKS 未立项、TPM 不进分级，探针禁
  `.dtb` 段口径不变、UKI v4 绑定不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜 initramfs/UKI 构建、固件
  加载、根文件系统三线并行，回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 晚间，initramfs/UKI 构建与固件加载深查两线回传）

- 范围：伊蕾娜 initramfs/UKI 构建、固件加载深查结论已落盘
  （INITRAMFS_UKI_DEEP、FIRMWARE_LOADING_DEEP），结论总数
  107→109 份；转达、本地未独立复核原文。她以研究包
  787 条目版为基准核对。已补图形用户态、网络用户态
  深查两线，与根文件系统维持三线并行。三门、探针
  NO-GO、UNVERIFIED 禁刷不变；下批批量记账入包。
- **initramfs/UKI 构建深查**：NixOS 26.11 scripted
  移除、只 systemd-initrd（26.05 默认）；推断
  systemd-initrd+裁剪+zstd+真 UKI、自研 generation
  重打包，Lanzaboote NoKI 只借思路；UKI PE Type2，
  cmdline 固化仅 SB 强制、Mu 未发布默认值；onyx
  NixOS/Mu UKI 闭环先例查不到；推断 SoC built-in、
  UFS/USB/根 FS 进 initrd、GPU/WiFi stage2；UFS
  defconfig module 须自有 fragment；
  includeDefault=false 最小、allowMissing=false；
  extraFirmwarePaths 不跟随；ESP 1 GiB 保留 2–3 代。
  本地对照：UKI v4 无 `.dtb` 段、DT 唯一固件来源
  已定版，转达单 dtb 内嵌/`acpi=off` 冲突不采信
  不实施，UKI v4 绑定不变；L0 89 件闭包为现行
  口径，裁剪清单只登记；分区仅设计 ESP 1 GiB+
  linux 64 GiB、PL 无一满足不变。
- **固件加载深查**：loader 不验签、TZ/PAS 验，
  签名错 PAS 拒≠`-ENOENT`；sysfs fallback 须关，
  60 秒超时掩盖问题、破坏 defer；GPU SQE/GMU+zap
  三件套成套、半套不唤醒；ADSP/CDSP/MPSS dtb
  co-firmware、MDT 段缺失失败；推断零分发自备、
  initramfs Tier1 三件套、Tier0 零、余 rootfs；
  sm8735 条目/A825 名查不到；ath12k BDF 包结构；
  UKI initrd 47 MB、旧 UEFI 大于 50 MB 失败、
  白名单 rootfs；命名 soc/OEM/device 冻结。
  本地对照：R-070 供给 6/7 未满足（MISSING 288、
  子集 11）、A825 无公开可再分发来源、固件零
  分发不变；WCN7750+icnss2 本地口径优先，7850
  BDF 不平移；Tier 分层只登记不定版。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜根文件系统、图形用户态、
  网络用户态三线并行，回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 晚间，根文件系统深查回传）

- 范围：伊蕾娜根文件系统深查结论已落盘
  （ROOTFS_DEEP），结论总数 109→110 份；转达、本地
  未独立复核原文。她以研究包 787 条目版为基准核对。
  已补音频用户态深查一线，与图形用户态、网络用户态
  维持三线并行。三门、探针 NO-GO、UNVERIFIED 禁刷
  不变；下批批量记账入包。
- **根文件系统深查**：推断落点整块 userdata/切尾部
  新 GPT/外置，不借 super 逻辑分区；首阶段 ext4，
  f2fs 第二阶段对照，btrfs 仅实验；不复用 HyperOS
  加密（FBE 密钥不兼容），独立 LUKS2 或不加密；
  dm-verity 只读 store 完整性非可信启动，root hash
  钉签名 UKI；双 OS 无硬件隔离；SM8735 UFS
  compatible/PHY/MCQ/ICE、onyx LUN 布局查不到；
  多 LU 独立 GPT、动态 super 逻辑分区；切尾须主备
  GPT/CRC/对齐/唯一名、userdata 格式化；HWKM
  不兼容、metadata 不可动、RPMB 限权；PARTUUID
  选根；f2fs GC/checkpoint、ext4 成熟；store bind
  只读；verity FEC 可选、首版无；NixOS 镜像
  verity opt-in。本地对照：super 尾部约 3.5 GiB
  禁用，转达「切尾部」不解作可用 super 尾部；分区
  仅设计 ESP 1 GiB+linux 64 GiB、PL-01..09 无一
  满足，切分位置未定版；userdata 核心集未采，任何
  切分/格式化排在备份门与单独 GPT 授权之后；ext4/
  LUKS2/verity 只登记不定版，LUKS 未立项。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜图形用户态、网络用户态、
  音频用户态三线并行，回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 晚间，图形用户态深查回传）

- 范围：伊蕾娜图形用户态深查结论已落盘
  （GRAPHICS_USERSPACE_DEEP），结论总数 110→111 份；
  转达、本地未独立复核原文。她以研究包 790 条目版
  为基准核对。已补输入用户态深查一线，与网络用户态、
  音频用户态维持三线并行。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；下批批量记账入包。
- **图形用户态深查**：Mesa 26.3.3 无 A825，推断首
  正式 27.0 约 2027-02、回移植查不到；A830 在
  26.3；NixOS 26.11 stock 无 A825，须 override/main
  或等 27；推断 phoc/Phosh 首选、KWin 二合一、
  mutter 对照，瓶颈 DPU/DSI/panel；onyx
  2772×1280 120 Hz LTPS，不按 LTPO、固定 60/120；
  drm/msm Wayland 实机/DDIC/DSC/TE 查不到；社区
  KGSL≠msm 原生；wlroots atomic/VRR；libinput
  校准；scale 2 整数先行；验收 G0 GOP→G7
  suspend/AOD/HDR 分开。本地对照：Mesa overlay
  草案已物化未接线、M0 未定版（2027-02 前推荐 A
  最小适配），转达不改变待拍板状态；面板已闭合、
  DDIC 未定版，转达「天马」说不采信；触控 NT38771
  已定、不得称 IC 未知；GPU 硬件渲染 L0 OUT、
  显示不作探针判据不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜网络用户态、音频用户态、
  输入用户态三线并行，回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 晚间，音频用户态深查回传）

- 范围：伊蕾娜音频用户态深查结论已落盘
  （AUDIO_USERSPACE_DEEP），结论总数 111→112 份；
  转达、本地未独立复核原文。她以研究包 790 条目版
  为基准核对。已补相机用户态深查一线，与网络用户态、
  输入用户态维持三线并行。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；下批批量记账入包。
- **音频用户态深查**：PipeWire+WirePlumber+UCM2/ACP
  →q6apm/GPR→AudioReach tplg→LPASS/SoundWire，
  pmOS 默认 PipeWire；难点 machine/DT、codec
  topology、UCM 三件套一致，缺失只剩 Dummy；
  不消费 ACDB、只参考重建；蓝牙 HCI 起
  BlueZ+PipeWire 非 A2DP 阻塞，offload 无等价，
  LE Audio 实验性；UCM 借结构不借数值，保护校准
  未明低音量短时；codec/amp/UCM/topology 转达侧
  查不到；验收 G0 库存→G7 回归、通话最后。
  本地对照：WCD9378+2×AW882xx+2×SIA91xx 拓扑
  已定版、不得预设 WCD9395/WSA8845，转达
  「查不到」不覆盖本地定版；H-PD-2 BLOCKED、
  音频 L2 OUT 不变；无线 WCN7750 已定。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜网络用户态、输入用户态、
  相机用户态三线并行，回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 晚间，网络、输入用户态深查回传）

- 范围：伊蕾娜网络用户态、输入用户态深查结论已落盘
  （NETWORK_USERSPACE_DEEP、INPUT_USERSPACE_DEEP），
  结论总数 112→114 份；转达、本地未独立复核原文。
  她以研究包 793 条目版为基准核对。已补传感器、
  电源用户态深查两线，与相机用户态维持三线并行。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **网络用户态深查**：推断用户态非瓶颈，墙在芯片、
  ath12k board、QRTR、IPA、EFS、IMS；NM+wpa
  生态、iwd experimental；MM MSSS 单活跃切主槽、
  非 DSDS/DSDA；WiFi/BT 芯片转达侧查不到；
  USB→WiFi→蜂窝→短信→语音分开验收，首里程碑
  不设网络门；EFS/rmtfs 只读 shadow、身份不可
  自愈。本地对照：WCN7750+icnss2 已定、786x
  推断不采信，WiFi 基线 75 件固件五件未决、
  R-070 未满足；基带六门、语音/IMS 排除不变；
  B 集五分区已加密上云回读一致，不得称未备份。
- **输入用户态深查**：libinput 触摸屏不手势透传、
  边缘归合成器，掌拒靠固件 MT_TOOL_PALM/压力/
  尺寸；推断 Phosh/phoc 基线、中文 Plasma
  （plasma-keyboard libpinyin）；480 采样≠报点率
  不作硬指标；IC 转达侧查不到。本地对照：
  NT38771 SPI+THP 已定、不得称 IC 未知，
  tm/csot 待 GPIO27 一采；evdev 契约未采集，
  触控 L0 OUT/L1 预备、显示不作探针判据不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜相机用户态、传感器用户态、
  电源用户态三线并行，回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 晚间，相机用户态深查回传）

- 范围：伊蕾娜相机用户态深查结论已落盘
  （CAMERA_USERSPACE_DEEP），结论总数 114→115 份；
  转达、本地未独立复核原文。她以研究包 794 条目版
  为基准核对。已补视频用户态深查，与传感器、
  电源用户态维持三线并行。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；下批批量记账入包。
- **相机用户态深查**：libcamera simple+Soft ISP
  可用、camss 专用 handler 未合入，raw Bayer
  CPU/GPU debayer；libcamera→PipeWire 链路成型；
  Soft AE/AWB 有、AF 缺，无 tuning 偏绿不稳；
  三摄驱动/tuning/SM8735 CAMSS 查不到；推断首期
  单摄 720/1080 预览通话、拍照弱；验收
  L0 读 ID→L6 多摄。本地对照：IMX882/OV08F/
  OV20B40 双供样本级登记，LYT-600 未证实不得
  立项；闭包 67 件、RAW 后置、可用相机排除不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜传感器用户态、电源用户态、
  视频用户态三线并行，回传后核对、落盘、批量
  记账并补下一条。

## 增补（2026-12-25 晚间，传感器、电源、视频用户态深查回传）

- 范围：伊蕾娜传感器、电源、视频用户态深查结论
  已落盘（SENSORS/POWER/VIDEO_USERSPACE_DEEP），
  结论总数 115→118 份；转达、本地未独立复核原文。
  她以研究包 797 条目版为基准核对。已补蓝牙、
  固件更新、生物识别用户态三线并行。三门、探针
  NO-GO、UNVERIFIED 禁刷不变；下批批量记账入包。
- **传感器用户态深查**：ADSP SSC→libssc→
  iio-sensor-proxy 3.9→D-Bus 四类（加速度/方向/
  光/接近/罗盘），陀螺/气压/步数无 D-Bus；
  GeoClue 2.8 BeaconDB/GeoIP/MM GNSS；芯片/
  registry/拓扑查不到。本地对照：stock 链在册、
  odm config 64 件，H-PD-2 BLOCKED，传感器
  L2 可预备、L0 OUT 不变。
- **电源用户态深查**：UPower 可用，ppd 在 ARM
  placeholder 切了无效果；推断 schedutil+EAS+
  封顶 scaling_max；停充阈值/MCA/PD 旁路查不到。
  本地对照：battery-guard 草案未接线未武装，
  H-PD-2 BLOCKED、快充 OUT、suspend 默认禁用
  不变。
- **视频用户态深查**：venus/iris stateful，
  GStreamer 先验，VA-API 独立 qcom-va 桥；
  推断 AV1 只解、编码 H.264/HEVC；VPU pipe/
  固件/PAS/HFI/compatible 查不到。本地对照：
  iris compatible 至 sm8750/milos、无 SM8735
  资源，R-070 未满足，iris 未立项不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。伊蕾娜蓝牙、固件更新、生物识别
  用户态三线并行，回传后核对、落盘、批量记账并
  补下一条。

## 增补（2026-12-25 晚间，生物识别用户态深查回传）

- 范围：伊蕾娜生物识别用户态深查结论已落盘
  （BIOMETRICS_USERSPACE_DEEP），结论总数
  118→119 份；转达、本地未独立复核原文。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变；
  下批批量记账入包。
- **生物识别用户态深查**：libfprint/fprintd/PAM
  成熟、NixOS 一等；无屏下光学/Qualcomm 屏下
  支持，屏下无 mainline 用户态成功先例；模板
  不出 TEE、拷 HyperOS 模板不成立；howdy 照片级、
  不支持 libcamera 不适用；供应商/总线/TA
  转达侧查不到。本地对照：Goodix FOD + jiiov
  双 HAL 样本级登记、本机装配未知，`mi_fp`
  闭包 5 件在册；**指纹排除不立项不变**。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，固件更新用户态深查回传）

- 范围：伊蕾娜固件更新用户态深查结论已落盘
  （FWUPD_USERSPACE_DEEP），结论总数
  119→120 份；转达、本地未独立复核原文。
  她以研究包 801 条目版为基准核对。已补
  时间同步用户态一线，与蓝牙、存储用户态
  三线并行。三门、探针 NO-GO、UNVERIFIED
  禁刷不变；下批批量记账入包。
- **固件更新用户态深查**：推断双 OS 单权威、
  HyperOS 唯一管 vendor 固件、fwupd 只盘点；
  fwupd 不创造可更新性，需 ESRT/capsule/
  LVFS；Mu v4.2 无 SB、onyx Linux 未通；
  capsule/ESRT/变量/ABL capsule 查不到。
  本地对照：ESP 文件权威、capsule 非目标
  F-4 永不选、SiPolicy 探针期 A 定版，
  R-070 供给未满足不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，蓝牙用户态深查回传）

- 范围：伊蕾娜蓝牙用户态深查结论已落盘
  （BLUETOOTH_USERSPACE_DEEP），结论总数
  120→121 份；转达、本地未独立复核原文。
  已补日志用户态一线，与存储、时间同步
  用户态三线并行。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变；下批批量记账入包。
- **蓝牙用户态深查**：BlueZ/PipeWire 用户态
  成熟，墙在 hci/固件/BD 地址/IBS/coex；
  LE Audio experimental、首期 A2DP/HFP；
  宣称 6.0/5.4 不一致、不反推芯片；芯片/
  固件/BD/UART/coex 转达侧查不到。本地
  对照：WCN7750 已定、orn*10 供给已闭
  hmt*20 禁用，btqca 草案 load_uA=0 TODO
  阻塞启用未进主候选；蓝牙 L2 预备不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，存储用户态深查回传）

- 范围：伊蕾娜存储用户态深查结论已落盘
  （STORAGE_USERSPACE_DEEP），结论总数
  121→122 份；转达、本地未独立复核原文。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变。
- **存储用户态深查**：周 fstrim 批处理、
  不同步 discard；ext4 基线、btrfs 实验、
  f2fs 对照；udisks 不决策，内部 UFS
  automount 需防线；UFS 料号/discard 粒度
  查不到。本地对照：ext4 首阶段定版同向，
  分区仅设计 PL-01..09 无一满足，
  super 尾部约 3.5 GiB 禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，时间同步用户态深查回传）

- 范围：伊蕾娜时间同步用户态深查结论已落盘
  （TIME_USERSPACE_DEEP），结论总数
  122→123 份；转达、本地未独立复核原文。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变。
- **时间同步用户态深查**：chrony 优于
  timesyncd、离线回退须补；RTC 存 UTC、
  时区各存；首启时间下限证书先爆；
  offset/alarm 转达侧查不到。本地对照：
  RTC 可读性未知、offset 未定版，alarm
  归属未验，suspend 默认禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，备份用户态深查回传）

- 范围：伊蕾娜备份用户态深查结论已落盘
  （BACKUP_USERSPACE_DEEP），结论总数
  123→124 份；转达、本地未独立复核原文。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变。
- **备份用户态深查**：世代/快照/OTA 三层
  互不替代；云端 restic/borg 1.4 经 SSH；
  不备 store、备 flake/persist/ESP；密钥
  丢失备份作废、escrow 分离。本地对照：
  ★A/B 集已加密上云回读一致，userdata
  核心集未采、口令 VM 单副本待抄存。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，日志用户态深查回传）

- 范围：伊蕾娜日志用户态深查结论已落盘
  （LOG_USERSPACE_DEEP），结论总数
  124→125 份；转达、本地未独立复核原文。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变。
- **日志用户态深查**：用户态成熟，墙在
  保留/reset/内存图；journald persistent
  双上限、转发关、脱敏；动态 ramoops
  合入查不到；禁写 HyperOS 先取证。
  本地对照：pstore 双 guard 已定版入
  UKI v4、ramoops 同址样本已登记、
  探针证据归档演练已完成。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，安全用户态深查回传）

- 范围：伊蕾娜安全用户态深查结论已落盘
  （SECURITY_USERSPACE_DEEP），结论总数
  125→126 份；转达、本地未独立复核原文。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变。
- **安全用户态深查**：AppArmor/Landlock
  优先、SELinux 远期；NixOS MAC 非开箱；
  沙箱默认关覆盖低；补不了启动/LUKS/root。
  本地对照：LSM bpf-only 定版、SiPolicy
  探针期 A、签名 (a) 保留表，MAC 留
  L1/L2 后评审，不改 UKI v4 绑定。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，应用生态用户态深查回传）

- 范围：伊蕾娜应用生态用户态深查结论已落盘
  （APPS_USERSPACE_DEEP），结论总数
  126→127 份；转达、本地未独立复核原文。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变。
- **应用生态用户态深查**：应用非主阻塞、
  离线优先设计；nixpkgs/Flatpak/Waydroid
  分工；aarch64 非障碍；中文高风险、
  Waydroid 内核条件查不到；推送非
  Android 等价。本地对照：用户态非瓶颈
  与分级一致、中文输入风险已登记、
  Waydroid 未立项、推送未承诺。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，通知用户态深查回传）

- 范围：伊蕾娜通知用户态深查结论已落盘
  （NOTIFICATION_USERSPACE_DEEP），结论总数
  127→128 份；转达、本地未独立复核原文。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变。
- **通知用户态深查**：成熟拼图，门槛在
  硬件通路与 suspend；suspend 推送不可达；
  勿扰三套默认放行须逐层收紧；PMIC/
  马达/AOD 转达侧查不到。本地对照：
  suspend 默认禁用、震动 AW8697/SIH6887
  双供装配未判别、flash 电流 dtbo 已登记
  丢 overlay 禁止点亮。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，远程访问用户态深查回传）

- 范围：伊蕾娜远程访问用户态深查结论已落盘
  （REMOTE_USERSPACE_DEEP），结论总数
  128→129 份；转达、本地未独立复核原文。
  三门、探针 NO-GO、UNVERIFIED 禁刷不变。
- **远程访问用户态深查**：顺序 console→
  USB→受限 LAN→WG/Tailscale 二选一、
  不开放公网；CGNAT 入站不可达；无
  TPM/SB 时 LUKS 为根、私钥不进
  store/ESP。本地对照：SSH 只走
  tailnet 只认密钥、通道走用户现有
  路线、suspend 禁用、LUKS 未立项。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，无障碍用户态深查回传）

- 范围：伊蕾娜无障碍用户态深查结论已落盘
  （ACCESSIBILITY_USERSPACE_DEEP），结论
  总数 129→130 份；转达、本地未独立
  复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **无障碍用户态深查**：AT-SPI2/Orca
  成熟、缺 TalkBack 式手势层；中文
  语音 sherpa-onnx+Fcitx5。本地对照：
  phoc/Phosh 首选登记、触控 L0 OUT/
  L1 预备、中文输入风险登记、无障碍
  未立项、suspend 禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，剪贴板共享用户态深查回传）

- 范围：伊蕾娜剪贴板共享用户态深查结论已落盘
  （CLIPBOARD_SHARE_USERSPACE_DEEP），结论
  总数 130→131 份；转达、本地未独立
  复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **剪贴板共享用户态深查**：与 SM8735
  解耦；历史需 data-control；无 Share
  portal/Sheet；局域网 SFTP/SSHFS；
  HyperOS FBE 不可直挂。本地对照：
  FBE 不复用定版、独立交换区未立项、
  分区仅设计 PL 无一满足、SSH 只走
  tailnet 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，国际化用户态深查回传）

- 范围：伊蕾娜国际化用户态深查结论已落盘
  （I18N_USERSPACE_DEEP），结论
  总数 131→132 份；转达、本地未独立
  复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **国际化用户态深查**：Noto CJK SC+emoji
  基线、MiSans 不进镜像；Fcitx5/IBus
  成熟、竖屏 OSK 中文短板；locale
  zh_CN+英文回退；initramfs/TTY 中文
  不可行。本地对照：中文输入高风险
  登记、RTC 约定未知 offset 未定版不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，容器用户态深查回传）

- 范围：伊蕾娜容器用户态深查结论已落盘
  （CONTAINER_USERSPACE_DEEP），结论
  总数 132→133 份；转达、本地未独立
  复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **容器用户态深查**：Podman/nspawn/
  Waydroid 分工；瓶颈内核 USER_NS/
  cgroups/binder；隔离补不了 ESP/
  无 SB；Waydroid 硬依赖 Wayland
  后段。本地对照：6.6.77 GKI、
  USER_NS/PID_NS 黑名单不补、
  binder 仅 defconfig 依据、
  Waydroid 未立项不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，游戏用户态深查回传）

- 范围：伊蕾娜游戏用户态深查结论已落盘
  （GAMING_USERSPACE_DEEP），结论
  总数 133→134 份；转达、本地未独立
  复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **游戏用户态深查**：四道门 MSM/
  A825 固件/Turnip/Steam 4K 页；
  Proton 需 FEX 转译；模拟器三档；
  反作弊逐游戏 opt-in、内核级无解。
  本地对照：Mesa M0 未定 overlay
  未接线、GPU 硬件渲染 L0 OUT、
  R-070 未满足不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，办公用户态深查回传）

- 范围：伊蕾娜办公用户态深查结论已落盘
  （OFFICE_USERSPACE_DEEP），结论
  总数 134→135 份；转达、本地未独立
  复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **办公用户态深查**：LibreOffice/
  ONLYOFFICE aarch64 可用；摩擦在
  竖屏/中文 OSK/CJK/WiFi/相机；
  打印 driverless IPP/eSCL；默认
  LibreOffice+Noto+Fcitx5。本地对照：
  中文输入高风险、WiFi 固件未决、
  相机后置、办公未立项不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，开发用户态深查回传）

- 范围：伊蕾娜开发用户态深查结论已落盘
  （DEV_USERSPACE_DEEP），结论
  总数 135→136 份；转达、本地未独立
  复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **开发用户态深查**：aarch64 非障碍；
  Remote-SSH/终端+外接键盘形态；
  缓存为主、远程 builder 为辅；
  OSK terminal layout 关键。
  本地对照：builder 首验待拍板
  未注册未上传、开发未立项不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，媒体用户态深查回传）

- 范围：伊蕾娜媒体用户态深查结论已落盘
  （MEDIA_USERSPACE_DEEP），结论
  总数 136→137 份；转达、本地未独立
  复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **媒体用户态深查**：软件栈齐，墙在
  A825 MSM 与视频 IP；Firefox 成本
  最低先行；V4L2 stateful、VA 靠桥、
  FFmpeg 无 AV1 硬解；Widevine L3
  封顶。本地对照：Mesa M0 未定、
  iris 未立项、Widevine L1 不支持
  不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，导航用户态深查回传）

- 范围：伊蕾娜导航用户态深查结论已落盘
  （NAVIGATION_USERSPACE_DEEP），结论
  总数 137→138 份；转达、本地未独立
  复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **导航用户态深查**：GeoClue 假 NMEA
  先行解耦 modem；Pure Maps+OSM Scout
  离线栈；短板中国数据路况与中文
  TTS；BeaconDB 实验、MLS 停服。
  本地对照：GNSS 六门未满足、
  不提前立项不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，通信用户态深查回传）

- 范围：伊蕾娜通信用户态深查结论已落盘
  （COMMS_USERSPACE_DEEP），结论
  总数 138→139 份；转达、本地未独立
  复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **通信用户态深查**：墙在推送保活、
  中文输入与通话路由；IM 开放协议
  基线、Telegram/微信/QQ 备选；
  邮件 Geary+Thunderbird 双候选；
  VoIP 先行、VoLTE 后置。本地对照：
  语音/IMS 排除、基带六门未满足
  不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，健康与穿戴用户态深查回传）

- 范围：伊蕾娜健康与穿戴用户态深查结论已落盘
  （HEALTH_USERSPACE_DEEP），结论
  总数 139→140 份；转达、本地未独立
  复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **健康与穿戴用户态深查**：数据层可先行，
  BLE 采集依赖控制器与 suspend；
  Gadgetbridge Android-only，
  Amazfish 为窄路；SSC 无步数。
  本地对照：传感器 L2 可预备、
  proxy 四类、H-PD-2 BLOCKED 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，支付与金融用户态深查回传）

- 范围：伊蕾娜支付与金融用户态深查结论已落盘
  （PAYMENT_USERSPACE_DEEP），结论
  总数 140→141 份；转达、本地未独立
  复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **支付与金融用户态深查**：瓶颈在授权
  与信任链；Waydroid 未认证、银行
  应用不可用；NFC 上限只读卡；
  金融留 HyperOS。本地对照：NFC
  后置、指纹排除不立项不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，阅读与教育用户态深查回传）

- 范围：伊蕾娜阅读与教育用户态深查结论已落盘
  （READING_USERSPACE_DEEP），结论
  总数 141→142 份；转达、本地未独立
  复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **阅读与教育用户态深查**：应用不缺、
  缺移动形态；Foliate/KOReader/Anki
  为基线候选；DRM 内容无原生路径，
  留 HyperOS。本地对照：触控 L0 OUT/
  L1 预备、中文输入高风险不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，创作用户态深查回传）

- 范围：伊蕾娜创作用户态深查结论已落盘
  （CREATIVE_USERSPACE_DEEP），结论
  总数 142→143 份；转达、本地未独立
  复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **创作用户态深查**：图像绘画先行、
  视频/DAW 等链排后；Blender 无
  Adreno Cycles；REAPER 有 aarch64
  版；压感不押注。本地对照：GPU
  渲染 L0 OUT、Mesa M0 未定、音频
  H-PD-2 BLOCKED 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，生活服务与出行用户态深查回传）

- 范围：伊蕾娜生活服务与出行用户态深查结论已落盘
  （LIFESTYLE_USERSPACE_DEEP），结论
  总数 143→144 份；转达、本地未独立
  复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **生活服务与出行用户态深查**：查询可达、
  闭环靠容器；微信 Linux ARM 扫码受限、
  支付宝无原生；交易闭环留 HyperOS。
  本地对照：Waydroid 未立项未认证、
  NFC 只读卡、金融留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，AI 助手用户态深查回传）

- 范围：伊蕾娜 AI 助手用户态深查结论已落盘
  （AIASSISTANT_USERSPACE_DEEP），结论
  总数 144→145 份；转达、本地未独立
  复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **AI 助手用户态深查**：llama.cpp
  Qwen3-4B、sherpa-onnx、Piper 本地栈
  可拼；NPU 路径查不到，息屏常听无
  路径。本地对照：NPU 未立项、音频
  H-PD-2 BLOCKED、suspend 默认禁用
  不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，日历任务与联系人用户态深查回传）

- 范围：伊蕾娜日历任务与联系人用户态深查
  结论已落盘（PIM_USERSPACE_DEEP），
  结论总数 145→146 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **日历任务与联系人用户态深查**：
  Nextcloud 为同步中枢；闹钟坎在
  RTC/suspend；拼音/农历/关机闹钟
  不承诺。本地对照：RTC 可读性未知、
  alarm 未验、suspend 默认禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，摄影与相册用户态深查回传）

- 范围：伊蕾娜摄影与相册用户态深查
  结论已落盘（PHOTO_USERSPACE_DEEP），
  结论总数 146→147 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **摄影与相册用户态深查**：相册+云
  中枢先行、拍照等 CAMSS；libcamera
  Soft ISP 为现实路径；Immich/Ente/
  Syncthing 三候选。本地对照：相机
  后置、RAW 后置可用相机排除不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，笔记与文档用户态深查回传）

- 范围：伊蕾娜笔记与文档用户态深查
  结论已落盘（NOTES_USERSPACE_DEEP），
  结论总数 147→148 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **笔记与文档用户态深查**：Markdown
  文件夹迁移、云端真相源；Papers/
  Okular 候选；Joplin 不支持坚果云、
  小米云无 API。本地对照：FBE 不可
  直挂、userdata 核心集未采不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，文件管理用户态深查回传）

- 范围：伊蕾娜文件管理用户态深查
  结论已落盘（FILES_USERSPACE_DEEP），
  结论总数 148→149 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **文件管理用户态深查**：Nautilus/
  Portfolio 或 Dolphin/Index 随 shell
  定版；userdata 不直挂；NCM+SSH
  先行，LocalSend/Syncthing 次之，
  MTP 后置。本地对照：FBE 不可直挂、
  独立交换区未立项、userdata 核心集
  未采不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，视频播放用户态深查回传）

- 范围：伊蕾娜视频播放用户态深查
  结论已落盘（VIDEO_PLAYBACK_USERSPACE_DEEP），
  结论总数 149→150 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **视频播放用户态深查**：Clapper/
  Showtime+GStreamer V4L2 硬解，
  Widevine L3 上限，坎在 iris/A825
  驱动层。本地对照：iris 未立项、
  Mesa M0 未定、音频 L2 OUT 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，浏览器用户态深查回传）

- 范围：伊蕾娜浏览器用户态深查
  结论已落盘（BROWSER_USERSPACE_DEEP），
  结论总数 150→151 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **浏览器用户态深查**：Firefox 扩展
  隐私主力+Chromium PWA 硬解对照
  双策略。本地对照：Mesa M0 未定、
  iris 未立项、中文输入高风险不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，音乐与音频用户态深查回传）

- 范围：伊蕾娜音乐与音频用户态深查
  结论已落盘（MUSIC_USERSPACE_DEEP），
  结论总数 151→152 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **音乐与音频用户态深查**：用户态
  齐备、播客 gpodder 可先行，门槛在
  声卡/蓝牙/suspend 息屏续播，通话
  录音不承诺。本地对照：音频 L2 OUT、
  H-PD-2 BLOCKED 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，主屏启动器用户态深查回传）

- 范围：伊蕾娜主屏启动器用户态深查
  结论已落盘（LAUNCHER_USERSPACE_DEEP），
  结论总数 152→153 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **主屏启动器用户态深查**：Phosh
  概览求稳、Plasma Folio 求习惯，
  缺边缘返回，坎在显示/触摸链。
  本地对照：触控 L0 OUT/L1 预备、
  shell 未定版不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，系统设置与个性化用户态深查回传）

- 范围：伊蕾娜系统设置与个性化用户态深查
  结论已落盘（SETTINGS_USERSPACE_DEEP），
  结论总数 153→154 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **系统设置与个性化用户态深查**：选壳
  即选设置栈，锁屏基线 PIN+PAM+
  faillock，AOD/指纹不承诺。本地对照：
  shell 未定版、指纹排除、suspend
  默认禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，应用商店与软件更新用户态深查回传）

- 范围：伊蕾娜应用商店与软件更新用户态深查
  结论已落盘（APPSTORE_USERSPACE_DEEP），
  结论总数 154→155 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **应用商店与软件更新用户态深查**：Nix
  管系统、商店只管 Flatpak；OTA 独占
  固件、fwupd 只读盘点。本地对照：
  builder 未定、R-070 未满足不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，输入法与键盘用户态深查回传）

- 范围：伊蕾娜输入法与键盘用户态深查
  结论已落盘（IME_USERSPACE_DEEP），
  结论总数 155→156 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **输入法与键盘用户态深查**：选 shell
  即选框架、无成熟中文+OSK 组合，Rime
  同步现成、语音可落地、手写不现成。
  本地对照：shell 未定版、触控 L0 OUT/
  L1 预备、音频 L2 OUT 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，密码与密钥管理用户态深查回传）

- 范围：伊蕾娜密码与密钥管理用户态深查
  结论已落盘（PASSWORD_USERSPACE_DEEP），
  结论总数 156→157 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **密码与密钥管理用户态深查**：无
  autofill/passkey、TEE 密钥不可导出，
  KeePassXC 或 Bitwarden 扩展为基线，
  长期密钥不提前上机。本地对照：指纹
  排除、PIN+PAM+faillock 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，电话与短信用户态深查回传）

- 范围：伊蕾娜电话与短信用户态深查
  结论已落盘（TELEPHONY_USERSPACE_DEEP），
  结论总数 157→158 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **电话与短信用户态深查**：UI 收敛
  ModemManager，门槛在 MPSS/AudioReach
  语音与来电唤醒，双卡/紧急呼叫不承诺。
  本地对照：基带只读枚举前置、语音/IMS
  排除、音频 L2 OUT 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，智能家居与物联网用户态深查回传）

- 范围：伊蕾娜智能家居与物联网用户态深查
  结论已落盘（SMARTHOME_USERSPACE_DEEP），
  结论总数 158→159 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **智能家居与物联网用户态深查**：HA 客户端
  + Matter controller 服务器外置，Thread
  按 dongle 规划，蓝牙等 bring-up。
  本地对照：蓝牙 L2 预备 load_uA TODO、
  WiFi L1 预备、suspend 默认禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，天气、时钟与小组件用户态深查回传）

- 范围：伊蕾娜天气、时钟与小组件用户态
  深查结论已落盘（WEATHER_CLOCK_USERSPACE_DEEP），
  结论总数 159→160 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **天气、时钟与小组件用户态深查**：手动
  城市天气、世界时钟现成，闹钟卡
  RTC/suspend，AOD 未成熟、关键闹钟
  归 HyperOS。本地对照：suspend 默认
  禁用、定位未立项、AOD 不承诺不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，终端与 Shell 用户态深查回传）

- 范围：伊蕾娜终端与 Shell 用户态
  深查结论已落盘（TERMINAL_USERSPACE_DEEP），
  结论总数 160→161 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **终端与 Shell 用户态深查**：最易迁移层
  Phosh+Stevia 证据闭合，
  ProxyJump+mosh+tmux 基线。本地对照：
  shell 未定版、L0 SSH 设计已定、
  中文 OSK 约束不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，扫码与二维码用户态深查回传）

- 范围：伊蕾娜扫码与二维码用户态
  深查结论已落盘（QR_USERSPACE_DEEP），
  结论总数 161→162 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **扫码与二维码用户态深查**：不阻塞
  UEFI、生成与图片解码先行，相机扫码
  卡相机栈、NFC 卡控制器，ZXing-C++
  覆盖 DataMatrix/PDF417，支付归
  HyperOS。本地对照：可用相机排除、
  ST21NFC 不匹配、支付闭环留
  HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，运动与健身记录用户态深查回传）

- 范围：伊蕾娜运动与健身记录用户态
  深查结论已落盘（FITNESS_USERSPACE_DEEP），
  结论总数 162→163 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **运动与健身记录用户态深查**：不阻塞
  UEFI、自动步数断 SSC，GPS 瓶颈
  modem 功耗保活，BLE 心率可拼、
  无 Health Connect 等价。本地对照：
  传感器 L2 预备等 H-PD-2、suspend
  默认禁用、定位未立项不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，计算器与小工具用户态深查回传）

- 范围：伊蕾娜计算器与小工具用户态
  深查结论已落盘（UTILITIES_USERSPACE_DEEP），
  结论总数 163→164 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **计算器与小工具用户态深查**：不阻塞
  UEFI 分层，录音卡麦克风、手电筒卡
  flash、指南针卡 SSC，转写与通话
  录音归 HyperOS。本地对照：音频 L2
  OUT、H-PD-2 BLOCKED、传感器 L2
  预备不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，桌面模式与外接显示用户态深查回传）

- 范围：伊蕾娜桌面模式与外接显示用户态
  深查结论已落盘（DESKTOP_MODE_USERSPACE_DEEP），
  结论总数 164→165 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **桌面模式与外接显示用户态深查**：不阻塞
  UEFI，瓶颈视频通路 USB2.0/无 DP，
  原生外屏不成立；仅内屏横屏+蓝牙
  键鼠+无线镜像绕行。本地对照：显示
  触控 L1 预备、USB gadget L0 IN、
  外接显示未立项不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，语音备忘录音用户态深查回传）

- 范围：伊蕾娜语音备忘录音用户态
  深查结论已落盘（VOICE_MEMO_USERSPACE_DEEP），
  结论总数 165→166 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **语音备忘录音用户态深查**：不阻塞
  UEFI，录音卡采集链、中文转写可拼；
  蜂窝通话录音结构缺口、VoIP 先行，
  HyperOS 承担。本地对照：音频 L2
  OUT、H-PD-2 BLOCKED 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，壁纸与锁屏个性化用户态深查回传）

- 范围：伊蕾娜壁纸与锁屏个性化用户态
  深查结论已落盘（WALLPAPER_LOCKSCREEN_USERSPACE_DEEP），
  结论总数 166→167 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **壁纸与锁屏个性化用户态深查**：不阻塞
  UEFI，静态/幻灯片/每日壁纸现成，动态
  卡硬解，AOD 结构性缺失、HyperOS 承担。
  本地对照：显示触控 L1 预备、suspend
  默认禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，游戏模式与性能调度用户态深查回传）

- 范围：伊蕾娜游戏模式与性能调度用户态
  深查结论已落盘（GAMING_MODE_USERSPACE_DEEP），
  结论总数 167→168 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **游戏模式与性能调度用户态深查**：不阻塞
  UEFI，无一体化靠拼装，卡 OPP/EM/
  thermal 数据，HyperOS 重度游戏闭环。
  本地对照：GPU L0 OUT、电源遥测待
  标定不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，多用户与访客模式用户态深查回传）

- 范围：伊蕾娜多用户与访客模式用户态
  深查结论已落盘（MULTIUSER_GUEST_USERSPACE_DEEP），
  结论总数 168→169 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **多用户与访客模式用户态深查**：不阻塞
  UEFI，仅登出换用户，访客/儿童拼装
  弱于 HyperOS、双系统扩绕过面。
  本地对照：NixOS minimal 单用户口径、
  分区仅设计不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，截图与录屏用户态深查回传）

- 范围：伊蕾娜截图与录屏用户态
  深查结论已落盘（SCREENSHOT_RECORD_USERSPACE_DEEP），
  结论总数 169→170 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **截图与录屏用户态深查**：不阻塞
  UEFI，用户态成熟，门槛 GPU/编码器/
  音频/P2P；无长截图、软编兜底、硬编
  卡 iris、权限弱于 Android。
  本地对照：GPU L0 OUT、Mesa 825 缺失、
  音频 L2 OUT 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，分屏与多窗口用户态深查回传）

- 范围：伊蕾娜分屏与多窗口用户态
  深查结论已落盘（SPLITSCREEN_USERSPACE_DEEP），
  结论总数 170→171 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **分屏与多窗口用户态深查**：不阻塞
  UEFI，合成器策略、无一键分屏；
  KWin 最接近，HyperOS 成熟分屏、
  NixOS 梯度推进。
  本地对照：显示触控 L1 预备、
  GPU L0 OUT 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，查找设备与防丢失用户态深查回传）

- 范围：伊蕾娜查找设备与防丢失用户态
  深查结论已落盘（FINDMY_USERSPACE_DEEP），
  结论总数 171→172 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **查找设备与防丢失用户态深查**：不阻塞
  UEFI，拼图缺 daemon 通路；无激活锁、
  无系统级唤醒，HyperOS 查找激活锁。
  本地对照：基带只读枚举前置、
  suspend 默认禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，快捷方式与自动化用户态深查回传）

- 范围：伊蕾娜快捷方式与自动化用户态
  深查结论已落盘（SHORTCUTS_AUTOMATION_USERSPACE_DEEP），
  结论总数 172→173 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **快捷方式与自动化用户态深查**：无统一
  Shortcuts 引擎、靠拼装；Phosh 锁屏最强、
  Folio 最接近 Android，HyperOS 成熟模式、
  NixOS 梯度自建。
  本地对照：HA 客户端口径、
  suspend 默认禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，应用双开与工作资料用户态深查回传）

- 范围：伊蕾娜应用双开与工作资料用户态
  深查结论已落盘（DUAL_APPS_USERSPACE_DEEP），
  结论总数 173→174 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **应用双开与工作资料用户态深查**：无一键
  双开，浏览器可真双开、GTK 单实例无解；
  隔离拼装，HyperOS 双账号。
  本地对照：NixOS minimal 单用户口径、
  分区仅设计 PL-01..09 未满足不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，显示色彩与护眼用户态深查回传）

- 范围：伊蕾娜显示色彩与护眼用户态
  深查结论已落盘（DISPLAY_COLOR_EYECARE_USERSPACE_DEEP），
  结论总数 174→175 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **显示色彩与护眼用户态深查**：协议成熟、
  门槛 DPU LUT/面板表征/DDIC 调光未确认；
  phoc gamma+sRGB，KWin/Mutter P3/HDR，
  HyperOS 色彩护眼。
  本地对照：面板已闭合、DDIC 未知，
  显示触控 L1 预备不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，手势与按键用户态深查回传）

- 范围：伊蕾娜手势与按键用户态
  深查结论已落盘（GESTURES_BUTTONS_USERSPACE_DEEP），
  结论总数 175→176 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **手势与按键用户态深查**：基础手势有、
  边缘返回等无原生；libinput 不解释手势，
  拼装无跟手，HyperOS 全套手势。
  本地对照：按键 L0 IN、触控 L1 预备，
  suspend 默认禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，字体与排版用户态深查回传）

- 范围：伊蕾娜字体与排版用户态
  深查结论已落盘（FONTS_USERSPACE_DEEP），
  结论总数 176→177 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **字体与排版用户态深查**：Noto 可再分发、
  MiSans 不可打包；scale 3 逻辑宽约 427，
  分数缩放有重采样代价。
  本地对照：面板宽 1280 算术一致，
  思源/Noto CJK 为本地候选不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，铃声与震动反馈用户态深查回传）

- 范围：伊蕾娜铃声与震动反馈用户态
  深查结论已落盘（RINGTONE_VIBRATION_USERSPACE_DEEP），
  结论总数 177→178 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **铃声与震动反馈用户态深查**：feedbackd
  骨架成熟，门槛音频/震动/suspend 未确认；
  勿扰缺定时/联系人例外策略层。
  本地对照：音频 L2 OUT、H-PD-2 BLOCKED，
  suspend 默认禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，全局搜索用户态深查回传）

- 范围：伊蕾娜全局搜索用户态
  深查结论已落盘（GLOBAL_SEARCH_USERSPACE_DEEP），
  结论总数 178→179 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **全局搜索用户态深查**：Folio 下滑最接近
  HyperOS，GNOME provider 最完整；拼音
  首字母需自补，中文全文 Recoll 最强。
  本地对照：shell 未定版，中文 OSK 为墙
  不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，主题与图标用户态深查回传）

- 范围：伊蕾娜主题与图标用户态
  深查结论已落盘（THEME_ICONS_USERSPACE_DEEP），
  结论总数 179→180 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **主题与图标用户态深查**：手动深色/默认
  图标/取色现成；定时、per-app、统一形状、
  完整 Material You 结构缺口。
  本地对照：shell 未定版，显示触控 L1
  预备不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，状态栏与通知中心用户态深查回传）

- 范围：伊蕾娜状态栏与通知中心用户态
  深查结论已落盘（STATUSBAR_NOTIFICATIONS_USERSPACE_DEEP），
  结论总数 180→181 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **状态栏与通知中心用户态深查**：Phosh
  贴挖孔插件化，Plasma 通知最全；无
  Channels/snooze，分组历史 shell 私有。
  本地对照：shell 未定版，显示触控 L1
  预备不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，电池与充电管理用户态深查回传）

- 范围：伊蕾娜电池与充电管理用户态
  深查结论已落盘（BATTERY_CHARGING_USERSPACE_DEEP），
  结论总数 181→182 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **电池与充电管理用户态深查**：UPower
  正门押 ADSP 在线；阈值接口有、90W
  不承诺；无 per-app 排行、无 Doze。
  本地对照：遥测 guard 待标定、suspend
  默认禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，应用权限与隐私指示器用户态深查回传）

- 范围：伊蕾娜应用权限与隐私指示器用户态
  深查结论已落盘（PERMISSIONS_PRIVACY_USERSPACE_DEEP），
  结论总数 182→183 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **应用权限与隐私指示器用户态深查**：无
  统一运行时权限、native 不受门控；
  隐私指示 GNOME 最全；撤销双层无
  仅本次。本地对照：LSM bpf-only、
  shell 未定版不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，存储管理与清理用户态深查回传）

- 范围：伊蕾娜存储管理与清理用户态
  深查结论已落盘（STORAGE_CLEANUP_USERSPACE_DEEP），
  结论总数 183→184 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **存储管理与清理用户态深查**：无
  分类一键清理、拼装口径不可加；
  Nix GC 保守删代失回滚；userdata
  FBE 不能普通挂载清理。本地对照：
  分区仅设计、super 尾部禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，亮度与自动亮度用户态深查回传）

- 范围：伊蕾娜亮度与自动亮度用户态
  深查结论已落盘（BRIGHTNESS_USERSPACE_DEEP），
  结论总数 184→185 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **亮度与自动亮度用户态深查**：手动链
  现成押 backlight 语义；自动算法前提
  ALS 经 SensorProxy；HBM 无通用接口。
  本地对照：面板已闭合、DDIC 未知不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，屏幕旋转与方向锁定用户态深查回传）

- 范围：伊蕾娜屏幕旋转与方向锁定用户态
  深查结论已落盘（ROTATION_USERSPACE_DEEP），
  结论总数 185→186 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **屏幕旋转与方向锁定用户态深查**：四对齐
  成败、SSC accel 默认禁用；横屏逻辑
  约 924×427 极矮。本地对照：传感器
  L2 预备、显示触控 L1 预备不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，飞行模式与网络切换用户态深查回传）

- 范围：伊蕾娜飞行模式与网络切换用户态
  深查结论已落盘（AIRPLANE_NETWORK_USERSPACE_DEEP），
  结论总数 186→187 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **飞行模式与网络切换用户态深查**：无单一
  飞行开关需自有状态机；Wi-Fi 优先靠
  metric、双卡 MSSS 单活。本地对照：
  WiFi L1 预备、基带只读枚举不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，音量与音频输出切换用户态深查回传）

- 范围：伊蕾娜音量与音频输出切换用户态
  深查结论已落盘（VOLUME_AUDIO_USERSPACE_DEEP），
  结论总数 187→188 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **音量与音频输出切换用户态深查**：PipeWire
  切换成形卡 topology/UCM/功放；分轨初步、
  LHDC 缺席，focus 无强制仲裁。本地对照：
  音频 L2 OUT、H-PD-2 BLOCKED 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，锁屏与解锁用户态深查回传）

- 范围：伊蕾娜锁屏与解锁用户态
  深查结论已落盘（LOCKSCREEN_USERSPACE_DEEP），
  结论总数 188→189 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **锁屏与解锁用户态深查**：无 LSKF、
  PIN 走 PAM 短 PIN 不等同 HyperOS；
  指纹 TA ABI 缺失长期阻塞。本地对照：
  指纹排除不立项、分区仅设计不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，VPN 与代理用户态深查回传）

- 范围：伊蕾娜 VPN 与代理用户态
  深查结论已落盘（VPN_PROXY_USERSPACE_DEEP），
  结论总数 189→190 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **VPN 与代理用户态深查**：NM WireGuard
  骨架缺移动语义；分应用无 per-UID、
  无 kill switch，DNS 泄漏风险先全隧道。
  本地对照：WiFi L1 预备、基带只读枚举不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，勿扰与专注模式用户态深查回传）

- 范围：伊蕾娜勿扰与专注模式用户态
  深查结论已落盘（DND_FOCUS_USERSPACE_DEEP），
  结论总数 190→191 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **勿扰与专注模式用户态深查**：手动勿扰
  现成定时需协调器；联系人例外无、
  CBM 强制发声缺口，先手动定时闹钟放行。
  本地对照：shell 未定版、suspend 禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，蓝牙配对与连接管理用户态深查回传）

- 范围：伊蕾娜蓝牙配对与连接管理用户态
  深查结论已落盘（BLUETOOTH_PAIRING_USERSPACE_DEEP），
  结论总数 191→192 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **蓝牙配对与连接管理用户态深查**：BlueZ
  骨架门槛控制器固件 BD_ADDR；双系统
  bond 互顶，LE Audio 缺 UI 先经典+HID。
  本地对照：WCN7750、load_uA TODO 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，Wi-Fi 连接管理用户态深查回传）

- 范围：伊蕾娜 Wi-Fi 连接管理用户态
  深查结论已落盘（WIFI_CONNECTION_USERSPACE_DEEP），
  结论总数 192→193 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **Wi-Fi 连接管理用户态深查**：NM 成熟
  墙芯片驱动固件；随机 MAC 默认差
  扫码缺，autoconnect 不抢占 EAP-SIM 差距。
  本地对照：WCN7750、WiFi L1 预备不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，移动数据与 SIM 管理用户态深查回传）

- 范围：伊蕾娜移动数据与 SIM 管理用户态
  深查结论已落盘（MOBILE_DATA_SIM_USERSPACE_DEEP），
  结论总数 193→194 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **移动数据与 SIM 管理用户态深查**：胜负
  modem 固件 QMI；MM 仅 MSSS 切卡重探测，
  漫游默认放行须改 true 流量自建账本。
  本地对照：基带只读枚举、移动数据后置不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，热点与共享网络用户态深查回传）

- 范围：伊蕾娜热点与共享网络用户态
  深查结论已落盘（HOTSPOT_SHARING_USERSPACE_DEEP），
  结论总数 194→195 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **热点与共享网络用户态深查**：零件齐
  墙并发 UDC modem；NM 无 WPA3 并发
  hostapd 自备，设备管理落差先 NM+USB。
  本地对照：WiFi L1 预备、移动数据后置不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，USB 连接模式用户态深查回传）

- 范围：伊蕾娜 USB 连接模式用户态
  深查结论已落盘（USB_MODE_USERSPACE_DEEP），
  结论总数 195→196 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **USB 连接模式用户态深查**：墙 DWC3/PHY
  充电固件；不复刻 MTP+ADB 用 NCM/ACM/SSH
  互斥，OTG 固件门后先充电 MTP NCM ACM 基线。
  本地对照：L0 gadget+SSH、充电遥测不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，账号与同步用户态深查回传）

- 范围：伊蕾娜账号与同步用户态
  深查结论已落盘（ACCOUNT_SYNC_USERSPACE_DEEP），
  结论总数 196→197 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **账号与同步用户态深查**：无小米账号
  自托管拼装；备份五件套离线根密钥，
  接力文件现成妙享封闭。
  本地对照：★加密上云、口令单副本不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，位置定位权限用户态深查回传）

- 范围：伊蕾娜位置定位权限用户态
  深查结论已落盘（LOCATION_PERMISSION_USERSPACE_DEEP），
  结论总数 197→198 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **位置定位权限用户态深查**：墙 modem
  LOC 暴露无精确模糊分档；MLS 退役
  BeaconDB 实验，GeoClue 收紧单源关网络源。
  本地对照：基带只读枚举、移动数据后置不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，设备管理企业管控用户态深查回传）

- 范围：伊蕾娜设备管理企业管控用户态
  深查结论已落盘（DEVICE_MANAGEMENT_USERSPACE_DEEP），
  结论总数 198→199 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **设备管理企业管控用户态深查**：墙注册
  命令通道证明；attestation 缺口合规自报，
  HyperOS 企业面 NixOS 研究机。
  本地对照：多用户访客拼装弱、权限无统一运行时不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，屏幕使用时间与数字健康用户态深查回传）

- 范围：伊蕾娜屏幕使用时间与数字健康用户态
  深查结论已落盘（SCREEN_TIME_USERSPACE_DEEP），
  结论总数 199→200 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **屏幕使用时间与数字健康用户态深查**：数字健康零件分三家 ActivityWatch、无单一套件等价闭环。
  本地对照：运动自动步数断 SSC、suspend 默认禁用、勿扰定时需协调器不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，键鼠与外设用户态深查回传）

- 范围：伊蕾娜键鼠与外设用户态
  深查结论已落盘（KEYBOARD_MOUSE_USERSPACE_DEEP），
  结论总数 200→201 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **键鼠与外设用户态深查**：键鼠三路现成、墙在枚举与 host。
  本地对照：桌面 USB2.0/无 DP、USB 墙 DWC3/PHY/role、蓝牙先经典+HID不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，家长控制用户态深查回传）

- 范围：伊蕾娜家长控制用户态
  深查结论已落盘（PARENTAL_CONTROL_USERSPACE_DEEP），
  结论总数 201→202 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **家长控制用户态深查**：家长本地齐远程自建、双系统可绕。
  本地对照：多用户访客拼装弱、设备管理 attestation 自报、权限无统一运行时不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，系统监控诊断用户态深查回传）

- 范围：伊蕾娜系统监控诊断用户态
  深查结论已落盘（SYSTEM_MONITORING_USERSPACE_DEEP），
  结论总数 202→203 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **系统监控诊断用户态深查**：墙传感器注册 GPU 分叉限容、硬崩丢日志。
  本地对照：传感器等 H-PD-2、GPU Mesa 缺表、pstore 双 guard 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，文件压缩归档校验用户态深查回传）

- 范围：伊蕾娜文件压缩归档校验用户态
  深查结论已落盘（ARCHIVE_COMPRESSION_USERSPACE_DEEP），
  结论总数 203→204 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **文件压缩归档校验用户态深查**：CLI 齐、7z 加密分卷可用，墙在中文编码。
  本地对照：文件管理浏览整理、★加密上云 gpg AES256、终端最易迁移不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，远程桌面远程协助用户态深查回传）

- 范围：伊蕾娜远程桌面远程协助用户态
  深查结论已落盘（REMOTE_DESKTOP_USERSPACE_DEEP），
  结论总数 204→205 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **远程桌面远程协助用户态深查**：被控随 shell、GRD 唯一登录屏，主控 Remmina、投屏 AirPlay。
  本地对照：shell 未定版、桌面模式无 DP、权限无统一运行时不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，打印扫描用户态深查回传）

- 范围：伊蕾娜打印扫描用户态
  深查结论已落盘（PRINT_SCAN_USERSPACE_DEEP），
  结论总数 205→206 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **打印扫描用户态深查**：网络 driverless 打印、eSCL 扫描现成，墙在多播发现与 USB host。
  本地对照：WiFi L1 WCN7750、USB 墙 DWC3/PHY/role、suspend 默认禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，任务管理习惯用户态深查回传）

- 范围：伊蕾娜任务管理习惯用户态
  深查结论已落盘（TASK_HABIT_USERSPACE_DEEP），
  结论总数 206→207 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **任务管理习惯用户态深查**：CalDAV VTODO 同步现成，习惯格式锁定，墙在提醒唤醒。
  本地对照：账号自托管拼装、suspend 默认禁用、闹钟卡 RTC 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，会议视频通话用户态深查回传）

- 范围：伊蕾娜会议视频通话用户态
  深查结论已落盘（MEETING_VIDEO_USERSPACE_DEEP），
  结论总数 207→208 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **会议视频通话用户态深查**：浏览器 WebRTC 主线原生无 aarch64，硬编 Iris 实验软编先行、摄像头最大不确定，RNNoise 常开。
  本地对照：相机可用排除、音频 H-PD-2 BLOCKED、浏览器双策略不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，思维导图白板用户态深查回传）

- 范围：伊蕾娜思维导图白板用户态
  深查结论已落盘（MINDMAP_WHITEBOARD_USERSPACE_DEEP），
  结论总数 208→209 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **思维导图白板用户态深查**：墙在竖屏打包协作、无主动笔；Minder 互通、Excalidraw 竖屏，tldraw 非开源排除。
  本地对照：显示触控 L1、NT38771 THP、账号自托管拼装不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，个人记账发票管理用户态深查回传）

- 范围：伊蕾娜个人记账发票管理用户态
  深查结论已落盘（ACCOUNTING_INVOICE_USERSPACE_DEEP），
  结论总数 209→210 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **个人记账发票管理用户态深查**：墙在竖屏多币种发票解析；Actual 单币种、Firefly 多币种，发票结构化优先 OCR 兜底。
  本地对照：账号自托管拼装、支付闭环留 HyperOS、扫码图片解码先行不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，翻译词典用户态深查回传）

- 范围：伊蕾娜翻译词典用户态
  深查结论已落盘（TRANSLATION_DICTIONARY_USERSPACE_DEEP），
  结论总数 210→211 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **翻译词典用户态深查**：离线可拼、墙在拍照划词；Argos 中英首选，GoldenDict 格式全移动缺。
  本地对照：相机可用排除、中文 OSK 无成熟组合、扫码图片解码先行不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，日记手账用户态深查回传）

- 范围：伊蕾娜日记手账用户态
  深查结论已落盘（DIARY_JOURNAL_USERSPACE_DEEP），
  结论总数 211→212 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **日记手账用户态深查**：墙在竖屏打包 ML E2EE；Simple Diary Markdown 首选，照片手账 Immich 与 Ente 二选一。
  本地对照：显示触控 L1、中文 OSK 无成熟组合、账号自托管拼装不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，播客制作音频编辑用户态深查回传）

- 范围：伊蕾娜播客制作音频编辑用户态
  深查结论已落盘（PODCAST_AUDIO_USERSPACE_DEEP），
  结论总数 212→213 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **播客制作音频编辑用户态深查**：墙在麦克风 Codec USB 竖屏；USB 麦 PipeWire Audacity ffmpeg 链，蓝牙麦不作主麦。
  本地对照：音频 L2 OUT、H-PD-2 BLOCKED、语音备忘卡采集链不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，电子证件票夹用户态深查回传）

- 范围：伊蕾娜电子证件票夹用户态
  深查结论已落盘（DIGITAL_ID_WALLET_USERSPACE_DEEP），
  结论总数 213→214 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **电子证件票夹用户态深查**：条码票券可拼墙验签锁屏；电子证件不可迁移；NFC 读卡可行模拟受限。
  本地对照：扫码图片解码先行、锁屏无 LSKF、NFC ST21NFC 不匹配后置不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，宠物植物养护用户态深查回传）

- 范围：伊蕾娜宠物植物养护用户态
  深查结论已落盘（PET_PLANT_USERSPACE_DEEP），
  结论总数 214→215 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **宠物植物养护用户态深查**：墙在提醒唤醒竖屏许可；宠物 EinVault Grocy Immich，植物 HortusFox、识别 Pl@ntNet。
  本地对照：suspend 默认禁用、闹钟卡 RTC、账号自托管拼装不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，菜谱烹饪用户态深查回传）

- 范围：伊蕾娜菜谱烹饪用户态
  深查结论已落盘（RECIPE_COOKING_USERSPACE_DEEP），
  结论总数 215→216 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **菜谱烹饪用户态深查**：Mealie Grocy PWA 首选，Mealie 简体中文查不到、中文导入须解析加人工校对；KClock 多计时常亮。
  本地对照：账号自托管拼装、中文 OSK 无成熟组合、suspend 默认禁用不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，家庭共享亲情关怀用户态深查回传）

- 范围：伊蕾娜家庭共享亲情关怀用户态
  深查结论已落盘（FAMILY_SHARING_USERSPACE_DEEP），
  结论总数 216→217 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **家庭共享亲情关怀用户态深查**：家庭三选 Nextcloud 省事 Ente E2EE Immich 体验；位置须自写守护、远程协助 Phosh 被控受阻；长辈模式不可一键等价。
  本地对照：账号自托管拼装、定位权限与 suspend 默认禁用、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，车辆出行记录用户态深查回传）

- 范围：伊蕾娜车辆出行记录用户态
  深查结论已落盘（VEHICLE_TRAVEL_USERSPACE_DEEP），
  结论总数 217→218 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **车辆出行记录用户态深查**：账本解耦墙 GNSS 功耗；LubeLogger May 竖屏 PWA；轨迹三选采集端自写。
  本地对照：定位权限、suspend 默认禁用、账号自托管拼装不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，儿童育儿用户态深查回传）

- 范围：伊蕾娜儿童育儿用户态
  深查结论已落盘（CHILD_PARENTING_USERSPACE_DEEP），
  结论总数 218→219 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **儿童育儿用户态深查**：墙在提醒唤醒、儿童模式双系统可绕过；Baby Buddy CalDAV Ente/Immich；疫苗三元组、曲线 WHO 与 WS/T 423 双标准。
  本地对照：suspend 默认禁用、账号自托管拼装、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，健身运动训练用户态深查回传）

- 范围：伊蕾娜健身运动训练用户态
  深查结论已落盘（FITNESS_TRAINING_USERSPACE_DEEP），
  结论总数 219→220 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **健身运动训练用户态深查**：墙在蓝牙/SSC/GNSS 采集未证；Liftosaur 离线 PWA、wger 常开服务器；FIT 母本归档、BLE 胸带 RR 是 HRV 前提。
  本地对照：传感器 L2 可预备、蓝牙先经典+HID、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，医疗健康记录用户态深查回传）

- 范围：伊蕾娜医疗健康记录用户态
  深查结论已落盘（MEDICAL_HEALTH_USERSPACE_DEEP），
  结论总数 220→221 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **医疗健康记录用户态深查**：墙在提醒唤醒、BLE 私有协议；Paperless-ngx 档案、ntfy/CalDAV 三态推送；血压血糖手动 CSV、BLE 标准 GATT 逐台核。
  本地对照：suspend 默认禁用、闹钟卡 RTC、账号自托管拼装、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，睡眠作息用户态深查回传）

- 范围：伊蕾娜睡眠作息用户态
  深查结论已落盘（SLEEP_SCHEDULE_USERSPACE_DEEP），
  结论总数 221→222 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **睡眠作息用户态深查**：墙在闹钟唤醒链、整夜采集功耗；作息长表+Syncthing、Gadgetbridge SQLite 入库；打鼾 YAMNet 非诊断、不报 AHI。
  本地对照：suspend 默认禁用、闹钟卡 RTC、传感器 L2 可预备、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，饮食营养记录用户态深查回传）

- 范围：伊蕾娜饮食营养记录用户态
  深查结论已落盘（NUTRITION_USERSPACE_DEEP），
  结论总数 222→223 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **饮食营养记录用户态深查**：墙在中文食物数据、竖屏缺位、BLE 秤协议；wger/NutriTrace 竖屏 PWA、USDA CC0+OFF 补充；体重平滑、原始不覆盖。
  本地对照：账号自托管拼装、蓝牙先经典+HID、suspend 默认禁用、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，经期生殖健康记录用户态深查回传）

- 范围：伊蕾娜经期生殖健康记录用户态
  深查结论已落盘（PERIOD_REPRODUCTIVE_USERSPACE_DEEP），
  结论总数 223→224 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **经期生殖健康记录用户态深查**：墙在原生应用缺位、中文算法深度；drip 英文深、中文基础；排卵预测不高于 21% 不作避孕、孕期开源缺位。
  本地对照：suspend 默认禁用、账号自托管拼装、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，情绪心理健康用户态深查回传）

- 范围：伊蕾娜情绪心理健康用户态
  深查结论已落盘（MOOD_MENTAL_USERSPACE_DEEP），
  结论总数 224→225 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **情绪心理健康用户态深查**：拼装 moodiary 等+Blanket 白噪音，无单一应用满足原生中文 E2EE；PHQ-9/GAD-7 筛查非诊断，危机入口 12356 与 110/120 常驻。
  本地对照：账号自托管拼装、中文 OSK 无成熟组合、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，习惯打卡戒断用户态深查回传）

- 范围：伊蕾娜习惯打卡戒断用户态
  深查结论已落盘（HABIT_QUIT_USERSPACE_DEEP），
  结论总数 225→226 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **习惯打卡戒断用户态深查**：mhabit 双系统同装唯一不用自写客户端；戒断事件日志不作诊断、戒酒突然停饮须就医提示；原生习惯应用与 nixpkgs 包查不到。
  本地对照：suspend 默认禁用、账号自托管拼装、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，老年与无障碍关怀用户态深查回传）

- 范围：伊蕾娜老年与无障碍关怀用户态
  深查结论已落盘（ELDERLY_ACCESSIBILITY_USERSPACE_DEEP），
  结论总数 226→227 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **老年与无障碍关怀用户态深查**：无一键简易模式、读屏触摸探索缺位；跌倒只作疑似告警人工确认；Phosh 锁屏紧急拨号实验性默认禁用，SOS 保底留 HyperOS。
  本地对照：显示/触控 L1 预备、suspend 默认禁用、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，求职与简历用户态深查回传）

- 范围：伊蕾娜求职与简历用户态
  深查结论已落盘（JOB_RESUME_USERSPACE_DEEP），
  结论总数 227→228 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **求职与简历用户态深查**：Reactive Resume 自托管 + Typst/JSON Resume 纯文本母版双轨；投递只能本人手动，自动投递/刷投/抓取违规。
  本地对照：账号自托管拼装、中文 OSK 无成熟组合、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，工作协作与项目管理用户态深查回传）

- 范围：伊蕾娜工作协作与项目管理用户态
  深查结论已落盘（WORK_COLLABORATION_USERSPACE_DEEP），
  结论总数 228→229 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **工作协作与项目管理用户态深查**：常开 Nextcloud 或 Vikunja 作任务真源 + 竖屏 PWA/Planify；Vikunja CalDAV 官方 early alpha 有 bug，Deck 卡片不是 VTODO；飞书/钉钉/企微闭源生态不可迁移。
  本地对照：账号自托管拼装、CalDAV VTODO 口径、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，租房与搬家用户态深查回传）

- 范围：伊蕾娜租房与搬家用户态
  深查结论已落盘（RENTAL_MOVING_USERSPACE_DEEP），
  结论总数 229→230 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **租房与搬家用户态深查**：找房只能本人手动，本地只做对比表/评分/时间线，不爬取不批量联系；记录层 Paperless-ngx 合同 OCR + Actual 押金租金账 + Homebox 搬家箱贴 + CalDAV 任务；《住房租赁条例》2025-09-15 施行口径已核（转达）。
  本地对照：账号自托管拼装、suspend 默认禁用、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，二手闲置与回收用户态深查回传）

- 范围：伊蕾娜二手闲置与回收用户态
  深查结论已落盘（SECOND_HAND_USERSPACE_DEEP），
  结论总数 230→231 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **二手闲置与回收用户态深查**：成交层闭源，Linux 只做准备层文案/图片/比价/台账/面单；闲鱼有官方网页端、闭环回 App，转转 2025 关停 C2C；出售前自擦除+索清除报告，NIST SP 800-88 Rev.2 为锚。
  本地对照：账号自托管拼装、★备份口径、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，婚礼与活动策划用户态深查回传）

- 范围：伊蕾娜婚礼与活动策划用户态
  深查结论已落盘（WEDDING_EVENT_USERSPACE_DEEP），
  结论总数 231→232 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **婚礼与活动策划用户态深查**：通用件拼装（Nextcloud Forms+ODS/CSV 母版+Actual/Firefly+Paperless+Vikunja+Immich/Ente），专用开源婚礼应用成熟度低不作默认推荐；红包台账与预算分离加密最小共享；请柬触达与红包留 HyperOS。
  本地对照：账号自托管拼装、敏感件不进研究包、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，装修与家居改造用户态深查回传）

- 范围：伊蕾娜装修与家居改造用户态
  深查结论已落盘（HOME_RENOVATION_USERSPACE_DEEP），
  结论总数 232→233 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **装修与家居改造用户态深查**：拼装 Vikunja 甘特+CalDAV/Actual 分期预算/Grocy+Homebox 材料保修/Paperless 合同/Immich 阶段相册/Sweet Home 3D 户型；法定保修 2 年、厨卫防渗漏 5 年（转达）；签约付款本人确认，不爬平台报价。
  本地对照：账号自托管拼装、敏感件不进研究包、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，园艺与阳台种植用户态深查回传）

- 范围：伊蕾娜园艺与阳台种植用户态
  深查结论已落盘（GARDENING_USERSPACE_DEEP），
  结论总数 233→234 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **园艺与阳台种植用户态深查**：HortusFox/Grocy+CalDAV 提醒+Immich 时间线，Pl@ntNet API 免费 500/天物种识别、病虫害仅候选筛查；传感器相对指示每盆校准；自动浇水常闭阀+本地最大时长+漏水独立一路+手动总阀缺一不无人值守。
  本地对照：账号自托管拼装、suspend 默认禁用、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，宠物医疗与保险用户态深查回传）

- 范围：伊蕾娜宠物医疗与保险用户态
  深查结论已落盘（PET_MEDICAL_INSURANCE_USERSPACE_DEEP），
  结论总数 234→235 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **宠物医疗与保险用户态深查**：EinVault 自托管档案中枢+Paperless 报告发票归档，芯片/绝育/驱虫字段缺口需绕行；理赔三对应（身份核验照片组+病历检查处方+费用清单发票）、时限分开存；投保理赔留 HyperOS，NixOS 先档案台账材料包时限提醒。
  本地对照：账号自托管拼装、敏感件不进研究包、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，露营与户外活动用户态深查回传）

- 范围：伊蕾娜露营与户外活动用户态
  深查结论已落盘（CAMPING_OUTDOOR_USERSPACE_DEEP），
  结论总数 235→236 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **露营与户外活动用户态深查**：Homebox+Grocy/CSV 装备重量台账，GPX+Markdown/CSV 营地档案，Organic Maps/CoMaps/Pure Maps 离线地图拼装；OSM WGS-84 与 GCJ-02 差数百米不可混用裸坐标；onyx 卫星消息查不到不假设，应急靠行程单失联预案。
  本地对照：账号自托管拼装、定位/suspend、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，收藏品与贵重物品管理用户态深查回传）

- 范围：伊蕾娜收藏品与贵重物品管理用户态
  深查结论已落盘（COLLECTIBLES_USERSPACE_DEEP），
  结论总数 236→237 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **收藏品与贵重物品管理用户态深查**：Homebox 主档案+Koillection 品类借出+Paperless 凭证+估值时间序列长表；家财险贵重物品须特别约定逐件列明才受保、超额无效；清单只记粗位置、加密分离。
  本地对照：账号自托管拼装、敏感件不进研究包、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，家庭应急与防灾用户态深查回传）

- 范围：伊蕾娜家庭应急与防灾用户态
  深查结论已落盘（HOME_EMERGENCY_USERSPACE_DEEP），
  结论总数 237→238 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **家庭应急与防灾用户态深查**：Grocy 物资保质期+Homebox 耐用品+Markdown/纸质应急计划+Paperless/restic 备份，Phosh 锁屏医疗信息；ModemManager CB API 有 CVE 修复须核、onyx modem 暴露查不到；地震预警 SOS 留 HyperOS。
  本地对照：账号自托管拼装、敏感件不进研究包、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，钓鱼与水上活动用户态深查回传）

- 范围：伊蕾娜钓鱼与水上活动用户态
  深查结论已落盘（FISHING_WATER_USERSPACE_DEEP），
  结论总数 238→239 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **钓鱼与水上活动用户态深查**：NocoDB/Baserow 或 CSV 渔获钓点台账+Homebox/Grocy 装备+GPX 航点交换层；潮汐调和常数本地求和极轻量，XTide free 只含美国站、TICON-4 中国站须清点核许可；长江禁渔非一刀切禁休闲垂钓，坐标系标注与 EXIF 去敏纪律。
  本地对照：账号自托管拼装、定位/suspend、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，观鸟与自然观察用户态深查回传）

- 范围：伊蕾娜观鸟与自然观察用户态
  深查结论已落盘（BIRDWATCHING_USERSPACE_DEEP），
  结论总数 239→240 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **观鸟与自然观察用户态深查**：台账 GPX/BirdNET 批处理，Merlin 中国鸟鸣不能押，敏感位置不公开。
  本地对照：账号自托管、定位/suspend、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，天文与观星用户态深查回传）

- 范围：伊蕾娜天文与观星用户态
  深查结论已落盘（ASTRONOMY_USERSPACE_DEEP），
  结论总数 240→241 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **天文与观星用户态深查**：Stellarium 离线拼装，传感器指向与相机长曝光 RAW 为硬件墙，现场留 HyperOS。
  本地对照：账号自托管、相机可用排除、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，骑行与自行车维护用户态深查回传）

- 范围：伊蕾娜骑行与自行车维护用户态
  深查结论已落盘（CYCLING_USERSPACE_DEEP），
  结论总数 241→242 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **骑行与自行车维护用户态深查**：FIT 主档+GPX 派生、BRouter 离线算路，实时导航不押 NixOS。
  本地对照：账号自托管、定位/suspend、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，登山徒步与越野跑用户态深查回传）

- 范围：伊蕾娜登山徒步与越野跑用户态
  深查结论已落盘（HIKING_TRAIL_USERSPACE_DEEP），
  结论总数 242→243 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **登山徒步与越野跑用户态深查**：FIT 主档+GPX 派生、BRouter 算路，爬升滤波敏感，保护区核心区穿越违法。
  本地对照：账号自托管、定位/suspend、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，棋牌与桌游用户态深查回传）

- 范围：伊蕾娜棋牌与桌游用户态
  深查结论已落盘（BOARD_GAMES_USERSPACE_DEEP），
  结论总数 243→244 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **棋牌与桌游用户态深查**：引擎外挂棋谱归档，象棋 GUI 薄、麻将闭源，商业桌游须授权。
  本地对照：账号自托管、中文 OSK、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，滑雪与冬季活动用户态深查回传）

- 范围：伊蕾娜滑雪与冬季活动用户态
  深查结论已落盘（SKIING_WINTER_USERSPACE_DEEP），
  结论总数 244→245 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **滑雪与冬季活动用户态深查**：轨迹归档离线雪道图装备台账，寒冷电池手套触控，购票救援留 HyperOS。
  本地对照：账号自托管、定位/suspend、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，手工与 DIY 制作用户态深查回传）

- 范围：伊蕾娜手工与 DIY 制作用户态
  深查结论已落盘（DIY_CRAFT_USERSPACE_DEEP），
  结论总数 245→246 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **手工与 DIY 制作用户态深查**：离线库台账日志，图纸授权不可再分发，找图纸买材料留 HyperOS。
  本地对照：账号自托管、中文 OSK、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，电影剧集与影音收藏用户态深查回传）

- 范围：伊蕾娜电影剧集与影音收藏用户态
  深查结论已落盘（FILM_TV_USERSPACE_DEEP），
  结论总数 246→247 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **电影剧集与影音收藏用户态深查**：Jellyfin 台账自托管，Widevine L3 限分辨率，豆瓣无官方导出。
  本地对照：账号自托管、视频硬解未验、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，摄影后期与相册整理用户态深查回传）

- 范围：伊蕾娜摄影后期与相册整理用户态
  深查结论已落盘（PHOTO_POST_USERSPACE_DEEP），
  结论总数 247→248 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **摄影后期与相册整理用户态深查**：Immich 非备份、原图+XMP 归档、restic 异地备份。
  本地对照：账号自托管、相机可用排除、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，音乐创作与乐器练习用户态深查回传）

- 范围：伊蕾娜音乐创作与乐器练习用户态
  深查结论已落盘（MUSIC_INSTRUMENT_USERSPACE_DEEP），
  结论总数 248→249 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **音乐创作与乐器练习用户态深查**：低延迟音频墙，离线曲谱节拍调音可拼。
  本地对照：账号自托管、音频阻塞、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，写作与出版用户态深查回传）

- 范围：伊蕾娜写作与出版用户态
  深查结论已落盘（WRITING_PUBLISHING_USERSPACE_DEEP），
  结论总数 249→250 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **写作与出版用户态深查**：Markdown+Git 母本、Pandoc/Typst 排版，投稿平台墙。
  本地对照：账号自托管、中文 OSK、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。

## 增补（2026-12-25 晚间，视频创作与剪辑用户态深查回传）

- 范围：伊蕾娜视频创作与剪辑用户态
  深查结论已落盘（VIDEO_EDITING_USERSPACE_DEEP），
  结论总数 250→251 份；转达、本地未
  独立复核原文。三门、探针 NO-GO、
  UNVERIFIED 禁刷不变。
- **视频创作与剪辑用户态深查**：Iris 硬编墙，Kdenlive/Shotcut 拼装、Olive alpha。
  本地对照：账号自托管、视频硬解未验、闭环留 HyperOS 不变。
- 总览不变：瓶颈仍在每代专属数据、firmware 再分发与
  TZ/Gunyah/PMIC 所有权；vendor 闭包+UEFI 探针路线
  与真机三步不变。
