# ONYX 电源 / 挂起设计更新（2026-12-24，并行 AL）

- 范围：主机侧设计 only。未碰设备、未改共享看板、未改历史文档；本文不授权探针、刷写、分区、充电实验或挂起实验。
- 证据等级沿用项目口径：`已验证（本项目，离线样本）` / `已验证（本项目）`（枚举≠功能）/ `已验证（第三方）`（逐项标机型）/ `源码依据` / `理论兼容` / `未知`。onyx 本机 Linux 电源、熄屏电流与 suspend/resume 功能验证仍为零。
- 输入：[AUDIO_CHARGING_OFFLINE_2026-12-24.md](AUDIO_CHARGING_OFFLINE_2026-12-24.md)（同版本官方样本 dtbo 实测）、[AUDIO_CHARGING_DEEPDIVE.md](AUDIO_CHARGING_DEEPDIVE.md)（G-C 门禁与首发安全子集）、[DRIVER_MATRIX.md](../../DRIVER_MATRIX.md)（L0 冻结、ADSP 单点）、[DESKTOP_PREREQUISITES.md](../nixos/DESKTOP_PREREQUISITES.md)（G5/G6）。
- 一句话结论：**L0/L1 不做 suspend-to-RAM**；首发形态是「DPMS off / 熄屏 idle + 电源键唤醒 + 独立 battery-guard」。挂起是 L2/G6 最后门，未过必须明示「不支持挂起」，不得用自动挂起换取表面续航。

## 1. 已知锚点与不可外推项

| 项 | 当前证据 | 设计含义 |
|---|---|---|
| 电池设计容量 7550 mAh（推定单位），atl/lwn 双供应商参数，本机供应商 `未知` | `已验证（本项目，离线样本）` | 容量只作电量换算上限；两套 FV 差约 20 mV 不得混用，供应商未判别前不写满充相关参数 |
| 原厂关机电压 `shutdown-voltage=3350` mV | `已验证（本项目，离线样本）` | battery-guard 阈值锚点；仍须本机放电曲线标定（G-C3），3350 mV 不是可直接照抄的触发值 |
| JEITA：48 °C 以上大幅降流、55 °C 以上停充（buck 表，温度推定 °C） | `已验证（本项目，离线样本）` | 只读引用作守护依据，禁止改写；Linux 守护阈值须比原厂停充更早动作（见 §4） |
| `charger_therm` trip 125 °C（推定 m°C） | `已验证（本项目，离线样本）` | PMIC 侧保护阈值，**不是**电池温度阈值，守护逻辑不得混用 |
| 单电荷泵（cp-num=1，sc8581 master）、无线充全 disabled + support=0 | `已验证（本项目，离线样本）` | 快充仍单独评审（G-C7）；无线充/反向充电不进任何阶段设计 |
| PD 协商经 ADSP charger_pd；MCA↔ADSP glink 通道启用方式 `未知` | 离线样本 + `未知` | ADSP 是 USB 角色/PD/音频/传感器/充电遥测共享单点；为任一子系统重启 ADSP 都可能断 SSH 通道 |
| hl7603 倾向面板 HBM boost/bypass，consumer 未定版 | `理论兼容` | 熄屏/亮度/HBM 与 hl7603 联动未明前，禁止改电压/使能；DPMS 循环验收须观察面板供电异常 |
| 板级充电/音频节点全在 dtbo overlay | `已验证（本项目，离线样本）` | UEFI DT 透传若丢 overlay，电量计/MCA 节点整体缺失——遥测缺失时守护必须 fail-closed（§4） |
| yupei（SM8735 平板）挂起 ❌、DPMS off idle 40 mA、battery-guard <3.3 V、MCA 过放至 2.5 V 教训 | `已验证（第三方）`，机型不同 | 只证明方法与风险形态；电流/阈值数值**不可迁移**到 onyx |
| gpio-keys / pmic_pwrkey 节点存在 | `已验证（本项目）` 枚举 | 电源键是首发唯一预设唤醒路径；Linux 侧事件与唤醒能力 `未知`，须实测 |
| RTC 可读性、watchdog、RPMh/电源域 resume 行为、vendor 模块 suspend 回调 | `未知` | G6 前置未知，逐项列入 §7 阻塞清单 |

## 2. 电源状态分级（设计定版）

| 级 | 状态 | 进哪一层 | 说明 |
|---|---|---|---|
| P0 | 亮屏活跃 | L0 起 | 帧缓冲级显示即可；功放静默、无声 |
| P1 | 熄屏 idle（DPMS off，SoC 不挂起） | L0 起，L1 验收 | 首发唯一「省电」形态；USB gadget/SSH、battery-guard、遥测采样持续运行；触摸随 panel notifier 挂起是预期行为 |
| P2 | 子系统 runtime PM（单器件 autosuspend） | L1 后逐项 | 只允许对已验收子系统逐个开启并单独回归；USB gadget、UFS rootfs、电量计 I2C 通路默认禁止 autosuspend（见 §5） |
| P3 | suspend-to-RAM（s2idle / deep，以平台实际支持为准） | L2 / G6 | 默认禁用、自动挂起禁用；手动触发也须过 §6 门禁后才允许实验 |
| — | hibernate（suspend-to-disk）、双击唤醒、屏下指纹唤醒、modem 唤醒 | 排除 | 与既有首发/L1 排除清单一致，不设设计投入 |

判定规则：P1 电流未实测前，不对续航作任何宣称；P3 未过 G6 前，桌面与文档一律写「不支持挂起」，logind/桌面自动挂起保持禁用，电源键短按语义不得映射为 suspend。

## 3. 唤醒源矩阵

| 唤醒源 | 首发态度 | 证据 / 门禁 |
|---|---|---|
| 电源键（pmic_pwrkey） | **唯一预设唤醒路径**（P1→P0；P3 实验亦只用它） | 节点枚举存在；事件/唤醒实测待上机。长按强制关机、Power+VolDown 回 fastboot 的硬件语义须上机前文档固定，人工恢复路径永远保留 |
| USB 插拔 / VBUS 变化 | 只作事件记录，不作唤醒承诺 | 单口同时承担 gadget SSH 与充电；插拔改变充电状态，守护须记录而非依赖其唤醒 |
| RTC 定时唤醒 | 不预设 | RTC 可读性 `未知`；日志时间以单调时钟 + 主机对齐为准。确认 RTC 与唤醒中断后才可立项 |
| 触摸双击/手势、FOD | 排除（后置） | `xiaomi_touch` 手势集合与使能方式 `未知`；DPMS off 后触摸被挂起，与唤醒设计冲突未解 |
| Wi-Fi / 蓝牙唤醒、modem 来电唤醒 | 排除 | Wi-Fi L1、蓝牙 L2、modem 排除首发/L1；唤醒能力全部 `未知`，不为其保留电源域 |
| 音量键 | 不作唤醒源 | 仅作输入/恢复组合键语义记录，避免盲操作误触发 |

## 4. battery-guard 与热守护（L0 硬要求，不可降级）

沿用 G-C 门禁，本文只补状态机与阈值分层，不解禁任何禁止项：

1. **独立性**：守护独立于 UPower/logind，基于电压触发（capacity 只作辅助，因 fake_soc 可能掩盖真实电量）；initramfs/早期 systemd 即可用；桌面崩溃不得带走守护。
2. **fail-closed**：读不到遥测（节点缺失、属性消失、数值越界/冻结）= 按低电处理并告警，禁止长时间无人值守运行；这同时覆盖 dtbo overlay 丢失导致节点缺失的形态。
3. **标定前置（G-C2）**：`current_now` 符号、`capacity` raw/fake、温度来源须以插拔 + 已知负载对照 Android 读数标定后守护才可信；误读比无守护更危险。
4. **阈值分层（项目策略建议，非电芯规格，标定后修订）**：
   - 预警：电压进入标定曲线低段或 capacity 低位 → SSH/桌面告警 + 落盘；
   - 有序关机：阈值锚定原厂 3350 mV 关机电压并留裕量（具体值由 G-C3 受控放电标定定版，禁止直接抄 3350 或 yupei 3.3 V 上线）；
   - 温度：电池 >45 °C 告警提示拔线、>50 °C 有序关机并提示拔线（既有策略）；48/55 °C 原厂 JEITA 降流/停充是硬件侧后备，不是 Linux 守护的替代。
5. **关机不停充**：守护关机对过充无效，唯一可靠动作是物理拔线；一切插电实验有人值守、可立即拔线，首发只用 5 V 外部限流源。
6. **采样落盘**：capacity（注明 raw/fake）、voltage、current（符号已标定）、temp（来源已确认）、status/health、VBUS online、关键 thermal zone 周期采样；P1/P3 电流实测与 G5/G6 判据都以此为据，不用桌面电量百分比代替。

## 5. 子系统电源耦合与 P2 禁区

| 子系统 | 耦合 / 风险 | 设计约束 |
|---|---|---|
| ADSP（charger_pd/audiopd/sensorspd） | 共享单点；重启可能断 USB 角色、PD 协商、遥测通道 | 禁止为音频/传感器反复重启 ADSP；ADSP 异常时先保 gadget/SSH 与守护，音频/传感器降级 |
| USB gadget + 充电单口 | 「不充电调试」不成立；autosuspend 会断 SSH 主通道 | gadget 通路禁止 autosuspend；每次上机验收含充电遥测；host/OTG/DP 与 gadget 互斥关系实测前不并行承诺 |
| 显示 / 触摸 / hl7603 | DPMS off 挂起触摸；HBM 与 hl7603 boost 联动未定版 | DPMS off→on ≥10 次循环为 G1 判据；亮度/HBM 实验观察面板供电；hl7603 电压/使能禁止改写 |
| UFS rootfs | runtime PM 异常 = 根文件系统掉线 | 首发禁止 UFS autosuspend 实验；P2 开启须单独做读写校验与掉电恢复演练 |
| GPU（KGSL） | hang/复位与电源域耦合 `未知` | L0 可缺；G2 连续 ≥1 h 无 hang 后才谈 runtime PM |
| Wi-Fi / 蓝牙 | 共用电源轨开关顺序 `未知`；hmt*20 固件禁用 | L1/L2 逐项验收；不作唤醒源；失败 probe 后勿盲目 rmmod 重试 |
| 音频功放 | 上电爆音/直流偏置、静默电流 | L0 验收含功放静默与无异常发热；播放实验走 G-A 门禁，与电源设计解耦 |
| 传感器 SSC | 依赖 ADSP；无内核 IIO 节点 | 不阻塞 L0/L1；不为旋转/亮度体验保留常开电源域 |

故障隔离优先级不变：**充电安全 > gadget/SSH > 显示/桌面 > 音频/传感器**。任一桌面/电源实验失败时，SSH/USB 通道与 battery-guard 必须保持可用。

## 6. P3 挂起实验门禁（G6 细化，全部满足才允许手动实验）

前置：L0 验收通过（冷启动、SSH、UFS 读写、遥测 + 守护就绪）；G1 DPMS 循环、G5 电源整合通过；ramoops 可用且失败日志可查；实验电量充足（建议 ≥50%，且不低于既有低电禁区）、5 V 外部限流、有人值守、可立即拔线与长按恢复；实验前 sync 并记录遥测基线。

PASS 判据（与 G6 对齐，逐项留实测记录）：

1. 电源键唤醒后显示/触摸/GPU/网络全部恢复，THP 固件重载与帧流恢复确认；
2. 连续 ≥20 次挂起/唤醒循环无失败、无整机复位、无文件系统损坏；
3. 挂起电流与 P1 熄屏 idle 电流同条件实测对照（onyx 本机数值，不与 yupei 40 mA 比较宣称）；
4. 挂起期间充电状态变化、温度、VBUS 事件行为记录明确，无异常发热；
5. 失败注入可观测：至少一次失败或超时路径有 ramoops/journal 证据，而非只能长按关机猜测。

任一不满足：维持默认降级（禁用自动挂起 + P1 idle），并在交付说明中明示不支持挂起。自动挂起（idle timeout 触发 P3）须在手动 G6 全过之后另行评审，不随 G6 自动解禁。

## 7. 未知项与下一步（主机侧可先行）

阻塞 P3 的未知：PMIC 型号与 PON/唤醒中断全集、RPMh/电源域与 GDSC resume 顺序、vendor 模块 suspend/resume 回调行为、ADSP 三 PD 在挂起中的状态保持、RTC 与 watchdog、UFS/USB PHY 挂起恢复、面板 DSC video mode 重入与双供识别保持。

主机侧下一步（不碰设备即可做，待排期）：

1. 离线解析 dtbo/vendor_boot DTB 的 wakeup-source、gpio-keys/pmic_pwrkey、thermal zone 与 regulator always-on/boot-on 节点，补唤醒源与常开电源域清单（只记清单与哈希）；
2. 汇总 vendor 模块中 suspend/resume 相关符号与模块依赖，标出无回调或已知风险模块（静态清单，不等于行为验证）；
3. 为 battery-guard 写状态机合成测试（遥测缺失/冻结/符号反转/温度越界 → fail-closed），与既有静态回归同级；
4. NixOS 侧 logind/桌面电源策略草案：自动挂起禁用、电源键语义、DPMS 与锁屏联动，标注 UNVERIFIED、未求值。

## 8. 边界重申

- 本文不改变 L0 冻结子集（挂起仍 OUT）、G-C/G-A/G5/G6 门禁与全部禁止项：快充协商、电荷泵使能、JEITA 改写、电量计写操作、hl7603 改写、无人值守插电运行均未解禁。
- 离线样本参数 ≠ 本机等同（U1 未证）；第三方同 SoC 数值 ≠ onyx 规格；模块加载 ≠ 电源功能通过。
- 一切上机电源/挂起实验仍须单独授权并满足备份与恢复门禁；本文仅为设计输入。
