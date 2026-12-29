# ONYX-LINUX 风险登记更新（RISK_REGISTER_UPDATE）

- 日期：2026-12-24（Asia/Shanghai）
- 性质：主机侧只读重估。**未接触设备，未执行 fastboot/adb，未刷写、未写任何分区，未分享私人信息，未用收费服务。** 本文件为新增文件，不修改、不覆盖旧登记与历史报告。
- 旧登记来源：交接资料 `~/workspace/user/files/ONYX_LINUX_PACKAGE.md` 第 9 节 `RISK_REGISTER.md`（文件行 2422 起，风险表行 2437–2466，更新日期 2026-12-23），共 R-001..R-030。
- 本次依据（2026-12-24 四份报告 + 审计 + 索引）：
  - [UEFI] `docs/boot-chain/UEFI_FEASIBILITY_PHASE1.md`（360 行）
  - [驱动] `docs/hardware/DRIVER_FEASIBILITY_PHASE2.md`（281 行）
  - [内核] `docs/kernel/KERNEL_REUSE_FEASIBILITY.md`（210 行）
  - [NixOS] `docs/nixos/NIXOS_MINIMAL_DESIGN.md`（173 行）
  - [构建审计] `docs/boot-chain/BUILD_ENV_AUDIT.md`；[索引] `RESEARCH_INDEX.md`
- 证据分级（沿用四份报告）：`已验证（本项目）`（交接资料只读采集 / 本机主机实测）/ `已验证（第三方）`（公开记录的真机结果，本项目未复现）/ `源码依据` / `理论兼容` / `未知`。凡标 `未知` 者不得以推测填充；同 SoC ≠ 外围兼容；UEFI 识别硬件 ≠ Linux 驱动可用；generation 回滚 ≠ 系统恢复。

## 0. 评分方法（本次新设，旧登记无此口径，须注意不可直接比数值）

- 旧等级：旧表「可能性」列的高/中/低（旧登记未给概率×影响分解）。
- 新等级 = 概率 P（1–5，若在相关阶段未进一步消解即推进，风险兑现/阻塞的可能性）× 影响 I（1–5，兑现后对设备、数据、HyperOS 共存或项目路线的损害）。乘积 ≥12 为**高**，6–11 为**中**，≤5 为**低**。
- 残余等级：假设本表缓解措施与门禁被严格执行（该停则停、该单独授权则不擅自推进）后的残余水平；I=5 的风险残余下限为中（影响不可逆时不因概率低而标低）。
- 触发/停止条件：出现即暂停相关阶段、复盘并重新取得用户授权，不重试、不改走刷写、不绕过拦截。

## 1. R-001 专项重估（用户更正，2026-12-24）

**新表述：Bootloader 已解锁（用户确认）；KSU/SUSFS 隐藏机制可能伪装 `ro.boot.*`、AVB 与 Verified Boot 属性；独立验证待完成。**

1. 三层必须区分（[UEFI] §0）：(a) 真实 Bootloader 状态 = 已解锁（用户确认）；(b) 内核暴露属性；(c) KSU/SUSFS 修改后的属性。交接资料中 `ro.boot.flash.locked=1`、`vbmeta.device_state=locked`、`verifiedbootstate=green`、`veritymode=enforcing` 属 (b)/(c)，**不得再以属性判锁**。交接资料记录的 `CONFIG_KSU=y`、`CONFIG_KSU_SUSFS=y`、`SPOOF_UNAME=y`、`SPOOF_CMDLINE_OR_BOOTCONFIG=y` 及 `uname` 与 `/proc/version` 不一致，与「属性可伪装」互相印证（`已验证（本项目）`）。第三方 UniXNU-onyx 捕获同样记录属性为 disguised 而 fastboot 报告 unlocked（`已验证（第三方）`，[UEFI] §4）。
2. **不得为了验证而重新锁定 Bootloader 或关闭安全保护**；不得为验证改 vbmeta、禁用 AVB/verity、切槽。独立验证只走只读、非破坏路径（[UEFI] §10 A-0：只读核对 fastboot 通道行为、槽位/retry 初值若可读、电量、可回 Android），且设备侧动作仍需用户单独授权。
3. 残余未知：本机 vbmeta flags/descriptor chain/rollback index 具体值 `未知`（[UEFI] §4、§11.10）；第三方记录「stock 镜像改 1 字节仍可启动、签名非早期障碍」仅限该记录的镜像/ABL 状态，且有小米新机型解锁仍拒 unsigned boot 的反例，不得外推为本机 AVB 行为已明。
4. 等级：旧**高** → 新**中**（P2×I5=10）。概率下降理由：矛盾已有机制解释且用户确认与第三方记录一致，「建立在错误前提上」的可能性大降；影响仍为 5（若 AVB/槽位判断错误并据此写入，后果不可逆），故不降为低。残余**中**。

### 门禁影响：G1 部分解除，其余门禁不解除（[UEFI] §9.3）

| 门禁 | 旧状态 | 重估 | 说明 |
|---|---|---|---|
| G1 Bootloader 状态 | 矛盾 UNKNOWN，BLOCKED | **部分解除** | 真实状态按用户确认取已解锁，属性冲突不再单独阻塞；「独立验证待完成」保留为 A 阶段前置只读核对项 |
| G2 fastboot 通道 | 未建立/未验证 | 未解除 | 本机 `fastboot boot` 未验证，ADB 关闭（R-011） |
| G3 可用镜像 | 无成品 | 未解除 | 须自建 FD + 静态验收（R-025/R-031/R-032） |
| G4 打包正确性 | 上游必挂 | 未解除但有解法 | 清零 text_offset、image_size=shim+FD、保留 x0、none 压缩（`已验证（第三方）`） |
| G5 电量 | 12%（交接时） | 未解除 | 探针前确认 ≥50%（建议值）；当前电量时效 `未知`（R-020） |
| G6 恢复路径 | 无 recovery | 未解除 | 官方 Fastboot ROM + 备份骨干未验证，不得假设（R-018） |

即：R-001 更正只解除「锁状态矛盾」这一阻塞理由，**不授权任何上机/写入动作**；A 阶段 RAM-only 探针仍须主机侧构建+静态验收通过、门禁齐备并取得用户单独授权（[索引] 决策顺序）。

## 2. 变化总览

| 口径 | 高 | 中 | 低 | 合计 |
|---|---:|---:|---:|---:|
| 旧登记 R-001..R-030 | 15 | 12 | 3 | 30 |
| 本次重估 R-001..R-030 | 15 | 11 | 4 | 30 |
| 新增 R-031..R-041 | 9 | 2 | 0 | 11 |
| **合计** | **24** | **13** | **4** | **41** |

- 新增 11 条中 8 条为任务点名拆分（上游 Inactive、gzip 打包、槽位重试、ramdisk 通道、KMI CRC、存储布局 OTA、主机内存、资料丢失/备份），另 3 条为四份报告新暴露（电池 MCA 安全、GOP/GDSC 与无串口观测、原厂内核信任根/GKI 天花板）。新增条与旧条有父子关系者已标注，**统计时注意勿与父条重复计权**（如 R-035 ⊂ R-013、R-036 ⊂ R-003/R-006/R-026/R-027）。
- 残余等级仍为**高**的只有 R-034（ramdisk/FDT/DT 交接）与 R-035（KMI CRC）——两者都是「缓解措施尚未产出证据、只能靠门禁停住」的风险；R-036 在当前不落盘前提下残余中，一旦划区而未知未解则残余高。

## 3. 旧登记对照表（保留旧表述要点，不改旧文件）

| ID | 风险（旧标题） | 旧等级 | 新等级 (P×I) | 残余 | 变化 |
|---|---|---|---|---|---|
| R-001 | Bootloader/AVB 真实状态与用户报告矛盾 | 高 | 中 (2×5) | 中 | ↓ 见 §1 |
| R-002 | KSU/SUSFS 伪装致启动参数/内核版本证据失真 | 高 | 高 (3×4) | 中 | — |
| R-003 | 异构构建指纹影响 OTA/双系统 | 高 | 高 (3×5) | 中 | — |
| R-004 | `super` 大小矛盾 | 高 | 高 (3×5) | 中 | — |
| R-005 | 已加载模块来源不明（140 个未匹配） | 高 | 高 (4×4) | 中 | — |
| R-006 | Virtual A/B + Dynamic Partitions + OTA 覆盖 | 高 | 高 (3×5) | 中 | — |
| R-007 | 临时启动方法尚未验证 | 中 | 高 (3×4) | 中 | ↑ |
| R-008 | 设备写入操作越界 | 中 | 中 (2×5) | 中 | — |
| R-009 | DSHA 策略拦截致命令中断 | 中 | 低 (2×2) | 低 | ↓ |
| R-010 | 原始 PII 泄漏 | 中 | 中 (2×5) | 中 | — |
| R-011 | ADB 无线调试关闭 | 中 | 中 (4×2) | 低 | — |
| R-012 | 同 SoC 误判外围兼容 | 中 | 中 (2×4) | 低 | — |
| R-013 | 内核/KMI 与 vendor 模块不匹配 | 高 | 高 (4×4) | 中 | — |
| R-014 | 证据被后续采集覆盖 | 低 | 中 (2×3) | 中 | ↑ |
| R-015 | 仓库未提交致工作丢失 | 低 | 中 (3×3) | 中 | ↑ |
| R-016 | 构建/运行环境与目标内核混淆 | 中 | 中 (2×4) | 低 | — |
| R-017 | 固件/模块签名与加载顺序不明 | 高 | 高 (4×4) | 中 | — |
| R-018 | 恢复方案未实机验证 | 高 | 高 (3×5) | 中 | — |
| R-019 | 显示/触摸/音频/摄像头功能未验证 | 中 | 高 (4×4) | 中 | ↑ |
| R-020 | 电池电量低影响后续测试 | 低 | 中 (2×4) | 低 | ↑ |
| R-021 | 参考项目自身说明冲突被照抄 | 高 | 高 (3×4) | 中 | — |
| R-023 | 国行 CN 与 Global 构建/固件错配 | 高 | 高 (3×5) | 中 | — |
| R-025 | Mu-Silicium onyx 无成品/ABL 限制/fastboot boot 风险 | 高 | 高 (4×5) | 中 | — |
| R-026 | 两槽位共用致 Linux 镜像被 OTA 覆盖 | 高 | 高 (3×5) | 中 | — |
| R-027 | userdata 划区挤占 VAB COW/swapfile | 高 | 高 (3×5) | 中 | — |
| R-029 | GMS/Play Integrity 未实机验证 | 中 | 低 (1×3) | 低 | ↓ |
| R-030 | 文档/证据写入工具被 DSHA 拦截 | 中 | 低 (2×2) | 低 | ↓ |

## 4. 逐条重估：旧登记 R-001..R-030

> 每条含：旧→新等级与概率×影响、变化理由（引用报告具体结论）、缓解措施、残余风险、触发/停止条件。R-001 详见 §1，下表仅摘要。

| ID | 旧→新 (P×I) / 残余 | 变化理由（证据） | 缓解措施 | 残余风险 | 触发/停止条件 |
|---|---|---|---|---|---|
| R-001 | 高→中 (2×5) / 中 | 用户确认已解锁 + KSU/SUSFS 伪装解释属性冲突，第三方 fastboot unlocked 记录一致（[UEFI] §0/§4，`已验证（第三方）`）；vbmeta 本机值仍 `未知` | 不以属性判锁；只读独立验证；不重锁/不关保护/不改 vbmeta；写入逐项授权 | AVB 实际强制程度未明，误判后写入仍可致砖 | 任何需改 vbmeta/切槽/重锁才能推进的方案出现即停 |
| R-002 | 高→高 (3×4) / 中 | 内核基线已精确定位 ACK `android15-6.6-2025-03` commit `8d05d8f2…`（[内核] §2.1，`源码依据`），版本未知面缩小；但 cmdline/bootconfig 伪装、config 全貌（EFI/SECCOMP/IPV6 等）仍 `未知`（[内核] §2.4/§6.3），现机含 KSU 补丁范围 `未知` | 以 `/proc/version`+config.gz+FDT chosen 交叉；正式路线用无 KSU 自建内核；待采集清单离线优先 | 采集证据污染面未全标定，config 缺项误判可致 systemd/EFI 设计错误 | 关键 config 项无实证即写入启动设计时停，先补只读采集授权 |
| R-003 | 高→高 (3×5) / 中 | 无新 OTA 实证；[NixOS] §4.2/§5 确认 OTA 覆盖范围 `未知`（L-006），异构指纹（missi/16 vs onyx/15）未解 | OTA 前检测清单；NixOS 与 HyperOS OTA 解耦；离线解析官方 OTA 包写入清单 | OTA 只更新部分分区致入口/rootfs 失配仍可能 | OTA 包写入集未离线核清前，不落盘 Linux 载荷 |
| R-004 | 高→高 (3×5) / 中 | 矛盾未解且三套值并存：lpdump 7.5 GiB vs sda33 11.0 GiB vs 设备树 11.0/8.5 GiB（[NixOS] §5）；A 槽余约 67 MiB（`已验证（本项目）`） | 不基于现数据算可用空间；Linux 不放 super；Phase 7 前独立核实 GPT/元数据（只读） | 任何 super 边界计算仍不可信 | 布局方案引用 super 尺寸/余量即停，待实测 |
| R-005 | 高→高 (4×4) / 中 | 140 个未匹配仍在，疑含 vendor_boot 第一阶段模块（UFS/clk/regulator 可能在其中）；`modules.load` 非依赖序、须 `modules.dep` 闭包（[内核] §2.2、[驱动] §2.4，`已验证（第三方）` yupei） | 离线解包 stock vendor_boot 核对 first-stage 清单/顺序/vermagic/签名；样本不全 KMI 门不通过 | 漏关键模块致 UFS 不 probe、启动卡 logo 类失败 | 模块样本集不全时不申请设备探针 |
| R-006 | 高→高 (3×5) / 中 | VAB+快照+压缩开启确认（`已验证（本项目）`，[NixOS] §5）；OTA 重建 super/写非活动槽行为 onyx 未实证 | Linux/UEFI 独立分区/ESP（长期倾向）；不照搬他机方案；OTA 写入集离线核清 | OTA 覆盖 Linux 入口的路径未被实证排除 | 载荷拟放 B 槽/super 即否决（[NixOS] §5 选项 C/D） |
| R-007 | 中→高 (3×4) / 中 | 证据双向变化：第三方 onyx `fastboot boot` 已执行到 SEC/DXE、HakiOS 声称 RAM-only（[UEFI] §5.1，`已验证（第三方/第三方声明）`）使「完全不可行」概率下降；但本机国行未验证，且槽位重试/ramdisk 两项未知被具体化（R-033/R-034），探针已临近决策点，故综合升级 | 仅 RAM-only 单次探针；A-0/A-1 门禁+静态验收+用户单独授权；记录 hash/槽位/retry 前后值 | 假成功（Booting OKAY≠执行）、状态污染、silent fallback 均已第三方实证 | Device Error/Load Error/EDL/不可回 Android/槽位异常即停，不重试、不改刷写 |
| R-008 | 中→中 (2×5) / 中 | 用户授权范围已明确为云端/主机侧自主研究，设备写入仍须单独授权（[索引]）；概率低、影响不可逆 | 红线清单；脚本只读/默认拒绝（如验收脚本绝不调用 fastboot）；写入逐项授权 | 自动化扩围时误触发写入的尾部风险常在 | 任一命令含 flash/erase/format/set_active/写分区即拦截并上报 |
| R-009 | 中→低 (2×2) / 低 | 本轮四份报告+审计均在云端主机完成，未再遇 DSHA 拦截（`已验证（本项目-主机）`）；风险仅在回到设备侧只读采集时复活 | 记录拦截不重试不绕过；只读核对用安全通道；主机侧先行 | 设备侧采集完整性仍可能受限 | 出现 `[POLICY_BLOCKED]` 即停该命令并记录，不换通道 |
| R-010 | 中→中 (2×5) / 中 | 本轮未分享私人信息、未登录账号（[索引]）；但未来采集/备份/日志仍可能带序列号/IMEI/MAC/token | 脱敏+提交前 PII 扫描；原始临时文件即删；报告不引原始标识；persist 只读不外传 | 泄漏不可逆，残余下限中 | 发现未脱敏标识进入文档/仓库即停并清除、复盘 |
| R-011 | 中→中 (4×2) / 低 | ADB 仍关闭、无新证据；影响被 USB gadget 网络/SSH 设计部分替代（[NixOS] §3.3，`理论兼容`，onyx 未验证） | 不绕过；如需 ADB 由用户按既有文档开启；最小系统以 gadget 救援为设计目标 | 调试通道单一，gadget 不通则无交互（[驱动] §3 L0） | 方案以 ADB 为唯一通道且未获开启授权时停 |
| R-012 | 中→中 (2×4) / 低 | 「误判」概率因逐项对照下降：面板/触摸 THP/音频/充电拓扑差异已逐项标注（[驱动] §0/§1）；但外围不兼容本身确定性上升，转移至 R-019 及各子系统难度 | 不因同 SoC 下结论；yupei 只证方法；逐项 onyx 标定 | 仍可能把 yupei 参数（THP 几何、MAC 路径、音频配置）误抄 | 引用同 SoC 结论未标证据等级/差异项即退回重写 |
| R-013 | 高→高 (4×4) / 中 | vermagic 6.6.57 vs 6.6.77 证为伪矛盾（MODVERSIONS 下只比后缀，[内核] §2.2）；真门槛 CRC 全量匹配未验证，fragment/工具链/protected 符号均可破 CRC；签名不构成障碍但有符号可见性门（[内核] §2.3） | ACK 精确基线+布局中性 fragment；离线 CRC 全量比对为第一门禁（R-035）；不以改 CRC 容忍绕过 | 自建内核拒载 vendor 模块则路线 A 不成立 | 必需模块集任一 CRC mismatch 未定位前不进探针 |
| R-014 | 低→中 (2×3) / 中 | 并行扩围、多报告交叉引用哈希/行号，覆盖面扩大；已有 backups 快照+SHA256SUMS（2026-12-24 两份，主机实测）部分缓解 | 只新增不覆盖历史；采集后重算哈希；关键快照保留；报告引用注明日期/commit | 证据与报告哈希不一致致结论不可追溯 | 发现历史文件被改写即停，恢复快照并记录 |
| R-015 | 低→中 (3×3) / 中 | `~/workspace/onyx-linux` 当前非 git 仓库（2026-12-24 主机实测）；成果量已增至四报告+草案+脚本，backups 与原件同卷 | 见 R-038 备份策略；用户明确要求时再提交，不自动 commit/push | 单点丢失可致数日研究成果损失 | 备份校验失败/快照缺失时先补备份再继续扩围 |
| R-016 | 中→中 (2×4) / 低 | 云端主机为 x86_64 Ubuntu（[构建审计] §1 实测），与设备 ARM64 内核混淆面较 DSHA 时期小；但交叉构建产物仍可能被误当设备验证 | 报告区分主机/第三方/设备证据；合成自测明确标注非真机验证 | 把主机验收通过误读为上机可用 | 结论未标证据等级或以主机结果声称设备可用即退回 |
| R-017 | 高→高 (4×4) / 中 | 固件链具体化：WLAN persist MAC/DMS、蓝牙 orn*10 vs hmt*20（后者致芯片复位）、ADSP/CDSP 与 charger_pd/SSC/audiopd 顺序（[驱动] §2.5/§2.6/§2.10/§2.11） | 离线固件清单与 yupei 逐名对照；persist 只读；orn 优先核对；加载顺序逐级验证设计 | 固件选错/顺序错致 WLAN/BT/USB/音频不可用甚至复位 | 固件清单未对照前不做对应子系统上机验证 |
| R-018 | 高→高 (3×5) / 中 | 恢复骨干已明确（官方国行 Fastboot ROM+备份，包量级已核）但未实刷验证；ARB 索引 `未知`，降级恢复可能被拒/变砖（[NixOS] §6）；第三方 recovery 仅辅助 | 备份清单五项为破坏性操作前置门禁；纸面演练+失败分支；不重锁/不绕 ARB/不用第三方 recovery 降级 | 进不了 fastboot 时只剩 EDL 未验证路径 | 备份/ROM/ARB 任一未核清，禁止一切破坏性操作 |
| R-019 | 中→高 (4×4) / 中 | 难度已量化：触摸 THP 高、音频高、相机/调制解调器极高、GOP 未证（[驱动] §1、[UEFI] §9.1）；onyx 本机 Linux 功能验证为零 | L0 无头→L1 桌面分层；相机/modem/指纹/suspend 排除首发；逐项功能实测才算通过 | 桌面体验完整度长期受限，预期管理风险 | 以枚举/模块加载声称功能可用即退回 |
| R-020 | 低→中 (2×4) / 低 | 12% 为交接时快照、时效已过期，当前电量 `未知`；探针决策临近，低电后果（中断/状态污染）权重上升；另电池安全见 R-039 | 探针前确认 ≥50% 并接稳定电源；低电不做启动实验 | 电量未知本身即门禁未满足 | 电量 <50% 或无法确认即 BLOCKED |
| R-021 | 高→高 (3×4) / 中 | 冲突实例增多：Pad8 vbmeta 两说、UniXNU board.example 与 README 矛盾、sheng 分支口径、Mesa 825 gen1/gen2 归类差、onyz 疑笔误（[UEFI] §1/§3.3、[驱动] §2.1/§4） | 参考只作证据不作指令；以文件实查为准；冲突标注并保持 OPEN | 照抄致 AVB 失败/dtbo 丢失/参数错误 | 来源自相矛盾未裁决即引用为操作依据时停 |
| R-023 | 高→高 (3×5) / 中 | 错配面扩大：Mu-Silicium 以 Poco F7 列 onyx 未分国行/Global、Device-Binaries 来源版本疑 Global、MiCode 无 onyx-w-oss、社区树默认 Global（[UEFI] §2.1/§6、[内核] §3.1） | 只用 CN 已验证基线；Global 产物逐项验证；不因代号相同互刷/套用 | 射频/基带/OTA/启动失败乃至变砖 | 产物区域基线不明即停，不得上机 |
| R-025 | 高→高 (4×5) / 中 | 上游现状基本无变化：Inactive、Linux Boot ❌、CI 不构建、无成品、打包必挂（[UEFI] §1/§2/§9.1，`源码依据`+`已验证（第三方）`）；拆分见 R-031/R-032/R-033 | 只做 RAM-only 探针（单独授权）；自建+补丁+静态验收；不写 uefi/xbl/abl/vbmeta/dtbo/super | 无成品意味着全部风险自担，无上游回归保障 | 需写关键分区才能继续即 NO-GO |
| R-026 | 高→高 (3×5) / 中 | [NixOS] §5 选项 D 单独使用否决：OTA 写非活动槽覆盖或致校验失败二选一均为坏结果 | 独立分区/ESP 长期形态；启动载体与 rootfs 分离设计；OTA 前检测 | 两槽语义下 Linux 无独立槽的根本约束未解 | 载荷拟长期放 B 槽即否决 |
| R-027 | 高→高 (3×5) / 中 | COW 阈值仍 `未知`（L-009），叠加 6 GiB swapfile 与 FBE 阻断文件镜像选项（[NixOS] §5 选项 A/B） | 划区前实测阈值+全备份+单独授权；预留空间不靠经验值 | OTA 中途空间不足致更新失败/系统不稳定 | COW 阈值未实测前不缩 userdata |
| R-030 | 中→低 (2×2) / 低 | 云端主机写文件/备份正常（本轮多文件落盘，`已验证（本项目-主机）`）；DSHA 拦截仅设备侧残留 | 主机侧落盘；设备侧只读；拦截记录不绕过 | 低 | 设备侧写拦截出现即停该路径 |

## 5. 新增风险 R-031..R-041（本次新增，单列）

> 标注「新增」；与旧条父子关系已注明，父条等级已含此子风险时勿重复计权，拆分目的是让门禁可逐项验收。

| ID | 新增风险 | 新等级 (P×I) / 残余 | 依据（报告章节，证据等级） | 缓解措施 | 残余风险 | 触发/停止条件 |
|---|---|---|---|---|---|---|
| R-031 | 【新增】上游 Inactive 无维护：Mu-Silicium onyx Inactive、CI 只构建 Active、无 release 成品、无 CODEOWNERS 确认 maintainer；UniXNU-onyx 自 2026-12-06 静止、诊断 FD 来自 dirty 树且非 bit-reproducible（父：R-025） | 高 (4×4) / 中 | [UEFI] §1/§2.1/§2.3/§3.1（`源码依据`）；onyxPkg 最近提交 `97b1182…`（2026-11-10） | 自建 FD 自担维护；固定 commit 与补丁系列；本地免费构建回归；不依赖上游修复时效 | 上游漂移/子模块变更可随时打破构建，无回归网 | 上游 HEAD 与固定基线漂移未做 diff 审查即合入时停 |
| R-032 | 【新增】打包缺陷：上游 BootShim `text_offset=FD_BASE` 与 onyx ABL `jump=load+text_offset` 冲突必挂、`image_size` 未含 shim；`onyx.toml` 默认 `kernel_compression="gzip"` 未在 onyx 验证（第三方实证为 `none`）；append DTB 与 x0 live FDT 优先级未明（父：R-025） | 高 (5×4) / 中 | [UEFI] §2.2/§4/§8#1#2#9（`已验证（第三方）`+`源码依据`）；[构建审计] §3 实测 toml/BootShim 文本 | 移植 UniXNU 0001+0007；打包后清零 text_offset 并记录原值/hash；压缩先 none、gzip 单独变量；静态验收脚本默认拒绝（合成自测通过，非真机验证，[索引]） | 验收脚本只证结构/字段，不证 ABL 接受；gzip 路径仍未知 | 验收 JSON 不过/hash 不一致/字段异常即不上机 |
| R-033 | 【新增】槽位重试未知：`fastboot boot` 是否消耗当前槽 retry、消耗几次、回 Android 后是否标 successful，onyx 无直接证据；Qualcomm A/B retry 初始 7、归零标 unbootable 为旁证/规范（父：R-007/R-025） | 高 (3×5) / 中 | [UEFI] §5.2/§9.1/§11.2（`未知`，旁证 venus/elish） | 单次探针、探针前后只读记录槽位/retry（若可读）；禁止 set_active 规避；失败不重试 | 即使单次探针也可能消耗未知次数，影响不可逆 | retry 异常/槽位切换/不可回 Android 即停并上报，不再探针 |
| R-034 | 【新增】ramdisk/FDT/DT 交接未知：传入 ramdisk 是否被 ABL 保留无 onyx 内容级证据（旁证多为忽略/改取分区 ramdisk）；DT/ACPI 发布被注释、无 `EFI_DTB_TABLE_GUID`、FDT/initrd 所有权保留未实现、静态 DTB 为 SoC 级 memory 全零不可作运行时 DT、内存描述符未测量、ExitBootServices 未验证（父：R-007/R-013） | 高 (4×4) / **高** | [UEFI] §2.2/§4/§7/§8#3#5#7/§9.1（`源码依据`+`未知`）；[内核] §5、[NixOS] §4.1 | SEC 守卫移植+复制/重定位到保留区设计；运行时 FDT 透传；GetMemoryMap 实测列入 C 阶段门禁；payload/ESP 通道先定版 | 缓解尚在设计层、无实现证据，故残余高；UEFI 跑起也交不出 Linux 硬件描述 | DT 发布/所有权未实现前不进 C 阶段内核交接 |
| R-035 | 【新增】KMI CRC 全量匹配：自建内核（ACK 基线+fragment+工具链/CFI）与原厂 vendor 模块逐符号 CRC 未在 onyx 验证；140 模块使基线不完整；protected/unprotected 符号门与 system_dlkm 身份降级待核（父：R-005/R-013/R-017） | 高 (4×4) / **高** | [内核] §0/§2.2/§2.3/§6.2（yupei 852 模块全过为`已验证（第三方）`，onyx `未知`）；[驱动] §6.1 第一门禁 | 离线取得全部 `.ko` 样本、提取 `__versions`、自写解析器与候选 `Module.symvers` 逐符号比对；必需集全匹配才 PASS | 数据未取得前缓解无证据，残余高；任一 mismatch 可否决路线 A | 样本不全或 mismatch 未定位即停，不以容忍补丁绕过 |
| R-036 | 【新增】存储布局与 OTA 冲突（综合）：独立分区+ESP 需改 GPT 且挤压 COW；userdata 文件镜像被 FBE 结构性阻断；super/占槽已否决；OTA 写入集与 COW 阈值均 `未知`（父：R-003/R-004/R-006/R-026/R-027） | 高 (3×5) / 中（不落盘时）；划区未解时高 | [NixOS] §0/§5（`已验证（本项目）`余量/快照开关 + `理论兼容`/`未知`） | 门禁前仅 RAM-only 不落盘；长期倾向独立分区+ESP 但单独授权+全备份+阈值实测+OTA 清单离线解析 | 布局未定版是双系统落地的最大结构性未知 | GPT/格式化/缩容任一动作无单独授权即禁止 |
| R-037 | 【新增】主机内存与构建环境不足：主机 7.8 GiB 总量、审计时可用约 334 MiB；pip 依赖、交叉工具链组件、子模块、mkbootimg/dtc、nix 均缺失，当前不能直接构建 FD/flake 求值 | 中 (4×2) / 中 | [构建审计] §1/§2/§4（`已验证（本项目-主机）`2026-12-24 实测）；[NixOS] §2 未求值 | 限并行度、RELEASE 先行；venv pip、子模块拉取等免费公开补齐；nix 单独评估；不用收费 CI | OOM/构建中断、产物不可复现；flake 草案语法正确性 `未知` | 构建环境未补齐/内存不足时不声称可构建，停在审计结论 |
| R-038 | 【新增】资料丢失与备份策略：工作区非 git 仓库，backups 快照与原件同卷同介质；并行子任务扩围增加覆盖/误删面；交接包为单文件真源（父：R-014/R-015） | 中 (3×3) / 中 | 主机实测 2026-12-24：`onyx-linux` 非 git、backups 两份含 SHA256SUMS（`已验证（本项目-主机）`） | 每阶段快照+SHA256SUMS 并校验；只新增不覆盖；重要成果异地/异卷副本（待用户决定介质）；恢复演练纸面走通 | 同卷备份不防整卷丢失；无版本历史难追溯单文件演变 | 快照校验失败或发现覆盖历史即停扩围先修复 |
| R-039 | 【新增】电池安全（MCA 策略）：Linux 侧若无人处理 `CAPACITY_LEVEL_CRITICAL`，yupei 实证电池被放到 2.5 V；onyx MCA/充电 IC 拓扑不同，battery-guard 安全逻辑须移植、参数须按 onyx 电池重标定；快充被 `pd_verifed` 类门控（父：R-019/R-020） | 高 (3×5) / 中 | [驱动] §2.9（`已验证（第三方）` yupei + onyx 枚举`已验证（本项目）`，参数`未知`）；[NixOS] §7 电源硬门槛 | L0 即含电量读取+battery-guard 低电保护；未就绪禁止长时间无人值守运行；慢充/维持供电路径先确认 | 过放/过充/热失控属人身与设备安全风险，非体验问题 | 低电保护未验证前禁止长时运行；电压异常即关机停测 |
| R-040 | 【新增】显示 GOP/GDSC 与无串口观测：第三方仅 DEBUG 文本后浅蓝、菜单不可见、MDSS GDSC collapsed、闪烁探针无效；倒计时与 stall 不可区分，no-return 不证明到达菜单（父：R-019/R-025） | 高 (4×3) / 中 | [UEFI] §3.2/§8#12/§9.1（`已验证（第三方）`问题定位，修复`未知`） | 先证 GOP 可画测试图案再谈菜单；时间编码/hash 绑定观测；USB/日志多通道 | 观测手段弱致误判 PASS/FAIL，浪费探针次数并叠加 R-033 | 仅凭面板颜色/USB 时长下结论即退回，须多证据 |
| R-041 | 【新增】原厂二进制信任根与 GKI 天花板：现机内核含 KSU/SUSFS 不可审计补丁，纯复用等于把其带入 NixOS PID 1 信任根且缺 DEVTMPFS/FHANDLE；自建路线则长期无 VT/USER_NS/PID_NS/NF_TABLES，桌面/容器/防火墙降级；主线 SM8735 零支持（父：R-002/R-013） | 高 (3×4) / 中 | [内核] §2.1/§2.4/§2.5/§4（`已验证（本项目）`config + `源码依据`主线 HEAD `204d9a62…`） | (a′) ACK 精确基线无 KSU 自建+布局中性 fragment；天花板在 NixOS 配置层显式接受并记录；主线仅背景跟踪 | 闭源 vendor 模块/用户态（KGSL/AudioReach/THP）长期不可审计面仍在 | 以原厂二进制作正式 NixOS 内核的方案即否决（仅最小探针可议） |

## 6. 最高残余风险与优先序

1. **R-035 KMI CRC 全量匹配（残余高）**——决定路线 A 是否成立的第一门禁，数据未取得前一切驱动结论不成立。下一步纯主机侧：落实全部 `.ko` 样本来源（官方 ROM 离线解包等只读路径）与比对工具准备。
2. **R-034 ramdisk/FDT/DT 交接（残余高）**——UEFI 即使跑到 DXE 也交不出 Linux 可用硬件描述；缓解仍在设计层。下一步主机侧：SEC 守卫/DT 发布实现设计与静态验收扩展。
3. **R-033 槽位重试未知（高，I=5）**——单次 RAM-only 探针也可能消耗未知 retry 且不可逆，是探针授权时用户须明示接受的残余风险；与 R-039 电池安全（Linux 长时运行前）并列为「上机即兑现」类风险。

其后：R-025/R-031/R-032（无成品自建打包）、R-036（存储布局定版）、R-018（恢复骨干验证）、R-023（CN/Global 基线）。R-001 已降为中且 G1 部分解除，不再是最高优先；但 G2–G6 未解除，A 阶段探针仍 BLOCKED 于主机侧构建+验收与用户单独授权。

## 7. 全局停止条件（任一成立即停相关阶段）

- 需要写任何关键分区（boot/init_boot/vendor_boot/dtbo/vbmeta/super/uefi/xbl/abl 等）、改 GPT、切槽、重锁、禁用 AVB/verity 才能继续；
- 主机侧验收不过（FD 结构/text_offset/image_size/hash 不一致）、KMI 必需集 CRC mismatch 未定位、模块样本不全；
- 电量 <50% 或无法确认、恢复备份/ROM/ARB 未核清、用户未单独授权设备动作；
- 探针出现 Device Error/Load Error/EDL/不可回 Android/槽位或 retry 异常；
- 出现 `[POLICY_BLOCKED]`、未脱敏 PII、历史文件被覆盖、来源冲突未裁决即被用作操作依据。

## 8. 来源清单（URL + commit + 日期 2026-12-24）

本文件结论引用四份报告章节；上游来源以报告内记录为准，关键项复列：

- Mu-Silicium：https://github.com/Project-Silicium/Mu-Silicium @ `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`；onyxPkg 最近 `97b118203ba3138caec89c6beefb8e5ec593f934`；release v4.2 @ `8c9db110c7676e63c0ced63fe86815028ad84793`（[UEFI] §1/§12）。
- UniXNU-onyx：https://github.com/Firef1yfly/UniXNU-onyx @ `e7962aa660c0dba96dfae2c9664f7bea90d58095`（[UEFI] §3）。
- Device-Binaries：https://github.com/Project-Silicium/Device-Binaries @ `8a0af9f69b01d126f016753f8909bf2d5b4ed3b0`；HakiOS-onyx：https://github.com/defixoff/hakios-onyx @ `f8ec093db874ff0a0e41bc307a34e4c1609fffa2`（[UEFI] §5.1/§12）。
- ACK：https://android.googlesource.com/kernel/common @ `8d05d8f2439f6a6659b324db458b27fb2f53bb50`（`deprecated/android15-6.6-2025-03`）；AOSP KMI：https://source.android.com/docs/core/architecture/kernel/stable-kmi （[内核] §2.1/§2.2/§8）。
- arch-xiaomi-pad8（yupei）：https://github.com/KoryoSony/arch-xiaomi-pad8 @ `623f98275210b5e65109da1f2cb65686551eaf56`（[驱动] §4、[内核] §8）。
- MiCode：https://github.com/MiCode/Xiaomi_Kernel_OpenSource @ `onyx-v-oss` `58e48d87fdc02f1e2978547f75ea524962217cc5`；issue https://github.com/MiCode/Xiaomi_Kernel_OpenSource/issues/41043 （open，[内核] §3.2）。
- 主线：https://github.com/torvalds/linux @ `204d9a62039b78714199e4e77b03d07618af1f3e`（2026-12-22，[驱动] §0/§4、[内核] §4.1）；Mesa @ `01ab6fbb3dc1a23cc10868b960edb4bbb7e9111a`（[驱动] §2.1）。
- nixos-sheng：https://github.com/DotRedstone/nixos-sheng @ `aa082a774b258997f7a8e2ca80be10e26ea19556`；mobile-nixos：https://github.com/mobile-nixos/mobile-nixos @ `820abae034cf834319f04cc45a76ee3577a64aa5`（[NixOS] §1）。
- 交接资料：`~/workspace/user/files/ONYX_LINUX_PACKAGE.md` 第 9 节（行 2422 起）旧风险登记 R-001..R-030（2026-12-23）；本文件未修改该文件。
- 本机主机实测（2026-12-24）：[构建审计] §1/§2 工具链与内存；本文件写作时核对 `onyx-linux` 非 git 仓库、backups 两份快照存在。

> 本更新为风险重估，不授权任何设备操作。下一步仅主机侧：补齐构建依赖尝试自建 FD 并过静态验收、离线 KMI CRC 比对准备、备份策略落实；A 阶段 RAM-only 探针须门禁齐备后由用户单独授权，并明示接受 R-033 残余风险。
