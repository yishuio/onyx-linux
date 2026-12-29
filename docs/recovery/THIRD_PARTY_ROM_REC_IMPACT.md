# 第三方系统 + 第三方 REC 对 ONYX-LINUX 的影响分析

- 日期：2026-12-24（Asia/Shanghai）
- 设备：Redmi Turbo 4 Pro 国行 `onyx`，型号 `25053RT47C`，SM8735，HyperOS 3 / Android 16，内核 6.6.77 GKI；Bootloader 已解锁（用户确认，R-001），KSU/SUSFS 可能伪装 `ro.boot.*`/AVB 属性。
- 触发：用户 2026-12-24 表示以后可能刷第三方系统并刷第三方 REC。本文为**规划分析**，不授权、不执行任何刷写；未碰设备、未碰 `firmware/`（固件下载并行中）、未覆盖历史。
- 证据分级：`已验证（本项目）` / `已验证（第三方）` / `源码依据` / `理论兼容` / `未知`；公开索引线索标 T1（第三方转述，未升级为官方事实）。

## 0. 结论先行

1. **官方同版本国行 Fastboot 包仍是唯一恢复骨干**，第三方 REC 只能辅助、永不作唯一恢复路径（沿用 [RECOVERY_BACKUP_CHECKLIST.md](../risk/RECOVERY_BACKUP_CHECKLIST.md) §1）。刷第三方系统/REC 前，★ 备份门禁与官方包核验不变，且须升级为破坏性操作全量门禁（★+☆）。
2. **第三方系统与 Linux 抢同一套 A/B 槽位与 `super`**：第三方 ROM 典型写 boot/init_boot/vendor_boot/dtbo/recovery 并经 recovery/sideload 写动态分区、format data（`已验证（第三方）`，见 §2）。它不给 Linux 留槽；Linux 独立分区+ESP 方案必须在刷第三方**之前**定版 GPT 布局，否则事后划区要动 userdata/super，风险与清数据叠加。
3. **刷第三方后 KMI 样本失效条件触发**：内核/vendor 模块集/firmware 基线任一变化，当前以 OS3.0.303.0.WOLCNXM 为准的 KMI 结论全部降级为历史参照，须按新基线重采（§6）。
4. **AVB/KSU 状态会被第三方链重写**：vbmeta flags、init_boot ramdisk、KSU 形态都可能变；R-001 纪律不变——不以属性判锁、不重锁、不为验证关保护。

## 1. onyx 第三方 REC/ROM 现状（公开资料，2026-12-24 核对）

| 项 | 现状 | 证据 |
|---|---|---|
| OrangeFox（非官方） | 有 onyx 构建（R11.3/R12.0/14.1 等多条线索）；早期构建解密不工作，后续线索称解密修复、含 KSU 类 root 刷入插件、OTG 不工作、Auto-DFE 变体差异 | T1：Telegram 更新频道、索引站转述（见 §7）；国行 `25053RT47C` 兼容性 `未知` |
| TWRP（非官方） | 有 onyx 构建线索（SMGReborn/unmoved21 等），初始版解密不工作 | T1：xiaomi.eu 汇总帖、索引站；官方 TWRP 设备列表未核到 onyx（`未知`，不得声称官方支持） |
| 第三方 ROM | 多个 Android 16/17 构建在维护：PixelOS、crDroid、Evolution X、Project Infinity X、Clover、BlissRoms、DerpFest、AxionOS、Lunaris AOSP 等；LineageOS **无官方** onyx（Poco F7）构建——LineageOS wiki 的 `onyx` 是 2015 年 OnePlus X，误刷可致不可启动 | T1：ROM 索引站 2026-12-22/23 同步记录（§7）；各 ROM 国行基线要求逐个 `未知` |
| firmware 基线包 | 社区有从官方 HyperOS 提取的 firmware-only 包供 ROM 打底，按区域选择 | T1；与官方完整包不等同，不作恢复骨干 |

注意：上述多为 POCO F7（全球版）社区生态，国行机刷入的区域 firmware、基带、NFC/支付等差异**未逐项核实**；代号同为 onyx 不构成国行可刷依据（R-023）。

## 2. A/B 槽位与 userdata 影响

- 后果：① HyperOS 不再是任一槽的完整系统，回到 HyperOS 只能走官方 Fastboot 包线刷（清数据）；② userdata FBE 密钥随 format 失效，裸镜像备份无用，文件级备份是唯一数据路径；③ Virtual A/B 快照/COW 状态被 ROM 安装重置，`super` 元数据与交接基线脱钩，备份集按失效处理（备份清单 §3.4）。
- 与探针关系：RAM-only 探针的 retry 未知（R-033）在第三方系统下同样未知，且槽位 successful 标记语义由第三方 ROM 的 update_engine 决定，探针判据须重写。

## 3. AVB / KSU 影响

- 第三方链通常改 vbmeta（禁用校验 flags 或自签链）或要求 DFE（disable force encryption）类处理；OrangeFox 线索含 Auto-DFE 变体与「刷 ROM 后重刷 DFE」要求（T1）。这会改变：AVB 强制程度、userdata 加密形态、vbmeta rollback index 记录——全部须在刷前离线记录原厂值（备份清单 §2.2），刷后重新登记。
- KSU：现机 KSU/SUSFS 在内核内（`已验证（本项目）`配置记录）；第三方 ROM 多为自带内核或 GKI+模块 root（REC 内置 KSU 刷入插件为 T1 线索）。刷第三方后 root 形态、SUSFS 伪装、模块集全部重置；R-001/R-002 解释框架须按新形态重建，不得沿用旧属性记录判锁。
- 红线不变：不重锁、不运行带 lock 线刷、不为验证关保护；第三方 REC 内禁用校验类操作属破坏性变更，须单独授权。

## 4. 与 UEFI/NixOS 独立分区的冲突

| 冲突点 | 分析 | 证据 |
|---|---|---|
| 槽位 | Linux 不占整槽、不用 super 的既定结论不变；第三方 ROM 占双槽轮换，Linux 更无槽可占，独立分区是唯一长期形态 | `已验证（本项目）`设计结论 |
| GPT 划区时机 | 独立 linux+ESP 需从 userdata 尾部划区；第三方 ROM 的 format data 与 OTA 不感知自定义 GPT 分区，ROM 安装器可能按原厂布局校验/重写 super 元数据，划区后刷 ROM 有被覆盖或校验失败风险（`理论兼容`，onyx 实证 `未知`） | 理论兼容 |
| ESP/启动入口 | UEFI FD 目前 RAM-only；若将来落盘 ESP，第三方 REC/ROM 更新写 recovery/boot 不直接触 ESP，但线刷官方包恢复会重写 GPT 相关区域，ESP 内容须有离线副本 | 理论兼容 |
| DT/FDT | 第三方 ROM 的 dtbo/vendor_boot DTB 与原厂可能不同；UEFI 交接的运行时 FDT 来源（ABL x0）随 firmware 基线变化，SEC 守卫所有权区假设须按新基线复核 | 未知，须重采 |
| 顺序建议 | 先完成：官方包核验→★备份→RAM-only 探针（原厂基线）；再决定刷第三方与划区先后。**不建议**在未探针、未备份时先刷第三方——会同时失去原厂基线证据与恢复骨干验证机会 | 本项目建议 |

## 5. 恢复骨干与刷前备份门禁

- 骨干不变：官方国行同版本（或经 ARB 核对的较新版）Fastboot 包 + fastboot 通道 + 完整备份。第三方 REC 定位：文件级抢救、日志查看、ROM 安装通道；**禁止**用其降级刷旧固件绕 ARB、禁止作唯一恢复路径。
- 刷第三方系统/REC 属破坏性操作，门禁 = 备份清单 §4 破坏性全量（★+☆）：双槽启动镜像、persist/modemst 加密备份、userdata 文件级全量、KSU 配置、研究成果异地快照、官方包已下载并过校验链、ARB 已核。

## 6. KMI 重采条件

任一触发即重采（旧结论降级历史参照）：

1. 内核版本/commit 变化（第三方自带内核、GKI 世代变化）；
2. vendor_dlkm/system_dlkm 模块集变化（计数、vermagic、CRC 任一）；
3. firmware 基线变化（303→305/306/OS4 或第三方 firmware 包）；
4. vendor_boot ramdisk 模块集变化（140 个未匹配模块嫌疑集随之重置）；
5. DT/dtbo 变化影响模块 probe 顺序时，驱动矩阵相关行同步复核。

重采内容：模块清单+逐文件哈希、vermagic 统计、候选内核 symvers 对照、指纹行登记；样本来源优先官方包离线提取，第三方 ROM 包提取须标注来源等级且不与官方样本混称。

## 7. 来源（2026-12-24 访问，T1 线索为主）

- OrangeFox/TWRP onyx 线索：https://t.me/s/PocoF7_Global_Updates?before=246 ；https://xiaomi.eu/community/threads/twrp-ofrp-pbrp-a-collection-of-current-recoveries-in-one-place.57730/page-41 ；https://mobileosupdates.com/hyperos/onyx/recovery ；https://fw-onyx.vercel.app/
- ROM 现状：https://thecustomrom.com/devices/xiaomi/onyx ；https://hackeracademy.org/poco-f7-custom-roms/ （含 LineageOS onyx=OnePlus X 警告）
- 本项目：[RECOVERY_BACKUP_CHECKLIST.md](../risk/RECOVERY_BACKUP_CHECKLIST.md)、[../../RECOVERY_STATUS.md](../../RECOVERY_STATUS.md)、[../../RISK_REGISTER.md](../../RISK_REGISTER.md)（R-001/R-018/R-023/R-033/R-035）

> 本文不授权刷第三方系统/REC。真要刷时：先过 §5 全量门禁并单独授权，目标包逐项核验（来源/区域/基线/哈希），且接受清 userdata 与回 HyperOS 只能线刷的预期。
