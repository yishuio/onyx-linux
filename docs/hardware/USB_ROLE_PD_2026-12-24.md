# ONYX USB 角色 / Type-C PD 设计更新（2026-12-24，并行 AM）

- 范围：**主机侧设计 only**。未碰设备、未 adb/fastboot、未刷写、未改共享看板/历史文档；本文只新增本文件。文中一切 sysfs 写入、角色切换、PD 协商动作均为未来探针/bring-up 的设计草案，**不构成执行授权**，执行须另行单独授权并过探针门禁。
- 目标形态：L0 首发单口三职的仲裁——USB gadget NCM+ACM+SSH（调试主通道）、sink 侧安全充电、其余（host/OTG、DP altmode、USB 音频、快充）全部让行。优先级沿用既定冻结：**充电安全 > gadget/SSH > host/音频**（[DRIVER_MATRIX.md](../../DRIVER_MATRIX.md) §7）。
- 证据等级：`已验证（本项目）`（交接实机只读枚举）/ `已验证（本项目，离线样本）`（同版本官方样本 `OS3.0.303.0.WOLCNXM` 离线解析，U1 本机等同未证）/ `已验证（第三方）`（yupei/sheng 同类真机，本项目未复现）/ `源码依据` / `理论兼容` / `未知`。Linux 侧功能验证仍为零；本文不把任何一项升级为「onyx Linux 可用」。
- 前置：[USB_GADGET_CONFIG_AUDIT.md](../nixos/USB_GADGET_CONFIG_AUDIT.md)（config 层闭环、UDC 角色链最大未知）、[R15_BASELINE_RECHECK_2026-12-24.md](../kernel/R15_BASELINE_RECHECK_2026-12-24.md) §1、[INITRAMFS_USB_DESIGN.md](../nixos/INITRAMFS_USB_DESIGN.md)（gadget-first、D-USB-1/2）、[AUDIO_CHARGING_OFFLINE_2026-12-24.md](AUDIO_CHARGING_OFFLINE_2026-12-24.md)（PD 经 ADSP、MCA 参数、buck 限流表）、[DRIVER_MATRIX.md](../../DRIVER_MATRIX.md) §3.10/§7、风险 R-051（UDC/角色/ADSP 链，残余高）/ R-044（ADSP 共享单点）。

## 0. 核心结论

1. **config 层已闭环，角色层仍是最大未知，两者不得混谈。** NCM+ACM function、dwc3 核心（`DUAL_ROLE`）、TYPEC 在 r15 样本 final 中均为内建 `=y`（离线样本实测）；`dwc3_msm` vendor glue 模块存在且传递闭包 35 个模块、核心 `dwc3/usb_f_ncm/usb_f_acm` 为 GKI 内建（KMI 离线实测）。但「无 Android USB HAL 的 Linux userspace 下，dwc3_msm 能否进 peripheral 并注册 UDC、强制节点在哪、是否依赖 ADSP `charger_pd` PDR」在 onyx 上全部 `未知`（R-051 不变）。本设计把这条链拆成可逐级证伪的状态机，而不是假设它通。
2. **四个正交轴必须分开设计、分开记录**（§1）：数据角色（host/device）、电源角色（source/sink）、PD 合同（电压/电流档位）、dwc3 控制器模式（host/peripheral/dual）。Android 枚举的 `data_role=host [device]`、`power_role=source [sink]` 是「当前值 [可切换值]」的 Android 时刻快照，不证明 Linux 下任一轴可切换，更不证明四轴联动关系。
3. **L0 只做一件事：peripheral + sink + 默认 5 V。** 不请求 power-role swap、不请求 data-role swap、不协商 PPS/QC/快充档位、不进 host、不开 DP altmode。PD 在 L0 的角色是「被动接受 sink 合同 + 只读遥测」，不是主动协商方；任何超出默认 5 V 的合同都属 G-C 快充评审范围，本文只记录原厂参数作守护依据、禁止改写。
4. **ADSP 是条件层，不是默认前置。** yupei/sheng 证明同类平台角色链依赖 ADSP `charger_pd`（`已验证（第三方）`），onyx 离线样本亦证 PD 协商经 ADSP（`mca,adsp_pd_protocol` 节点 + 基底 DTB `msm/adsp/charger_pd` protection-domain 互证，离线样本实测）；但「无 ADSP 时 UDC 是否出现」未在 onyx 实测。设计保持双分支（§3）：先无 ADSP 试 UDC，失败才纳入 ADSP 链，且纳入即触发共享单点纪律（R-044：ADSP 重启可能同时断 USB 角色/PD/传感器/音频，禁止无备援重启）。
5. **单口冲突的仲裁写死在状态机里，不靠运行时临场判断。** gadget 已绑定且 SSH 活跃时，禁止角色翻转、禁止为音频/host 实验重启 ADSP、禁止解绑重建 gadget（stage-2 接管不重建，沿用既有契约）；充电异常（过温/过压/电量守护触发）优先于一切数据面动作，处置是降流/停充侧的安全动作而非角色动作。

## 1. 四轴模型与证据现状

| 轴 | 含义 | onyx 证据 | 等级 | L0 设计取值 |
|---|---|---|---|---|
| 数据角色 data role | Type-C 口作 host（DFP）还是 device（UFP） | Android 枚举 `data_role=host [device]`，UCSI/altmode 节点存在 | 已验证（本项目，Android 快照） | **device 固定**；不请求 swap |
| 电源角色 power role | source（对外供电）还是 sink（受电） | Android 枚举 `power_role=source [sink]`、PD revision 3.0 | 已验证（本项目，Android 快照） | **sink 固定**；不请求 swap；禁止 OTG 对外供电 |
| PD 合同 | 协商电压/电流（固定档/PPS 等） | PD 经 ADSP charger_pd（离线样本节点互证）；buck 输入限流表 SDP 500/CDP 900/DCP 1500/PD in 1600（推定 mA）、`chg_pd=3000`；快充 max_power 90 W 量级、JEITA 表全在 dtbo | 已验证（离线样本，参数只读）；协商主导方分工（ADSP vs MCA `mca_protocol_pd_class support_mode=4`）`未知` | **被动 sink、默认 5 V**；限流表只作守护阈值引用，不写入、不解禁快充 |
| dwc3 模式 | 控制器 host/peripheral/dual | 核心 `USB_DWC3=y`+`DUAL_ROLE=y`（样本实测）；`ssusb@a600000` `qcom,dwc-usb3-msm` + `dwc3@a600000` `snps,dwc3`（实机 FDT）；`usb_role` switch 实机值 `none`（`/sys/class/usb_role/a600000.ssusb-role-switch/role`）；强制 peripheral 节点路径 `未知`（yupei 路径不得照抄） | 混合：config/FDT 已验证；Linux 下模式控制 `未知` | **peripheral 目标态**；进入路径双分支实测（§3），不预设节点 |

补充事实（防误读）：

- `USB_DWC3_QCOM=y` 已内建于样本 final 并与 vendor `dwc3_msm` 并存（r15 复核修正项）：原厂即双 glue 构成，「两 glue 必抢 probe」旧警告不成立；候选构建若缺此项属 config delta，须构建线归因，不得顺手改 fragment。本设计不依赖任一 glue 的内部实现，只依赖「UDC 是否注册」这一可观测结果。
- HS PHY `hsphy@88e3000`（eUSB2）okay、SS PHY `ssphy@88e8000`（QMP USB3/DP combo）disabled（实机 FDT）：L0 NCM 跑 USB2 高速即可，**不依赖 SS PHY**；DP altmode 在原厂配置下未启用、原因 `未知`，L0/L1 不得把外接显示写进降级预案。
- `usb_f_gsi`/`usb_f_qdss` vendor function 已枚举存在：stage-1 不加载、不绑定，防 GSI（modem 数据面）抢占 UDC；闭包连带加载与否须主机侧核查（H-USB-3 既有项）。
- UEFI 形态下 Mu-Silicium onyx 状态为 USB Device Mode ✅ / USB Host ❌ / USB PD ❌（第三方上游状态表）：UEFI 阶段不预设 PD 协商已发生，Linux 接管时口的电气/角色初始态 `未知`，状态机须从「未知初始态」起步先只读快照、再动作（§2 S0）。

## 2. L0 状态机设计

状态只描述 L0 允许集；host/source/DP 等状态**不存在于 L0 状态机**（不是「禁用开关」，是设计上无此转移，防误触发）。

```text
S0 UNKNOWN_INIT   内核刚接管，口状态未知（UEFI/ABL 遗留态未知）
  |  只读快照：typec/usb_role/udc/ssusb 候选节点枚举落日志（不写任何节点）
  v
S1 ROLE_SETTLING  目标 peripheral+sink；按 §3 双分支推进（无 ADSP 优先）
  |  UDC 出现且角色读数与目标一致（或角色读数不可得但 UDC 出现，记录降级）
  v
S2 GADGET_BOUND   configfs NCM+ACM 组装、绑定最后一步；主机枚举 = 就绪信号
  |  ACM getty + NCM 静态 IP + SSH 密钥登录全通
  v
S3 L0_STABLE      稳态：只读遥测（充电/温度/PD 合同读数）、battery-guard 生效
  |  拔线 / 主机消失 / ADSP 异常 / 充电异常
  v
S4 DEGRADED       保留 gadget 绑定与日志；不重建、不翻转角色、不重启 ADSP
  |  重新插线且 UDC/枚举恢复（同一 gadget 实例）
  +--> S3
  |  超时未恢复
  v
S5 PARKED         写阶段标记、保留 ramoops/pstore 证据、等待人工/看门狗策略
                  （不盲目重启循环，沿用 INITRAMFS §1.6/§5）
```

转移纪律：

- **S0→S1 前禁止任何写。** 先枚举并记录：`/sys/class/typec/*`（data/power role、PD revision 若可读）、`/sys/class/usb_role/*`、`/sys/class/udc/*`、ssusb 平台设备下 `mode` 类候选节点**是否存在**（只列目录不写值）。快照进探针时间线，作为「初始态」证据；节点缺失本身即结论（角色链未注册），不得以猜测路径写入补救。
- **S1 内每步动作后复读。** 模块加载（dwc3-msm 闭包）、可能的 peripheral 强制写、ADSP 链启动（分支 B）各自为一步：动作前快照、动作、等待有界超时（UDC 等待草案 15 s，沿用 stage-1 草案值，待实测调整）、复读快照。任一步使已出现的 UDC 消失或角色读数反转，立即停在该步记录，不叠加下一步动作掩盖因果。
- **S2 绑定是单向门。** 绑定后 L0 内不解绑、不重建（switch_root 接管不重建为既有契约）；function 增减、VID/PID/MAC 变更都属新镜像评审，不属运行时动作。
- **S3 稳态只读。** 允许：周期读充电状态/温度/合同读数并落日志、battery-guard 按既定阈值（锚定原厂关机电压 3350 mV，曲线标定仍待 G-C3）触发低电处置。禁止：role swap 请求、PD 重新协商请求、输入限流改写、JEITA/MCA 参数改写、ADSP 重启。
- **S4/S5 不自救式翻转。** 拔线恢复只接受「同一 gadget 重新枚举」；若恢复需要解绑重建或角色写，判定为探针 FAIL/INCONCLUSIVE 并记录，不在现场即兴修复——即兴修复会污染「哪一步起作用」的证据链。

## 3. UDC 出现双分支（D-USB-1 设计细化）

决策点 D-USB-1（ADSP 是否 stage-1 必需）保持双分支，探针按序证伪，不预选：

### 分支 A：无 ADSP（优先试）

1. 加载 dwc3-msm 传递闭包（35 模块，depends 口径；清单以 `modules.dep` 主机侧填实为准，GSI/QDSS 不在内）。
2. 只读枚举 UDC/typec/usb_role（S0 快照复读）。
3. 若 UDC 已出现 → 分支 A 成立，ADSP 不进 stage-1（体积、共享单点风险双降），直接 S2。
4. 若 UDC 未出现但存在 ssusb `mode` 类节点 → 记录节点路径/当前值/可写性，**是否写入 `peripheral` 属探针授权范围内的单项动作**，写入后复读 UDC；yupei 的节点路径与取值仅作假设清单，onyx 以实测枚举为准，不得照抄路径盲写。
5. 若无 UDC 且无 mode 节点 → 分支 A 证伪，转分支 B；证伪证据（枚举清单）完整落盘。

### 分支 B：ADSP 链纳入

1. 前置：ADSP 固件清单/加载顺序离线填实（文件名全集、remoteproc/PAS、pd-mapper 注册表、`adsprpcd` charger_pd 共存关系）——此项未填实前分支 B 不可执行，只能记录为 BLOCKED，不得以「照 yupei 顺序」代替。
2. 启动顺序设计：remoteproc 加载 ADSP → pd-mapper 就绪 → `charger_pd` PDR UP 可观测 → pmic_glink/ucsi_glink 注册 → typec 口出现 → usb_role 读数 → dwc3-msm UDC 出现。每级设可观测判据与超时，缺一级停一级记录，不跳级。
3. 分支 B 成立的代价入账：stage-1 体积（固件+用户态件）、ADSP 共享单点（此后音频/传感器实验全部受 R-044 约束）、ADSP 崩溃即 USB/PD 同断的失效模式写入 L0 验收（S4 处置须覆盖）。
4. MCA 通道注意：基底 DTB 中 `mca,adsp_glink` 与 `qcom,battery_charger` 为 disabled、dtbo 未改其状态（离线样本实测），MCA 与 ADSP 的 glink 启用方式 `未知`；分支 B 不得假设 MCA 遥测/策略通道随 ADSP 自动可用，充电遥测可读性单独验收（§5）。

### 两分支共同禁止

- 不以改 config/fragment 盲试 UDC（config 层已闭环，R-051 触发纪律）。
- 不加载 GSI/QDSS/CCID/CDEV function 试探绑定。
- 不在 UDC 未出现时组装/绑定 gadget 制造假就绪信号。
- 不把主机侧枚举到 fastboot/Android 模式误记为 Linux gadget 枚举（以 VID/PID+序列号+MAC 三元组区分，沿用 INITRAMFS §2.5）。

## 4. PD / 充电侧设计（L0 安全子集）

- **合同姿态**：被动 sink。插线后无论对端是电脑 USB 口、5 V 适配器还是 PD 充电器，L0 只接受默认 5 V 合同；若对端/固件自动协商出更高电压档（ADSP/MCA 原厂策略可能在 Linux 无干预时自行协商，行为 `未知`），设计要求是**只读记录合同读数并告警入日志**，不主动请求回退或升档——主动 PD 报文干预属未评审面。合同读数不可得时记录「不可得」，不以充电电流反推合同。
- **电流姿态**：外部限流按 SDP/CDP 档位量级设计（500/900 mA 推定值与首发 5 V 形态天然兼容，离线样本）；gadget 描述符 MaxPower 声明须与实际协商一致并实测（INITRAMFS D-8 既有项），声明值不得为「快充预留」虚报。
- **遥测与守护**：bq27z561 电量计（7550 mAh 设计容量、双电芯供应商 atl/lwn 本机未知、FV 差约 20 mV 不得混用）只读遥测；battery-guard 锚定 3350 mV 原厂关机电压（待曲线标定）；温度守护引用 JEITA 表的停充/降流温度带作**告警阈值**（48 °C 降流带、55 °C 停充带为原厂标定记录），Linux 侧不改写任何 MCA/JEITA/限流参数。`charger_therm` 125 °C trip 是 PMIC 保护阈值、不是电池温度阈值，守护逻辑不得混用（离线样本注记）。
- **快充红线**：PD PPS/QC、90 W 量级策略、电荷泵 sc8581 使能、FFC 档位全部在 L0 之外（G-C 单独评审）；`pd_verifed` 类门控在 onyx 的等效物 `未知`，不得以绕过/伪造门控方式启用快充。hl7603 倾向面板 HBM boost（未定版），与 USB/PD 无关，禁改电压/使能不变。
- **供电与会话稳定性**：gadget 长时会话（数小时 emergency/SSH）的供电/热验收沿用 D-8；低电量下优先保数据面日志落盘与受控停机，而非保会话——充电安全 > gadget/SSH 的优先级在此具体化。

## 5. 验收矩阵（设计判据，执行待授权）

`[主机]` 离线可验；`[采集]` 只读采集授权后；`[上机]` RAM-only 探针单独授权。本文不授权任何一项。

| 编号 | 判据 | 通过标准 | 失败处置 |
|---|---|---|---|
| H-PD-1 `[主机]` | dwc3-msm 闭包清单填实 | `modules.dep` 闭包与 35 模块口径对账，GSI/QDSS 不在 stage-1 清单，体积入 manifest | 清单未填实不进探针镜像 |
| H-PD-2 `[主机]` | ADSP 固件清单（分支 B 前置） | 文件名全集/加载顺序/pd-mapper 注册表来源与哈希登记 | 分支 B 记 BLOCKED，只试分支 A |
| H-PD-3 `[主机]` | 状态机日志格式演练 | dummy UDC 环境下 S0–S5 标记与快照格式可机读（承 H-4） | 修日志格式，不带病上机 |
| C-PD-1 `[采集]` | Android 侧角色快照补采 | typec data/power role、usb_role、PD revision、插线/拔线两态只读记录（不记序列号等敏感标识） | 缺项记录，不推断 |
| D-PD-a `[上机]` | S0 初始态快照 | 四轴读数/节点存在性完整落盘，未知项明示 | 快照缺失则本次探针证据降级 INCONCLUSIVE |
| D-PD-b `[上机]` | 分支 A/B 判定 | UDC 出现条件单义归因（无 ADSP / mode 写 / ADSP 链逐级），D-USB-1 关闭 | 双分支皆失败记 FAIL 并复盘，不盲试 config |
| D-PD-c `[上机]` | gadget 枚举与通道 | VID/PID/序列号/MAC 三元组一致，ACM 登录、NCM ping、SSH 密钥登录全通（承 D-USB-b） | 通道未通不进 rootfs 阶段 |
| D-PD-d `[上机]` | PD 合同只读记录 | 电脑口与 5 V 适配器两场景合同/充电读数落盘；出现非 5 V 合同有告警记录 | 合同不可读记「不可得」，不反推 |
| D-PD-e `[上机]` | 拔插恢复 | 同一 gadget 重枚举恢复 S3，未发生解绑重建/角色写 | 需重建才恢复记 FAIL/INCONCLUSIVE |
| D-PD-f `[上机]` | 长时供电/热 | 数小时会话充电可读、无异常发热、MaxPower 声明与协商一致（承 D-8） | 异常即停长时实验，先查供电侧 |
| D-PD-g `[上机]` | ADSP 异常处置（仅分支 B） | ADSP 异常时 S4 行为与设计一致（不重启自救、日志完整） | 与设计不符则分支 B 验收不通过 |

## 6. 未知项与核查路径

1. **UDC 注册条件与强制 peripheral 节点**（最大未知，R-051）：路径为探针 D-PD-b 双分支证伪；离线可先读 MiCode `dwc3-msm-core.c` 文本核对 mode 节点与角色逻辑（既有离线项，未执行）。
2. **PD 协商主导分工**（ADSP charger_pd vs MCA protocol_pd）：离线节点证据只证「经 ADSP」，分工与命令通道 `未知`；路径为 vendor/odm 清单 + 探针合同读数对照，不假设。
3. **无干预自动协商行为**：Linux 不发 PD 请求时，原厂固件/MCA 是否自行升档 `未知`；路径 D-PD-d 两场景实测，出现升档先记录后评审，不现场干预。
4. **UEFI 交接时口初始态**：Mu-Silicium PD ❌，ABL/UEFI 遗留角色态 `未知`；路径 D-PD-a S0 快照。
5. **host/OTG/DP altmode/USB 音频**：全部 L2 待验，ssphy disabled 原因 `未知`；L0 状态机无此转移，桌面降级预案不得预设（既有纪律不变）。
6. **本机身份项**：电芯供应商（atl/lwn）、AW chip id 等与 PD 无直接关系但同属只读采集清单，采集时一并记录类别、不记敏感值。

## 7. 与既有设计的关系

- 本文不改 INITRAMFS_USB_DESIGN 的 gadget-first 顺序、NCM+ACM 组合、stage-1/stage-2 接管契约；只把其中 D-USB-1 的角色/PD 面细化为四轴模型+状态机+双分支判据。
- 本文不改 DRIVER_MATRIX 的 L0 冻结与单口优先级；host/DP/快充仍在 OUT/L2，移入须先记 DECISION_LOG。
- 风险口径不变：R-051 残余高、R-044 ADSP 共享单点、探针 NO-GO（★备份/异地/单独授权门禁未满足前不执行 §5 上机项）。

> 一句话：L0 的 USB 角色/PD 设计是「peripheral+sink+默认 5 V」单目标状态机，config 已闭环、角色链靠双分支探针证伪、PD 只被动接受与只读记录；host/DP/快充全部在状态机之外。设计完成不等于可用，onyx Linux 功能验证仍为零。
