# ONYX-LINUX 全项目一致性审计

- 日期：2026-12-24（Asia/Shanghai）
- 性质：云端只读审计。**未接触设备，未运行克隆代码，未构建，未下载大固件，未分享私人信息；只新增本文件，未修改旧报告。**
- 设备与路线前提：Redmi Turbo 4 Pro（`onyx`，SM8735），NixOS ARM64 与 HyperOS 共存，Mu-Silicium UEFI，RAM-only 优先；Bootloader 已解锁（用户确认），KSU/SUSFS 伪装 `ro.boot.*`（R-001）。

## 1. 审计范围与方法

### 1.1 范围

通读并交叉核对以下 23 个文件：

- 索引与汇报稿：`RESEARCH_INDEX.md`（92 行）、`docs/TOMORROW_BRIEFING.md`（81 行）；
- `docs/boot-chain/` 6 份：`UEFI_FEASIBILITY_PHASE1.md`、`BUILD_ENV_AUDIT.md`、`BUILD_READINESS.md`、`BUILD_ATTEMPT_LOG.md`、`PATCH_PORTING_PLAN.md`、`DT_ACPI_PUBLICATION_DESIGN.md`；
- `docs/hardware/` 3 份：`DRIVER_FEASIBILITY_PHASE2.md`、`PANEL_TOUCH_DEEPDIVE.md`、`AUDIO_CHARGING_DEEPDIVE.md`；
- `docs/kernel/` 4 份：`KERNEL_REUSE_FEASIBILITY.md`、`KMI_OFFLINE_CHECK_PLAN.md`、`ACK_FRAGMENT.md`、`FIRMWARE_SAMPLE_SOURCES.md`；
- `docs/nixos/` 5 份：`NIXOS_MINIMAL_DESIGN.md`、`FLAKE_STATIC_CHECK.md`、`INITRAMFS_USB_DESIGN.md`、`USB_GADGET_CONFIG_AUDIT.md`、`DESKTOP_PREREQUISITES.md`；
- `docs/risk/` 2 份：`RISK_REGISTER_UPDATE.md`、`RECOVERY_BACKUP_CHECKLIST.md`；
- `nixos/README.md`（8 行）。

`docs/` 下共 21 份 `.md`，合计 4,729 行；加索引与 `nixos/README.md` 后，本审计通读文本合计 4,829 行（行数以审计时文件为准，不含本审计文件；汇报稿计入 `docs/` 的 21 份之内，不重复计）。

### 1.2 方法

1. 逐份通读，按主题对齐结论：唯一决策、阶段/门禁命名、桌面顺序、存储布局、USB gadget、hl7603、fragment、登录死锁、DT/ACPI、固件样本版本、构建拦截、备份位置、行数/计数、证据等级。
2. 数字逐处复算：风险条数与分级、补丁片数与分类、fragment 项数、自测分数、模块计数、内存快照、子模块体积、DTB/FDT/initrd 大小、`super` 余量等。
3. 链接逐个核对：提取索引、汇报稿及全部 `docs/*.md` 与 `nixos/README.md` 的 Markdown 相对链接，解析相对目标并检查存在性；另单独检查索引与汇报稿中代码样式（反引号）路径引用的相对基准。
4. 判定原则：同一主题以后续专门报告的修正为准；设计决定与已验证事实分开；第三方/源码依据不得升级为本项目已验证；时间快照类数字（可用内存等）不因数值不同直接判冲突，但指出其时效标注问题。
5. 本审计不复核外部链接的在线可达性，不运行任何脚本或克隆内容，不复算备份哈希；备份与自测产物只核对目录/文件存在性。

### 1.3 总体结论

- **核心路线一致**：R-001、vendor GKI+原厂模块路线、`super`/整槽禁区、generation 回滚边界、RAM-only 优先、DT 单发布方向等核心结论在各报告间一致（见 §8）。
- **主要不一致不在路线，而在「当前状态表述」**：索引顶部与汇报稿正文停留在较早时点，后续追加段落已改变唯一决策、门禁与若干定性，但顶部摘要未同步；阶段/门禁字母命名多套并行且互相碰撞；风险登记的覆盖范围停留在前四份报告，后续深挖的新风险未入册。
- 共登记冲突 **18 条**（C-01–C-18），其中直接影响用户决策表述的 3 条为 C-01（唯一决策）、C-02（命名碰撞）、C-03（后续门禁未回填到探针决策框架）。
- Markdown 相对链接 **80 处全部有效**，无失效链接；但汇报稿代码样式路径混用两种相对基准（见 §5）。

## 2. 冲突清单表

| 编号 | 主题 | 出处 A | 出处 B | 判定以何为准 | 修正建议 |
|---|---|---|---|---|---|
| C-01 | 「唯一需要用户决策的事项」三处说法互斥，且实际待决策项不止一个 | `RESEARCH_INDEX.md` 顶部：「唯一需要用户醒来决策的事项：是否授权 A 阶段 RAM-only 上机探针」；决策顺序亦以探针为唯一上机决策 | `TOMORROW_BRIEFING.md` 正文：「醒来只需决策 1 件事：是否明确批准云端处理 Mu-Silicium 克隆内容并实际构建 FD」；其追加段又称用户已批准但系统拦截再触发、需主对话 plain words 直接确认。索引追加段（02:16 后）与此一致，但顶部未改 | 以追加段为准：当前最靠前的决策是构建放行的直接确认；RAM-only 探针是其后单独决策。且固件包选择（`FIRMWARE_SAMPLE_SOURCES.md` §7 Q1–Q6）、备份采集授权、存储布局亦是独立待决策项，「唯一」表述在全项目层面不成立 | 索引顶部与汇报稿标题处改「当前最靠前决策」并列出后续决策队列（构建放行→固件包/备份授权→探针→存储布局）；删除两处互相矛盾的「唯一」 |
| C-02 | 阶段/门禁字母命名多套并行且直接碰撞 | `UEFI_FEASIBILITY_PHASE1.md` §10：A 临时启动（A-0 只读检查/A-1 主机打包/A-2 探针）、B 硬件初始化、C 内核交接、D 驱动、E NixOS、F 双系统；§9.3 门禁 G1–G6（G1=Bootloader、G6=恢复） | `TOMORROW_BRIEFING.md` 路线图：A0 构建、A1 KMI、A2 探针、B DT/USB、C NixOS+存储、D 桌面；`DESKTOP_PREREQUISITES.md` 门禁 G1–G6（G1=KMS、G6=挂起）；`DRIVER_FEASIBILITY_PHASE2.md` L0/L1/L2 与 `INITRAMFS_USB_DESIGN.md` 日志级别 L0–L4；补丁批次 0–5、DT 子步 4a–4e、音频 G-A/G-C、验收 H-/D-/H-USB-/D-USB- 并存 | 无一份文件声明为命名真源；裸写「A2/G6/L0/B 阶段」已无法判定所指。内容本身不矛盾，命名空间冲突 | 在索引新增命名对照表并给每套加前缀（如 UEFI-A、ROAD-A0、DESK-G1、DRV-L0、LOG-L0）；后续引用一律带前缀；汇报稿路线图阶段改名或加注与第一阶段 A–F 的映射 |
| C-03 | 后续门禁未回填到早期探针决策框架，探针前置条件实际已扩围 | 索引顶部/汇报稿正文：探针前置为 FD 构建+静态验收、电量 ≥50%、恢复预案、接受槽位重试/ramdisk 未知 | `RECOVERY_BACKUP_CHECKLIST.md` §2/§4：探针最低门禁 ★ 含 GPT/`super` 元数据、当前槽启动镜像、`persist`/`modemst`、userdata 文件级、KSU 配置、研究成果异地快照，任一缺失默认 NO-GO；`FLAKE_STATIC_CHECK.md` P1-1 登录死锁与 `INITRAMFS_USB_DESIGN.md` §3 的构建期 fail-closed 亦为新门禁 | 以恢复清单与后续设计为准；早期框架不完整。当前研究成果备份为同卷快照（见 C-12），★ 中的异地快照一项按现状未满足 | 索引/汇报稿的探针决策段补入 ★ 门禁摘要与登录死锁修复状态；明确探针授权与备份采集授权互不替代 |
| C-04 | 桌面顺序：先 GNOME 后 KDE 是后续定版，早期文件为未定/含 wlroots | `NIXOS_MINIMAL_DESIGN.md` §7：「才选 GNOME 或 KDE……非先验决定」；`DRIVER_FEASIBILITY_PHASE2.md` §3 L1 与 `PANEL_TOUCH_DEEPDIVE.md` §3.4：合成器 mutter/wlroots 二选一 | `DESKTOP_PREREQUISITES.md` §0/§5：先试 GNOME/Mutter，KDE/KWin 第二候选，wlroots 不在候选内；索引追加段与汇报稿追加段同此顺序 | 以桌面专门报告为准（yupei Mutter 实证为据）；早期「未定」已过时，wlroots 路线已被默默放弃但未明示 | 索引/汇报稿保留现顺序；建议在索引注明 wlroots 已排除及理由，避免读者回早期文件误以为仍三选一 |
| C-05 | 存储布局：倾向已定、定版未定，两层表述易混 | `NIXOS_MINIMAL_DESIGN.md` §5：选项 A 独立分区+ESP 为长期倾向但门禁最重，B 文件镜像被 FBE 阻断，C `super` 否决，D 占非活动槽单独使用否决；布局未定版 | 索引顶部：「长期倾向独立分区+ESP」；汇报稿路线图 C 阶段「存储布局定版」；`PATCH_PORTING_PLAN.md` 批次 3 与 `DT_ACPI_PUBLICATION_DESIGN.md` 中 payload/ESP 承载方式仍未定 | 一致但层级不同：倾向≠定版，ESP/payload 通道未定与独立分区倾向并存不矛盾；`super`/整槽禁区全项目一致（§8） | 索引/汇报稿凡提 ESP 处加「倾向、未定版、payload 通道未定」限定；路线图 C 阶段工时注明受 GPT/COW/OTA 门禁制约 |
| C-06 | postmarketOS 是否有 sheng 设备包，直接事实冲突 | `NIXOS_MINIMAL_DESIGN.md` §1：检索到 sheng 为 pmOS testing 类设备（`xiaomi-sheng`），未发现 onyx/yupei | `DRIVER_FEASIBILITY_PHASE2.md` §0 与 `PANEL_TOUCH_DEEPDIVE.md` §1.2：pmaports 设备目录无 onyx/yupei/sheng，sheng 的 pmOS 形态为非官方社区包 | 以驱动/面板两份的目录枚举为准；NixOS 设计稿的检索结论不成立或口径不同（可能检到非官方包） | 索引不引用 pmOS 结论时无须改；建议后续修订 NixOS 设计稿该行，或在索引注明以驱动报告为准 |
| C-07 | 桌面报告要求「补齐 VT」，与 fragment 黑名单直接冲突 | `DESKTOP_PREREQUISITES.md` §1：内核 fragment 缺项（`VT` 等）须先补齐，无 VT 时 logind seat 行为未知 | `ACK_FRAGMENT.md` §3/§4 与 `KERNEL_REUSE_FEASIBILITY.md` §2.4：`VT` 明确不补（改 console/tty 布局、破 KMI CRC），代价以 seatd VT-less 绕法接受；`USER_NS`/`PID_NS`/`NF_TABLES` 同理 | 以 fragment/KMI 报告为准；桌面报告该句错误，会误导把 VT 加入 fragment | 桌面报告后续修订时改「VT 不补、seat 行为待 L0 核查」；索引/汇报稿不引用该句即可，审计在此登记 |
| C-08 | 内核路线表述层级：纯原厂二进制 vs ACK 自建 | `NIXOS_MINIMAL_DESIGN.md` §4.1：内核为原厂 GKI 6.6 系列，候选源码 6.6.144/6.6.143 待 CRC 定版，模块拷贝冻结倾向 | `KERNEL_REUSE_FEASIBILITY.md` §0：推荐 (a′) ACK 精确基线自建+fragment+原厂模块，纯 (a) 原厂二进制只适合最小探针、缺 `DEVTMPFS`/`FHANDLE` 且含不可审计 KSU 补丁；索引顶部已按 (a′) 表述 | 以内核专门报告为准；NixOS 设计稿 §4.1 的候选清单已过时 | 索引维持 (a′) 表述；建议汇报稿路线图 B/C 阶段注明内核为自建 ACK 而非原厂二进制 |
| C-09 | DT 发布路径由「二选一未定」收敛为单方案，早期文件仍呈未定 | `UEFI_FEASIBILITY_PHASE1.md` §8#5：启用 DtPlatformDxe 发布运行时 FDT，或 loader 以 DTB 方式传递；`KERNEL_REUSE_FEASIBILITY.md` §5、`NIXOS_MINIMAL_DESIGN.md` §4.1：DT 交接方式未知 | `DT_ACPI_PUBLICATION_DESIGN.md` §0：DT 单发布禁 ACPI/双发布，运行时 FDT 唯一生产来源、静态 DTB 禁作运行时 DT，FDF 只启用 DtPlatformDxe+自备 loader，`/chosen` 净化（默认删 initrd 范围），fail-closed | 以 DT 设计稿为准（设计决定，非已验证实现）；早期「未定」已被设计收敛，但实现与探针证据仍为零 | 索引/汇报稿现表述已跟上；建议凡提「DT/ACPI 未解」处区分「设计已定、实现未做、探针未证」三层 |
| C-10 | DSC 库映射现状被后续报告修正 | `UEFI_FEASIBILITY_PHASE1.md` §8#4 与 `PATCH_PORTING_PLAN.md` 0009 行：onyx DSC 需新增 DtPlatform/FdtLib 映射、移植 0009 集成 | `DT_ACPI_PUBLICATION_DESIGN.md` §1.1：onyx.dsc 本体无映射，但继承链 `SiliciumPkg.dsc.inc` 已映射 `FdtLib` 与默认 `DtPlatformDtbLoaderLib`，DtPlatformDxe 等组件会被构建但不在 FV 故不 dispatch；需覆盖的是 loader 实现，FdtLib 无需重复 | 以 DT 设计稿的文本实查为准；「构建了≠发布了」为关键区分 | 补丁批次 2/4 执行清单按 DT 设计稿 §2.2 落位，避免重复添加 FdtLib 映射 |
| C-11 | 构建状态：自主推进 vs 执行拦截，及三份克隆并存 | 索引顶部：下一步自主补齐子模块、尝试自建 FD、过静态验收；`BUILD_READINESS.md` §8：源码就绪到可开始补依赖 | `BUILD_ATTEMPT_LOG.md` §3 与索引/汇报稿追加段：克隆后系统执行风险拦截，未绕过，无 FD/验收 JSON；用户批准转述后重试仍被拦截，需 plain words 直接确认。克隆目录有三份：`research/Mu-Silicium`（就绪核查）、`research/Mu-Silicium-build`（构建尝试）、`research/Mu-Silicium-check`（审计文本核对），HEAD 同为 `96d84def…` | 以拦截状态为准：构建未放行前「自主推进」只适用于只读研究；三份克隆同 HEAD 不矛盾，但索引/汇报稿只提一份，易误以为单克隆 | 索引顶部「自主推进中」改与拦截状态一致；注明三份克隆的用途分工与哪份是未来构建树 |
| C-12 | 备份位置与份数：同卷快照被表述为阶段备份，异地门禁未满足 | 索引各追加段：产出备份至 `backups/2026-12-24-0217/`、`-0220/`、`-0223/`、`-0226/`（SHA256 校验，同卷非异地）；汇报稿：每阶段备份至 `backups/` 时间戳目录，建议日后复制到用户存储 | `RISK_REGISTER_UPDATE.md` R-038：backups 两份快照（写作时点）；`RECOVERY_BACKUP_CHECKLIST.md` §2.7/§3.5：研究成果须异地一份，同卷不防整卷丢失，且列为探针 ★。审计时 `backups/` 实际有 6 个目录（另有 `-0206/`、`-0207/` 未见于索引/汇报稿），各含 `SHA256SUMS.txt`；`-0226/` 无 `artifacts/` 子目录（前几份有） | 以恢复清单的门禁标准为准：现有备份是同卷快照，不满足异地要求；份数以实际目录为准，风险登记的「两份」已过时 | 索引备份行统一注明「同卷快照、非异地、异地副本待落实」；补记 `-0206/`/`-0207/` 的定位或说明其为早期快照；`-0226/` 缺 `artifacts/` 是否有意应在索引注明 |
| C-13 | 风险登记覆盖范围停留在前四份报告，后续新风险未入册 | `RISK_REGISTER_UPDATE.md`：41 条（旧 30+新增 11），依据为四份报告+构建审计+索引；最高残余为 R-034/R-035 | 其后报告新增：登录死锁（`FLAKE_STATIC_CHECK.md` P1-1）、hl7603 误操作（`AUDIO_CHARGING_DEEPDIVE.md` §2.2）、DT `/chosen` 净化错误与厂商自发 ACPI（`DT_ACPI_PUBLICATION_DESIGN.md` §6）、固件 T1 来源与 ARB（`FIRMWARE_SAMPLE_SOURCES.md`）、UDC/ADSP 链（`USB_GADGET_CONFIG_AUDIT.md` §5）、备份异地缺失（恢复清单） | 41 条的计数本身正确（见 §4），但作为「当前风险全集」已不完整；索引/汇报稿引用 41 条时未标注覆盖时点 | 索引风险行加「截至前四份报告，后续深挖风险待入册」；下一轮风险更新把上述六项入册或映射到既有 R 编号 |
| C-14 | 汇报稿「最高残余」与风险登记的残余分级口径不一致 | `TOMORROW_BRIEFING.md` 风险行：最高残余为 KMI CRC、ramdisk/FDT/DT 交接、槽位重试未知 | `RISK_REGISTER_UPDATE.md` §2/§6：残余仍为高的只有 R-034 与 R-035；槽位重试 R-033 为高等级（P3×I5）但残余中 | 以风险登记为准；汇报稿把「等级高」与「残余高」混列 | 汇报稿改「残余高：R-034/R-035；另 R-033 影响不可逆」 |
| C-15 | 固件包「已知可用」vs T1 线索未核官方 | `NIXOS_MINIMAL_DESIGN.md` §6：已知可用完整包 OS4.0.4.0.XOLCNXM 约 11.0 GB、OS3.0.305/306 约 10.8 GB | `FIRMWARE_SAMPLE_SOURCES.md` §0/§2：同版本 303 包只有第三方索引 T1 线索，未在小米官方页面核到 onyx 国行条目；305/306/OS4 为较新版、KMI 样本必须用 303；`RECOVERY_BACKUP_CHECKLIST.md` §0：恢复骨干尚未成立。GB 数差约 1.074 倍为 GB↔GiB 换算，固件报告已解释 | 以固件/恢复两份为准：包存在性为 T1 线索，恢复骨干未成立；NixOS 设计稿「已知可用」证据等级过高，GB/GiB 标注亦不统一 | 索引/汇报稿现表述已带 T1 限定，保持；建议统一大小单位标注（索引 GB 与 GiB 换算并列） |
| C-16 | 主线内核 HEAD 两套快照并存 | `DRIVER_FEASIBILITY_PHASE2.md`、`KERNEL_REUSE_FEASIBILITY.md`、`AUDIO_CHARGING_DEEPDIVE.md`：主线 HEAD `204d9a62…`（2026-12-22） | `PANEL_TOUCH_DEEPDIVE.md` §1.2/§2.2：主线 HEAD `c4a6ad67…`（同为 2026-12-24 核对） | 两套均为文本核对快照，核心结论（无 SM8735/tuna、无 825 catalog、无 NT38771）一致；引用时须带各自 HEAD，不得混引行级结论 | 索引不涉及主线 HEAD 时无须改；后续报告统一注明快照日期与 HEAD |
| C-17 | initramfs 形态倾向演进，早期倾向已被替代 | `NIXOS_MINIMAL_DESIGN.md` §3.1：倾向 mobile-nixos stage-1 为骨架、菜单降级可选 | `INITRAMFS_USB_DESIGN.md` §1.1：探针期极简 busybox init、定版期 NixOS systemd-initrd，mobile-nixos 只借救援网络思想；stage-1 第一职责为先建 USB 通道、gadget 先于 rootfs | 以 initramfs 专门设计为准 | 索引/汇报稿提 initramfs 时按新倾向表述，避免读者按旧倾向理解 stage-1 选型 |
| C-18 | DT 子步计数 4a–4d vs 4a–4e | 索引追加段与汇报稿追加段：DT 设计映射批次 4a–4d | `DT_ACPI_PUBLICATION_DESIGN.md` §5：批次 4 内分 4a–4e，4e 为回归与定版（验收脚本判据固化、失败模式演练、冷启复现） | 以 DT 设计稿为准；4e 被摘要漏记 | 索引/汇报稿改 4a–4e，或注明 4e 为定版步 |

## 3. 过时说法清单

以下为已被后续报告修正、但早期文件或摘要中仍可读到的说法。按「不覆盖历史报告」原则，处置方式是在索引/汇报稿中标注以何为准，而非改旧文件。

| 编号 | 过时说法 | 出处 | 修正出处与新说法 |
|---|---|---|---|
| O-01 | USB gadget 网络 `CDCETHER/NCM/EEM=m`，可据此认为 gadget 可用；优先 ECM+RNDIS、NCM 待模块齐备 | `DRIVER_FEASIBILITY_PHASE2.md` §2.10、`PANEL_TOUCH_DEEPDIVE.md` §3.1、`NIXOS_MINIMAL_DESIGN.md` §3.3 | `USB_GADGET_CONFIG_AUDIT.md` §0：三项 `=m` 是主机侧驱动，与 gadget 侧无关（命名空间陷阱实锤）；ACK 基线 `CONFIG_USB_CONFIGFS_NCM/ACM=y` 内建，`F_NCM/F_ACM` 由 select 拉起，fragment 无需追加；RNDIS 不在基线内。onyx 实机 function 级仍未知，UDC/角色/ADSP 链须探针 |
| O-02 | hl7603 为充电相关 IC（与 sc8581 并列于充电拓扑） | `DRIVER_FEASIBILITY_PHASE2.md` §1 表/§2.9、`NIXOS_MINIMAL_DESIGN.md` §7 | `AUDIO_CHARGING_DEEPDIVE.md` §2.2：hl7603 实为 2.5 MHz 同步升压转换器（I2C 调压，应用含音频 PA 与 USB OTG 供电），非充电 IC；onyx 上实际负载未知，确认前禁止改写输出电压/使能 |
| O-03 | fragment 项数表述为「8 项布局中性只加法」 | 索引追加段、汇报稿追加段 | `ACK_FRAGMENT.md` §2：8 项 = 5 项新增（`DEVTMPFS=y`、`FHANDLE=y`、`AUTOFS_FS=m`、`CRYPTO_USER_API_HASH/SKCIPHER=m`）+ 3 项原厂已 `=y` 的 pin（相对原厂 no-op）；「布局中性」只是同 SoC 第三方先例支持的假设，onyx 上未经 CRC 比对证实，整体 UNVERIFIED。`USB_GADGET_CONFIG_AUDIT.md` §3.1 的「5 新增+3 pin」表述为准确口径 |
| O-04 | SSH 仅密钥登录+root 锁定+单用户 sudo 的形态已落实 | `NIXOS_MINIMAL_DESIGN.md` §3.2 的设计形态 | `FLAKE_STATIC_CHECK.md` P1-1：草案实际为 `authorizedKeys.keys = [ ]`+禁密码+root 锁定+用户无密码+`wheelNeedsPassword=true`，零登录路径（登录死锁）；`INITRAMFS_USB_DESIGN.md` §3 给出注入路径与构建期 fail-closed 断言设计，但草案本身尚未按此修改 |
| O-05 | DT/ACPI 发布未定、取消注释即可启用、静态 DTB 可作候选 | `UEFI_FEASIBILITY_PHASE1.md` §2.2/§8#5 的未定表述（该报告本身已指出注释指向不存在的 FdtBlob 文件） | `DT_ACPI_PUBLICATION_DESIGN.md` §0/§2.1：取消注释只会找不存在的静态文件且默认 loader 读 FV 静态 DTB；定版为 DT 单发布、运行时 FDT 唯一来源、静态 DTB 禁作运行时 DT、自备 loader 复制+净化+fail-closed |
| O-06 | 固件样本可用较新版包（305/306/OS4）或 Global 包替代 | `NIXOS_MINIMAL_DESIGN.md` §6 的包清单（恢复语境）、`UEFI_FEASIBILITY_PHASE1.md` §6 中 Device-Binaries 来源 `OS3.0.7.0.WOLMIXM` 的记录 | `FIRMWARE_SAMPLE_SOURCES.md` §0/§1：KMI 样本必须用同版本国行 `OS3.0.303.0.WOLCNXM`，305/306 模块 CRC 世代可能漂移，CN 与 Global 绝不混用；且 303 包目前仅 T1 线索、未核官方页、未下载 |
| O-07 | 构建可自主推进：拉子模块、装 pip、跑构建脚本 | 索引顶部「自主推进中/下一步主机侧」、`BUILD_READINESS.md` §6 的待执行路径 | `BUILD_ATTEMPT_LOG.md` §3 及索引/汇报稿追加段：系统执行风险拦截，未绕过；用户批准转述后重试仍被拦截，需主对话 plain words 直接确认。当前状态为无 FD、无验收 JSON |
| O-08 | 构建环境缺口清单的若干项（uuid-dev 缺失、llvm-objcopy 缺失、系统 mkbootimg 必需、限并行 `-n 2`/`-j2`） | `BUILD_ENV_AUDIT.md` §1/§2/§4；`BUILD_ATTEMPT_LOG.md` §1 重复「uuidgen/uuid-dev 缺失」、§2/§5 写限并行 -j2 或等价 | `BUILD_READINESS.md` §3.3/§4：`uuid-dev` 实际已装（仅 `uuidgen` 命令缺失）、`llvm-objcopy-23` 本体存在只缺无版本名、打包用仓库内 `mkbootimg.py` 故系统 mkbootimg 非必需、构建入口无并行度参数；另新增缺口 gettext/python3-git |
| O-09 | 备份已完成/两份快照（暗示保全问题已解决） | `RISK_REGISTER_UPDATE.md` R-014/R-015/R-038 的「backups 两份」；汇报稿正文「每阶段产出备份」 | `RECOVERY_BACKUP_CHECKLIST.md` §2.7/§3.5 与索引各追加段自注：快照与原件同卷、非异地备份；审计时实际 6 个快照目录。异地副本仍待落实，且为探针 ★ 门禁项 |
| O-10 | 行数/计数类声明的时效：索引报告清单行数、汇报稿「一页纸」、风险 41 条 | 索引报告清单（360/281/210/173 行，经复算与文件一致）；汇报稿标题「一页纸」但追加后 81 行；风险 41 条为前四份报告时点 | 行数声明本身准确（见 §4），但汇报稿已非一页纸、风险覆盖已滞后（C-13）；后续引用应带时点 |
| O-11 | 充电难度「厂商路线中」可覆盖快充 | `DRIVER_FEASIBILITY_PHASE2.md` §1 表/§2.9：充电厂商路线中、主线高（快充） | `AUDIO_CHARGING_DEEPDIVE.md` §0/§2.6：只读遥测+低电守护为中，快充为高–极高且首发禁止协商/电荷泵使能/JEITA 改写；首发只做只读+5V 外部限流+温度告警+低电守护 |
| O-12 | 音频为桌面必需项的笼统表述 | `NIXOS_MINIMAL_DESIGN.md` §7 音频行、`DESKTOP_PREREQUISITES.md` G4 | `AUDIO_CHARGING_DEEPDIVE.md` §0/§3：音频非首发阻塞，无声 L0 可接受，蓝牙音频替代优先于厂商 AudioReach 扬声器；两组功放（AW882xx/SIA91xx）分工与 PID 未知，ACDB 禁跨机型 |

## 4. 数字核对表

| 项目 | 数值与出处 | 复算/对照 | 判定 |
|---|---|---|---|
| 风险条数与分级 | 41 条、高 24/中 13/低 4（索引、汇报稿、`RISK_REGISTER_UPDATE.md` §2） | 旧 30（高 15/中 12/低 3）→重估旧 30（高 15/中 11/低 4）+新增 11（高 9/中 2/低 0）=41（高 24/中 13/低 4）；降级 6+升级 5+不变 19=30 | 一致；覆盖时点问题见 C-13 |
| 补丁片数与分类 | UniXNU 27 片：必需 4、测试参考 2、需重设计 6、不移植 2、诊断 13（汇报稿、`PATCH_PORTING_PLAN.md` §1） | 4+2+6+2+13=27；编号 0001+0007–0032 共 1+26=27，0002/0003 已撤回 | 一致；「必需 4」含 0001/0009 的部分移植，摘要未标注 |
| fragment 项数 | 8 项（索引、汇报稿）；5 新增+3 pin（`ACK_FRAGMENT.md` §2、`USB_GADGET_CONFIG_AUDIT.md` §3.1） | 新增：DEVTMPFS、FHANDLE、AUTOFS_FS、CRYPTO_USER_API_HASH、CRYPTO_USER_API_SKCIPHER 共 5；pin：TMPFS、TMPFS_XATTR、TMPFS_POSIX_ACL 共 3 | 总数一致，口径须用 5+3（O-03） |
| 自测分数 | accept 合成 4 例（好镜像 ACCEPT、缺陷/gzip/缺文件 REJECT）；kmi 10/10；fragment 15/15（索引、汇报稿） | kmi 10 例明细见 `KMI_OFFLINE_CHECK_PLAN.md` 附录 A；三者均为合成数据自测，产物文件 `artifacts/build-logs/{accept,kmi,fragment}-selftest.txt` 存在（审计核对存在性，未运行） | 一致；不得表述为真机/真实样本验证 |
| flake 问题计数 | P0 确认 0（条件性风险 2）/P1 6/P2 8（`FLAKE_STATIC_CHECK.md` §0、索引、汇报稿） | P1-1 至 P1-6、P2-1 至 P2-8 与计数吻合；TODO 17 处为该报告文本计数 | 一致 |
| 模块计数 | 已加载 605；vendor_dlkm 394 个 `.ko`；system_dlkm 96 个；140 个已加载未匹配可见清单（`KERNEL_REUSE_FEASIBILITY.md` §1 等多处） | 394+96=490 个可见文件；605−140=465 个已加载且已匹配；490−465=25 个可见文件未在已加载匹配集内。三组数字是不同集合（文件数/加载数/未匹配数），不可相加为 630 | 数字本身一致，但多处表述易误读为 394+96+140；样本完整性门禁应表述为覆盖三个来源而非三数相加 |
| 主机内存 | 总量 7.8 GiB；available：审计约 334 MiB（`BUILD_ENV_AUDIT.md`）、就绪核查约 416 MiB/约 0.4 GiB（`BUILD_READINESS.md`）、构建尝试约 221 MiB（`BUILD_ATTEMPT_LOG.md`）；汇报稿约 0.4 GiB 与 0.2–0.4 GiB 两处 | 三个时点快照，量级一致（并行任务占用下余量紧张）；风险 R-037 只引 334 MiB 一处 | 不冲突，属时效快照；引用时应带时点，勿作当前值 |
| 子模块数量与体积 | 6 个子模块（多处一致）；完整源码约 5 GB（上游自述，`BUILD_ENV_AUDIT.md`/`BUILD_READINESS.md`）；子模块合计约 4.7 GB（`BUILD_READINESS.md` 推算、汇报稿作下载量） | 4.7 GB = 5 GB − 主仓库浅克隆实测 295 MiB 的推算，非实测；各子模块单独体积未实测，`BUILD_ATTEMPT_LOG.md` 明示无数据不得推测 | 数量一致；4.7 GB 为理论推算，汇报稿表述为下载量时证据等级偏高 |
| 主仓库浅克隆 | 295 MiB、2402 个文件、约 6.5 分钟（`BUILD_READINESS.md`）；约 295M、约 304 s（`BUILD_ATTEMPT_LOG.md`） | 两份为不同克隆目录（见 C-11），体积一致、耗时不同属正常波动 | 一致 |
| FD 与 shim | FD 3 MiB（`0x300000`，基址 `0xA7100000`）；shim 112 B→`image_size 0x300070` 与 256 B→`0x300100` 两记录；验收脚本默认 `--shim-size 112`（`UEFI_FEASIBILITY_PHASE1.md` §4、`PATCH_PORTING_PLAN.md` §3） | 0x300000+112=0x300070；0x300000+256=0x300100 | 一致；验收须传实际 shim 尺寸，默认值与 0007 后形态不符已在补丁计划标注 |
| 静态 DTB 与运行时 FDT | 静态 `onyx.dtb` 483,524 B（`UEFI_FEASIBILITY_PHASE1.md` §2.2、`DT_ACPI_PUBLICATION_DESIGN.md` §1.4）；`BUILD_READINESS.md` 记 473 KiB；运行时 FDT 846,401 B（多处）；UniXNU 镜像 DTB 约 847 KB（第一阶段报告 §4） | 483,524 B = 472.2 KiB，与 473 KiB 差约 0.8 KiB（取整口径）；846,401 B ≈ 847 KB（十进制），与 UniXNU 记录量级吻合但是否为同一棵树未明示 | 基本一致；473 KiB 宜改 472 KiB 或注约数；847 KB 与静态 DTB 不是同一文件，引用时勿混 |
| initrd 范围大小 | `/chosen` 记录 `0xb5921000–0xb7ffeb18`（`UEFI_FEASIBILITY_PHASE1.md` §4、`DT_ACPI_PUBLICATION_DESIGN.md` §1.4），DT 设计 §3.2 记约 39 MiB；`KERNEL_REUSE_FEASIBILITY.md` §1 记约 29.12 MiB | 0xb7ffeb18−0xb5921000 = 40,753,944 B ≈ 38.9 MiB，与 DT 设计的约 39 MiB 吻合；与内核报告的 29.12 MiB 不吻合（差约 9.7 MiB），且 end 另有 `0xb7ffeb04` 一记录 | **不一致**：以地址范围复算的约 38.9 MiB 为准，29.12 MiB 出处待复核（可能为另一捕获或压缩后大小，文件内未说明） |
| `super` 余量与尺寸 | A 槽已用 7612.91/7680 MiB、余约 67 MiB（`NIXOS_MINIMAL_DESIGN.md` §0/§5）；lpdump 8,053,063,680 B；`sda33` 11,534,336 KiB；设备树 11.0/8.5 GiB | 7680−7612.91=67.09 MiB；8,053,063,680 B 恰为 7680 MiB；11,534,336 KiB = 11 GiB。三套物理尺寸矛盾为已登记未知（R-004） | 余量复算一致；物理尺寸矛盾未解，不得据此算布局 |
| boot 分区与镜像约束 | boot 98,304 KiB（恢复清单 §2.2）；kernel+initrd ≤96 MiB（`NIXOS_MINIMAL_DESIGN.md` §3.1、`INITRAMFS_USB_DESIGN.md` §1.4） | 98,304 KiB = 96 MiB | 一致 |
| 固件包大小 | 303 Recovery 9.0 GB / Fastboot 11.6 GB（索引、汇报稿、`FIRMWARE_SAMPLE_SOURCES.md` §2.2，T1 索引标注）；交接量级 8.4/10.8 GiB | 9.0 GB≈8.4 GiB、11.6 GB≈10.8 GiB，换算吻合 | 一致；单位标注须统一（C-15） |
| 报告行数声明 | 索引：360/281/210/173 行；汇报稿：`INITRAMFS_USB_DESIGN.md` 358 行；风险登记依据行数同索引 | 与审计时 `wc -l` 逐一吻合（见 §1.1 范围行数） | 一致 |
| 面板几何 | 1280×2772、520 dpi（交接包口径）；公开规格 6.83″ 推得约 447 ppi；帧缓冲 1280×2772×32（DSC） | `PANEL_TOUCH_DEEPDIVE.md` §1.1 已标注口径冲突、刷新率/VRR/HDR 未确认 | 冲突已登记为未知，桌面缩放定版须待实测 mm 尺寸 |
| THP 几何 | yupei 60×40 int16 矩阵；onyx 第三方线索 18×39 列主序（`PANEL_TOUCH_DEEPDIVE.md` §2.2） | 两者为不同机型参数，文件已明示不可照抄、须 onyx 复核 | 一致（差异即结论） |
| Binaries 引用计数 | onyxPkg 三个 `.inc` 共 187 处引用 `Binaries/onyx/...`（APRIORI 54/DXE 58/RAW 75，`BUILD_READINESS.md` §2） | 54+58+75=187 | 一致 |

## 5. 链接核对结果

### 5.1 Markdown 相对链接：80 处全部有效

提取范围：`RESEARCH_INDEX.md`、`docs/TOMORROW_BRIEFING.md`、全部 `docs/**/*.md`、`nixos/README.md` 中的 Markdown 链接，剔除外部 URL 后共 80 处相对链接，逐个按所在文件目录解析，目标全部存在，无失效链接。其中：

- `RESEARCH_INDEX.md` 32 处，全部有效（覆盖全部 21 份 docs 报告、3 个脚本、`kernel/onyx-systemd.fragment`、`nixos/README.md`）；
- `docs/TOMORROW_BRIEFING.md` 9 处，全部有效；
- 其余 docs 文件合计 39 处，全部有效；`nixos/README.md` 无 Markdown 链接（以代码样式引用设计稿路径）。

外部 URL（GitHub、lore、AOSP 等）不在本次核对范围，未验证在线可达性。

### 5.2 代码样式路径引用：汇报稿混用两种相对基准

索引的代码样式路径（`artifacts/build-logs/...`、`backups/...` 共 6 处）均为项目根相对，目标全部存在。汇报稿的代码样式路径则混用两种基准，同一文件内不一致：

- 项目根相对（相对汇报稿所在 `docs/` 解析则不存在，相对项目根存在）11 处：`artifacts/build-logs/kmi-selftest.txt`、`artifacts/build-logs/accept-selftest.txt`、`backups/`、`artifacts/build-logs/02-retry-blocked-2026-12-24.log`、`kernel/onyx-systemd.fragment`、`docs/kernel/ACK_FRAGMENT.md`、`scripts/check-fragment.py`、`artifacts/build-logs/fragment-selftest.txt`、`docs/nixos/INITRAMFS_USB_DESIGN.md`、`backups/2026-12-24-0223/`、`backups/2026-12-24-0226/`；
- `docs/` 相对（相对汇报稿所在目录存在，相对项目根不存在）6 处：`nixos/USB_GADGET_CONFIG_AUDIT.md`、`boot-chain/DT_ACPI_PUBLICATION_DESIGN.md`、`kernel/FIRMWARE_SAMPLE_SOURCES.md`、`hardware/AUDIO_CHARGING_DEEPDIVE.md`、`risk/RECOVERY_BACKUP_CHECKLIST.md`、`nixos/DESKTOP_PREREQUISITES.md`。

两组目标文件本身都存在，不是失效引用，但读者或工具按单一基准解析会误判一半为不存在；且追加段落全部用代码样式而非可点击链接。另索引脚本自测行中 `kmi-selftest.txt` 未带目录，靠上下文推断为 `artifacts/build-logs/` 下。

建议：汇报稿路径统一为项目根相对或 `docs/` 相对其一，并尽量改 Markdown 链接；索引 `kmi-selftest.txt` 补全目录。

### 5.3 文件引用存在性抽查

索引与汇报稿引用的产物均存在：`scripts/accept-onyx-image.py`、`scripts/kmi-check.py`、`scripts/check-fragment.py`、`kernel/onyx-systemd.fragment`、`artifacts/build-logs/` 下 5 个日志/自测文件、`backups/` 下 6 个快照目录（各含 `SHA256SUMS.txt`）。未发现引用不存在文件的情况；备份内容与哈希未在本审计复算。

## 6. 证据等级问题

以下为把第三方/源码依据/设计决定表述得强于证据的实例。多数专门报告内部标注严谨，漂移主要发生在索引与汇报稿的摘要压缩中。

| 编号 | 表述 | 出处 | 实际证据等级 | 建议表述 |
|---|---|---|---|---|
| E-01 | 「gki_defconfig 文本实证 CONFIGFS_NCM/ACM=y，F_NCM/F_ACM 由 select 链内建」 | 索引 USB 行 | `CONFIGFS_*=y` 为 defconfig 文本（源码依据）；`F_*` 内建为 select 语义推导，须 olddefconfig 复核；onyx 实机 function 级未知（`USB_GADGET_CONFIG_AUDIT.md` §0/§2.1 自述封顶源码依据） | 「基线 defconfig 含 CONFIGFS_NCM/ACM=y，F_* 预期由 select 拉起（待 olddefconfig 复核）；onyx 实机未采」 |
| E-02 | 「6 子模块全必需（约 4.7GB 未拉）」 | 汇报稿构建就绪行 | 必需性分三档：编译必需、构建系统强制、条件必需（openssl 仅 SecureBoot 时编译）；4.7 GB 为推算（§4） | 「6 子模块为上游入口强制清单（其中 openssl 条件编译），合计约 4.7 GB（推算，未实测）」 |
| E-03 | 「样本锁定同版本国行 OS3.0.303.0.WOLCNXM」 | 索引、汇报稿固件行 | 文件名/大小仅第三方索引 T1，未核官方页，未下载，包内与本机是否等同未知（U1） | 「候选样本锁定为同版本国行包（T1 线索，未核官方、未下载）」；两处现已带 T1 限定，「锁定」一词仍偏强 |
| E-04 | 「DT 单发布、运行时 FDT 唯一来源、fail-closed」以结论语气陈述 | 索引、汇报稿 DT 行 | 设计决定（UNVERIFIED 设计稿），实现未做，RamManager 是否尊重保留未知，须探针 dump 证伪 | 加「设计定版、未实现未探针」限定 |
| E-05 | 「先 GNOME/Mutter（yupei 同 SoC 实证）」 | 索引、汇报稿桌面行 | yupei 为同 SoC 平板第三方实证，面板为双 DSI、与 onyx 单面板不同；onyx 上 Mutter 零实测 | 现表述已注同 SoC，可再加「onyx 未实测」 |
| E-06 | 「厂商路线驱动现成」类摘要（面板/触摸/音频） | 索引面板行、汇报稿面板行 | 驱动件存在为枚举/源码依据，onyx Linux 上 probe/modeset/解码零实测；两处摘要已带「零实测/THP 须自写」限定 | 保持现限定，勿在转述时丢弃 |
| E-07 | 合成自测 ACCEPT/10/10/15/15 与真机结论并列于成果表 | 索引顶部与追加段、汇报稿 | 合成数据自测，非真机/真实样本验证；各专门文件均有明示 | 成果表内保留「合成」二字（现已保留），转述时不得省略 |
| E-08 | 「已知可用完整包」 | `NIXOS_MINIMAL_DESIGN.md` §6 | T1 线索+交接转述，未核官方（C-15） | 后续修订该文件时降为线索表述；索引不引用此说法 |
| E-09 | HakiOS-onyx 的显示/触摸参数（120 Hz、THP 18×39、SPI 上限） | `PANEL_TOUCH_DEEPDIVE.md` §1.2/§2.2 引为参数线索 | 第三方 XNU 内核记录，本项目未复现，非 Linux 证据；该文件已逐项加限定 | 保持线索定位，解码器定值前须 Linux 侧复核 |
| E-10 | 「已验证（本项目）」用于交接包枚举（模块/FDT/属性） | 多份报告的证据分级定义 | 枚举≠功能验证；各报告定义处均已明示，摘要转述时易丢失 | 索引/汇报稿转述枚举类结论时保留「枚举」限定 |

另：`FLAKE_STATIC_CHECK.md` 新增 `记忆未验证` 一档（选项名凭记忆对照），与全项目五档分级不一致但该文件已自述定义，属可接受的局部扩展；后续引用其选项结论时须带此限定。

## 7. 给索引/汇报稿的具体修正建议（逐条可执行）

以下只建议改 `RESEARCH_INDEX.md` 与 `docs/TOMORROW_BRIEFING.md` 的摘要层，不改历史报告正文；每条可独立执行。

1. **唯一决策改决策队列**（C-01）：索引顶部「唯一需要用户醒来决策」与汇报稿「醒来只需决策 1 件事」改为同一队列：①构建放行 plain words 直接确认（当前最靠前）；②固件包选择与备份采集授权（`FIRMWARE_SAMPLE_SOURCES.md` §7 Q1–Q6、恢复清单 ★）；③A 阶段 RAM-only 探针单独授权；④存储布局定版。删除两处「唯一」。
2. **索引顶部状态同步追加段**（C-11）：「自主推进中」改为与拦截状态一致——只读研究可自主，拉子模块/装 pip/跑构建脚本待放行；注明三份克隆目录分工与未来构建树。
3. **命名对照表入索引**（C-02）：新增一节列明 UEFI A–F、汇报路线图 A0–D、桌面 G1–G6、驱动 L0–L2、日志 L0–L4、补丁批次 0–5/4a–4e 的所指与前缀约定；汇报稿路线图阶段加前缀或映射注。
4. **探针门禁摘要补全**（C-03）：索引决策顺序与汇报稿探针段补入恢复清单 ★ 门禁要点与「任一缺失默认 NO-GO」，并注明研究成果异地快照尚未落实、登录死锁修复尚在设计层。
5. **fragment 口径改 5+3**（O-03）：索引与汇报稿「8 项布局中性只加法」改「5 项新增+3 项 pin，布局中性为假设、UNVERIFIED、真实 merge/KMI 未跑」。
6. **USB 表述降级**（E-01）：索引 USB 行改「基线 defconfig 含 CONFIGFS_NCM/ACM=y，F_* 预期 select 拉起待 olddefconfig 复核；onyx 实机 function 级未采，UDC/角色链须探针」。
7. **子模块表述修正**（E-02）：汇报稿「6 子模块全必需（约 4.7GB 未拉）」改「6 子模块为上游入口强制清单，合计约 4.7 GB 为推算未实测」。
8. **DT 批次与状态**（C-09/C-18）：索引与汇报稿「批次 4a–4d」改「4a–4e」；DT 行加「设计定版、未实现、须探针 dump」。
9. **风险引用带时点**（C-13/C-14）：索引风险行改「41 条（截至前四份报告，后续深挖风险待入册），残余高为 R-034/R-035」；汇报稿「最高残余」按 C-14 修正。
10. **备份表述统一**（C-12/O-09）：索引各备份行统一「同卷快照、非异地」；补记 `-0206/`、`-0207/` 定位与 `-0226/` 无 `artifacts/` 的说明；汇报稿保留异地复制建议并标注为探针 ★ 未满足项。
11. **路径基准统一**（§5.2）：汇报稿代码样式路径统一为项目根相对（或全部改 Markdown 链接）；索引 `kmi-selftest.txt` 补全为 `artifacts/build-logs/kmi-selftest.txt`。
12. **initrd 大小口径**（§4）：索引/汇报稿现未引用 initrd 大小，无须改；但后续引用时用约 38.9 MiB（地址范围复算），不用 29.12 MiB，待内核报告复核该数出处。
13. **汇报稿标题与形态**（O-10）：「一页纸」在追加后已不成立，改标题为「明日汇报稿（正文+追加）」或把追加段移入索引式流水；保留正文时点标注。
14. **桌面与存储限定词**（C-04/C-05）：桌面行保留「先 GNOME 后 KDE」并加「onyx 未实测」；ESP 相关表述加「倾向、未定版」。

## 8. 未发现冲突的核心结论清单

以下结论在全部 23 个文件中一致，未发现互相矛盾的表述（证据等级以各专门报告标注为准）：

1. **R-001**：Bootloader 已解锁（用户确认）；KSU/SUSFS 可能伪装 `ro.boot.*`/AVB/Verified Boot 属性，不得以属性判锁，不得为验证而重锁或关闭保护；G1 部分解除，G2–G6 未解除。
2. **vendor 路线**：可行路线为 ACK 精确基线自建 GKI+布局中性 fragment（假设待 CRC 证）+原厂 vendor 模块+原厂 DTB/dtbo；主线缺整个 SM8735 平台层，不能作近期路线；相机/调制解调器排除首发。
3. **KMI 门禁**：vermagic 6.6.57/6.6.77 为伪矛盾，真门槛是符号 CRC 全量比对；样本不全或 mismatch 未定位前「驱动可用」结论不成立；严禁用改 CRC/vermagic/强制加载绕过。
4. **`super`/整槽禁区**：Linux rootfs 不得放 `super`、不得占一整槽；独立分区+ESP 为长期倾向但门禁最重、未定版；userdata 文件镜像被 FBE 阻断。
5. **generation 回滚边界**：只回滚 stage-2 用户空间（及随 generation 打包的模块/固件），不恢复 Android 分区、Bootloader、内核、DTB、stage-1、GPT；恢复骨干为官方国行 Fastboot ROM+fastboot+完整备份，第三方 recovery 仅辅助，EDL 仅最后手段。
6. **RAM-only 优先与授权边界**：探针须主机侧构建+静态验收+门禁齐备+用户单独授权；刷写、写关键分区、切槽、改 GPT、格式化、重锁、禁用 AVB/verity 逐项单独授权；失败即停、不重试、不改走刷写。
7. **打包约束**：`text_offset` 打包后清零、`image_size=shim+FD`、保留运行时 x0、压缩先 `none`（gzip 未在 onyx 验证）、header v4；上游默认产物不得直接上机；静态验收 ACCEPT 只证打包约束。
8. **DT 方向**：DT 单发布、禁 ACPI/双发布、静态 SoC 级 DTB 禁作运行时 DT、运行时 FDT 为唯一候选来源（设计层一致，见 C-09 的层级说明）。
9. **USB 先行降级**：显示/触摸非 L0 前提，USB gadget NCM+ACM+SSH 为主通道，ramoops 为事后证据，盲操作规避与默认项即安全项；登录死锁必须构建期 fail-closed（设计层一致，草案待改）。
10. **充电安全姿态**：首发只读遥测+低电守护+温度告警+5V 外部限流，快充/PD 协商/电荷泵使能后置且须单独安全评审；hl7603 定性以升压转换器为准（O-02）。
11. **证据纪律**：已验证（本项目）/已验证（第三方）/源码依据/理论兼容/未知五档；同 SoC≠外围兼容，UEFI 识别硬件≠Linux 驱动可用，合成自测≠真机验证，枚举≠功能验证。
12. **CN/Global 不混用**：国行 `25053RT47C`/`WOLCNXM` 与 Global POCO F7 `25053PC47G`/`WOLMIXM` 代号同为 onyx 不构成互换依据。

## 9. 审计边界与未核事项

- 本审计只核对项目内部文件间的一致性，不判断各报告对外部事实的引用是否正确；外部 URL 未验证在线可达性，第三方仓库内容未重新核对。
- 备份快照只核对目录与 `SHA256SUMS.txt` 存在性，未复算哈希，未核对快照内容完整性；自测产物只核对文件存在，未运行脚本复现分数。
- `nixos/` 草案的 `.nix` 文件不在通读范围（仅 `nixos/README.md`），其状态以 `FLAKE_STATIC_CHECK.md` 的静态核对为准；登录死锁在草案中的现存状态据该报告判定。
- 交接资料 `ONYX_LINUX_PACKAGE.md` 不在审计范围，其与各报告的引用关系以报告内转述为准。
