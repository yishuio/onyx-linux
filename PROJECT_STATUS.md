# ONYX-LINUX 项目状态（2026-12-24，Integration Agent）

设备：Redmi Turbo 4 Pro，型号 25053RT47C，代号 onyx，SM8735，Adreno 825，16GB，HyperOS 3/Android 16，内核 6.6.77 GKI。
长期目标：HyperOS + NixOS ARM64 双系统独立更新/恢复；短期厂商 ACK/GKI + vendor modules；中长期主线化；最终桌面。
边界：云端/主机侧非破坏性研发；未连接/操作真实手机，未 ADB/Fastboot，未刷写/写分区/GPT/切槽/重锁。真实设备工作等用户单独批准。

## 当前里程碑

| 阶段 | 状态 | 证据等级 |
|---|---|---|
| UEFI 可行性研究 | 完成，有条件 GO 主机侧、NO-GO 直接上机 | 源码依据+第三方 |
| FD 云端构建 | 完成，补丁镜像静态验收 14/14 PASS | 真实构建+静态检查 |
| 驱动/内核/NixOS 预研 | 完成设计与矩阵草案 | 源码依据/理论 |
| KMI 真实 CRC | 未完成，真实 vendor .ko 样本未落实 | 合成测试 10/10 |
| RAM-only 探针 | 未授权、未执行，门禁未齐 | — |
| 双系统存储定版 | 设计比较中，未定版 | 理论 |
| 主线支持 | 调查中 | 源码依据 |

## 最新构建（复核 2026-12-24）

- Mu-Silicium HEAD `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`
- `SILICIUM_UEFI.fd` 3,145,728 B，SHA256 `e71ae14f1cad74f9f86a3677490082d68c25222465f4ccdb47f9af076fda7944`（复算一致）
- `Mu-onyx-patched-UNVERIFIED.img` 3,645,440 B，SHA256 `7bed0fa4ae806c8f77ace1dbaf038e01fed497abcf3c8c663015aa6e5b91661e`，验收 ACCEPT_STATIC_ONLY 14/14
- 上游默认 `Mu-onyx.img` 1,622,016 B，SHA256 `946fe75ea05bb1069b1e12fa697219f55a082943e309ef8ddef50729ce260970`，验收 REJECT（预期缺陷）
- 产物 UNVERIFIED、禁止刷写；静态通过 ≠ 真机可执行/GOP/DT 交接成立。

## 关键结论（不变）

- R-001：Bootloader 已解锁（用户确认）；KSU/SUSFS 伪装 ro.boot.*，不得以属性判锁，不得重锁/关保护验证。
- 路线：ACK 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor modules；主线缺 SM8735 平台层。
- 存储不放 super、不占整槽；generation 回滚 ≠ 系统恢复；DT 单发布禁 ACPI 双发布。
- 恢复骨干未成立：官方国行包仅第三方 T1 线索，备份 ★ 门禁未满足（含异地快照）。

## 文档地图

索引 RESEARCH_INDEX.md；汇报 docs/TOMORROW_BRIEFING.md；路线 docs/ROADMAP.md；任务 TASK_BOARD.md；决策 DECISION_LOG.md；风险 RISK_REGISTER.md；证据 EVIDENCE_INDEX.md；构建 BUILD_MATRIX.md；驱动 DRIVER_MATRIX.md；主线 MAINLINE_MIGRATION_ROADMAP.md；恢复 RECOVERY_STATUS.md；变更 CHANGELOG.md；阶段报告 STAGE_REPORT_2026-12-24.md。

## 2026-12-24 下一批更新
- 批次4a 审计完成：DtPlatformDxe stock 启用否决，4b 改自备最小发布驱动（设计，未实现）。
- GKI stub config 核查完成（ACK 精确 commit 文本证据）：DT 只能经配置表进入，initramfs 不得选 XZ，chosen initrd 残留会优先于 LoadFile2。
- 0008 对齐完成：本地构建零体现，Arg0 管线为 fork 自带改动不在补丁系列，移植须自备。
- 静态回归复跑 51 pass/0 fail/2 skip，链接 138 条 0 断裂。未碰设备。

## 2026-12-24 实现准备批更新
- OnyxDtPublishDxe 骨架落码（edk2/，UNVERIFIED，未构建）：fail-closed、无变量/HII/ACPI，HOB GUID ff0fe7a7-…/48B 定版。
- SEC Arg0 管线设计+0004/0005 补丁草案（未apply）：x19首指令保存、串口后校验、三态标记；A1-A6寄存器审计为apply前门禁。
- HANDOFF_DESIGN §12 三处修正：initrd配置表/chosen优先级、cmdline整体覆盖、内建cmdline EXTEND。
- 未碰设备、未构建FD、未运行克隆代码。

## 2026-12-24 构建树核对批更新
- 纯文本核对完成：主仓 HEAD 96d84def…、6 子模块 HEAD、补丁0001改名/0002两行、pip 32 dist-info 全部与 BUILD_AUDIT 一致；0003 语义对但 hunk 头行号差1。
- A1–A6 审计：A1/A2/A3/A5/A6 PASS，A4 共享范围未知；x19 方案对 onyx 可落位，不改方案B。
- 骨架接入构建验收未执行：克隆树触发系统执行风险拦截（git/构建/复制入树均属处理可运行代码），且 gcc-aarch64/nasm/mono 实测缺失。须用户针对执行风险 plain-words 明确确认后继续；未绕拦截、未碰设备。静态回归 51/0/2，链接149条0断裂。

## 2026-12-24 骨架接入构建批更新
- 用户针对执行风险确认后实跑 git/pip：本地改动完整性关闭（仅0001-0003+MuPatches），0003真实diff修正，apt工具重装版本一致。
- OnyxDtPublishDxe 已移入 onyxPkg 并接入 DSC/FDF（patches/0006），RELEASE 构建 Success（51 images），FVMAIN 未溢出（free 2,424B）。
- 新 FD `54b14818…`/img `b919ad95…` 静态验收 14/14，存 artifacts/onyx-fd-skeleton-UNVERIFIED/，UNVERIFIED 禁止刷写；SEC HOB 未建，驱动预期 fail-closed。报告 docs/boot-chain/BUILD_SKELETON_2026-12-24.md。未碰设备。

## 2026-12-24 SEC生产端HOB批更新
- 0004 Arg0管线+0005守卫接线手工落位，守卫本体原创实现（所有权先于解引用、initrd必需、单区包含、512B取整），48B HOB/GUID与DXE消费者一致，真实diff patches/0007。
- RELEASE构建Success 51 images（日志13/14），FD c3c51e90…/img 64ae5dd9…静态验收14/14，五标记M1-M5在FD，存artifacts/onyx-fd-sec-hob-UNVERIFIED/，UNVERIFIED禁止刷写。生产/消费静态链闭合，运行时零验证。报告docs/boot-chain/BUILD_SEC_HOB_2026-12-24.md。未碰设备。

## 2026-12-24 SEC守卫测试/A4/探针清单批更新
- SEC守卫合成负例53/53 PASS（scripts/test-sec-guard-synthetic.py，接入静态回归）；合成逻辑非真机证据。
- A4共享审计PASS（构建树文本范围）：38个PlatformSecLib实现全不写x19，SecEntry模块外零引用，92机型共用同一SEC；树外ABL本体未知，探针观察。A1-A6门禁至此全关闭（文本级）。
- 探针清单复核NO-GO不变：主机项P-01..05备齐，备份★/异地/风险接受/探针授权未满足。未碰设备。

## 2026-12-24 并行批更新（第三方影响+备份手册）
- 用户表示以后可能刷第三方系统+第三方REC：影响分析落盘 docs/recovery/THIRD_PARTY_ROM_REC_IMPACT.md。结论：官方Fastboot包仍唯一恢复骨干、第三方REC仅辅助；第三方占A/B+super并清userdata，独立分区划区时机须在刷第三方前定版；刷后KMI按新基线重采。公开现状：OrangeFox/TWRP均非官方构建、解密成熟度不一，国行兼容未知；LineageOS无官方onyx构建（wiki onyx为OnePlus X）。
- 备份采集可执行手册落盘 docs/risk/BACKUP_COLLECTION_RUNBOOK.md（★逐项+勾选总表）。未碰设备、未碰 firmware/。

## 2026-12-24 固件样本批更新
- 国行 OS3.0.303.0.WOLCNXM Fastboot 包下载核验完成：双索引一致、最终小米官方域名、MD5前缀实证、SHA256 b3a4f529…，存 firmware/（不打包不分发）。下载≠刷写授权，未碰设备。
- .ko 全集提取：vendor_dlkm 394/system_dlkm 96 与本机计数吻合，vendor_boot 435，并集 630；清单 firmware/ko-manifest.tsv，溯源 firmware/PROVENANCE.md。KMI 真实 CRC 样本门关闭，候选 symvers 待构建。
- 恢复骨干文件级就绪（官方同版本包+anti_version=1记录）；实际恢复/刷写仍单独授权。

## 2026-12-24 KMI真实分析批更新
- KMI样本侧全关闭：925条真实.ko离线解析，导入6344唯一符号零冲突、模块互引CRC零mismatch、module_layout CRC三来源全同；原厂内核导出表8692条提取成功，vendor向内核索要的3905符号CRC全等，kmi-check正式比对PASS 6344/6344。报告 docs/kernel/KMI_REAL_ANALYSIS_2026-12-24.md。
- 候选基线修正为ACK android15-6.6-2025-03_r15（4a507830d890）；候选构建因执行风险拦截未执行，待用户针对ACK源码checkout/构建明确批准。protected符号面、CFI/运行时仍未关闭。未碰设备。

## 2026-12-24 并行T：当前口径更新段（依一致性审计 V2，覆盖顶部历史时点表述）

> 本段为追加的当前口径；上方标题、里程碑表、「最新构建」「关键结论」及各批流水为其落盘时点的历史记录，不改写。**引用当前状态以本段及此后最新追加段为准**，与顶部冲突时以本段为准。依据：[docs/CONSISTENCY_AUDIT_V2.md](docs/CONSISTENCY_AUDIT_V2.md)（V2-01..12）、[RESEARCH_INDEX.md](RESEARCH_INDEX.md) 补收段。未碰设备。

- **ACK 基线修正（V2-01，最重要）**：样本/候选基线为 `android15-6.6-2025-03_r15`，commit `4a507830d8909940399dbc711cc4d0bf54f4069b`；旧文档裸引的 `8d05d8f2…` 是设备 KSU 内核对应 deprecated 分支 HEAD，不是原厂基线。旧 defconfig/fragment/USB gadget/GKI stub 结论只能作同世代推断，关键项须在 r15 复核后才可升级（R-065）。
- **KMI（V2-02/04/12）**：样本侧已关闭——925 条真实 .ko 记录（vendor_dlkm 394 + system_dlkm 96 + vendor_boot 435；630 名并集、632 canonical，三组集合不可相加）全解析，vendor 向内核索要的 3905 符号对原厂导出 CRC 全等，kmi-check 6344/6344 PASS。**这只证明样本自洽，不证明自建候选内核兼容。** 候选构建已获用户 2026-12-24 11:07 CST 明确确认（`research/ack-kmi/` 内 checkout 并构建），进行中、结果未出、不得预称通过；关闭标准为 stock+fragment 两版 symvers 对 3905 必需集全等，**且** protected/unprotected 两张生成表条数与导出面交集入档（R-064 残余高，签名三选一待两表生成后定版、不得默认）。
- **固件/恢复骨干（V2-03）**：同版本国行 Fastboot 包 `OS3.0.303.0.WOLCNXM` 已双索引+官方域名六步核验并下载，实测 10,781,814,919 B（旧 11.6 GB 为索引单位误标），SHA256 `b3a4f529…`，存 `firmware/` 不打包不分发；恢复骨干**文件级就绪**。文件级就绪 ≠ 恢复已成立：逐分区 verify、ARB 设备侧、★备份、异地快照、恢复演练仍缺，实际恢复/刷写仍须单独授权。顶部「仅 T1 线索、未下载、骨干未成立」已过时。
- **UEFI 静态链**：三代 FD 已构建（最新 SEC HOB 版 FD `c3c51e90…`/img `64ae5dd9…`，静态验收 14/14），SEC 生产端与 OnyxDtPublishDxe 消费端静态链闭合、守卫合成 53/53、A1–A6 文本级关闭；**运行时零验证**，全部产物 UNVERIFIED、禁止刷写。顶部「最新构建」只记第一代，已被后续批流水与本段取代。
- **探针**：NO-GO 不变。主机项 P-01..05 备齐；P-06..22（同日真机确认、★备份+异地、风险接受、绑镜像哈希的单独探针授权）未满足。`Booting OKAY` 不等于 UEFI 已执行。
- **风险计数（V2-06）**：已新增 R-064/R-065/R-066，实际至少 66 条，不得再称 63 条全集；R-035 残余降中（门禁不变），R-064 为残余高，最高残余含 R-034/R-051/R-055/R-064/R-033。
- **super（V2-07）**：离线证据偏向 11.0 GiB（super raw 11.0 GiB、LP maximum 约 10.99 GiB、A 槽求和约 9.53 GiB，与 `sda33` 一致），旧 A 槽 7612.91/7680 MiB 与 lpdump 7.5 GiB 不可能同时成立；设备 GPT 未实测，R-004 不关闭，约 1.46 GiB 未分配量不得计入 Linux 空间，super 禁区不变（R-066）。
- **面板/触摸（V2-08）**：dtbo 离线实测双供 `o10u_42_02_0a`/`o10u_36_02_0b` 均为 video mode DSC、无 o10u cmd 变体，18×39 矩阵由 MP criteria 证实；旧「口径冲突/仅线索」过时。DDIC、本机双供身份（lcd_id strap GPIO27/46 待只读采集）、ABL 默认面板选择、THP 解码阈值仍未知；样本参数 ≠ 本机验证。
- **存储（V2-09）**：形态与推荐尺寸定版为独立 ESP 1 GiB + linux 64 GiB（下限 0.5+32、宽裕 2+96），仅设计取值非实测；闭包/COW/GPT 均未实测，实施须 PL-01..09 + ☆备份 + GPT 单独授权。「定版」不等于可实施。
- **L0 首发子集已冻结**（DRIVER_MATRIX §7.3、DECISION_LOG）：IN 为 UFS、USB gadget+SSH、充电遥测/守卫、按键、framebuffer 级显示、功放静默；OUT 不得顺手进首发，变更须先记 DECISION_LOG。
- **回归口径（V2-05）**：审计时点实跑静态回归 54 pass / 0 fail / 2 skip、相对链接 168 条 0 断裂；其后索引补收等追加已改变链接总数，引用计数必须带时点。54 pass 为静态/合成检查，不是启动/KMI/恢复验证。
- **索引（V2-10）**：RESEARCH_INDEX 已补收至全项目 Markdown 覆盖缺漏 0（补收时点）；并行线后续新文档落盘后需再补收一轮。
- **不变项**：R-001、vendor 路线、DT 单发布禁 ACPI 双发布、RAM-only 优先、super/整槽禁区、官方包唯一恢复骨干、第三方 REC 仅辅助、CN/Global 不混用、generation 回滚 ≠ 系统恢复、一切设备/破坏性操作须单独明确授权。

## 2026-12-24 并行 CL：面板身份回填（追加段，取代上方 V2-08 面板分句的一部分）

> 本段为 append-only 追加；上方历史正文不改写。依据：[docs/hardware/PANEL_IDENTITY_2026-12-24.md](docs/hardware/PANEL_IDENTITY_2026-12-24.md) §1/§5（用户上传只读采集包 + dtbo 离线样本对照，主机侧核对，未碰设备）。引用面板身份以本段为准。

- **本机面板节点身份已定版：`o10u_42_02_0a`**（非 `o10u_36_02_0b`），三字段互证：`panel_name=mdss_dsi_o10u_42_02_0a_dsc_vid`、cell-id 长 13（42 供读长，36 供为 14）、wp 长 8 B（42 供读长，36 供为 3）。上方「本机双供身份（lcd_id strap GPIO27/46 待只读采集）仍未知」就面板节点身份而言关闭；本机 on-command 为 42 供 4316 B 变体，36 节点保留给其它个体/换屏，不得写死 42 为全机型事实、不得删双供支持。
- **仍未知（不得由面板身份反推）**：42 供对应 tm（天马）还是 csot（华星）、触摸固件/ini 实际加载份、GPIO27/46 strap 电平组合与映射表（采集只有引脚号，flags 非电平）、DDIC 型号、ABL/驱动选供机制。身份绑定填值：`identity.panel_supplier="o10u_42_02_0a"`、`identity.panel_id=1`、`identity.cell_id="<panel-cell-id>"`；`identity.touch_firmware=null`、`identity.strap=null`。
- **不变项**：时序/DSC/电源/GPIO/背光两供相同，G1 排查口径不变（选错供是初始化序列错误非时序错误）；`fps144` 计数不构成 144 Hz 模式证据；dtbo 整分区哈希与样本文件哈希不可比，U1 未证；Linux modeset/背光/触摸帧流零验证，L0 触摸 OUT、G1/G3 门禁、探针 NO-GO 不变。换屏/换机/面板维修后结论失效须重采。
- **未改文件说明**：DRIVER_MATRIX 显示行、DESKTOP_UPDATE、TOUCH_CALIBRATION 中「本机双供身份未知」旧表述由本段及索引追加段取代，未直接改写（DRIVER_MATRIX 哈希已在 EVIDENCE_INDEX 登记，改写须同步更新登记，留待专门集成批）。

## 2026-12-24 并行 CP：设备只读采集口径回填（依 CE 整合，覆盖相关旧推论）

> 本段为追加的当前口径；上方历史流水不改写。依据：[docs/evidence/DEVICE_COLLECTION_2026-12-24.md](docs/evidence/DEVICE_COLLECTION_2026-12-24.md)（线 CE）。来源为用户 2026-12-24 11:46 CST 上传的只读采集包 `workspace/user/files/onyx-muse-collection-20261224.zip`（SHA256 `33b999da3f7cddfeb0ed10bc5579e0f1739db50062074085d2e013e839dd8015`，包内证据 13/13 哈希复核 OK）；采集为 11:39 快照，主机侧未接触设备。电量/COW/userdata 空闲为时变值，探针当天须复测。

- **设备基线（本机实测快照）**：槽位 `_a`，`OS3.0.303.0.WOLCNXM` / Android 16 / SDK 36，安全补丁系统 `2026-03-01`、vendor `2026-02-01`，采集时电量 74%。与离线官方包同版本，U1「同版本」得到支持；逐分区字节等同仍未证（启动链只有哈希，未与官方包逐项比对）。
- **super / R-004（口径取代）**：本机 `super` 块设备实测 **11,811,160,064 B = 11.0 GiB**，「块设备多大」子项关闭，不再是理论推论；但 `lpdump` metadata 8,053,063,680 B（7.5 GiB）是本机真实值而非旧推论的「疑误读」，A 槽 extent 求和 ≈7.434 GiB 与之自洽，即 metadata 只覆盖前 7.5 GiB、尾部 3.5 GiB 未覆盖原因未知。**R-004 不整体关闭**（GPT 原始表项未采集，PL-02 未满足）；3.5 GiB 尾部与组内约 67 MiB 余量均不得计入 Linux 可用空间，R-066 不变且加强。
- **面板身份定版**：本机激活变体为 `mdss_dsi_o10u_42_02_0a_dsc_vid`（`panel_id=1`、`panel_build_id=PC0`、`cell_id=<panel-cell-id>`，strap GPIO27/46），不再是双供二选一未知；G1/校准以 42 变体 on-command 为准。供应商名称映射、DDIC、strap 电平仍未知，不得由 `PC0` 推断厂商。
- **电池**：型号 `O10U_7550mah_90w`，设计 7550 mAh 本机实证；`charge_full` 6479 mAh（设计值 85.8%）与循环 5、健康 Good 不自洽，不得宣称衰减或据此标定 battery-guard，标定仍须受控曲线。供应商 atl/lwn 仍未知。
- **COW / userdata（时变快照）**：采集时 update state `none`、COW merge size 0、无进行中 OTA 合并；`userdata` 478.72 GiB、报告可用约 246.51 GiB（报告值，无独立原始文件支撑，布局只用约数）。探针/分区当天必须复查 COW，非 `none` 即停。
- **KSU/SUSFS（R-001 再实证）**：`ksud 2.1.1 (uapi: 7)`、已装模块 18 项；SUSFS 伪装 uname（冒充 stock r15 串）与 cmdline，真实 `/proc/version` 为自定义内核 `8d05d8f2…`。uname/cmdline/boot 属性不得用于判锁或定基线，R-001 纪律不变。
- **门禁不变**：启动链/敏感分区只有哈希、无整镜像，★备份、userdata 文件级备份、异地快照仍未满足；探针 **NO-GO** 不变，P-06..P-22 当天复测、风险接受、绑镜像哈希单独授权要求不变。未采集项（GPT 表项、设备侧 ARB、strap 电平、供应商/DDIC、逐分区字节比对）仍开放，不得以本包宣称关闭。

## 2026-12-24 并行 DM：状态 V3 追加（append-only，约 11:55 CST）

> 本段为追加的当前口径，不改写上方历史流水；与上方冲突时以本段及此后最新追加段为准。依据：[阶段报告 V3](docs/STAGE_REPORT_V3_2026-12-24.md)、[简报 V3](docs/BRIEFING_V3_2026-12-24.md)、[一致性审计 V3](docs/audit/CONSISTENCY_V3_2026-12-24.md)、[BUILD_MATRIX V3 段](BUILD_MATRIX.md)、[RECOVERY_STATUS V3 段](RECOVERY_STATUS.md)、[DECISION_LOG V3 段](DECISION_LOG.md)、[RISK_REGISTER V3 段](RISK_REGISTER.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁。全部产物 UNVERIFIED、禁止刷写；探针 **NO-GO** 不变。

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor modules → NixOS L0 冻结子集 → 独立 ESP+linux 双系统 → 桌面 G1..G6。未跨：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。任一未齐不得上机、刷写或划区。
- **UEFI 静态链（运行时零验证）**：当前 FD 候选为 SEC HOB 版 FD `c3c51e90…` / img `64ae5dd9…`，静态验收 14/14，SEC 生产端与 OnyxDtPublishDxe 消费端静态闭合、守卫合成 53/53、A1–A6 文本级关闭。`Booting OKAY` 不等于 UEFI 已执行；x0/FDT、RamManager、GOP/串口可见性仍待探针观测。
- **RAM-only 口径降级**：「RAM-only = 什么都没写」降级为目标表述、非已证事实。SiPolicy 文件系统删除回调（R-067）、EFI 变量写入面/后端持久性未知（R-068）、`EFI_VARS_PSTORE` 默认启用（R-069）三面已登记；介质纪律已挂为 P-05 子门禁 **P-05M**（见 [PROBE_MEDIA_2026-12-24.md](docs/boot-chain/PROBE_MEDIA_2026-12-24.md)、[SIPOLICY_CALLBACK_2026-12-24.md](docs/boot-chain/SIPOLICY_CALLBACK_2026-12-24.md)）。SiPolicy 二选一（介质纪律 / 禁用回调补丁，草案未应用未构建）与 pstore 三选一须探针授权前定版，不得默认；无变量基线/diff 不得宣称零写入。
- **ACK 候选（关键路径，无结果）**：用户已批准 `research/ack-kmi/` 内 checkout 并构建，stock + fragment 两版进行中；约 11:55 CST 实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空，无 symvers、无 protected/unprotected 两表落盘，**不得预称 KMI 通过**。样本侧已闭（925 条 .ko、必需集 3905/3905 CRC 全等、kmi-check 6344/6344，仅样本自洽）；关闭标准为两版 symvers 分别对 3905 全等 + 两表条数及与 4189 unsigned + 351 降级 signed 导出的交集入档（R-064 残余高）。fragment 口径 7 新增 + 1 pin，TMPFS 两项 mismatch 时去项二分，不临场改输入；签名三选一等两表后定版。
- **本机基线与 super（采集快照）**：槽 `_a`、`OS3.0.303.0.WOLCNXM`、面板 `o10u_42_02_0a` 定版、电池设计 7550 mAh、COW `none`（时变，探针当天复测）。super 块设备 11.0 GiB 子项关闭，LP metadata 7.5 GiB 为本机真实值，尾部约 3.5 GiB 成因未证（形态像 metadata 重建，不指认）且**禁用**于 ESP/linux/swap；R-004 不整体关闭，GPT 原始表项未采、PL-02 未满足。旧「1.46 GiB 未分配 / lpdump 疑误读」作废。OTA 建议 ★备份—探针窗口内冻结，接受 OTA 按新基线全量重采（见 [OTA_RISK_2026-12-24.md](docs/recovery/OTA_RISK_2026-12-24.md)）。
- **恢复骨干仍未成立**：官方同版本包文件级就绪、vbmeta 离线链核对、hashtree 真实复算 2/8（剩余 6 脚本已落盘、合成自测 24/24、真实复算未执行）、纸面演练 S1–S8 完成，G-D5 仅部分关闭。采集包哈希 only ≠ 整镜像备份；★整镜像/GPT、NV 加密异地、userdata 文件级、异地快照、设备侧 ARB、逐分区 U1 等同仍缺。官方包唯一恢复骨干、第三方 REC 仅辅助、永不 `flash_all_lock`/不重锁不变。
- **供给未闭包**：固件需求侧（369 token、mdt 契约/对账脚本）已齐，但约 11:55 CST 实查 `firmware/vendor-odm-manifest.tsv` 仍不存在，vendor/odm 与 WiFi/蓝牙供给清单未落盘，mdt 真实对账为 SKIP。需求齐/脚本自测过 ≠ 供给满足，SKIP 不得折入 PASS（R-070）；专有固件不打包不分发。
- **NixOS/stage1 工具层**：Debian trixie 未签名 stub 已取件；打包脚本含 authorized-keys 单源注入、ASCII cmdline 硬化、目录模式/属主与 passwd/shells/home 登录前置断言（专题自测 75/75，合成层），staging 登录清单已定版。真实钥未注入（用户动作）、空钥 fail-closed、dropbear 版本门（≥2025.87 硬条件、建议 ≥2026.95）未接线断言前不得宣称 SSH 就绪（R-071）；NixOS 未求值、未构建系统镜像。
- **图形口径更新**：GL 唯一 Zink→Turnip，Gallium 无 KGSL 后端；flake pin 内 Mesa 26.3.3 默认含 KGSL/Zink 选项，但设备表无 Adreno 825 条目，overlay 理由改为回移 825 条目 vs 整 pin 升级二选一未定（见 [MESA_PIN_2026-12-24.md](docs/nixos/MESA_PIN_2026-12-24.md)）。L0 GPU OUT 冻结，运行时 chip_id/渲染零验证。
- **硬件离线增量（Linux 验证仍为零）**：reserved-memory 全表落盘、`ramoops_region 0xa3500000+4 MiB` 位置离线关闭（见 [RESERVED_MEM_2026-12-24.md](docs/hardware/RESERVED_MEM_2026-12-24.md)）；热管理基底 64 区清单与 L0/L1 只读纪律定版（禁写 trip/关 cooling/emulation，见 [THERMAL_2026-12-24.md](docs/hardware/THERMAL_2026-12-24.md)）。位置/清单关闭不等于交接或驱动可用。
- **计数口径（带时点）**：静态回归最新实跑 2026-12-24 11:47 CST **70 pass / 0 fail / 4 skip**；其后新脚本接线与复跑属集成批，复跑前不得引用新计数。风险登记至少 **72 条**（新增 R-067..R-072），最高残余仍为 R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立；索引/CHANGELOG 补收滞后为 R-072，集成批处理。静态/合成 PASS 非构建/启动/KMI/恢复/真机验证。
- **决策队列（顺序不变）**：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版；② ★备份采集 + 异地快照授权；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。每步互不替代，本段不授权任何设备动作。

## 2026-12-24 并行 EJ：官改系统口径回填（append-only，11:59 CST 用户补充）

> 本段为追加当前口径，不改写上方历史流水；与上方 super 成因表述冲突时以本段为准。依据：[SUPER_CAUSE_2026-12-24.md §8](docs/hardware/SUPER_CAUSE_2026-12-24.md)、[SUPER_METADATA_2026-12-24.md §8](docs/hardware/SUPER_METADATA_2026-12-24.md)（并行 EF 已登记）。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

- **用户自述（用户事实，非设备实测）**：用户 2026-12-24 11:59 Asia/Shanghai 说明「super可能是因为我是官改系统的原因，不过，不必在意，只修改了很少的东西，底层仍然与官方系统通用」。其中「官改、改动很少、底层通用」为用户对当前系统的直接说明；super 成因句带「可能」，仍是推测，不确认具体打包者、工具或刷入环节。
- **super / R-004 口径更新**：LP metadata 7.5 GiB 声明域的最可信解释由「形态像非官方 metadata 重建」收窄为「官改制作/刷入时重建 super/LP metadata（形态 + 用户自述双支撑，具体环节未证）」。成因不必再单独深究，原只读区分证据降为可选、不再是推进前置。物理块设备 11.0 GiB 子项已关闭；**R-004 不整体关闭**，GPT 原始表项/PL-02 仍未采集。
- **官方样本基线维持**：同版本官方包 `OS3.0.303.0.WOLCNXM` 继续作内核/模块/固件/DT 分析基线合理，既有样本侧结论不因官改整体失效；官改不得等同 AOSP/移植类第三方 ROM 套用其占双槽等风险口径。
- **不能推出的事项（红线不变）**：「改动很少」不证明逐分区/逐文件字节等同（U1 未证，super 内部等同已被实测否定）；3.5 GiB 物理尾部与声明域内余量仍禁用（R-066）；下一次官方 OTA 在 7.5 GiB 组上限内的行为、官改接受官方 OTA 的方式仍未知，OTA 前单独评估、不得预先手工改 metadata；官方恢复会覆盖官改改动并改回约 11 GiB metadata，★备份/异地门禁不豁免。「不必在意」仅指成因不必深究，不构成 OTA、恢复、探针或任何设备动作授权。

## 2026-12-24 并行 ET：状态 V4 追加（append-only，约 12:04 CST）

> 本段为追加当前口径，不改写上方历史流水；与上方冲突时以本段及此后最新追加段为准。依据：[阶段报告 V4](docs/STAGE_REPORT_V4_2026-12-24.md)、[简报 V4](docs/BRIEFING_V4_2026-12-24.md)、[一致性审计 V4](docs/audit/CONSISTENCY_V4_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor modules → NixOS L0 冻结子集 → 独立 ESP+linux 双系统 → 桌面 G1..G6。未跨：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。工具/设计层完成度不得折算门禁进度。
- **关键路径仍无结果（本段实查）**：`artifacts/kmi-candidate-2026-12-24/` 仍为空，无 symvers、无 protected/unprotected 两表，不得预称 KMI 通过；`firmware/vendor-odm-manifest.tsv` 仍不存在，vendor/odm 与 WiFi/蓝牙供给未闭包（R-070），mdt 真实对账 SKIP 不折入 PASS。样本侧口径不变：925 条 .ko、必需集 3905/3905 CRC 全等、kmi-check 6344/6344 仅样本自洽。
- **官改口径（承 EJ）**：用户 11:59 CST 自述官改系统、改动很少、底层与官方通用；super 7.5 GiB 声明域最可信解释为官改制作/刷入时重建 LP metadata（具体环节未证），成因排查降为可选。官方同版本样本基线维持；U1 逐字节等同未证、3.5 GiB 尾部与声明域余量禁用（R-066）、R-004 不整体关闭、OTA 前单独评估、★备份/异地不豁免；「不必在意」不构成任何设备授权。
- **V3 后主机侧增量（离线/合成/设计级）**：启动链样本区段冻结表已备（[BOOT_SEGMENT_FREEZE_2026-12-24.md](docs/evidence/BOOT_SEGMENT_FREEZE_2026-12-24.md)，本机区段采集未授权）；vbmeta 盐更正已回填（boot 内嵌描述符盐不同于顶层，7/7 数值结论不变，见 [VBMETA_CHAIN_2026-12-24.md](docs/recovery/VBMETA_CHAIN_2026-12-24.md) §7）；dtbo 热区/reserved 补扫离线关闭（125 °C 占位 trip 不构成自动保护、qseecom 池 20→200 MiB 修正，U1/Linux 交接零验证）；Mesa pin 26.3.3 无 825 条目、回移草案 checker 9/0、M0 回移 vs 整 pin 升级待决；staging T1–T3 合成端到端满足（[STAGING_T3_E2E_2026-12-24.md](docs/nixos/STAGING_T3_E2E_2026-12-24.md)），dropbear T5 本机无 ≥2026.95 二进制、当前不能跑（[DROPBEAR_SMOKE_2026-12-24.md](docs/nixos/DROPBEAR_SMOKE_2026-12-24.md)），真实钥为用户动作、空钥 fail-closed；OTA 解析器 22/22 接回归但无真实样本、L-006 未关闭；hashtree 执行准备完成但仍 2/8、G-D5 部分关闭（[HASHTREE_EXEC_PREP_2026-12-24.md](docs/recovery/HASHTREE_EXEC_PREP_2026-12-24.md)）；P-05M 介质门、desktop/input 设计、battery-guard 阈值登记（登记 ≠ 标定）均不改变门禁。
- **研究包快照更新**：`onyx-linux-research-2026-12-24.tar.gz` 约 12:02:56 CST 快照 11,069,813 B、292 条目、SHA256 `e29ec4df674621f0fbae8d04302602780d1d38c59d93ddb67d1429a9cd833554`，解包校验 292/292 OK，firmware 专有内容排除；同卷快照不满足异地门禁，快照后文件不在包内，索引/证据登记同步留集成批。取代 V4 报告中 265 条目 `dced20bc…` 的现行包指针（历史口径保留）。
- **计数口径（带时点）**：EB 11:59 CST 全套实跑 **75/0/7**；DR 同步后复跑 **77/0/7**（链接 660 条 0 断裂，证据哈希 49/0/1）；其后 reserved-dtbo 等并行接线首跑 77/1/8（唯一 FAIL 为登记哈希漂移），最终计数以集成批复跑实测为准，漂移未清前不引用新总数为全绿。风险至少 **72 条**（R-067..R-072），最高残余不变。静态/合成 PASS 非构建/启动/KMI/恢复/真机验证。
- **决策队列（顺序不变）**：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版；② ★备份采集 + 异地快照授权；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 FK：状态 V5 追加（append-only，约 12:08 CST）

> 本段为追加当前口径，不改写上方历史流水；与上方冲突时以本段及此后最新追加段为准。依据：[阶段报告 V5](docs/STAGE_REPORT_V5_2026-12-24.md)、[简报 V5](docs/BRIEFING_V5_2026-12-24.md)、[一致性审计 V5](docs/audit/CONSISTENCY_V5_2026-12-24.md)、[CI 静态检查](docs/ci/CI_STATIC_CHECKS.md) DV 节。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor modules → NixOS L0 冻结子集 → 独立 ESP+linux 双系统 → 桌面 G1..G6。未跨：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。工具/设计层完成度不得折算门禁进度。
- **关键路径仍无结果（本段实查）**：`artifacts/kmi-candidate-2026-12-24/` 仍为空，无 symvers、无 protected/unprotected 两表，不得预称 KMI 通过，签名三选一不得默认（R-064 残余高）；`firmware/vendor-odm-manifest.tsv` 仍不存在，vendor/odm 与 WiFi/蓝牙供给未闭包（R-070），mdt 真实对账 SKIP 不折入 PASS。样本侧口径不变：925 条 .ko、必需集 3905/3905 CRC 全等仅样本自洽。
- **官改口径（承 EJ/ET）**：super 7.5 GiB 声明域最可信解释为官改制作/刷入时重建 LP metadata（具体环节未证），成因排查为可选；官方同版本样本基线维持，U1 逐字节等同未证、3.5 GiB 尾部与声明域余量禁用（R-066）、R-004 不整体关闭、OTA 前单独评估、★备份/异地不豁免；「不必在意」不构成任何设备授权。
- **V4 后主机侧增量（离线/合成/设计级）**：索引补收覆盖遗漏 0（时点口径）、SBOM/风险/决策/构建/恢复/驱动矩阵/主线路线/路线图 V4 追加完成；reserved-dtbo 判据（自测 9/9、真实样本 SKIP）与 thermal-dtbo 判据（自测 11/11、真实样本 SKIP）+ battery-guard 阈值登记（[BATTERY_GUARD_THRESHOLDS_2026-12-24.md](docs/hardware/BATTERY_GUARD_THRESHOLDS_2026-12-24.md)，登记 ≠ 标定，125 °C 占位 trip 禁作电池阈值）已接回归；dropbear 自建路线定版（[DROPBEAR_BUILD_2026-12-24.md](docs/nixos/DROPBEAR_BUILD_2026-12-24.md)：pin aarch64 为最终件首选、x86_64 自建先行上限 `SMOKE_LOGIC_ONLY`、强制 bundled-libtom + 双验），T5 仍 BLOCKED、真实钥为用户动作、空钥 fail-closed；[决策队列一页版](docs/DECISION_QUEUE_2026-12-24.md) 与 [用户回复模板](docs/USER_REPLY_TEMPLATES_2026-12-24.md) 已备，②★备份+异地为当前唯一需用户拍板项；hashtree 仍 2/8、OTA 真实样本缺失 L-006 未关闭、Mesa M0 待决、SiPolicy/pstore 待探针授权前定版，均不改变门禁。
- **研究包快照更新（本段实测）**：`onyx-linux-research-2026-12-24.tar.gz` 11,138,127 B、299 条目、SHA256 `3658d883138ae1e5576bcbb59a258df68117fca1d7ba3f2889f2d252e7088100`，firmware 专有内容排除；同卷快照不满足异地门禁，快照后文件不在包内，索引/证据登记同步留集成批。取代 ET 段 292 条目 `e29ec4df…` 的现行包指针（历史口径保留）。
- **计数口径（带时点）**：全套静态回归 2026-12-24 约 12:07 CST 收尾复跑 **80 pass / 0 fail / 9 skip**（total 89，相对链接 880 条 0 断裂），证据哈希 **55 PASS / 0 FAIL / 1 SKIP**（SKIP-LARGE 专有固件包未复算、不折入 PASS）；后续并行接线/重打包仍须同批同步登记，漂移未清前不引用新总数为全绿。风险至少 **72 条**，最高残余不变。静态/合成 PASS 非构建/启动/KMI/恢复/真机验证。
- **决策队列（顺序不变）**：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版；② ★备份采集 + 异地快照授权；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 FZ：状态 V6 追加（append-only，约 12:10 CST）

> 本段为追加当前口径，不改写上方历史流水；与上方冲突时以本段及此后最新追加段为准。依据：[阶段报告 V6](docs/STAGE_REPORT_V6_2026-12-24.md)、[简报 V6](docs/BRIEFING_V6_2026-12-24.md)、[一致性审计 V5](docs/audit/CONSISTENCY_V5_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor modules → NixOS L0 冻结子集 → 独立 ESP+linux 双系统 → 桌面 G1..G6。未跨：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V5 后增量为 V5 口径回填全部看板 + 报告/简报 V6，登记/文档层完成度不得折算门禁进度，无门禁跨越。
- **关键路径仍无结果（本段 12:10 CST 实查）**：`artifacts/kmi-candidate-2026-12-24/` 仍为空，无 symvers、无 protected/unprotected 两表，不得预称 KMI 通过，签名三选一不得默认（R-064 残余高）；`firmware/vendor-odm-manifest.tsv` 仍不存在，供给未闭包（R-070）。vendor/odm 音频子清单已落盘（`artifacts/audio-inventory-2026-12-24/vendor-odm-audio-manifest.tsv`，370 音频行、odm Fluence 双套 ACDB 选套未知、AW+SIA 双功放同路径），但不替代全量 manifest，L0/L1 音频静默不变。样本侧口径不变：925 条 .ko、必需集 3905/3905 CRC 全等仅样本自洽。
- **执行中事项不预称**：hashtree 真实六分区复算执行中（`firmware/scratch-hashtree/super.img` 本段实查约 3.4 GB 仍增长、未出结果），仍记 2/8、FEC 未验，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，部分文件不得作对账输入；dropbear 自建路线定版但 T5 仍 `SMOKE_BLOCKED`、真实钥为用户动作、空钥 fail-closed；OTA 真实样本缺失 L-006 未关闭、Mesa M0 待决、SiPolicy/pstore 待探针授权前定版。
- **官改口径（承 EJ/ET/FK）**：super 7.5 GiB 声明域最可信解释为官改制作/刷入时重建 LP metadata（具体环节未证），成因排查为可选；官方同版本样本基线维持，U1 逐字节等同未证、3.5 GiB 尾部与声明域余量禁用（R-066）、R-004 不整体关闭、OTA 前单独评估、★备份/异地不豁免；「不必在意」不构成任何设备授权。
- **研究包指针（本段实测，已再滚动）**：`onyx-linux-research-2026-12-24.tar.gz` 11,166,359 B、304 条目、SHA256 `be2f9a7fe28f20fa70f7522246863604f68de7227978a8db9573cf560a5f2965`（取代 FK 段 299 条目 `3658d883…` 现行指针，历史口径保留），firmware 专有内容排除；同卷快照不满足异地门禁，快照后文件不在包内，索引/证据登记同步留集成批，登记未同步前不作定版指针引用。
- **计数口径（带时点）**：全套静态回归约 12:07 CST 实跑 **80 pass / 0 fail / 9 skip**（相对链接 880 条 0 断裂）、证据哈希 **55 PASS / 0 FAIL / 1 SKIP**（SKIP-LARGE 专有固件包未复算、不折入 PASS）；后续并行追加/重打包将再致登记漂移（R-072 结构性复发、不关闭），引用须带时点，漂移未清前不引用新总数为全绿。风险至少 **72 条**，最高残余不变。静态/合成 PASS 非构建/启动/KMI/恢复/真机验证。
- **决策队列（顺序不变）**：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 GK：状态 V7 追加（append-only，约 12:12 CST）

> 本段为追加当前口径，不改写上方历史流水；与上方冲突时以本段及此后最新追加段为准。依据：[阶段报告 V7](docs/STAGE_REPORT_V7_2026-12-24.md)、[简报 V7](docs/BRIEFING_V7_2026-12-24.md)、[一致性审计 V6](docs/audit/CONSISTENCY_V6_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor modules → NixOS L0 冻结子集 → 独立 ESP+linux 双系统 → 桌面 G1..G6。未跨：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V6 后增量为看板 V6 回填 + 报告/简报 V7 + 一致性 V6，登记/文档层完成度不得折算门禁进度，无门禁跨越。
- **关键路径仍无结果（本段 12:12 CST 实查）**：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers、无 protected/unprotected 两表，不得预称 KMI 通过，签名三选一不得默认（R-064 残余高）；`firmware/vendor-odm-manifest.tsv` 仍不存在，供给未闭包（R-070）。样本侧口径不变：925 条 .ko、必需集 3905/3905 CRC 全等仅样本自洽。
- **供给/音频增量**：vendor/odm 音频清单已定版（[VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)，370 音频行；odm Fluence 双套 ACDB 选套未知、vendor 参考 SKU 禁混用、`aw882xx_acf.bin`/`sipa.bin` 定版但 AW PID 未知、AW+SIA 双功放同路径协同、ADSP 固件本体不在 vendor/odm 故 H-PD-2 仍 BLOCKED），但不替代全量 manifest，L0/L1 音频静默不变，Linux 音频验证仍为零。
- **dropbear EQ-1 关闭、T5 未关闭**：2026.95 取源双验（签名钥指纹与独立公告一致、三方哈希一致）+ 仓外 x86_64 首建 rc=0（bundled-libtom、`-V`/`-h` 含 `-D`，见 [DROPBEAR_EQ1_2026-12-24.md](docs/nixos/DROPBEAR_EQ1_2026-12-24.md)），源码/产物不入仓不进 initrd；EQ-2/EQ-3 逻辑冒烟待跑、上限 `SMOKE_LOGIC_ONLY`，pin aarch64/`SMOKE_PASS_T5` 未关闭，不得宣称 stage1 SSH 就绪，真实钥为用户动作、空钥 fail-closed，R-071 不关闭。
- **执行中事项不预称**：hashtree 真实六分区复算执行中（`firmware/scratch-hashtree/super.img` 本段实查约 5.1 GB 仍增长、未出结果），仍记 2/8、FEC 未验，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，部分文件不得作对账输入；OTA 真实样本缺失 L-006 未关闭、Mesa M0 待决、SiPolicy/pstore 待探针授权前定版。
- **官改口径（承 EJ/ET/FK/FZ）**：super 7.5 GiB 声明域最可信解释为官改制作/刷入时重建 LP metadata（具体环节未证），成因排查为可选；官方同版本样本基线维持，U1 逐字节等同未证、3.5 GiB 尾部与声明域余量禁用（R-066）、R-004 不整体关闭、OTA 前单独评估、★备份/异地不豁免；「不必在意」不构成任何设备授权。
- **研究包指针（本段实测，已再滚动）**：`onyx-linux-research-2026-12-24.tar.gz` 11,184,943 B、308 条目、SHA256 `9c8e914fdba886dace7b51361bced3949b2792d9f53538e1c7499abfc56098d3`（取代 FZ 段 304 条目 `be2f9a7f…` 现行指针，历史口径保留；包指针以 [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md) 登记处为准，内嵌数字仅为本段快照），firmware 专有内容排除；同卷快照不满足异地门禁，快照后文件不在包内，登记同步留集成批，登记未同步前不作定版指针引用。
- **计数口径（带时点）**：全套静态回归 DT/FH 约 12:08 CST 实跑 **80 pass / 0 fail / 9 skip**（相对链接 962–963 条 0 断裂，时点差），证据哈希 GA/GC/FH 同步后 **55 PASS / 0 FAIL / 1 SKIP**（SKIP-LARGE 专有固件包未复算、不折入 PASS）；索引补收遗漏 0（时点口径）；后续并行追加/重打包将再致登记漂移（R-072 结构性复发、不关闭），引用须带时点。风险至少 **72 条**，最高残余不变。静态/合成 PASS 非构建/启动/KMI/恢复/真机验证。
- **决策队列（顺序不变）**：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 GW：状态 V8 追加（append-only，约 12:14 CST）

> 本段为追加当前口径，不改写上方历史流水；与上方冲突时以本段及此后最新追加段为准。依据：[阶段报告 V8](docs/STAGE_REPORT_V8_2026-12-24.md)、[简报 V8](docs/BRIEFING_V8_2026-12-24.md)、[一致性审计 V7](docs/audit/CONSISTENCY_V7_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor modules → NixOS L0 冻结子集 → 独立 ESP+linux 双系统 → 桌面 G1..G6。未跨：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V7 后增量为看板/风险/决策/构建/恢复/SBOM V7 与路线/主线/驱动 V6 回填 + 报告/简报 V8 + 一致性 V7，登记/文档层完成度不得折算门禁进度，无门禁跨越。
- **关键路径仍无结果（本段约 12:14 CST 实查）**：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers、无 protected/unprotected 两表，不得预称 KMI 通过，签名三选一不得默认（R-064 残余高）；`firmware/vendor-odm-manifest.tsv` 仍不存在，供给未闭包（R-070），音频子清单 370 行定版不替代全量 manifest，L0/L1 音频静默不变。样本侧口径不变：925 条 .ko、必需集 3905/3905 CRC 全等仅样本自洽。
- **dropbear EQ-1 关闭、T5 未关闭**：2026.95 取源双验 + 仓外 x86_64 首建（bundled-libtom、`-h` 含 `-D`）承 GK 段，源码/产物不入仓不进 initrd；EQ-2/EQ-3 逻辑冒烟待跑、上限 `SMOKE_LOGIC_ONLY`，pin aarch64/`SMOKE_PASS_T5` 未关闭，不得宣称 stage1 SSH 就绪，真实钥为用户动作、空钥 fail-closed，R-071 不关闭。
- **执行中事项不预称**：hashtree 真实六分区复算执行中（`firmware/scratch-hashtree/super.img` 本段实查 6,083,071,488 B 仍增长、未出结果），仍记 2/8、FEC 未验，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，部分文件不得作对账输入；OTA 真实样本缺失 L-006 未关闭、Mesa M0 待决、SiPolicy/pstore 待探针授权前定版。
- **官改口径（承 EJ/ET/FK/FZ/GK）**：super 7.5 GiB 声明域最可信解释为官改制作/刷入时重建 LP metadata（具体环节未证），成因排查为可选；官方同版本样本基线维持，U1 逐字节等同未证、3.5 GiB 尾部与声明域余量禁用（R-066）、R-004 不整体关闭、OTA 前单独评估、★备份/异地不豁免；「不必在意」不构成任何设备授权。
- **研究包指针（本段实测）**：`onyx-linux-research-2026-12-24.tar.gz` 11,184,943 B、308 条目、SHA256 `9c8e914fdba886dace7b51361bced3949b2792d9f53538e1c7499abfc56098d3`（与 GK 段一致，包指针以 [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md) 登记处为准，内嵌数字仅为本段快照，并行重打包后即滞后），firmware 专有内容排除；同卷快照不满足异地门禁，快照后文件不在包内。
- **计数口径（带时点）**：全套静态回归约 12:08–12:09 CST 多跑实测 **80 pass / 0 fail / 9 skip**（相对链接 962–970 条 0 断裂，时点差，9 SKIP 不折入）；证据哈希本段约 12:14 CST 复跑 **55 PASS / 0 FAIL / 1 SKIP**（SKIP-LARGE 专有固件包未复算、不折入 PASS）；索引补收遗漏 0（时点口径）；后续并行追加/重打包将再致登记漂移（R-072 结构性复发、不关闭），引用须带时点。风险至少 **72 条**，最高残余不变。静态/合成 PASS 非构建/启动/KMI/恢复/真机验证。
- **决策队列（顺序不变）**：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。


## 2026-12-24 并行 HB：dropbear EQ-2/EQ-3 回填（append-only，约 12:15 CST）

> 本段只更正上方 GW 段及更早段中“EQ-2/EQ-3 逻辑冒烟待跑”的时点口径，不改写历史。依据：[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)（99 行，SHA256 `4b4b1bbc…2d9`）。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

- **dropbear EQ-2/EQ-3 逻辑面关闭，上限 `SMOKE_LOGIC_ONLY`**：EQ-1 仓外 x86_64 dropbear 2026.95 件在新建 `/root` 0700 冒烟根内完成 S-A loopback 与 S-B chroot；SMK-01..09、11、12 全过（双钥、错钥/无钥拒绝、三处权限负例恢复复登、forced-command 语义、chroot 正负例与清理），SMK-10 因 sk 钥型未定版按定版记 BLOCKED。临时钥/host key 跑后随冒烟根删除、不入仓，未注入真实钥。
- **不等于 T5 关闭**：S-C pin `pkgs.dropbear` aarch64 身份/运行未闭合，不是 `SMOKE_PASS_T5`；S-B 以 dash 代 `/bin/sh`，busybox applet 形态未证，pin 件 NSS 面未测，chroot 无设备节点不替代 devtmpfs 面。`command=` 前缀会被执行为 forced command，钥行 options 前缀仍须在注入侧拦截。真实唯一钥源为用户动作，空钥 fail-closed，R-071 不关闭，不得宣称 stage1 SSH 就绪。
- **关键路径与门禁不变（本段约 12:15 CST 实查）**：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers/protected 两表，不预称 KMI、签名三选一不得默认；`firmware/vendor-odm-manifest.tsv` 仍不存在，供给未闭包 R-070。hashtree 仍记 2/8、FEC 未验，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8。候选 KMI+protected、★备份+异地、绑哈希探针授权三道门均未跨，②★备份+异地仍为当前唯一需用户拍板项。
- **登记边界**：风险/决策/索引同期已回填 EQ23；本段与其余 HB 看板追加会使证据登记再次漂移，须集成批同批同步，R-072 不关闭。x86_64 逻辑冒烟 PASS 不是 aarch64/构建/启动/恢复/真机验证。

## 2026-12-24 并行 HH：状态 V9 追加（append-only，约 12:16 CST）

> 本段为追加当前口径，不改写上方历史流水；与上方冲突时以本段及此后最新追加段为准。依据：[阶段报告 V9](docs/STAGE_REPORT_V9_2026-12-24.md)、[一致性审计 V8](docs/audit/CONSISTENCY_V8_2026-12-24.md)、[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor modules → NixOS L0 冻结子集 → 独立 ESP+linux 双系统 → 桌面 G1..G6。未跨：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V8 后实质增量仅 dropbear EQ-2/EQ-3 逻辑冒烟关闭（下条），其余为看板/风险/决策/索引/登记同步与研究包再滚动，登记层完成度不得折算门禁进度，无门禁跨越。
- **关键路径仍无结果（本段约 12:16 CST 实查）**：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers、无 protected/unprotected 两表，不得预称 KMI 通过，签名三选一不得默认（R-064 残余高）；`firmware/vendor-odm-manifest.tsv` 仍不存在，供给未闭包（R-070），音频子清单 370 行定版不替代全量 manifest，L0/L1 音频静默不变。样本侧口径不变：925 条 .ko、必需集 3905/3905 CRC 全等仅样本自洽。
- **dropbear EQ-2/EQ-3 逻辑面关闭，上限 `SMOKE_LOGIC_ONLY`（承 HB 段）**：EQ-1 仓外 x86_64 2026.95 件完成 S-A loopback 与 S-B chroot，SMK-01..09/11/12 全过、SMK-10 BLOCKED，临时钥删除不入仓；不等于 `SMOKE_PASS_T5`，S-C pin aarch64 身份/运行、busybox 真件、真实唯一钥源未闭合，不得宣称 stage1 SSH 就绪，空钥 fail-closed，R-071 不关闭。
- **执行中事项不预称**：hashtree 真实六分区复算执行中（`firmware/scratch-hashtree/super.img` 本段实查约 7.0 GB 仍增长、未出结果），仍记 2/8、FEC 未验，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，部分文件不得作对账输入；OTA 真实样本缺失 L-006 未关闭、Mesa M0 待决、SiPolicy/pstore 待探针授权前定版。
- **官改口径（承 EJ/ET/FK/FZ/GK/GW）**：super 7.5 GiB 声明域最可信解释为官改制作/刷入时重建 LP metadata（具体环节未证），成因排查为可选；官方同版本样本基线维持，U1 逐字节等同未证、3.5 GiB 尾部与声明域余量禁用（R-066）、R-004 不整体关闭、OTA 前单独评估、★备份/异地不豁免；「不必在意」不构成任何设备授权。
- **研究包指针（本段实测）**：`onyx-linux-research-2026-12-24.tar.gz` 11,214,391 B、312 条目、SHA256 `cb67617600f4360cd18690bc0b5093bacd0a9db65a155c51c9b287177e1b4157`（取代 GW 段 308 条目 `9c8e914f…` 现行指针，历史口径保留；包指针以 [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md) 登记处为准，内嵌数字仅为本段快照，并行重打包后即滞后），firmware 专有内容排除；同卷快照不满足异地门禁，快照后文件不在包内。
- **计数口径（带时点）**：全套静态回归 GR 约 12:13–12:14 CST 实跑 **80 pass / 0 fail / 9 skip**（相对链接 1070 条 0 断裂，9 SKIP 不折入）；证据哈希 GY/HA/GR 同步后约 12:15 CST **55 PASS / 0 FAIL / 1 SKIP**（SKIP-LARGE 专有固件包未复算、不折入 PASS）；索引补收遗漏 0（时点口径）；后续并行追加/重打包将再致登记漂移（R-072 结构性复发、不关闭），引用须带时点。风险至少 **72 条**，最高残余不变。静态/合成/逻辑冒烟 PASS 非构建/启动/KMI/恢复/真机验证。
- **决策队列（顺序不变）**：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 HR：状态 V10 追加（append-only，约 12:18 CST）

> 本段为追加当前口径，不改写上方历史流水；与上方冲突时以本段及此后最新追加段为准。依据：[阶段报告 V10](docs/STAGE_REPORT_V10_2026-12-24.md)、[简报 V10](docs/BRIEFING_V10_2026-12-24.md)、[一致性审计 V9](docs/audit/CONSISTENCY_V9_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor modules → NixOS L0 冻结子集 → 独立 ESP+linux 双系统 → 桌面 G1..G6。未跨：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V9 后**无实质增量**，增量为 HB dropbear EQ23 回填补齐、HD 构建/恢复/SBOM V8、HJ 路线/主线/驱动 V8、HH 状态 V9、HL 风险/决策 V9、HI 索引补收 V9 与研究包再滚动/登记同步，登记层完成度不得折算门禁进度，无门禁跨越。
- **关键路径仍无结果（本段约 12:18 CST 实查）**：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers、无 protected/unprotected 两表，不得预称 KMI 通过，签名三选一不得默认（R-064 残余高）；`firmware/vendor-odm-manifest.tsv` 仍不存在，供给未闭包（R-070），音频子清单 370 行定版不替代全量 manifest，L0/L1 音频静默不变。样本侧口径不变：925 条 .ko、必需集 3905/3905 CRC 全等仅样本自洽。
- **dropbear 口径不变**：EQ-2/EQ-3 逻辑面关闭至上限 `SMOKE_LOGIC_ONLY`（SMK-01..09/11/12 全过、SMK-10 BLOCKED，临时钥删除不入仓），不等于 `SMOKE_PASS_T5`；S-C pin aarch64 身份/运行、busybox 真件、真实唯一钥源未闭合，不得宣称 stage1 SSH 就绪，空钥 fail-closed，R-071 不关闭。
- **执行中事项不预称**：hashtree 真实六分区复算执行中（`firmware/scratch-hashtree/super.img` 本段实查约 8.1 GB 仍增长、未出结果），仍记 2/8、FEC 未验，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，部分文件不得作对账输入；OTA 真实样本缺失 L-006 未关闭、Mesa M0 待决、SiPolicy/pstore 待探针授权前定版。
- **官改口径（承 EJ/ET/FK/FZ/GK/GW/HH）**：super 7.5 GiB 声明域最可信解释为官改制作/刷入时重建 LP metadata（具体环节未证），成因排查为可选；官方同版本样本基线维持，U1 逐字节等同未证、3.5 GiB 尾部与声明域余量禁用（R-066）、R-004 不整体关闭、OTA 前单独评估、★备份/异地不豁免；「不必在意」不构成任何设备授权。
- **研究包指针（本段实测）**：`onyx-linux-research-2026-12-24.tar.gz` 11,176,820 B、316 条目、SHA256 `d59e4ca927afac78c90f4704b12ed5316ffd63b76503dbab26ff6791f8cfcd20`（HG 快照 12:16:13 CST，取代 HH 段 312 条目 `cb676176…` 现行指针，历史口径保留；HP 已同步登记，包指针以 [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md) 登记处为准，内嵌数字仅为本段快照，并行重打包后即滞后），firmware 专有内容排除；同卷快照不满足异地门禁，快照后文件不在包内。一致性 V9 另记重打包竞写窗口（根目录包一度 0 B 后恢复、原件保留无丢失），后续重打包应改临时文件+原子改名。
- **计数口径（带时点）**：全套静态回归 GR 约 12:13–12:14 CST 实跑 **80 pass / 0 fail / 9 skip**（相对链接 1070 条 0 断裂，9 SKIP 不折入，本段未复跑全套）；证据哈希 HP 同步后约 12:17 CST **55 PASS / 0 FAIL / 1 SKIP**，本段复跑一度 55/2/1（并行写入瞬态）后回到 55/0/1（SKIP-LARGE 专有固件包未复算、不折入 PASS）；索引补收 V9 时点遗漏 0；后续并行追加/重打包将再致登记漂移（R-072 结构性复发、不关闭），引用须带时点。风险至少 **72 条**，最高残余不变。静态/合成/逻辑冒烟 PASS 非构建/启动/KMI/恢复/真机验证。
- **决策队列（顺序不变）**：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 IA：状态 V11 追加（append-only，约 12:19 CST）

> 本段为追加当前口径，不改写上方历史流水；与上方冲突时以本段及此后最新追加段为准。依据：[阶段报告 V11](docs/STAGE_REPORT_V11_2026-12-24.md)、[简报 V11](docs/BRIEFING_V11_2026-12-24.md)、[一致性审计 V10](docs/audit/CONSISTENCY_V10_2026-12-24.md)、[VENDOR_ODM_MANIFEST_2026-12-24.md](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor modules → NixOS L0 冻结子集 → 独立 ESP+linux 双系统 → 桌面 G1..G6。未跨：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V10 后唯一实质增量为全量 vendor/odm manifest 落盘（下条），其余为看板回填、报告/简报 V11、一致性 V10、索引补收与研究包再滚动，登记层完成度不得折算门禁进度，无门禁跨越。
- **全量供给清单落盘，R-070 仍不关闭（GI，本段实查）**：`firmware/vendor-odm-manifest.tsv` 已存在，719,991 B、6,196 行（表头 + 6,195 条：vendor_a 4,033、odm_a 2,162；file 5,495、dir 385、symlink 315），SHA256 `ee15659fce080285d6e5772231dcba29b0cd1641f8138d7b8f165c73c132e3ae`，与 GI 登记文档一致；音频子清单 370/370 在全量表命中且 size+SHA256 一致，BO §8.1/§8.2 关闭。**但供给闭包未满足**：369 个 firmware 需求 token 求交分类、独立镜像（NON-HLOS/BTFM/MODEM-FW/dspso）成员清单与 `.mdt` 分段枚举、反向表及 AW PID/面板双供/bd 区域分叉定版均未做；`bd_o10u.elf`、蓝牙 orne 固件、`hmt*` 不在 vendor/odm 表内不得据此宣称 MISSING。manifest 存在 ≠ 任一子系统固件已备齐，L0/L1 音频静默与 L0 冻结不变，样本与本机（官改）U1 逐字节等同仍未证。
- **关键路径候选仍无结果（本段约 12:19 CST 实查）**：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers、无 protected/unprotected 两表，不得预称 KMI 通过，签名三选一不得默认（R-064 残余高）。样本侧口径不变：925 条 .ko、必需集 3905/3905 CRC 全等仅样本自洽。
- **dropbear 口径不变**：EQ-2/EQ-3 逻辑面关闭至上限 `SMOKE_LOGIC_ONLY`（SMK-01..09/11/12 全过、SMK-10 BLOCKED，临时钥删除不入仓），不等于 `SMOKE_PASS_T5`；S-C pin aarch64 身份/运行、busybox 真件、真实唯一钥源未闭合，不得宣称 stage1 SSH 就绪，空钥 fail-closed，R-071 不关闭。
- **执行中事项不预称**：hashtree 真实六分区复算执行中（`firmware/scratch-hashtree/super.img` 本段实查约 9.3 GB 仍增长、未出结果），仍记 2/8、FEC 未验，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，部分文件不得作对账输入；OTA 真实样本缺失 L-006 未关闭、Mesa M0 待决、SiPolicy/pstore 待探针授权前定版。
- **官改口径（承 EJ/ET/FK/FZ/GK/GW/HH/HR）**：super 7.5 GiB 声明域最可信解释为官改制作/刷入时重建 LP metadata（具体环节未证），成因排查为可选；官方同版本样本基线维持，U1 逐字节等同未证、3.5 GiB 尾部与声明域余量禁用（R-066）、R-004 不整体关闭、OTA 前单独评估、★备份/异地不豁免；「不必在意」不构成任何设备授权。
- **研究包指针（本段实测，滚动中）**：`onyx-linux-research-2026-12-24.tar.gz` 本段复算 11,248,506 B、324 条目、SHA256 `468ad3e59e6e048b37ee2874203bf749199fcfecbffa3d280c7b68a772822e98`，已取代 HR 段 HG 316 条目 `d59e4ca9…` 现行指针（历史口径保留；登记尚未同步至本哈希，包指针以 [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md) 登记处为准，内嵌数字仅为本段快照，并行重打包后即滞后），firmware 专有内容排除；同卷快照不满足异地门禁，快照后文件不在包内。重打包竞写窗口已登记，后续应临时文件+原子改名。
- **计数口径（带时点）**：全套静态回归 GR 约 12:13–12:14 CST 实跑 **80 pass / 0 fail / 9 skip**（相对链接 1070 条 0 断裂，9 SKIP 不折入，本段未复跑全套）；证据哈希本段约 12:19 CST 复跑 **53 PASS / 2 FAIL / 1 SKIP**（FAIL 为驱动矩阵 HT 追加与研究包再滚动的登记漂移，SKIP-LARGE 专有固件包未复算、不折入 PASS），55/0/1 只在同步后窗口成立；索引补收 V10 时点遗漏 0（239 文件）；后续并行追加/重打包将再致登记漂移（R-072 结构性复发、不关闭），引用须带时点，须集成批终局同步。风险至少 **72 条**，最高残余不变。静态/合成/逻辑冒烟 PASS 非构建/启动/KMI/恢复/真机验证。
- **决策队列（顺序不变）**：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。


## 2026-12-24 并行 IN：状态 V12 追加（append-only，约 12:21 CST）

> 本段为追加当前口径，不改写上方历史流水；与上方冲突时以本段及此后最新追加段为准。依据：[阶段报告 V12](docs/STAGE_REPORT_V12_2026-12-24.md)、[简报 V12](docs/BRIEFING_V12_2026-12-24.md)、[一致性审计 V11](docs/audit/CONSISTENCY_V11_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor modules → NixOS L0 冻结子集 → 独立 ESP+linux 双系统 → 桌面 G1..G6。未跨：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V11 后**无新的门禁跨越**：增量为 IA 状态 V11、IB 索引补收 V11、ID manifest 看板回填、IG 路线/主线/驱动 V10、IH/II 报告/简报 V12、IJ 一致性 V11、HX 研究包原子重打包与 IF 登记同步，登记层完成度不得折算门禁进度。
- **全量供给清单已落盘，R-070 仍不关闭（本段复算）**：`firmware/vendor-odm-manifest.tsv` 719,991 B、6,196 行（表头 + 6,195 条：vendor_a 4,033、odm_a 2,162），SHA256 `ee15659fce080285d6e5772231dcba29b0cd1641f8138d7b8f165c73c132e3ae`，与 GI 登记一致（[VENDOR_ODM_MANIFEST_2026-12-24.md](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md)）；`gen80600_gmu.bin`/`aw882xx_acf.bin`/`sipa.bin` 在表，`bd_o10u.elf`、蓝牙 orne 固件、`hmt*` 不在 vendor/odm 表内不得宣称 MISSING。但 369 token 求交分类、独立镜像（NON-HLOS/BTFM/MODEM-FW/dspso）成员清单、`.mdt` 分段枚举、反向表与分叉定版未做，manifest 存在 ≠ 供给闭包，供给存在 ≠ 运行时加载，L0 冻结不变。
- **关键路径候选仍无结果（本段约 12:21 CST 实查）**：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers、无 protected/unprotected 两表，不得预称 KMI 通过，签名三选一不得默认（R-064 残余高）。样本侧口径不变：925 条 .ko、必需集 3905/3905 CRC 全等仅样本自洽。
- **dropbear 口径不变**：EQ-2/EQ-3 逻辑面关闭至上限 `SMOKE_LOGIC_ONLY`（SMK-01..09/11/12 全过、SMK-10 BLOCKED，临时钥删除不入仓），不等于 `SMOKE_PASS_T5`；S-C pin aarch64 身份/运行、busybox 真件、真实唯一钥源未闭合，不得宣称 stage1 SSH 就绪，空钥 fail-closed，R-071 不关闭。
- **执行中事项不预称**：hashtree 真实六分区复算执行中（`firmware/scratch-hashtree/super.img` 本段实查 10,196,658,420 B 仍增长、未出结果），仍记 2/8、FEC 未验，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，部分文件不得作对账输入；OTA 真实样本缺失 L-006 未关闭、Mesa M0 待决、SiPolicy/pstore 待探针授权前定版。
- **官改口径（承前）**：super 7.5 GiB 声明域最可信解释为官改制作/刷入时重建 LP metadata（具体环节未证）；官方同版本样本基线维持，U1 逐字节等同未证、3.5 GiB 尾部与声明域余量禁用（R-066）、R-004 不整体关闭、OTA 前单独评估、★备份/异地不豁免；「不必在意」不构成任何设备授权。
- **研究包指针（本段复算，登记已同步）**：`onyx-linux-research-2026-12-24.tar.gz` 11,248,506 B、324 条目、SHA256 `468ad3e59e6e048b37ee2874203bf749199fcfecbffa3d280c7b68a772822e98`（HX 快照约 12:19:30 CST、临时文件+原子改名落盘，IF 已同步登记；包指针以 [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md) 登记处为准，内嵌数字仅为本段快照，并行重打包后即滞后），firmware 专有内容排除、manifest 本体未入包、入包口径待定版；同卷快照不满足异地门禁，快照后文件不在包内。
- **计数口径（带时点）**：全套静态回归最新文档化实跑 HN 约 12:18–12:19 CST **79 pass / 1 fail / 9 skip**（相对链接 1229 条 0 断裂，唯一 FAIL 为登记漂移，9 SKIP 不折入；GR 80/0/9 仅同步窗口口径）；证据哈希本段约 12:21 CST 复跑 **55 PASS / 0 FAIL / 1 SKIP**（IF 同步后窗口，SKIP-LARGE 专有固件包未复算、不折入 PASS），IJ 时点曾 54/1/1；后续并行追加/重打包将再致登记漂移（R-072 结构性复发、不关闭），引用须带时点。风险至少 **72 条**，最高残余不变。静态/合成/逻辑冒烟 PASS 非构建/启动/KMI/恢复/真机验证。
- **决策队列（顺序不变）**：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 IS：状态 V13 追加（append-only，约 12:22 CST）

> 本段为追加当前口径，不改写上方历史流水；与上方冲突时以本段及此后最新追加段为准。依据：[阶段报告 V13](docs/STAGE_REPORT_V13_2026-12-24.md)、[简报 V13](docs/BRIEFING_V13_2026-12-24.md)、[一致性审计 V11](docs/audit/CONSISTENCY_V11_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor modules → NixOS L0 冻结子集 → 独立 ESP+linux 双系统 → 桌面 G1..G6。未跨：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V12 后**无实质增量、无门禁跨越**：增量为 IG 路线 V10、IJ 一致性 V11、IL 风险/决策 V11、IM 构建/恢复/SBOM V10、IN 状态 V12、IK 索引补收 V12、IH/II/IP/IQ 报告/简报 V12–V13 与登记同步，登记层完成度不得折算门禁进度。
- **全量供给清单已落盘，R-070 仍不关闭（本段复算）**：`firmware/vendor-odm-manifest.tsv` 719,991 B、6,196 行（表头 + 6,195 条：vendor_a 4,033、odm_a 2,162），SHA256 `ee15659fce080285d6e5772231dcba29b0cd1641f8138d7b8f165c73c132e3ae`，与 GI 登记一致（[VENDOR_ODM_MANIFEST_2026-12-24.md](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md)）；`gen80600_gmu.bin`/`aw882xx_acf.bin`/`sipa.bin` 在表，`bd_o10u.elf`、蓝牙 orne 固件、`hmt*` 不在 vendor/odm 表内不得宣称 MISSING。但 369 token 求交分类、独立镜像（NON-HLOS/BTFM/MODEM-FW/dspso）成员清单、`.mdt` 分段枚举、反向表与分叉定版未做，manifest 存在 ≠ 供给闭包，供给存在 ≠ 运行时加载，L0 冻结不变。
- **关键路径候选仍无结果（本段约 12:22 CST 实查）**：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers、无 protected/unprotected 两表，不得预称 KMI 通过，签名三选一不得默认（R-064 残余高）。样本侧口径不变：925 条 .ko、必需集 3905/3905 CRC 全等仅样本自洽。
- **dropbear 口径不变**：EQ-2/EQ-3 逻辑面关闭至上限 `SMOKE_LOGIC_ONLY`（SMK-01..09/11/12 全过、SMK-10 BLOCKED，临时钥删除不入仓），不等于 `SMOKE_PASS_T5`；S-C pin aarch64 身份/运行、busybox 真件、真实唯一钥源未闭合，不得宣称 stage1 SSH 就绪，空钥 fail-closed，R-071 不关闭。
- **执行中事项不预称**：hashtree 真实六分区复算未见结果登记（`firmware/scratch-hashtree/super.img` 本段实查 10,196,658,420 B、短时大小稳定），仍记 2/8、FEC 未验，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，部分文件不得作对账输入；OTA 真实样本缺失 L-006 未关闭、Mesa M0 待决、SiPolicy/pstore 待探针授权前定版。
- **官改口径（承前）**：super 7.5 GiB 声明域最可信解释为官改制作/刷入时重建 LP metadata（具体环节未证）；官方同版本样本基线维持，U1 逐字节等同未证、3.5 GiB 尾部与声明域余量禁用（R-066）、R-004 不整体关闭、OTA 前单独评估、★备份/异地不豁免；「不必在意」不构成任何设备授权。
- **研究包指针（本段复算，登记已同步）**：`onyx-linux-research-2026-12-24.tar.gz` 11,248,506 B、324 条目、SHA256 `468ad3e59e6e048b37ee2874203bf749199fcfecbffa3d280c7b68a772822e98`（HX 原子落盘，IF 已同步登记；包指针以 [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md) 登记处为准，内嵌数字仅为本段快照，并行重打包后即滞后），firmware 专有内容排除、manifest 本体未入包、入包口径待定版；同卷快照不满足异地门禁，快照后文件不在包内。
- **计数口径（带时点）**：全套静态回归最新文档化实跑 HN 约 12:18–12:19 CST **79 pass / 1 fail / 9 skip**（相对链接 1229 条 0 断裂，唯一 FAIL 为登记漂移，9 SKIP 不折入；GR 80/0/9 仅同步窗口口径，本段未复跑全套）；证据哈希本段约 12:22 CST 复跑 **55 PASS / 0 FAIL / 1 SKIP**（同步窗口，SKIP-LARGE 专有固件包未复算、不折入 PASS）；后续并行追加/重打包将再致登记漂移（R-072 结构性复发、不关闭），引用须带时点。风险至少 **72 条**，最高残余不变。静态/合成/逻辑冒烟 PASS 非构建/启动/KMI/恢复/真机验证。
- **决策队列（顺序不变）**：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 IV：369 token 对账回填（append-only，约 12:23 CST）

> 本段为追加当前口径，不改写上方历史；与上方「369 token 求交/反向表未做」冲突时以本段为准。依据：[FIRMWARE_INTERSECTION_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md)（IC）。主机侧登记 only，未碰设备/ADB/Fastboot，未刷写/分区/GPT/切槽/重锁；产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

- **对账已执行、供给仍未闭包**：369 token × vendor_a+odm_a 6,195 条目六类闭合——`SUPPLIED` 23 / `SUPPLIED-AMBIG` 0 / `MISSING` 323 / `TEMPLATE-INST` 10 / `PERSIST-ONLY` 2 / `OUT-OF-SCOPE` 11；判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`，BO §6 七判据满足 4（限 vendor/odm 范围），**R-070 不关闭**。`MISSING` 只表示 vendor/odm 内无同名：波形改名或缺失 115、他机型残留 59、他代 GPU 57、RTP 编号改名候选 53（不升级供给）、WiFi onyx 预期他源 13、远程处理器预期独立镜像 12、aw882xx PID 未决 8、其余 6。
- **onyx 子集 49 项**：`SUPPLIED` 11（`gen80600_gmu.bin`、触摸双供 fw/mp+THP ini 六件、`aw882xx_acf.bin`、`sipa.bin`、`aw8697_haptic.bin`、WCNSS cfg symlink）/ `PERSIST-ONLY` 1 / `MISSING` 37，其中 27 件预期在 NON-HLOS/BTFM 等未清单化独立镜像（WiFi 13+远程 12+蓝牙 orne 2，`hmt*` 全无），不得宣称真缺失。**新发现**：aw882xx PID monitor 八件 vendor/odm 全无（全表 `aw882` 仅 acf），PID 定版前先缺供给源，扬声器保护 L1/L2 阻塞，L0 静默不受影响。反向表：`firmware/` 356 件命中 54、未命中 302。
- **未关闭**：独立镜像（NON-HLOS/BTFM/MODEM-FW/dspso）成员清单+重跑求交、`.mdt` 分段枚举、PID monitor 供给源、RTP 映射证明、三处分叉定版（gl/in 即使他源有供给亦禁用）；供给存在 ≠ 运行时加载，L0 冻结不变。产出 `scripts/intersect-firmware-manifest.py` 与 `firmware/firmware-intersection{,-reverse}.tsv`/`.json`（哈希见 IC 文档），三件是否入研究包待集成线定版，专有内容未转录分发。
- **其余不变**：候选目录本段实查仍空（0 项），无 symvers/protected 两表，不预称 KMI、签名三选一不得默认；hashtree 未见全六结果仍 2/8、FEC 未验；dropbear 上限 `SMOKE_LOGIC_ONLY` 非 T5；三道未跨之门不变，②★备份+异地仍为当前唯一需用户拍板项。本段不授权任何设备动作；并行追加将致登记漂移（R-072 不关闭），须集成批同批同步。

## 2026-12-24 并行 JC：状态 V14 追加（append-only，约 12:24 CST）

> 本段为追加当前口径，不改写上方历史流水；与上方冲突时以本段及此后最新追加段为准。依据：[阶段报告 V14](docs/STAGE_REPORT_V14_2026-12-24.md)、[简报 V14](docs/BRIEFING_V14_2026-12-24.md)、[一致性审计 V12](docs/audit/CONSISTENCY_V12_2026-12-24.md)、[FIRMWARE_INTERSECTION_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor modules → NixOS L0 冻结子集 → 独立 ESP+linux 双系统 → 桌面 G1..G6。未跨：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V13 后一项实质增量为 369 token 供给对账完成（下条），其余为回归复跑、报告/简报 V14、一致性 V12、路线 V11、索引补收 V13、研究包再滚动与登记同步；无门禁跨越，登记层完成度不得折算门禁进度。
- **369 token 对账完成、供给仍未闭包（IC/IV，本段承接）**：369 token × vendor_a+odm_a 6,195 条目六类闭合——`SUPPLIED` 23 / `SUPPLIED-AMBIG` 0 / `MISSING` 323 / `TEMPLATE-INST` 10 / `PERSIST-ONLY` 2 / `OUT-OF-SCOPE` 11；判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`，BO §6 七判据满足 4（限 vendor/odm 范围），**R-070 不关闭**。onyx 子集 49 项：`SUPPLIED` 11 / `PERSIST-ONLY` 1 / `MISSING` 37，其中 27 件预期在 NON-HLOS/BTFM 等未清单化独立镜像（WiFi 13+远程 12+蓝牙 orne 2，`hmt*` 全无），不得宣称真缺失；新发现 aw882xx PID monitor 八件 vendor/odm 全无，扬声器保护 L1/L2 阻塞、L0 静默不受影响。反向表已做（356 件命中 54、未命中 302）。未关闭：独立镜像成员清单+重跑求交、`.mdt` 分段枚举、PID monitor 供给源、RTP 映射证明、三处分叉定版；供给存在 ≠ 运行时加载，L0 冻结不变。
- **全量供给清单口径（本段复算）**：`firmware/vendor-odm-manifest.tsv` 719,991 B、6,196 行（表头 + 6,195 条），SHA256 `ee15659fce080285d6e5772231dcba29b0cd1641f8138d7b8f165c73c132e3ae`，与 GI 登记一致（[VENDOR_ODM_MANIFEST_2026-12-24.md](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md)）；manifest 本体与对账三件未入研究包、入包口径待集成线定版，专有内容不转录分发。
- **关键路径候选仍无结果（本段约 12:24 CST 实查）**：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers、无 protected/unprotected 两表，不得预称 KMI 通过，签名三选一不得默认（R-064 残余高）。样本侧口径不变：925 条 .ko、必需集 3905/3905 CRC 全等仅样本自洽。
- **dropbear 口径不变**：EQ-2/EQ-3 逻辑面关闭至上限 `SMOKE_LOGIC_ONLY`，不等于 `SMOKE_PASS_T5`；S-C pin aarch64 身份/运行、busybox 真件、真实唯一钥源未闭合，不得宣称 stage1 SSH 就绪，空钥 fail-closed，R-071 不关闭。
- **执行中事项不预称**：hashtree 真实六分区未见全六结果登记（`firmware/scratch-hashtree/super.img` 本段实查 10,196,658,420 B、短时大小稳定），仍记 2/8、FEC 未验，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，部分文件不得作对账输入；OTA 真实样本缺失 L-006 未关闭、Mesa M0 待决、SiPolicy/pstore 待探针授权前定版。
- **官改口径（承前）**：super 7.5 GiB 声明域最可信解释为官改制作/刷入时重建 LP metadata（具体环节未证）；官方同版本样本基线维持，U1 逐字节等同未证、3.5 GiB 尾部与声明域余量禁用（R-066）、R-004 不整体关闭、OTA 前单独评估、★备份/异地不豁免；「不必在意」不构成任何设备授权。
- **研究包指针（本段复算，登记已同步）**：`onyx-linux-research-2026-12-24.tar.gz` 11,280,999 B、329 条目、SHA256 `2940ef8947ba8be3e080b074ba4b4b2f9129516a369332032526869b25735f85`（IO 快照约 12:22:30 CST、临时文件+原子改名落盘，IY 已同步登记；包指针以 [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md) 登记处为准，内嵌数字仅为本段快照，并行重打包后即滞后），firmware 专有内容排除（仅 5 个元数据文件）；同卷快照不满足异地门禁，快照后文件不在包内。
- **计数口径（带时点）**：全套静态回归 IE 约 12:21–12:22 CST 实跑 **80 pass / 0 fail / 9 skip**（相对链接 1298 条 0 断裂，9 SKIP 不折入，本段未复跑全套）；证据哈希本段约 12:24 CST 复跑 **55 PASS / 0 FAIL / 1 SKIP**（同步窗口，SKIP-LARGE 专有固件包未复算、不折入 PASS）；索引补收 V13 终局范围内 253 文件、未提及 1 个（盘点后落盘的简报 V14，留下一轮）；后续并行追加/重打包将再致登记漂移（R-072 结构性复发、不关闭），引用须带时点。风险至少 **72 条**，最高残余不变。静态/合成/逻辑冒烟 PASS 非构建/启动/KMI/恢复/真机验证。
- **决策队列（顺序不变）**：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。


## 2026-12-24 并行 JK：状态 V15 追加（append-only，约 12:25 CST）

> 本段为追加当前口径，不改写上方历史流水；与上方冲突时以本段及此后最新追加段为准。依据：[阶段报告 V15](docs/STAGE_REPORT_V15_2026-12-24.md)、[简报 V15](docs/BRIEFING_V15_2026-12-24.md)、[一致性审计 V13](docs/audit/CONSISTENCY_V13_2026-12-24.md)、[FIRMWARE_INTERSECTION_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor modules → NixOS L0 冻结子集 → 独立 ESP+linux 双系统 → 桌面 G1..G6。未跨：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V14 后**无实质增量、无门禁跨越**：增量为对账回填看板、路线/驱动 V11、风险/决策 V12、一致性 V13（核心路线无新冲突）、报告/简报 V15、索引补收 V14 与研究包登记同步，均为登记层，登记层完成度不得折算门禁进度。
- **369 token 对账口径维持、供给仍未闭包**：369 token × vendor_a+odm_a 6,195 条目六类闭合——`SUPPLIED` 23 / `SUPPLIED-AMBIG` 0 / `MISSING` 323 / `TEMPLATE-INST` 10 / `PERSIST-ONLY` 2 / `OUT-OF-SCOPE` 11；判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`，BO §6 七判据满足 4（限 vendor/odm 范围），**R-070 不关闭**。onyx 子集 49 项：`SUPPLIED` 11 / `PERSIST-ONLY` 1 / `MISSING` 37，其中 27 件预期在 NON-HLOS/BTFM 等未清单化独立镜像（WiFi 13+远程 12+蓝牙 orne 2，`hmt*` 全无），不得宣称真缺失；aw882xx PID monitor 八件 vendor/odm 全无，扬声器保护 L1/L2 阻塞、L0 静默不受影响。未关闭：独立镜像成员清单+重跑求交、`.mdt` 分段枚举、PID monitor 供给源、RTP 映射证明、三处分叉定版；供给存在 ≠ 运行时加载，L0 冻结不变。
- **全量供给清单口径（本段复算）**：`firmware/vendor-odm-manifest.tsv` 719,991 B、6,196 行（表头 + 6,195 条），SHA256 `ee15659fce080285d6e5772231dcba29b0cd1641f8138d7b8f165c73c132e3ae`，与 GI 登记一致（[VENDOR_ODM_MANIFEST_2026-12-24.md](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md)）；manifest 本体与对账三件未入研究包、入包口径待集成线定版，专有内容不转录分发。
- **关键路径候选仍无结果（本段约 12:25 CST 实查）**：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers、无 protected/unprotected 两表，不得预称 KMI 通过，签名三选一不得默认（R-064 残余高）。样本侧口径不变：925 条 .ko、必需集 3905/3905 CRC 全等仅样本自洽。
- **dropbear 口径不变**：EQ-2/EQ-3 逻辑面关闭至上限 `SMOKE_LOGIC_ONLY`，不等于 `SMOKE_PASS_T5`；S-C pin aarch64 身份/运行、busybox 真件、真实唯一钥源未闭合，不得宣称 stage1 SSH 就绪，空钥 fail-closed，R-071 不关闭。
- **执行中事项不预称**：hashtree 真实六分区未见全六结果登记（`firmware/scratch-hashtree/super.img` 本段实查 10,196,658,420 B、短时大小稳定），仍记 2/8、FEC 未验，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，部分文件不得作对账输入；OTA 真实样本缺失 L-006 未关闭、Mesa M0 待决、SiPolicy/pstore 待探针授权前定版。
- **官改口径（承前）**：super 7.5 GiB 声明域最可信解释为官改制作/刷入时重建 LP metadata（具体环节未证）；官方同版本样本基线维持，U1 逐字节等同未证、3.5 GiB 尾部与声明域余量禁用（R-066）、R-004 不整体关闭、OTA 前单独评估、★备份/异地不豁免；「不必在意」不构成任何设备授权。
- **研究包指针（本段复算，登记已同步）**：`onyx-linux-research-2026-12-24.tar.gz` 11,280,999 B、329 条目、SHA256 `2940ef8947ba8be3e080b074ba4b4b2f9129516a369332032526869b25735f85`（IO 原子落盘，IY 已同步登记；包指针以 [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md) 登记处为准，内嵌数字仅为本段快照，并行重打包后即滞后），firmware 专有内容排除（仅 5 个元数据文件）；同卷快照不满足异地门禁，快照后文件不在包内。
- **计数口径（带时点）**：全套静态回归 IE 约 12:21–12:22 CST 实跑 **80 pass / 0 fail / 9 skip**（相对链接 1298 条 0 断裂，9 SKIP 不折入，本段未复跑全套）；证据哈希本段约 12:25 CST 复跑 **54 PASS / 1 FAIL / 1 SKIP**（并行追加登记漂移复发，SKIP-LARGE 专有固件包未复算、不折入 PASS；55/0/1 仅同步窗口口径）；索引补收 V14 终局范围内 256 文件、未提及 0 个（时点后新文件不在覆盖内）；R-072 结构性复发、不关闭，引用须带时点。风险至少 **72 条**，最高残余不变。静态/合成/逻辑冒烟 PASS 非构建/启动/KMI/恢复/真机验证。
- **决策队列（顺序不变）**：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 JT：状态 V16 追加（append-only，约 12:27 CST）

> 本段为追加当前口径，不改写上方历史流水；与上方冲突时以本段及此后最新追加段为准。依据：[阶段报告 V17](docs/STAGE_REPORT_V17_2026-12-24.md)、[简报 V16](docs/BRIEFING_V16_2026-12-24.md)、[一致性审计 V15](docs/audit/CONSISTENCY_V15_2026-12-24.md)、[FIRMWARE_INTERSECTION_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor modules → NixOS L0 冻结子集 → 独立 ESP+linux 双系统 → 桌面 G1..G6。未跨：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V15 后**无实质增量、无门禁跨越**：增量为状态 V15、路线/驱动 V12、风险/决策 V13、一致性 V14/V15（核心路线无新冲突）、报告/简报 V16–V17、研究包再滚动与登记同步，均为登记层，登记层完成度不得折算门禁进度。
- **369 token 对账口径维持、供给仍未闭包**：369 token × vendor_a+odm_a 6,195 条目六类闭合——`SUPPLIED` 23 / `SUPPLIED-AMBIG` 0 / `MISSING` 323 / `TEMPLATE-INST` 10 / `PERSIST-ONLY` 2 / `OUT-OF-SCOPE` 11；判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`，BO §6 七判据满足 4（限 vendor/odm 范围），**R-070 不关闭**。onyx 子集 49 项：`SUPPLIED` 11 / `PERSIST-ONLY` 1 / `MISSING` 37，其中 27 件预期在 NON-HLOS/BTFM 等未清单化独立镜像（WiFi 13+远程 12+蓝牙 orne 2，`hmt*` 全无），不得宣称真缺失；aw882xx PID monitor 八件 vendor/odm 全无，扬声器保护 L1/L2 阻塞、L0 静默不受影响。未关闭：独立镜像成员清单+重跑求交、`.mdt` 分段枚举、PID monitor 供给源、RTP 映射证明、三处分叉定版；供给存在 ≠ 运行时加载，L0 冻结不变。
- **全量供给清单口径（本段复算）**：`firmware/vendor-odm-manifest.tsv` 719,991 B、6,196 行（表头 + 6,195 条），SHA256 `ee15659fce080285d6e5772231dcba29b0cd1641f8138d7b8f165c73c132e3ae`，与 GI 登记一致（[VENDOR_ODM_MANIFEST_2026-12-24.md](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md)）；manifest 本体与对账三件未入研究包、入包口径待集成线定版，专有内容不转录分发。
- **关键路径候选仍无结果（本段约 12:27 CST 实查）**：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers、无 protected/unprotected 两表，不得预称 KMI 通过，签名三选一不得默认（R-064 残余高）。样本侧口径不变：925 条 .ko、必需集 3905/3905 CRC 全等仅样本自洽。
- **dropbear 口径不变**：EQ-2/EQ-3 逻辑面关闭至上限 `SMOKE_LOGIC_ONLY`，不等于 `SMOKE_PASS_T5`；S-C pin aarch64 身份/运行、busybox 真件、真实唯一钥源未闭合，不得宣称 stage1 SSH 就绪，空钥 fail-closed，R-071 不关闭。
- **执行中事项不预称**：hashtree 真实六分区未见全六结果登记（`firmware/scratch-hashtree/super.img` 本段实查 10,196,658,420 B、大小稳定），仍记 2/8、FEC 未验，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，部分文件不得作对账输入；OTA 真实样本缺失 L-006 未关闭、Mesa M0 待决、SiPolicy/pstore 待探针授权前定版。
- **官改口径（承前）**：super 7.5 GiB 声明域最可信解释为官改制作/刷入时重建 LP metadata（具体环节未证）；官方同版本样本基线维持，U1 逐字节等同未证、3.5 GiB 尾部与声明域余量禁用（R-066）、R-004 不整体关闭、OTA 前单独评估、★备份/异地不豁免；「不必在意」不构成任何设备授权。
- **研究包指针（本段复算，登记已同步）**：`onyx-linux-research-2026-12-24.tar.gz` 11,294,753 B、337 条目、SHA256 `f031333817e00a08f2f4ba5bfd6db805ce5e6ab766f4b5ef25648a4d3b36ace9`（JH 快照约 12:25:03 CST、临时文件+原子改名落盘，JQ 已同步登记，取代 V15 的 IO 329 条目口径；包指针以 [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md) 登记处为准，内嵌数字仅为本段快照，并行重打包后即滞后），firmware 专有内容排除（仅 5 个元数据文件）；同卷快照不满足异地门禁，快照后文件不在包内。
- **计数口径（带时点）**：全套静态回归 IE 约 12:21–12:22 CST 实跑 **80 pass / 0 fail / 9 skip**（相对链接 1298 条 0 断裂，9 SKIP 不折入，本段未复跑全套）；证据哈希本段 12:26:55 CST 复跑 **55 PASS / 0 FAIL / 1 SKIP**（JQ 同步后窗口，SKIP-LARGE 专有固件包未复算、不折入 PASS；此前 JR 时点曾 53/2/1、JK/JO 时点 54/1/1，往返即 R-072 结构证据）；R-072 结构性复发、不关闭，引用须带时点，后续并行追加将再致登记漂移、须集成批同批同步。风险至少 **72 条**，最高残余不变。静态/合成/逻辑冒烟 PASS 非构建/启动/KMI/恢复/真机验证。
- **决策队列（顺序不变）**：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 KZ：KH/KI 回填（append-only，约 12:35 CST）

> 本段为追加当前口径，不改写上方历史流水；与上方冲突时以本段及此后最新追加段为准。依据：[EFI_VARIABLE_BACKEND_2026-12-24.md](docs/boot-chain/EFI_VARIABLE_BACKEND_2026-12-24.md)（KH）、[PSTORE_EFI_VARS_DECISION_2026-12-24.md](docs/boot-chain/PSTORE_EFI_VARS_DECISION_2026-12-24.md)（KI）。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。KH/KI 为实质分析增量，但**无门禁跨越**。

- **EFI 变量标准后端=RAM 仿真（KH，源码依据）**：`PcdEmuVariableNvModeEnable=TRUE`（构建报告 FIXED=1）、Reserved=0、Flash NV/FTW PCD 全 0、FV 无 FTW/FVB；NV 库为 64 KiB runtime pool、空库初始化、不读不回写 `uefivarstore`，`SetVariable` NV 路径与 reclaim 均为 RAM 内拷贝。BDS/`Loader*`/pstore 经标准服务只进 RAM、跨重启不保留、与 HyperOS 变量不共存。R-068 由「后端持久性未知」收窄为「标准后端=RAM 仿真；残余=闭源厂商 DXE 旁路持久写+真机未验证」，残余中不变；整机零写入仍未证，H-1..H-4 基线/diff 不取消。候选 FD 验收新增四项静态断言，探针观测增补 K-1..K-6（K-5 `uefivarstore` diff 变化可直接归因闭源/ABL 侧）。
- **pstore 推荐选 1 双保险、未拍板（KI）**：`efi_pstore.pstore_disable=1 pstore.backend=ramoops`，fail-closed；选 2 fail-open 不推荐作首次探针默认，选 3 默认不选。ramoops `0xa3500000+4 MiB` 仅 console 2 MiB + pmsg 2 MiB、无 dmesg record（布局预期）。未关闭：用户选择与 `panic=` 秒数、扫描器 exact-token fail-closed 收紧（现 token 错误/过弱仅 WARN）、stage-1 后端/DT/清单/哈希/pmsg 标记、候选 `.config` PSTORE 复核、变量基线/diff。R-069 残余中不变，未定版探针镜像不默认放行；KI §8 后端未知子项已被 KH 标准后端结论取代。
- **其余不变**：候选目录本段实查仍空（0 项），无 symvers/protected 两表，不预称 KMI、签名三选一不得默认（R-064 残余高）；369 对账 `INTERSECTION_DONE_SUPPLY_UNCLOSED`、R-070 不关闭；hashtree 未见全六结果仍 2/8、FEC 未验；dropbear 上限 `SMOKE_LOGIC_ONLY` 非 T5；SiPolicy 二选一仍待定版（R-067 中）；三道未跨之门不变，②★备份+异地仍为当前唯一需用户拍板项，pstore 拍板为探针前置子决策。本段不授权任何设备动作；并行追加将致登记漂移（R-072 不关闭），须集成批同批同步。

## 2026-12-24 并行 LT：hashtree 8/8 回填（append-only，约 12:42 CST）

> 本段为追加当前口径，不改写上方历史流水；与上方 hashtree
> 「2/8 / 执行中」表述冲突时以本段为准。依据 EC
> [HASHTREE_EXEC_RESULT_2026-12-24.md](docs/recovery/HASHTREE_EXEC_RESULT_2026-12-24.md)。
> 主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止
> 刷写，探针 **NO-GO** 不变。

- **hashtree 8/8、G-D5 hashtree 部分关闭（实质增量）**：
  super 内六分区（mi_ext/system_ext/system/odm/vendor/
  product）+ 回归 vendor_dlkm/system_dlkm 真实复算全部
  PASS（root 全值相等、存储树逐字节相等、footer/内嵌
  描述符副本一致），全量 `PASS_STATIC_ONLY`、exit 0
  （13m49s，降级开关均未使用）；检查点
  `firmware/scratch-hashtree/checkpoint-full.json` SHA256
  前缀 `fa2d0e8c…467f8`。**FEC 未验边界保留**：
  `fec_verified=false`，FEC 区只登记大小/哈希，未复算
  Reed-Solomon/纠错恢复，8/8 不得写成 FEC 有效；G-D5
  另一半（包内 CRC/MD5 清单）仍未关闭，G-D5 不整体关闭。
  上限：同版本官方样本内部自洽，不证明信任根/U1 本机
  等同/设备 ARB/可刷；本脚本不验签名（签名链见 BK）。
- **三道未跨之门不变**：① 候选 symvers CRC + protected
  交集（本段实查候选目录仍空 0 项，不预称 KMI、签名
  三选一不得默认）；② ★备份整镜像 + 异地快照（当前唯一
  需用户拍板项）；③ 绑镜像哈希的探针单独授权。
  hashtree 关闭不替代任一门，恢复骨干仍未成立；
  R-070/R-072 等其余未关闭项不因本段改变。本段不授权
  任何设备动作。

## 2026-12-24 并行 ML：Nix/hashtree/供给口径回填（append-only，约 12:46 CST）

> 本段为追加当前口径，不改写上方历史流水；与上方
> 「无 nix/未求值」「旧对账」「80/0/9」表述冲突时以本段
> 为准。主机侧登记 only，未碰设备。

- **Nix/dropbear**：便携 Nix 2.36.1 已落地并求值成功（KV，官方 tarball 哈希与官方 `.sha256` 一致、bwrap bind `tools/nix-kv/` 为规范 `/nix`、不建系统用户/服务）；pin 内 dropbear 求值为 **2026.95 达标**（KF 未证项关闭，attr 路径修正为 `legacyPackages.aarch64-linux.dropbear`）；`nixos/flake.lock` 已落仓（593 B，SHA256 `4495f180…965f`，rev `b0447f79…515c`，narHash 已登记）。不得再以「无 nix/未求值」述阻塞：现阻塞为可写 store 的 xattr 方案、A2 产物获取与 S-C 身份/运行未闭合，`SMOKE_LOGIC_ONLY` 上限、T5 未关闭、空钥 fail-closed 不变。依据 [NIX_ACQUISITION_KV_2026-12-24.md](docs/nixos/NIX_ACQUISITION_KV_2026-12-24.md)。
- **供给**：供给口径更新（IW/LM/LZ）：369 token × 六源 7,102 条合并求交 SUPPLIED 48 / AMBIG 2 / MISSING 296，LZ 将 aw882xx PID 八 token 改判 **SUPPLIED-EMBEDDED 8**（ACF 内嵌 type-0xa monitor 条目 2 条实证，不并入 SUPPLIED 冒充独立文件）后 MISSING **288**，分布 48/2/8/288/10/2/11；onyx 子集 49 项为 SUPPLIED 27 / AMBIG 2 / PERSIST 1 / EMBEDDED 8 / MISSING **11**（WiFi 5+远程 4+lt9611+NV）。R-070 由 4/7 推进至 **6/7 仍未满足**：子集 MISSING 11 归宿、RTP 映射、AMBIG/bd 分叉、mdt 完整性、`/lib/firmware` 布局、未清单化来源未决；供给存在 ≠ 运行时加载。依据 [FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md) §7。
- **hashtree**：hashtree **8/8**（EC 六分区+回归两分区真实复算全部 PASS、全量 `PASS_STATIC_ONLY` exit 0，LT 已回填），G-D5 hashtree 部分关闭；`fec_verified=false` 边界保留（FEC 只登记哈希、未复算纠错），G-D5 另一半包内 CRC/MD5 清单仍未关闭、G-D5 不整体关闭；只证同版官方样本内部自洽，不证信任根/U1/ARB/可刷。依据 [HASHTREE_EXEC_RESULT_2026-12-24.md](docs/recovery/HASHTREE_EXEC_RESULT_2026-12-24.md)。
- **回归**：静态回归现行口径为 KT 约 12:40–12:42 CST 全套 **87 pass / 0 fail / 10 skip**、相对链接 1632/0，取代 IE 80/0/9；10 SKIP（含 env:nix 系回归未接 KV 路径、非 nix 不存在）须连同 PASS 引用、不折入 PASS，计数为时点量、R-072 不关闭。依据 [CI_STATIC_CHECKS.md](docs/ci/CI_STATIC_CHECKS.md) KT 节。
- 三道未跨之门不变：① 候选 symvers CRC + protected 交集（本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍空 0 项，不预称 KMI、签名三选一不得默认）；② ★备份整镜像 + 异地快照（当前唯一需用户拍板项）；③ 绑镜像哈希的探针单独授权。探针 **NO-GO**、全部产物 UNVERIFIED 禁止刷写不变；本段不授权任何设备动作。依据 [CONSISTENCY_V19_2026-12-24.md](docs/audit/CONSISTENCY_V19_2026-12-24.md) V19-01/03/05/08。

## 2026-12-24 并行 NB：Nix 链回填（append-only，约 12:58 CST）

- **Nix 链增量（取代 ML「可写 store/A2/S-C 未闭合」口径）**：ME `flake.lock` 落仓并只读求值成功，MM 三修复（删失效 `boot.initrd.systemd.enable`、journald 新名、`loglevel` 去重至单个 7）后断言失败 3→2、余两条均为空钥同根 fail-closed；MD 定版 tmpfs 会话 store（xattr 阻塞根因实查，不伪造移除）；MO dropbear A2 substitute 本体执行成功，身份 `SC_IDENTITY_READY_RUNTIME_NOT_RUN`（pin 2026.95、src 与上游 tarball 967/967 逐文件相同、bundled libtom 排除法成立），**非 `SMOKE_PASS_T5`**，runtime `-V`/`-h`（A4）与 reproducibility（A5）未跑。依据 [FLAKE_FIX_MM_2026-12-24.md](docs/nixos/FLAKE_FIX_MM_2026-12-24.md)、[NIX_WRITABLE_STORE_MD_2026-12-24.md](docs/nixos/NIX_WRITABLE_STORE_MD_2026-12-24.md)、[DROPBEAR_A2_MO_2026-12-24.md](docs/nixos/DROPBEAR_A2_MO_2026-12-24.md)。
- **busybox**：MF 实证 pin 默认动态链接、裸拷不成立；MU 已获取 `pkgsStatic.busybox` 1.37.0 静态件（1 路径 substitute、applet 并集 15/15 缺失 0），但 `grep -E`/`od -An -tx1`/busybox `ip` 语法冒烟未实跑（无 qemu-aarch64），applet 存在 ≠ 语法已证，形态定版归接线批。依据 [BUSYBOX_STATIC_FETCH_MU_2026-12-24.md](docs/nixos/BUSYBOX_STATIC_FETCH_MU_2026-12-24.md)。
- **LSM 待拍板（新）**：MR 实证合并 `lsm=landlock,yama,bpf` 净效果为仅 bpf（+capability）、**SELinux 被禁用**（landlock/yama 未编译、死名静默忽略），非无害默认；候选 A `mkForce ["bpf"]`（与现净效果等效、建议项）/ B `mkForce []` / C `mkForce ["selinux" "bpf"]` 待用户拍板，未代选、未改构建输入，不得保留隐式默认。`root=fstab` 与探针打包禁词冲突，探针 cmdline 须与 stage2 分线定版。依据 [CMDLINE_DEFAULTS_MR_2026-12-24.md](docs/nixos/CMDLINE_DEFAULTS_MR_2026-12-24.md)。
- **无钥残余关闭**：MT 试装发现打包器默认调用可产无钥镜像，MV 已修复为三入口默认 require 唯一钥源、无 opt-out（自测 79/79、变异校验真能失败）；真实钥注入仍为用户动作，空钥 fail-closed 不变。依据 [PACKAGER_DEFAULT_REQUIRE_MV_2026-12-24.md](docs/nixos/PACKAGER_DEFAULT_REQUIRE_MV_2026-12-24.md)。
- **mdt/供给**：LQ 判在表七集（adsp/cdsp/modem/wpss/三 dtb）分段完整、编号跳号对应 `p_filesz==0` 空段，wcnss/slpi/spss1t 六源零供给仍未决；BO §6.4 推进，**R-070 仍 6/7 未满足**，分段完整 ≠ PAS/加载证明。依据 [MDT_COMPLETENESS_LQ_2026-12-24.md](docs/hardware/MDT_COMPLETENESS_LQ_2026-12-24.md)。
- **写面**：LP 闭源 DXE 实为 FV 内 54 件、blackbox/logfs 日志写面新登记，MJ 观测纪律已回填 runbook §12；RAM-only 零写入仍为目标表述、未证，SFN PASS 不替代 P-05M/探针授权。依据 [CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md](docs/boot-chain/CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md)。
- **回归（取代 KT 87/0/10）**：LV/MS 终跑约 12:52–12:56 CST **99 pass / 0 fail / 14 skip**（total 113，链接 1772→1798/0，证据哈希 57/0/1），时点量、SKIP 不折入 PASS、R-072 不关闭。依据 [CI_STATIC_CHECKS.md](docs/ci/CI_STATIC_CHECKS.md) LV 节。
- 三道未跨之门不变：① 候选 symvers CRC + protected 交集（本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍空 0 项，不预称 KMI、签名三选一不得默认）；② ★备份整镜像 + 异地快照（当前唯一需用户拍板项，LSM 为可延后子决策、不连带）；③ 绑镜像哈希的探针单独授权。探针 **NO-GO**、全部产物 UNVERIFIED 禁止刷写不变；本段不授权任何设备动作。依据 [CONSISTENCY_V20_2026-12-24.md](docs/audit/CONSISTENCY_V20_2026-12-24.md) V20-01/03/07/08。

## 2026-12-24 并行 NJ：FEC 抽样回填（append-only，约 13:03 CST）

- **FEC 抽样级实证（LX，取代 ML/NB 段「FEC 只登记哈希、
  未复算纠错」口径）**：LX 真实样本抽样复算（种子 `20261224`，每分区 4,096 种子随机+ 确定性边界层，实际 4,101–4,105/分区；6 super 分区经 sparse extent 读、2 dlkm 读独立 img；每分区 FEC 区全量重哈希与 EC checkpoint `fec_sha256` 8/8 相等为输入绑定）：8 分区全部 `PASS_SAMPLED_ONLY`，合计 **32,836 / 40,001,536 码字 parity 逐字节一致、零 mismatch**（product 4,105/20,004,864，余类推），exit 0、520.9 s。证明 LJ 公开格式模型（交织/parity 字节序/覆盖区=image+tree）与同版本官方样本生成端一致，样本 FEC 内容真实可复算、非随机填充。依据
  [AVB_FEC_SAMPLED_LX_2026-12-24.md](docs/recovery/AVB_FEC_SAMPLED_LX_2026-12-24.md)。
- **边界不变**：verdict 上限抽样级，`fec_verified=false` 不变（每分区 n≈4,096 对 0.1% 坏码字检出率约 98.3%、0.01% 约 33.6%；未抽 99.92% 码字未验证），不得置真、不得写成全量 FEC 有效；纠错恢复未对真实字节演练，全量 40,001,536 码字验证仍需向量化/C 实现、是否投入属决策事项。不证明信任根/U1 本机等同/ARB/可刷；G-D5 hashtree 部分已关闭（EC/LT）、FEC 仅抽样级，另一半包内 CRC/MD5 清单以 LU 判定为准，**G-D5 不整体关闭**；恢复骨干仍未成立，探针 NO-GO、UNVERIFIED 禁止刷写不变。
- 三道未跨之门不变：① 候选 symvers CRC + protected 交集
  （本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍空 0 项，
  不预称 KMI、签名三选一不得默认）；② ★备份整镜像 + 异地
  快照（当前唯一需用户拍板项）；③ 绑镜像哈希的探针单独授权。
  本段不授权任何设备动作；R-072 不关闭。

## 2026-12-24 并行 NM：T5/FEC 口径回填（append-only，约 13:05 CST）

> 本节为追加当前口径，不改写上方历史；与上方「非
> `SMOKE_PASS_T5`、runtime 未跑、busybox 语法未实跑」
> 及「FEC 未验/只登记哈希」表述冲突时以本节为准。
> 主机侧登记 only，未碰设备。依据一致性 V21
> V21-05/V21-06：[CONSISTENCY_V21_2026-12-24.md](docs/audit/CONSISTENCY_V21_2026-12-24.md)。

- **T5 通过（MX/ND，取代 NB 段登录链口径）**：MX 以
  qemu-aarch64 实跑 MU 静态 busybox 目标件（`--list`、
  `grep -E`、`od -An -tx1`、隔离 netns 内 `ip` 配置+
  回读全过）与 MO pin dropbear 2026.95 aarch64 目标件
  （`-V`/`-h` 含 `-D` 等必需旗标、server+dbclient+
  busybox ash 回环登录成功、错钥拒绝）；ND 按 EK §6
  裁定 **`SMOKE_PASS_T5`**，身份升级为
  `SC_IDENTITY_READY_RUNTIME_ASSERTED`（A4 已回填）。
  依据 [QEMU_AARCH64_SMOKE_MX_2026-12-24.md](docs/nixos/QEMU_AARCH64_SMOKE_MX_2026-12-24.md)、
  [DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md](docs/nixos/DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md)。
- **T5 边界不变**：无单次运行在 aarch64 目标件跑完
  SMK 全矩阵（权限负例/双钥/`command=` 在 x86 同版本件
  完成，等价性靠同版本+src 967/967 逐文件相同）；
  qemu-user 不证 ACK 内核/vendor 模块/UDC/gadget/NSS/
  devtmpfs/熵源；reproducibility（A5）仍 not-run；
  SMK-10 sk 仍 BLOCKED。**T5 ≠ stage1 SSH 就绪**：
  真实唯一钥源（用户动作）、T4 derivation、闭包裁剪/
  32 MiB 对照、设备通道均未关闭，空钥 fail-closed 不变。
  R-071 版本门子项关闭、残余降为运行时面（见
  RISK_REGISTER NM 节），不新增风险编号。
- **FEC 抽样级实证（LX/NJ，取代「FEC 未验」口径）**：
  8 分区全部 `PASS_SAMPLED_ONLY`，合计 **32,836 /
  40,001,536 码字 parity 逐字节一致、零 mismatch**，
  每分区 FEC 哈希与 EC checkpoint 8/8 相等（输入绑定）。
  依据 [AVB_FEC_SAMPLED_LX_2026-12-24.md](docs/recovery/AVB_FEC_SAMPLED_LX_2026-12-24.md)。
  边界：`fec_verified=false` 不变、未抽 99.92% 未验证、
  纠错恢复未演练、全量验证需向量化/C 决策；G-D5
  hashtree 部分关闭、FEC 仅抽样级、CRC/MD5 半以 LU
  判定为准，**G-D5 不整体关闭**，不证信任根/U1/ARB/可刷。
- 三道未跨之门不变：① 候选 symvers CRC + protected
  交集（本节实查 `artifacts/kmi-candidate-2026-12-24/`
  仍空 0 项，不预称 KMI、签名三选一不得默认）；
  ② ★备份整镜像 + 异地快照（当前唯一需用户拍板主项，
  研究包 MZ 429 条目同卷快照不满足异地）；③ 绑镜像
  哈希的探针单独授权。探针 **NO-GO**、全部产物
  UNVERIFIED 禁止刷写不变；本节不授权任何设备动作，
  本次追加致证据登记漂移、R-072 不关闭。

## 2026-12-24 并行 NU：蓝牙八轨/振动阴性/回归口径回填（append-only，约 13:51 CST）

> 本节为追加当前口径，不改写上方历史；与上方
> 「btqca orn 草案电压轨 TODO 未填」「LR 结论不预称」
> 及回归 99/0/14 表述冲突时以本节为准。主机侧登记
> only，未碰设备。依据一致性 V22 V22-05/V22-06：
> [CONSISTENCY_V22_2026-12-24.md](docs/audit/CONSISTENCY_V22_2026-12-24.md)。

- **蓝牙八轨实测填表（LR/NL，取代「电压轨 TODO
  未填」口径）**：LR 在同版本样本 dtbo `fragment@64`
  的 `bt_tuna`（`compatible="qcom,wcn7750-bt"`，与
  草案拟新增一致）实证八轨 supply/config，第九轨
  `bt-vdd-asd` 无 supply、btpower 缺失容忍；
  aon/rfacmn/dig 共用 S3B，轨集与上游 6750/7850
  实测不同、禁止整表照抄。NL 据此把 btqca 草案
  `qca_soc_data_wcn7750` 由空表填为八轨
  （`num_vregs=8`），binding 同步新增
  `vddrfa1/vddrfa2/vddipa2p2-supply` 三属性；
  checker `PASS_STATIC_ONLY`、自测 9/9。依据
  [BT_VREG_DT_LR_2026-12-24.md](docs/hardware/BT_VREG_DT_LR_2026-12-24.md)、
  [btqca-wcn7750-orn.md](patches-draft/btqca-wcn7750-orn.md)。
- **蓝牙边界不变**：八轨 `load_uA` 暂记下游
  btpower/DT 值 **0**，非上游 RPMh 模式投票，
  `TODO(onyx/NL)` 保留并**阻塞构建启用**，不得发明
  6750 类投票值；`regulator_set_load(0)` 行为、
  retention/fmd 关断对应、`bt_rf_clk1`≠susclk、
  UART oper speed/BD 地址仍未定。草案**未应用、
  未构建**，hmt20 禁用不变，蓝牙仍 L2/OUT，
  不得宣称蓝牙可用；U1 本机逐字节等同未证。
- **振动 XML 阴性（LB）**：样本 vendor 两份
  Haptics XML 全文（含注释）无任何文件名、
  `_RTP`/`.bin`/`firmware` 命中均为 0，无
  effect_id→文件名表；其为 Qualcomm 参数化波形
  合成 + 能力策略配置，KW 体量推断被证伪，
  拼名者不在 XML 层（KN 三选一全部存活）。
  KD 156/168 维持 `RENAMED-CANDIDATE` 不升级，
  **R-070 6/7 仍未满足**，振动 L2/OUT 不变。
  依据 [HAPTICS_XML_LB_2026-12-24.md](docs/hardware/HAPTICS_XML_LB_2026-12-24.md)。
- **回归口径（NG/NS，取代 99/0/14）**：NG 第八批
  接线后 NS 于 2026-12-24 13:08:37–13:10:03 CST
  实跑 **103 pass / 0 fail / 16 skip**（total 119，
  rc=0），相对链接 **1979 条 0 断裂**，证据哈希
  60/0/1（SKIP-LARGE 不折入 PASS）。依据
  [CI_STATIC_CHECKS.md](docs/ci/CI_STATIC_CHECKS.md)。
  计数为时点量、引用须带时点，R-072 不关闭；
  静态/合成 PASS 非构建/启动/KMI/恢复/真机验证。
- 本节不判定候选 KMI/签名三选一（不得默认），
  不改变三道门与决策队列口径；②★备份整镜像 +
  异地快照仍为唯一需用户拍板主项（同卷研究包
  不满足异地）。探针 **NO-GO**、全部产物
  UNVERIFIED 禁止刷写不变；本节不授权任何设备
  动作，本次追加致证据登记漂移、R-072 不关闭。

## 2026-12-24 候选ACK构建/KMI对比批更新
- ACK r15 checkout+stock/fragment两版构建完成（用户批准，host clang23 -j2 BTF开）：两版kmi-check均6339/6344 matched、missing 0、5个icc_* mismatch（counted_by工具链差异），KMI门FAIL-5未清零。
- fragment layout-neutral实证：相对stock零CRC变化、仅+46导出，8项全存活。关BTF口径被实测推翻（btf_type_tag，2971 mismatch）。
- 清零需r510928工具链另行批准或counted_by强制关复核；protected/CFI/运行时/探针门禁不变。报告docs/kernel/KMI_CANDIDATE_BUILD_2026-12-24.md，未碰设备，产物UNVERIFIED禁止刷写。

## 2026-12-25 晨批量记账（主机侧，未碰设备；append-only）

- **FAIL-5 清零（CRC 层）**：用户批准下载官方 Android clang r510928（clang 18.0.0，与原厂一致，`CONFIG_CC_HAS_COUNTED_BY` 消失）重建 ACK r15 stock/fragment 两版（BTF 开、6344 白名单）：两版均 **3905/3905 matched、0 mismatch、0 missing**，kmi-check **PASS 6344/6344**；5 个 icc_* CRC 恢复原厂值，`module_layout=0x4e276f37`；fragment 相对 stock 仍仅 +46 导出、layout-neutral 不变。symvers：stock-r510928 SHA256 `8e168b7f…19f2`、fragment-r510928 `1a51dd9c…8b10`（`artifacts/kmi-candidate-2026-12-24/`，旧 symvers 未覆盖）。只关闭工具链口径；签名三选一（工作假设 (a) 保留 protected 表、未改表、待定版）、CFI type-id、运行时可加载未关闭。
- **Image+CFI**：fragment 版 `make Image` EXIT:0，Image 36,125,184 B SHA256 `53299cab…87e7c9`，header text_offset=0、magic ARMd；CFI 相关 config 与 stock 全同（`CFI_CLANG=y`、CFI_PERMISSIVE 关、`LTO_NONE=y`、`SHADOW_CALL_STACK=y`、`MODULE_SIG_PROTECT=y`），System.map 有 cfi_handler。配置一致≠CFI 运行时兼容已证。
- **UKI v1**：stage1 busybox+dropbear 真件、真实公钥注入，initrd 2,313,248 B `3368d594…709df`，UKI 38,537,216 B `c28d78cd…d167d`，accept-uki **ACCEPT_STATIC_ONLY**（21 项全 PASS），cmdline 含 pstore 双 guard token。无 vendor 模块，仅登录骨架。
- **L0 闭包 63（v2）**：dwc3-msm/ufs_qcom+phy-niobe/充电遥测/按键根，闭包 63 件全 vendor_boot 未签名、OUT 零进入；3,703 条导入 CRC mismatch 0、缺提供方 0，protected 交集 0。initrd v2 4,102,875 B `5a310c5b…28522c`，UKI v2 40,326,656 B `c93bd33d…ebe6`，ACCEPT_STATIC_ONLY。依据 [L0_MODULE_SET_2026-12-25.md](docs/kernel/L0_MODULE_SET_2026-12-25.md)、[L0_RUNTIME_PREREQ_2026-12-25.md](docs/kernel/L0_RUNTIME_PREREQ_2026-12-25.md)。
- **v3 供应商 89**：补供应商根 19、闭包 89 件/9,534,904 B，4,870 条导入 CRC mismatch 0、protected 交集 0，`PASS_STATIC_ONLY`；initrd v3 4,580,722 B `a8881c8b…afea10`，UKI v3 40,804,352 B `bb7795d7…ab55d`，ACCEPT_STATIC_ONLY；init 含 deferred 重试与 binding.log 双快照。依据 [L0_SUPPLIER_CLOSURE_V3_2026-12-25.md](docs/kernel/L0_SUPPLIER_CLOSURE_V3_2026-12-25.md)。
- **phy 缺失已解释**：`phy-msm-snps-hs` 接受缺失、不补件不内建——样本全集无此 .ko、原厂/候选 config 均未内建、DT 无 femto 节点、本机 HS PHY 为 eUSB2 已在闭包内，softdep 仅排序提示且本项目 insmod 不消费。从未决残余降级为已解释缺失，不再阻塞 L0 探针准备。依据 [PHY_MSM_SNPS_HS_2026-12-25.md](docs/kernel/PHY_MSM_SNPS_HS_2026-12-25.md)。
- **三门状态**：①候选 KMI CRC 层已闭合，残余签名定版+CFI/运行时未验；②★整镜像/userdata 备份+异地快照未完成（同卷研究包不算异地）；③绑哈希 RAM-only 探针单独授权未给。探针 **NO-GO**，全部产物 UNVERIFIED 禁刷，未碰设备。专有 .ko/Image/UKI/initrd 不入研究包，仅文本/元数据入包。

## 2026-12-25 ★备份/异地/userdata 批量记账（append-only）

- **★A 集采集完成**：经用户打通的 Termux SSH 通道只读采集（未写设备，槽 `_a`，电量 71%），当前槽启动链 7/7 整镜像存 `backups/star-2026-12-25/`，字节数与分区容量逐件相等，`MANIFEST.sha256` 复算 10/10 OK；boot_a `b1bfa462…dd7`、vendor_boot_a `3e8ab871…e7a`、recovery_a `09f9aa5d…02f`、dtbo_a `f95ac015…668`、init_boot_a `c25e82da…4b3`、vbmeta_a `1ba85e86…9f2`、vbmeta_system_a `0c2c9cd8…b19`；boot/vbmeta 设备端二次哈希与 VM 副本一致。依据 [STAR_BACKUP_EXECUTION_PACKAGE_2026-12-25.md](docs/recovery/STAR_BACKUP_EXECUTION_PACKAGE_2026-12-25.md)。
- **B 集仅哈希登记**：persist `6753b29f…aaf`、modemst1 `e00a43a3…5e0`、modemst2 `f45d3631…bde`、fsg `e040d515…ef0`、fsc `30e14955…b58`；内容未进 VM，用户侧加密备份未勾选，★未齐。
- **异地 Drive 加密快照完成**：A 集+研究包 496 条目归档（未加密 112,902,960 B `0a0248b4…9822`）经 gpg AES256 对称加密为 112,903,075 B `c4810f07…854c`，上传用户 Google Drive 私有（shared=false），回读下载大小与 SHA256 逐字节一致，验证副本与未加密 tar 已删，本地 A 集原件保留。解密口令单独保管、未入 chat/记忆/包；口令单副本风险已提示用户抄存。依据 [OFFSITE_SNAPSHOT_PREUPLOAD_2026-12-25.md](docs/recovery/OFFSITE_SNAPSHOT_PREUPLOAD_2026-12-25.md)。
- **userdata 清单与采集停滞**：只读清单完成，核心不可替代集约 4.89 GiB/6,329 文件（DCIM 4.64 GiB、Pictures 259 MiB、Documents 3.3 MiB），Download 10.21 GiB 可选、Android 应用数据 42.1 GiB 默认排除；内容未采。经移动数据+VPN 中继采集耗流量，用户已批准核心集加密采集但执行停滞/待续（速率未实测，推断 4–17 分钟），不得记为已备份。依据 [USERDATA_INVENTORY_2026-12-25.md](docs/recovery/USERDATA_INVENTORY_2026-12-25.md)。
- **三门状态**：①候选 KMI CRC 层已闭合，残余签名定版（工作假设 (a)）+CFI/运行时未验；②★A 集+异地快照已完成，残余 B 集内容用户侧备份+userdata 内容未采，★门未齐；③绑哈希 RAM-only 探针单独授权未给。探针 **NO-GO**，全部产物 UNVERIFIED 禁刷。备份成立不等于恢复已证。

## 2026-12-25 L1 WiFi 三文档批量记账（append-only）

- **L1 闭包 77 件**：根 qca_cld3_wcn7750/cfg80211/mac80211/icnss2 等，闭包 77 件/40,315,306 B，与 L0 v3 重叠 49 件、增量 28 件；6,410 条导入 CRC mismatch 0、缺提供方 0，protected 交集仅 rfkill 15+libarc4 2（假设 (a) 下原厂签名件拒载，须候选替代件，cfg80211 导入 7/7、libarc4 2/2 覆盖且 CRC 相等，本体/precedence 未验）。固件已供给 bd_o10u/wpss.mdt+12 分段等，未决五件（athwlan/athsetup 等）六源无同名。依据 [L1_WIFI_CLOSURE_2026-12-25.md](docs/kernel/L1_WIFI_CLOSURE_2026-12-25.md)。
- **DT/WPSS 实证**：本机 WiFi 是 icnss2 集成路径非 cnss2/PCI（PCIe 基座 disabled、无 cnss 节点）；`qcom,wcn7750` 五轨供应商引用全解析（load 全 0、投票未知），WPSS remoteproc（`qcom,tuna-wpss-pas`，wpss.mdt）加载链结构已证、PAS/TZ 接受度与 glink/WLFW 运行时未证。依据 [L1_WIFI_DT_WPSS_2026-12-25.md](docs/kernel/L1_WIFI_DT_WPSS_2026-12-25.md)。
- **PAS 补入+cnss2 裁剪**：`qcom_q6v5_pas` 原不在 77 件内，补入 +4 件；裁 cnss2 根 -6 件；推荐 L1 组镜像基线 **75 件/38,573,538 B**，5,884 条导入 CRC mismatch 0、protected 交集不变。裁剪为按本机 DT 的推断，运行时按名请求 cnss2 则回滚。依据 [L1_WIFI_PAS_TRIM_2026-12-25.md](docs/kernel/L1_WIFI_PAS_TRIM_2026-12-25.md)。
- **晨间总结**：[MORNING_SUMMARY_2026-12-25.md](docs/MORNING_SUMMARY_2026-12-25.md) 一页汇总三门/残余/待拍板（签名定版、B 集、userdata WiFi 采、探针两段授权）。L0 未通过前不进 L1，探针 **NO-GO**，UNVERIFIED 禁刷不变。

## 2026-12-25 L2蓝牙/btqca构建/L1显示触控/音频预备批量记账（append-only）

- **L2 蓝牙预备**：候选 config BT/BT_QCA/BT_HCIUART+QCA/RFKILL/LIB_ARC4 全 =m，蓝牙栈可由候选自建模块提供，绕开假设 (a) 下原厂 bluetooth 54+btqca 5 protected 拒载面及 device_find_any_child 导入面，不依赖签名三选一定版；固件 ornbtfw10/ornnv10 已供给（TLV 路径用 .tlv 件勿混 .mbn），hmt20 禁用不变。八轨 load 推荐首版填下游值 0+TODO，不发明投票值。L2 未立项。依据 [L2_BLUETOOTH_PREP_2026-12-25.md](docs/hardware/L2_BLUETOOTH_PREP_2026-12-25.md)（SHA256 `4be2dd36…89ea`）。
- **btqca 草案编译验证**：独立 worktree 应用草案 diff（4 文件 +82/−1），r510928 构建 btqca.o/hci_qca.o W=1 rc=0 无警告，strings 实证 orn 模板/qcom,wcn7750-bt/八轨入目标文件；手动 modpost rc=0 零 undefined，btqca.ko 470,736 B `b82a71fa…88b7`、hci_uart.ko 2,112,952 B `6a8b648b…020`，__versions CRC 对 fragment symvers mismatch/缺失 0；dt_binding_check rc=0。只证编译/modpost/binding 静态通过，未签名、load_uA TODO 阻塞不变，草案未进主候选。依据 [BTQCA_WCN7750_BUILD_2026-12-25.md](docs/hardware/BTQCA_WCN7750_BUILD_2026-12-25.md)（SHA256 `8b3f5d89…0fff`）。
- **L1 显示/触控闭包**：符号闭包 93 件/14,497,912 B（91 vendor_boot+2 vendor_dlkm，全未签名），与 L0 v3 重叠 56、增量 37 件；5,545 条导入 CRC mismatch 0、protected 交集 0，假设 (a) 下无拒载件。本机面板 o10u_42_02_0a 身份已证、触控双供固件+THP ini 全 SUPPLIED；阻塞：触控选份 tm/csot 与 strap 电平未证（禁试错加载）、默认面板选择机制未证、msm_drm 四 token 未决、DT 供应商 dispcc_tuna/spi_msm_geni 真增量未补。L0 未通过前不进 L1。依据 [L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md](docs/kernel/L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md)（SHA256 `3c33b4b9…85fdb`）。
- **音频预备**：闭包并集 63 件，CRC/protected 继承全集零面结论，aw882xx_acf 内嵌 monitor 与 sipa.bin 供给实证、adsp mdt 分段完整；H-PD-2 仍 BLOCKED，主阻塞收窄为用户态 pd-mapper/adsprpcd 证据全缺，另 aw PID/ACDB 选套/hal_monitor 运行时未定。音频保持 L2 OUT，L0 静音不变。依据 [AUDIO_PREP_2026-12-25.md](docs/hardware/AUDIO_PREP_2026-12-25.md)（SHA256 `500e949d…cc21`）。
- **三门状态不变**：①KMI CRC 层闭合，残余签名定版+CFI/运行时未验；②★A 集+异地完成，残余 B 集内容+userdata 内容未采；③探针单独授权未给。探针 **NO-GO**，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 L2蓝牙/btqca构建/L1显示触控/音频预备批量记账（append-only）

- **L2 蓝牙预备**：候选 config BT/BT_QCA/BT_HCIUART+QCA/RFKILL/LIB_ARC4 全 =m，蓝牙栈可由候选自建模块提供，绕开假设 (a) 下原厂 bluetooth 54+btqca 5 protected 拒载面及 device_find_any_child 导入面，不依赖签名三选一定版；固件 ornbtfw10/ornnv10 已供给（TLV 路径用 .tlv 件勿混 .mbn），hmt20 禁用不变。八轨 load 推荐首版填下游值 0+TODO，不发明投票值。L2 未立项。依据 [L2_BLUETOOTH_PREP_2026-12-25.md](docs/hardware/L2_BLUETOOTH_PREP_2026-12-25.md)（SHA256 `4be2dd36…89ea`）。
- **btqca 草案编译验证**：独立 worktree 应用草案 diff（4 文件 +82/−1），r510928 构建 btqca.o/hci_qca.o W=1 rc=0 无警告，strings 实证 orn 模板/qcom,wcn7750-bt/八轨入目标文件；手动 modpost rc=0 零 undefined，btqca.ko 470,736 B `b82a71fa…88b7`、hci_uart.ko 2,112,952 B `6a8b648b…020`，__versions CRC 对 fragment symvers mismatch/缺失 0；dt_binding_check rc=0。只证编译/modpost/binding 静态通过，未签名、load_uA TODO 阻塞不变，草案未进主候选。依据 [BTQCA_WCN7750_BUILD_2026-12-25.md](docs/hardware/BTQCA_WCN7750_BUILD_2026-12-25.md)（SHA256 `8b3f5d89…0fff`）。
- **L1 显示/触控闭包**：符号闭包 93 件/14,497,912 B（91 vendor_boot+2 vendor_dlkm，全未签名），与 L0 v3 重叠 56、增量 37 件；5,545 条导入 CRC mismatch 0、protected 交集 0，假设 (a) 下无拒载件。本机面板 o10u_42_02_0a 身份已证、触控双供固件+THP ini 全 SUPPLIED；阻塞：触控选份 tm/csot 与 strap 电平未证（禁试错加载）、默认面板选择机制未证、msm_drm 四 token 未决、DT 供应商 dispcc_tuna/spi_msm_geni 真增量未补。L0 未通过前不进 L1。依据 [L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md](docs/kernel/L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md)（SHA256 `3c33b4b9…85fdb`）。
- **音频预备**：闭包并集 63 件，CRC/protected 继承全集零面结论，aw882xx_acf 内嵌 monitor 与 sipa.bin 供给实证、adsp mdt 分段完整；H-PD-2 仍 BLOCKED，主阻塞收窄为用户态 pd-mapper/adsprpcd 证据全缺，另 aw PID/ACDB 选套/hal_monitor 运行时未定。音频保持 L2 OUT，L0 静音不变。依据 [AUDIO_PREP_2026-12-25.md](docs/hardware/AUDIO_PREP_2026-12-25.md)（SHA256 `500e949d…cc21`）。
- **三门状态不变**：①KMI CRC 层闭合，残余签名定版+CFI/运行时未验；②★A 集+异地完成，残余 B 集内容+userdata 内容未采；③探针单独授权未给。探针 **NO-GO**，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 NixOS minimal/stage1接线批量记账（append-only）

- **NixOS minimal 断言清零**：公钥单源落地——新建真源 `nixos/hosts/onyx-minimal/authorized-keys.txt`（SHA256 `458d1e23…6892`，真实公钥 `muse-<termux-host>`，与探针 initrd 同钥，私钥未入仓），`authorized-keys.nix` 降为转发层；便携 Nix 2.36.1 求值 1534 条断言失败 **2→0**（余 2 条既有 UNVERIFIED 警告），toplevel drvPath 求值成功。可达子集 aarch64 dropbear 2026.95+busybox 1.37.0 substitute 构建 rc=0。依据 [NIXOS_MINIMAL_BUILD_2026-12-25.md](docs/nixos/NIXOS_MINIMAL_BUILD_2026-12-25.md)（SHA256 `8c3e6cc0…dcb6`）。
- **全构建不可达**：toplevel dry-run 244 derivations 待建+408 paths 待拉（428 MiB/解包 1.6 GiB）；本机无 aarch64 builder（platform mismatch 实测）、tmpfs/内存上限、且建成也只是 generic 内核+占位 rootfs 证明不了启动。推荐等 aarch64 原生/远程 builder，无 builder 前不强行全构建。
- **stage1 单源接线**：`package-probe-image.py` 三入口省略 `--authorized-keys` 时默认读仓内真源 txt，显式路径优先，真源缺失 fail-closed；自测 **79/79 PASS**，真源去注释与现用公钥逐字节相等。未重组 UKI，v3 哈希 `bb7795d7…55d` 不变；预期漂移：v3 内钥为纯钥行、真源含 2 行注释，现无 flag 对 v3 跑 accept-uki 仅 L3 字节项 FAIL（钥相同），下次重组注入真源全文转绿并重新登记哈希，探针按 v3 授权须知此项。单钥警告保留，是否加备用钥待用户定。依据 [STAGE1_KEY_WIRING_2026-12-25.md](docs/nixos/STAGE1_KEY_WIRING_2026-12-25.md)（SHA256 `e647567e…cd06a`）。
- **三门状态不变**：①KMI CRC 层闭合，残余签名定版+CFI/运行时未验；②★A 集+异地完成，残余 B 集内容+userdata 内容未采；③探针单独授权未给。探针 **NO-GO**，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 V23 漂移修复（append-only）

- 4 份关键文档（探针授权包/P-04/签名 OE/sign-file 合成）已补入双索引；研究包指针更新至 513 条目/`851c3d42…1355`；authorized-keys.nix 新哈希 `c0a32081…a95a` 已登记；offsite SHA256SUMS 已追加加密件行。
- 三门不变：①KMI CRC 闭合残余签名定版+运行时；②★A 集+异地完成残余 B 集+userdata；③探针绑哈希授权未给。NO-GO，UNVERIFIED 禁刷。

## 2026-12-25 传感器/指纹/NFC预备+V23修复批量记账（append-only）

- **传感器/指纹/NFC 预备**：闭包实算传感器 29 件/2.11 MB（拖入音频 Q6 组，与 H-PD-2 同链）、指纹 5 件/238 KB（全 vendor_boot）、NFC 26 件/1.94 MB（拖入 TEE 簇+签名件 nfc/rfkill），并集 42 件/2.89 MB；唯一 protected 拒载面为原厂 rfkill，须候选替代件（同 L1 WiFi 口径），传感器/指纹零拒载面。供给新实证：odm SSC 配置 74 条，IMU icm4x6xx/lsm6dsv、磁力计 mmc56x3x/qmc6308、光线 tsl2522、SAR aw963xx 双供可枚举；指纹 Goodix FOD+jiiov 双 HAL；NFC NXP nqnfc+libnfc-nxp+eSE 声明，qsn 选份与 SN 型号未定。分级：传感器 L2 可预备（主阻塞 H-PD-2 pd-mapper/adsprpcd sensorspd+persist overlay）、NFC 单独立项后置、指纹排除不立项（TEE+闭源栈无供给路径）。依据 [SENSORS_FP_NFC_PREP_2026-12-25.md](docs/hardware/SENSORS_FP_NFC_PREP_2026-12-25.md)（92 行，SHA256 `20230276…ddf8`）。
- **V23 修复已落地**（本节确认）：4 关键文档入双索引、研究包指针 513 条目、7 根看板回填、offsite sums 补加密件；R-072 结构未关闭。
- **三门不变**：①KMI CRC 闭合残余签名定版+运行时；②★A 集+异地完成残余 B 集+userdata；③探针绑哈希授权未给。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 签名 (a) 定版回填

用户定版签名选 (a) 保留 protected 表（探针/L0，L1/L2 前再议 b/c），见 DECISION_LOG 同日节。三门①：KMI CRC 闭合+签名定版，残余运行时验证；②★残余 B 集+userdata；③探针授权未给。NO-GO/UNVERIFIED 不变。

## 2026-12-25 探针第一段授权（append-only）

用户 11:41 授权探针第一段 FD 单次 RAM-only（接受 userdata 残余，B 集已加密上云），仅第一段、第二段另行；暂无电脑/U盘，执行待主机+现场勾 P-05M/06/07/08。执行包 docs/boot-chain/PROBE_STAGE1_FD_EXECUTION_PACKAGE_2026-12-25.md。三门③：第一段已授权待执行。UNVERIFIED 禁刷不变。

## 2026-12-25 相机/基带/GPU/B集/签名/探针授权批量记账（append-only）

- **相机预备**：闭包 67 件/11,808,480 B（vendor_boot 65+vendor_dlkm 2），缺提供方 0，全 vendor 未签名、签名 (a) 下零拒载面（继承全集结论）。传感器型号可枚举：主摄 Sony IMX882（aac/ofilm 双供）、超广 OV08F、前摄 OV20B40（aac/sunny 双供），本机装配供未知；vendor+odm `lib64/camera/` 约 295 MB 为 CHI/ISP/3A 闭源栈，ICP 固件选份未知。分级：RAW 抓取单独立项后置（主线 camss 无 SM8735），可用相机排除不预承诺。依据 [CAMERA_PREP_2026-12-25.md](docs/hardware/CAMERA_PREP_2026-12-25.md)（73 行，SHA256 `87a85d01…228be`）。
- **基带/蜂窝预备**：并集 77 件/14,788,664 B（数据面 IPA/rmnet 63、控制面 QMI/QRTR 18、MPSS PAS 25、MHI 29），全 vendor 未签名、protected 零拒载面（继承全集结论）；本机 PCIe 基座 disabled，MHI 疑超集噪声，通路（SMD/glink vs MHI）立项先裁决。MPSS 固件在 MODEM-FW 独立分区（530 文件/112 MB）；用户态全 Android 形态，Linux 无对应供给；`rmtfs` 清单命中 0，NV 远程文件服务形态未知。分级：只读枚举单独立项前置、移动数据后置、语音/IMS/紧急呼叫排除；维持 L0/L1 OUT。依据 [MODEM_CELLULAR_PREP_2026-12-25.md](docs/hardware/MODEM_CELLULAR_PREP_2026-12-25.md)（79 行，SHA256 `9c4b277c…7ae76`）。
- **GPU Adreno 825 预备**：Mesa pin 26.3.3 后端启用面零差集，缺口只在设备表无 825 条目（主线 27.0 开发线有、无 27.x tag）；kgsl 闭包 55 件、图形全集 88 件/约 17.46 MB，`msm_kgsl.ko` 只在 vendor_dlkm、`gpucc-tuna.ko` 只在 vendor_boot 须两集合并；`gen80600_gmu.bin` 本体已供给（88,964 B），SQE/AQE 形态与 zap 预载未实证。A backport（单文件 +28 行，立即可做）vs B 等 release（不早于 2027-02）材料齐，M0 待用户拍板；aarch64 builder 与运行时全未验为阻塞。依据 [GPU_PREP_2026-12-25.md](docs/hardware/GPU_PREP_2026-12-25.md)（44 行，SHA256 `cdd735ce…a9f87`）。
- **B 集加密上云完成**：用户手机侧采集 persist/modemst1/modemst2/fsg/fsc，modemst1/2、fsg、fsc 哈希与登记一致，persist 为活文件系统哈希已变（`cf6b2d64…39d3`，属正常时点备份）；手机本地 gpg AES256 加密、解密流哈希一致，明文未落 VM，加密件 17,030,865 B SHA256 `a93832d2…5238` 已上传用户 Drive 私有（shared=false）并回读逐字节一致，VM 留加密件副本 `backups/bset-2026-12-25/`，口令仅存 VM（单副本风险，用户抄存待办），手机明文文件夹保留待用户确认删除。★残余仅 userdata 核心集（等 WiFi/USB）。
- **签名/探针授权确认**：签名 (a) 保留 protected 表已定版（探针/L0，L1/L2 前再议 b/c，见 DECISION_LOG）；探针第一段 FD 已授权（单次 RAM-only、接受 userdata 残余、第二段另行），暂无电脑/U盘待主机执行，执行包 [PROBE_STAGE1_FD_EXECUTION_PACKAGE_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_FD_EXECUTION_PACKAGE_2026-12-25.md)（SHA256 `c222df53…15e5f`），授权一页纸 [PROBE_STAGE1_FD_AUTHORIZATION_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_FD_AUTHORIZATION_2026-12-25.md)（SHA256 `531b2825…4afe`）。
- **三门**：①KMI CRC 闭合+签名 (a) 定版，残余 CFI/运行时验证；②★A 集+异地+B 集加密上云完成，残余 userdata 核心集；③探针第一段已授权待执行、第二段未授权。未执行前探针仍 NO-GO，UNVERIFIED 禁刷。

## 2026-12-25 电源/suspend/充电预备批量记账（append-only）

- **电源预备清单**：闭包实算 55 件 / 3,558,416 B（根 bq27z561/sc8581_sy6541/pm8941-pwrkey/MCA 栈/qti_pmic_glink，全 vendor_boot，缺提供方 0），全 vendor 未签名、签名 (a) 下零拒载面（继承全集结论，未逐件重跑）；闭包含快充/无线充策略件仅为符号拖入不等于启用，L0 只许只读遥测+guard，G-C 禁止项不变，无线充节点 disabled+support=0 排除。供给：三根双集在册、MCA 栈 vendor_dlkm 30+ 件，主线无对应（bq27xxx compatible 不匹配、sc8581/hl7603/MCA 无主线件）；battery-guard 须自研+合成测试，PD 经 ADSP charger_pd、MCA↔ADSP glink 启用方式未知。分级：充电遥测+guard L0 IN 预备就绪待上机标定（G-C2/G-C3，禁抄 3350 mV/yupei 数值）、P1 熄屏 idle L0 起 L1 验收、suspend-to-RAM L2/G6 单独立项默认禁用、快充 L2 末单独评审 OUT 不变、无线/反向充电排除。依据 [POWER_PREP_2026-12-25.md](docs/hardware/POWER_PREP_2026-12-25.md)（69 行，SHA256 `283d7ff8…694d1`）。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余 CFI/运行时验证；②★A 集+异地+B 集加密上云完成，残余 userdata 核心集（等 WiFi/USB）；③探针第一段已授权待主机执行、第二段未授权。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 SBOM 接线/manifest 转换批量记账（append-only）

- **manifest 转换**：SBOM.md §1–§4、§7.1、§7.3、§8、§11.1 条目转 `docs/ci/sbom-manifest.json` 68 条（SHA256 `ab0bf16d…bd0f`）；许可证只记实读 7 条、未读不填，证据等级/注记走 properties。§5 产物与增量登记未转防双登记漂移。
- **脚本+回归接线**：`generate-sbom.py` 自测 6/6→13/13（properties 透传、sha256 校验、负例）；`run-static-checks.py` 新增 `check_sbom()`（self-test/declared-inputs 两 PASS + CycloneDX schema SKIP 无离线校验器）。实跑 manifest+flake 产 69 组件、两跑字节一致（`4c5edddd…5e07`，临时件未入仓）。全套回归 **105 pass / 0 fail / 17 skip**（原 103/0/16），证据哈希 60/0/1、相对链接 2215/0。依据 [CI_SBOM_PREP_2026-12-25.md](docs/ci/CI_SBOM_PREP_2026-12-25.md) §6。
- **边界**：SBOM 只记录声明输入，不证明来源/许可证合规/完备；CI 未启用、公开边界/aarch64 builder 待拍板。三门不变，探针 NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 上游贡献预备批量记账（append-only）

- **上游预备清单**：可上游化 patch 按就绪度 U1–U5——U1 btqca WCN7750（mainline，就绪度最高，编译/modpost/dt_binding_check 全过，阻塞 load_uA=0 TODO+协议分支推断+无 Tested-by）、U2 Mu-Silicium 机型配置 compression-none（高，先 Issue 问 ABL 期望）、U3 BootShim text_offset/image_size（中，影响面未核先讨论）、U4 OnyxDtPublishDxe+SEC HOB（低，设计讨论+探针证据先行）、U5 Mesa 825 backport（不投 Mesa 上游，M0 选 A 后本地 overlay/nixpkgs）。建议顺序 U2→U1→U3→U5→U4。依据 [UPSTREAM_PREP_2026-12-25.md](docs/UPSTREAM_PREP_2026-12-25.md)（61 行，SHA256 `1f1d9891…0c44d`）。
- **门禁不变**：预备 only，未实际提交、未联系任何上游；对外发送/提交须用户逐项批准（账号、目标、文本版本、公开范围），不附专有二进制/设备标识，证据分级如实标注未真机测试。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余 CFI/运行时验证；②★残余 userdata 核心集（等 WiFi/USB）；③探针第一段已授权待主机执行、第二段未授权。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 LSM/SiPolicy 决策材料批量记账（append-only）

- **LSM A/B/C**：隐式默认 `lsm=landlock,yama,bpf` 净效果仅 bpf、SELinux 被禁用，且与探针 UKI v3 的 selinux(permissive)+bpf 不一致；推荐 A 显式 bpf-only（探针与 stage2 同选，第二段 UKI 重组时加 `lsm=bpf` 换哈希；第一段 FD 不跑内核不受影响）。未定版，拍板前不得宣称隐式默认无害。依据 [LSM_ABC_DECISION_2026-12-25.md](docs/nixos/LSM_ABC_DECISION_2026-12-25.md)（43 行，SHA256 `093ab926…433`）。
- **SiPolicy/pstore**：推荐探针两段用 A 介质纪律（P-04 已冻结，不作废已授权 FD 哈希）、B 禁用回调补丁留 FD 下次重建顺带落；pstore 双 guard 推荐定版（UKI v3 已含双 token，定版不改镜像不换哈希，代价为 ramoops 失败无事后日志等须明示接受）。两项均不阻塞第一段，须第二段 UKI 授权前定版。依据 [SIPOLICY_PSTORE_DECISION_2026-12-25.md](docs/boot-chain/SIPOLICY_PSTORE_DECISION_2026-12-25.md)（55 行，SHA256 `407b65b4…0ed`）。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余 CFI/运行时验证；②★残余 userdata 核心集（等 WiFi/USB）；③探针第一段已授权待主机执行、第二段未授权。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 备用钥双钥方案批量记账（append-only）

- **备用钥对已生成**：ed25519 `muse-onyx-spare`，公钥指纹 `SHA256:<redacted>`，私钥 VM `~/.ssh/muse_onyx_spare`（600，不入仓/镜像/设备/chat）；日常钥指纹 `SHA256:<redacted>`。现 UKI v3 `bb7795d7…55d` 未改、哈希不变，未碰设备。依据 [SPARE_KEY_DUAL_2026-12-25.md](docs/nixos/SPARE_KEY_DUAL_2026-12-25.md)（SHA256 `f32a19c0…653c`）。
- **故障域警告**：备用私钥与日常钥同在 VM，只防单钥损坏/误删，不防 VM 丢失；真备用须用户离线抄存（与异地/B 集口令同批待抄存）。
- **双钥注入设计**：下次重组时真源 `authorized-keys.txt` 追加备用公钥一行，三消费者（flake/stage1/探针打包）自动跟随、单钥警告消失；重组后 UKI 哈希必变须重新登记，第二段授权绑定新哈希不得沿用 v3；换钥演练待 L0 通过后，未演练前仅静态材料。
- **待用户定版**：是否启用双钥、备用私钥离线抄存方式。三门不变：①KMI CRC 闭合+签名 (a) 定版，残余 CFI/运行时验证；②★残余 userdata 核心集（等 WiFi/USB）；③探针第一段已授权待主机执行、第二段未授权。NO-GO，UNVERIFIED 禁刷。

## 2026-12-25 aarch64 builder 方案材料批量记账（append-only）

- **需求**：NixOS onyx-minimal toplevel 全构建（244 drv 待建、aarch64 原生；本机 x86_64 无 binfmt、内存不足）。公开免费优先，额度均待开通时按官方页复核，不作定版。
- **方案面**：GitHub Actions `ubuntu-24.04-arm`（公开仓标准 runner 免费，须公开仓、14GB 磁盘偏紧）；nixbuild.net（注册含 25 免费 CPU 小时、无需信用卡，须设硬上限防超额，构建内容经第三方）；Oracle Always Free A1（约 2 OCPU/12GB 待核，注册卡验证与容量抢占风险）；nix-community builder（仅受信任成员，不作主线）；本机 binfmt/qemu-user（慢且内存不足，仅冒烟）。
- **推荐**：首选 nixbuild.net 免费额度做首次 toplevel 全构建验证（零公开、零绑卡）；长期 GitHub Actions 公开仓 arm runner（须用户同意公开）；Oracle A1 作常驻备选。未开通任何账号、未上传构建内容，待用户拍板。依据 [AARCH64_BUILDER_OPTIONS_2026-12-25.md](docs/nixos/AARCH64_BUILDER_OPTIONS_2026-12-25.md)（21 行，SHA256 `f7a4a3ba…7a9e`）。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余 CFI/运行时验证；②★残余 userdata 核心集（等 WiFi/USB）；③探针第一段已授权待主机执行、第二段未授权。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 LSM/SiPolicy/pstore 定版（append-only）

- 用户 11:59 按推荐定版：LSM A 显式 bpf-only（探针/stage2 同选，下次重组加 `lsm=bpf` 换哈希重登记）、SiPolicy 探针期 A 介质纪律（B 留 FD 下次重建）、pstore 双 guard 定版（UKI v3 已含双 token，不改镜像不换哈希）。依据 DECISION_LOG 本日定版节。
- 三门不变：①KMI CRC 闭合+签名 (a) 定版残余运行时；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 登记漂移修正（伊蕾娜审阅，append-only）

- 顶层文档标题日期（2026-12-24）为创建日期，现行口径以各文件末尾 2026-12-25 追加节为准，标题不改、历史不覆盖。
- 五看板同文记账节为重复登记：指针以 RESEARCH_INDEX/EVIDENCE_INDEX 为准，PROJECT_STATUS/TASK_BOARD 只作状态摘要，CHANGELOG 只作一行流水；后续记账按此分工，不再同文复制。
- RISK 计数口径：编号至 R-072，「至少 72 条」为编号上限口径；RISK_REGISTER.md 本文件内出现的唯一编号 22 个，全量枚举不在本文件，引用计数须带此口径，不得称本文件登记 72 条。
- CONSISTENCY_V23 已入研究包，研究包指针更新至 529 条目（528+V23，含本批回填；整包哈希以当批汇报为准，取代 528 登记）。

## 2026-12-25 UKI v4 重组+伊蕾娜结论批量记账（append-only）

- **UKI v4**：LSM 定版后重组，仅三项变更（cmdline 追加 `lsm=bpf`、authorized_keys 真源全文 byte-equal、marker-4）；Image/89 件供应商闭包/stub 不变。UKI 40,804,352 B `c4c84aed…83f1b`，initrd `4c6dd6b6…f548`，accept-uki ACCEPT_STATIC_ONLY 17/17（v3 L3 预期 FAIL 转绿），SHA256SUMS 6/6。旧 v3 `bb7795d7…ab55d` 保留，第二段授权须绑 v4 新哈希。依据 [PROBE_UKI_V4_LSM_2026-12-25.md](docs/kernel/PROBE_UKI_V4_LSM_2026-12-25.md)（`e037a351…40a9`）。
- **伊蕾娜结论**：三线已接（mainline SM8735/Adreno 825、Mu-Silicium onyx、研究包审阅）；审阅漂移修正已落地（顶层日期口径/重复记账分工/RISK 计数口径/V23 入包），mainline 与 Mu-Silicium 两线结论待回，未回前不作已证引用。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 stage2 lsm+正午总结批量记账（append-only）

- **stage2 lsm=bpf 落地**：`nixos/modules/onyx-hardware.nix` 新增 `security.lsm = lib.mkForce [ "bpf" ];`（SHA256 `879beed8…9cc` → `74e99c6b…07c`，改前快照 `backups/stage2-lsm-2026-12-25/`）；求值复验合并 kernelParams 含 `lsm=bpf`（原 `lsm=landlock,yama,bpf`）、断言 1534/0、警告 2 既有，与探针 UKI v4 一致，两套形态并存问题配置层关闭。toplevel drvPath 被 workspace store xattr 写失败挡住未取得；全构建仍等 aarch64 builder。依据 [STAGE2_LSM_BPF_2026-12-25.md](docs/nixos/STAGE2_LSM_BPF_2026-12-25.md)（`1bdbbb44…a46bc`）。
- **正午总结**：[NOON_SUMMARY_2026-12-25.md](docs/NOON_SUMMARY_2026-12-25.md)（49 行，`d4da4c23…d9c07`）续晨间总结：上午签名 (a)/LSM/SiPolicy/pstore 定版、B 集上云、探针第一段已授权待主机、UKI v4、L1/L2 预备、伊蕾娜分担；三门与待拍板见该文。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 Mesa 825 overlay 草案批量记账（append-only）

- **Mesa 825 backport overlay 草案物化+求值**：`nixos/overlays/patches/mesa-825-backport.patch`（1,339 B，`4231f677…5f0`，单文件 +28 行）+ `nixos/overlays/mesa-onyx.nix`（729 B，`df04bfd9…88a`，新属性名 `mesa-onyx` 不覆盖 `mesa`）；未接线实证（flake/hosts/modules 零命中，onyx-minimal 不受影响）。便携 Nix 求值：version 26.3.3 同基线、patches 恰多一件、mesonFlags 逐字相等、drvPath 不同（cache miss 形态）；check-turnip-id 自检 10/10。依据 [MESA825_OVERLAY_DRAFT_2026-12-25.md](docs/hardware/MESA825_OVERLAY_DRAFT_2026-12-25.md)（`6315f933…984`）。
- **边界**：M0 未定版（A backport vs B 等 release 待用户拍板，2027-02 前推进）；求值只证差集形态，不证构建（aarch64 builder 缺位）/Turnip 枚举/渲染，G2 像素校验判定。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 CI 本地化批量记账（append-only）

- **CI 本地 cron 化静态回归**：`scripts/ci-local-cron.py`（`a1beb948…b321`）包装 run-static-checks，flock 防重叠（exit 75）、超时 exit 124、rc 透传、SUMMARY 解析、日志轮转 30 份+`latest.json` 原子更新；`docs/ci/onyx-ci.crontab.example`（`c955c53f…39d`）每日 04:17 示例。本 VM 无 crontab 命令，未安装、未启用外部服务。验证：自测 6/6 PASS，真实全量 rc=0、pass=107 fail=0 skip=17。依据 [CI_LOCAL_CRON_2026-12-25.md](docs/ci/CI_LOCAL_CRON_2026-12-25.md)（`cef9c4cf…d8`）。
- **边界**：只证主机侧静态/合成不变量，SKIP 不算 PASS；无异地冗余/PR 门禁/失败通知，公开仓/GitHub Actions 仍待 CI 公开边界拍板；日志在 backups/ 不入研究包。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性审计 V24 批量记账（append-only）

- **V24 轻量审计全绿**：证据哈希 60 PASS / 0 FAIL / 1 SKIP，静态回归 107/0/17、相对链接 2282/0 断裂；研究包实包 538 条目与双索引指针一致（V23-01/02 指针层关闭，R-072 结构仍未关闭），docs 284/284 双索引+入包（V23-04 关闭），UKI v4 `c4c84aed…83f1b` 与 FD img `64ae5dd9…31178` 复算与登记/授权绑定一致，V23-08 随 v4 关闭。依据 [CONSISTENCY_V24_2026-12-25.md](docs/audit/CONSISTENCY_V24_2026-12-25.md)（`20aa73b9…2d3a`）。
- **重复记账**：历史存量 25 条长行同现 ≥3 份看板，只报不删；近期分工已生效，无需专项清理。全绿为静态/文件级证据，不构成运行时验证。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 探针第一段预检演练批量记账（append-only）

- **预检合成演练完成**：`scripts/probe-stage1-preflight-synth.py`（`e1a675c9…f0ea`）预检门+观测判读，自测 23/23 PASS；10 类单项失败全拦（载荷哈希/字节、P-05M 零外接、P-06 电量≥50%、P-07 基线、P-08 记录者、单设备、槽位、指令恰授权三条、设备重大变化作废授权），判读与执行包 §4 一致（强=PASS 仅可申请第二段、中=评审、弱/缺复核=INCONCLUSIVE、Error=FAIL 不重试、未登记启动项=HARD_STOP）。真载荷只读复演 img 3,645,440 B `64ae5dd9…31178` 一致、acceptance ACCEPT_STATIC_ONLY 14/14。依据 [PROBE_STAGE1_PREFLIGHT_SYNTH_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_PREFLIGHT_SYNTH_2026-12-25.md)（`55ed5f66…63b`）。
- **边界**：只证逻辑与登记口径自洽，不证 ABL/UEFI/GOP/返回；未碰设备、未调用 fastboot/adb。第一段仍已授权待主机现场勾选执行，第二段未授权（绑 v4 哈希）。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 userdata 采集草案批量记账（append-only）

- **WiFi/USB 采集草案完成**：`scripts/userdata-collect-wifi-usb.py`（`34d0060a…3f78`）默认 dry-run 只打印计划，`--execute` 实测拒绝 rc=2，真执行须单独授权；核心集 DCIM+Pictures+Documents+Movies+Music（≈4.89 GiB），Download 可选勾选，Android 永远排除，relay transport 直接拒绝（移动中继已实证停滞）。WiFi 同局域网 rsync over SSH 文件级断点续传，USB `adb pull -a` 逐目录备选；收尾逐文件 `MANIFEST.sha256` + gpg AES256，明文不上传不入包，空间预检 ≥估算×1.2。合成测试 16/16 PASS。依据 [USERDATA_COLLECT_WIFI_USB_DRAFT_2026-12-25.md](docs/recovery/USERDATA_COLLECT_WIFI_USB_DRAFT_2026-12-25.md)（`d593006a…71fe`）。
- **残余**：Termux 无 /sdcard 权限，WiFi 路径真执行前须定 su 侧 rsync 或存储授权，`<LAN-IP>` 现场填，口令抄存先定；未碰设备、未采集。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集（草案就绪、待 WiFi/USB 执行）；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 下午总结批量记账（append-only）

- **下午总结一页纸落盘**：[AFTERNOON_SUMMARY_2026-12-25.md](docs/AFTERNOON_SUMMARY_2026-12-25.md)（51 行，`6a25bf9e…585a`），续正午总结，汇总正午后增量（stage2 lsm=bpf、Mesa overlay 草案、CI 本地化、V24 全绿、探针预检演练 23/23、userdata 采集草案 16/16、伊蕾娜多线分担与「等确认不停工」入技能），均为静态/合成证据、未碰设备。
- **待拍板合并清单（附推荐）**：真机三步顺序、口令/备用私钥抄存+双钥（推荐启用）、aarch64 builder（推荐 nixbuild.net 首验）、Mesa M0（2027-02 前推荐 A）、CI 公开边界（推荐暂不公开）、上游 U2 Issue 逐项批准、愿望清单/dsh-Go 确认；以该文为准。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 双钥 UKI v5 草案批量记账（append-only）

- **v5 草案实际组装完成（不替换 v4 绑定）**：相对 v4 仅双钥注入（日常钥 `5/MrKEz7…` + 备用钥 `govcmkiW…`，草案真源 397 B `9e7c19f8…74382`）+ marker `onyx-probe-5`；内核/89 件闭包/stub/cmdline（含 `lsm=bpf` 与 pstore 双 guard）/osrel 全同 v4。产物 `artifacts/probe-image-fragment-r510928-v5-dualkey-draft-UNVERIFIED/`：UKI 40,804,352 B `8195d082…59ab`，initrd 4,580,815 B（较 v4 +57 B），目录 SHA256SUMS 5/5。静态校验实跑：assemble-uki 21 项全 PASS、`key_count=2`、单钥警告消失，独立 accept-uki `ACCEPT_STATIC_ONLY` 17/17，marker 不匹配曾被校验器正确 REJECT。依据 [PROBE_UKI_V5_DUALKEY_DRAFT_2026-12-25.md](docs/kernel/PROBE_UKI_V5_DUALKEY_DRAFT_2026-12-25.md)（63 行，`6d806bbb…aa39`）。
- **边界**：真源 `authorized-keys.txt` 未动（仍单钥 `458d1e23…892e`），启用双钥待用户定版；v4 复算 `c4c84aed…83f1b` 未被触碰、第二段仍绑 v4，不得沿用 v4 授权执行 v5；备用私钥仍 VM 单副本待离线抄存。只证打包/注入形态，不证运行时双钥登录。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 builder 首验清单批量记账（append-only）

- **首验执行清单细化完成**：依据官方 getting-started 2026-12-25 抓取复核，注册含 25 免费 CPU 小时、无需信用卡、未启用 billing 不收费；专用 ECDSA P-384 钥，`eu.nixbuild.net` host key 钉法（指纹 `SHA256:EgDuMV3L…`），builders 参数换 `aarch64-linux` 条目 + `--max-jobs 0` + `builders-use-substitutes`。上传面实查：`nixos/` 仅 152K、flake 唯一输入 nixpkgs pin、树内无 firmware/.ko 本体、authorized-keys 只含公钥；私钥/口令/B 集/研究包永不进构建输入，设为执行前门。分级冒烟：admin shell 查额度起始值 → 官方形态小构建 → 单包 → toplevel 全构建（244 drv），逐级放行，额度过半未过半程即停。依据 [BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md](docs/nixos/BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md)（54 行，`58360f99…8fe`）。
- **回退与边界**：断开即停、不启用 billing 补额度、删钥即断访问、本地删专用钥+SSH 块完全回退，失败不改 pin/不更新 flake.lock；备选仍 GitHub Actions 公开仓 / Oracle A1。注册须用户拍板选型后本人完成，未注册、未上传；只证可构建不证可启动。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 上游 U2 草稿批量记账（append-only）

- **U2 onyx.toml Issue 草稿细化完成**：本地 Mu-Silicium 树 HEAD `96d84de`（浅克隆，发送前复核当日上游）；全仓 92 份机型 toml 中 78 份 `gzip`、13 份 `none`（Samsung 系 + vili），onyx 现值 `gzip`；`build_uefi.py:271-298` 按机型字段直接压缩、无 ABL 能力协商。推断 onyx 为模板默认值，已在草稿中标明为推断。依据 [UPSTREAM_U2_ONYX_TOML_ISSUE_DRAFT_2026-12-25.md](docs/UPSTREAM_U2_ONYX_TOML_ISSUE_DRAFT_2026-12-25.md)（111 行，`b696e467…7894`）。
- **草稿形态与门禁**：独立一事一帖英文 Issue（从草案 B 拆出），四问——gzip 是否有意/已测、单行 PR 还是等探针日志、回归范围是否扩至其他小米/高通机型、CI 静态检查形态；如实标注 host-side/static only、国行型号、UNVERIFIED，不附专有物料。维护者同意后单文件单行 PR（本地补丁 0003 `b01563cb…2935` 本体），不与 U3/U4 混 PR，不冒充 Tested-by。发送须用户逐项批准（账号/仓库/文本/公开范围）+ 发送前复核上游 HEAD 与 onyx.toml 现值（若已被改草稿作废）；与草案 A 顺序待定版，建议 U2 先行。未发送、未联系上游。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 L1 WiFi 固件复核批量记账（append-only）

- **五件供给复核完成（只清单）**：merged 交集表（370 行）五件仍各一行 `MISSING / ONYX-UNRESOLVED-AFTER-MERGED`；vendor/odm（6,196 行）+ 四独立镜像（2,313 行）+ wcn7750 清单（107 行）六源复扫仍无同名，未清单化来源（mi_ext/product/system/persist 等）不覆盖、不升级为真缺失。依据 [L1_WIFI_FIRMWARE_SUPPLY_RECHECK_2026-12-25.md](docs/kernel/L1_WIFI_FIRMWARE_SUPPLY_RECHECK_2026-12-25.md)（54 行，`8aded959…9828`）。
- **新定性与残余**：`config.ini` 在 qca_cld3_wcn7750.ko 内恰 1 处、只出现在日志文案「conflicts with config.ini (sub 20 MHz)」中，非独立路径串，从未决降为日志文案残留；athwlan/athsetup 各 1 处独立路径串（邻接 `pld_*` 符号）仍按潜在阻塞登记，wifi_module_param.ini 可能可选/运行时生成，qdss 推断拼名取 `_debug_v1/_perf_v1` 变体。三模块均无 MODULE_FIRMWARE 声明，请求真实性仍须运行时定性。已供给清单逐件在场复核一致，闭包外 Data.msc/wpss.qdb/regdb.bin 只登记存在性、不入闭包。R-070 仍未满足，未下载专有本体。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 btqca load_uA 复核批量记账（append-only）

- **公开依据复核完成**：本地 ACK 树 hci_qca.c 三表（WCN6750/6855/7850）load_uA 逐项复制零差异，形态为模板沿袭（推断）；onyx 八轨仅五轨有同名先例，vddrfa1/vddrfa2/vddipa2p2 无先例，照抄填不满。依据 [BTQCA_LOAD_UA_RECHECK_2026-12-25.md](docs/hardware/BTQCA_LOAD_UA_RECHECK_2026-12-25.md)（87 行，`090901af…8cc2`）。
- **语义与处置推荐**：probe 期 enable_count=0 不触发 DRMS；`drms_uA_update()` 首检 DT `regulator-allow-set-load`，未允许则 load 恒不生效；RPMh 只有 `get_optimum_mode`，load 只选模式档位不设电压/电流。填 0 最坏是物理轨汇总为 0 被选低功耗模式，风险集中于共用 S3B 的 aon/rfacmn/dig 三轨，运行时未证。维护者称此类值为 "made up numbers"，power-sequencer 系列明示新 consumer 不再设 load_uA；维持 0+TODO 与上游方向一致，阻塞由「构建启用」降为「L2 功能定版」，L2 先查八轨 DT 是否带 allow-set-load（当前未知）——若未带 TODO 可直接关闭，若带再做 0 vs 先例值对照。未改主候选/草案。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 触控固件选份复核批量记账（append-only）

- **选份映射静态解明**：样本 `nt38771_touch.ko`（1,037,816 B，`1c24cbbc…6353`）反汇编解明——`lcd_id-gpio1`（GPIO27）=value1、`lcd_id-gpio2`（GPIO46）=value2；日志判读 (0,1)=TM、(1,0)=CSOT、其余 Unknown；实际选名只看 value1：0→tm fw/ini，非 0→csot fw/ini（MP 同理），Unknown 组合不停机仍按 value1 选，复刻须保留并告警。依据 [TOUCH_FIRMWARE_SELECTION_RECHECK_2026-12-25.md](docs/hardware/TOUCH_FIRMWARE_SELECTION_RECHECK_2026-12-25.md)（49 行，`a6b29c37…183d`）。
- **阻塞降级与残余**：由「选份逻辑未知」降为「本机 GPIO27 电平一采即定」（只读电平或 dmesg `this panel is` 行，GPIO46 作反相校验）；42 供↔tm/csot 在采到电平前仍不得反推。`nvt_touch_vendor_read` 硬编码 `'4'`、`nvt_panel_vendor_read` 仅上报，均不参与选名；公开搜索仍无映射命中。未试错加载任何固件，L0 触控 OUT 不变。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 音频 H-PD-2 用户态复核批量记账（append-only）

- **口径修正**：「用户态件全缺」过时。pd-mapper 有 linux-msm 开源实现（读固件目录 JSON 注册表）；adsprpcd 已随 Qualcomm fastrpc 开源、Debian `fastrpc-support` 打包，手册明示 `adsprpcd audiopd adsp` / `sensorspd` / rootpd；hexagonrpc 为备选且给出 Android 路径映射模板；nixpkgs fastrpc 1.0.10 PR 2026-11-29 已提出（pin 内是否含未核）。依据 [AUDIO_HPD2_USERSPACE_RECHECK_2026-12-25.md](docs/hardware/AUDIO_HPD2_USERSPACE_RECHECK_2026-12-25.md)（35 行，`6fbb526f…d9358`）。
- **计账修正与残余**：charger_pd 不是 adsprpcd 实例，是固件内 PDR 服务；三 PD 问题拆为 PDR UP 时序 + FastRPC listener 两层，不再按「adsprpcd ×3」计。内核内 `QCOM_PD_MAPPER` 需 per-platform 静态域表，SM8735 无主线数据，回移植只是把注册表缺口换位置，不解 onyx。残余：onyx servreg JSON 清单定位+哈希、rfsa/ACDB 文件服务根对账、stock init 启动参数、DT fastrpc reserved-memory 核对、加载顺序定版。H-PD-2 仍 BLOCKED，阻塞降为「有件、无 onyx 数据」；音频 L2 OUT 不变。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 传感器 L2 预备复核批量记账（append-only）

- **闭包与条数更正**：五根重跑 29 件 / 2,106,208 B，missing 空，音频 Q6 组拖入复现，PD 裁剪要求不变；原清单「odm sensors/config 共 74 条」不成立，实数 **64 件**（vendor 3 件），原文档不覆盖、后续引用以 64 为准。依据 [SENSORS_L2_PREP_RECHECK_2026-12-25.md](docs/hardware/SENSORS_L2_PREP_RECHECK_2026-12-25.md)（76 行，`1f30e4a7…d593`）。
- **用户空间阻塞降级与残余**：pin `b0447f79…` 求值实测 libssc 0.4.4、iio-sensor-proxy 3.9 且 `-Dssc-support=enabled`（求值级，未构建未运行），hexagonrpc 0.5.0/qrtr 1.2/rmtfs 1.3 在 pin，pd-mapper/fastrpc 不在 pin；stock 链 `bin/sscrpcd`+rc、`bin/pd-mapper`、`bin/adsprpcd`、`sns_reg_config`、`libsns_registry_skel.so` 清单在册（参数/内容未采）。残余：H-PD-2 onyx 数据（servreg 注册表、sensorspd 参数、persist overlay 策略）、双供装配靠 SSC 枚举定版、闭包 PD 裁剪、pd-mapper derivation 与音频 L2 合并决策。传感器 L2 可预备、L0 OUT 不变。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 基带只读枚举预备复核批量记账（append-only）

- **闭包/供给复算一致**：四组 63/18/25/29、并集 77 件 / 14,788,664 B、缺提供方 0；来源拆分 38+39 是去重偏好口径（多件两处同名同大小），引用不得当供给结论。MODEM-FW 530 文件 / 112,090,096 B 口径成立（另 1011 目录行），modem.bNN 34 件；`rmtfs` 三清单命中仍 0，stock IPC 件（pd-mapper/qrtr-*/tftp_server 等）在册。依据 [MODEM_READONLY_ENUM_RECHECK_2026-12-25.md](docs/hardware/MODEM_READONLY_ENUM_RECHECK_2026-12-25.md)（97 行，`856c56ec…d30`）。
- **config 与用户态阻塞降级**：候选 fragment 与 stock 均 `CONFIG_QRTR/MHI_BUS/RMNET` 未设，控制面入镜像前须补 config 并走 fragment/KMI 复核，不得顺手加；DT 侧 mpss_region 205 MiB 已定版，MPSS 节点本体未核。pin 求值实测 modemmanager 1.24.2、libqmi 1.38.0、libmbim 1.34.0、qrtr 1.2、rmtfs 1.3、tqftpserv 在 pin（求值级），仅 pd-mapper 缺（与 H-PD-2 同一缺口）；「Linux 无对应供给」收窄为 Android HAL/RIL 栈无对应，pin 内有 rmtfs ≠ stock 用 rmtfs，引入即新设 NV 写面、须先定版。
- **只读枚举六门与三门不变**：通路裁决、NV 只读策略、射频不发射证明（枚举须先启动 MPSS、非被动观察）、脱敏口径、崩溃/回滚、config/DT 前置——缺一不开；基带 L0/L1 OUT、移动数据后置、语音/IMS 排除不变。①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备、未启动 MPSS。

## 2026-12-25 相机 RAW 后置清单复核批量记账（append-only）

- **闭包复算一致**：四根重跑 67 件 / 11,808,480 B，missing 空；工具按 L0-OUT 规则 REJECT 属预期拦截。依据 [CAMERA_RAW_DEFERRED_RECHECK_2026-12-25.md](docs/hardware/CAMERA_RAW_DEFERRED_RECHECK_2026-12-25.md)（58 行，`6f99b831…21b0`）。
- **供给计数两处归属更正**（原文档不覆盖，后续以复核为准）：`lib64/camera/` 238 件 / 166,738,996 B 是 vendor+odm 合计（vendor 132 + odm 106），非「vendor 238 件」；CAMERA ICP 固件 97 件 / 17,591,660 B 亦为合计（vendor 51 + odm 46）。三摄双供文件名在册，装配仍未知。
- **主线支持度与后置不变**：IMX882/OV08F/OV20B40 公开检索无主线驱动命中（无命中≠证明不存在）；主线 `ov08x40` 与 OV08F 不同传感器不得混同；MIPI CCS 仅理论路径标推断。camss 无 SM8735 资源不变，RAW 五前置缺一不开；RAW 单独立项 L2 后评估，可用相机排除。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 电源遥测标定预备复核批量记账（append-only）

- **复算一致**：闭包七根重跑 55 件 / 3,558,416 B 与登记逐件一致，problems 空；七根双集在册、大小与登记一致。battery-guard 合成复跑 47/47，阈值口径未漂移（45/50 策略占位、48/55 JEITA 锚点、3350 mV 锚点、3450/3600 占位、125 °C 禁混用）。依据 [POWER_TELEMETRY_CALIB_RECHECK_2026-12-25.md](docs/hardware/POWER_TELEMETRY_CALIB_RECHECK_2026-12-25.md)（65 行，`ab32c7f1…babd9c`）。
- **落地缺口与标定协议**：guard 只有合成模型+登记+草案，未进 NixOS 模块；L0 带 guard 须先物化服务单元，不得以合成模型宣称已防护。G-C2 双侧对照字段与判读门补齐（符号/capacity/温度偏差 >2 °C 收紧不放宽、23 区可读性、fail-closed）；G-C3 受控放电步骤补齐（5 V 限流有人值守、曲线低段定版、同批三处改+复跑）。
- **残余与三门不变**：供应商未知、charge_full 不自洽、MCA↔ADSP glink、fsa4480 定性、G-C2/G-C3 实测；遥测+guard L0 IN 待标定，suspend/快充 OUT 口径不变。①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 battery-guard NixOS 服务单元物化草案批量记账（append-only）

- **物化件（未接线）**：`nixos/modules/battery-guard.nix`（`ec7c2b8f…4de`）+ `nixos/modules/battery-guard.py`（`41308027…88b`）。`services.onyx-battery-guard` 选项、enable 默认 false、阈值经生成 JSON 传入、无 capacity-only 选项；守护轮询 `/sys/class/power_supply`，决策顺序与合成模型一致，动作词表封闭、永不写充电/JEITA/电量计状态，关机前快照落 StateDirectory。未接线实证：flake/hosts/既有模块零命中，onyx-minimal 不受影响。依据 [BATTERY_GUARD_SERVICE_DRAFT_2026-12-25.md](docs/hardware/BATTERY_GUARD_SERVICE_DRAFT_2026-12-25.md)（60 行，`4d9fbe4d…673`）。
- **双重防误武装与求值实测**：启用断言要求 `currentSignCalibrated=true` 显式声明（G-C2 未标定拒绝武装），`dryRun` 默认 true 首次启用只记录不 poweroff；断言另守 shutdownMv>3350、tempShutdown<55。便携 Nix 2.36.1 pin 求值：导入未启用断言 1534/失败 0、服务不存在；enable+标定 1539/0，ExecStart/Restart=on-failure/wantedBy 渲染正确；enable 未标定失败 1（G-C2 门拦截，预期）。守护 `--self-test` PASS 4 例，合成模型 47/47，ci-local 全量 109/0/17 rc=0。
- **边界与三门不变**：只证模块合并/断言门/脚本逻辑；不证构建（等 aarch64 builder）、sysfs 节点存在性/单位/符号（G-C2）、poweroff 与沙箱真机行为。阈值仍占位，G-C3 定版须三处同批改；守护与合成模型两份实现无机械同步检查，接线前评估单源化。①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 NFC 后置清单复核批量记账（append-only）

- **闭包复算一致**：三根重跑 26 件 / 1,942,730 B 与登记逐件一致，TEE 簇拖入复现；`nfc.ko` 不在 NZ 降级名单（命中 0），唯一拒载面仍原厂 rfkill（protected 15，替代件已证覆盖）。依据 [NFC_DEFERRED_RECHECK_2026-12-25.md](docs/hardware/NFC_DEFERRED_RECHECK_2026-12-25.md)（69 行，`99e0d0a4…9057`）。
- **新定性**：`stm_nfc_i2c.ko` 字符串实查为 ST ST21NFC 字符设备驱动，OF alias 仅 `st,st21nfc`，与 dtbo 节点 `qcom,sn-nci` 不匹配、绑不上（样本形态，本机 dtbo 本体不在本地、U1 未证）；stock `CONFIG_NFC=m` 但 `NFC_NCI/HCI/DIGITAL` 全未设，通路是 HAL 直开字符设备。清单双栈实证：odm 同时有 NXP 栈（nqnfc-service + nqx HAL）与 ST 栈（st21nfc HAL + libstnfc 两件），装配判别仍未知。固件计数补齐：qsn*.bin 18 件 / 1,069,412 B，选份规则仍未知，型号不得定版。
- **用户空间口径修正与后置不变**：pin 求值 neard 0.20 / libnfc 1.8.0 在 pin，但 neard 依赖内核 NCI 设备、stock 未开——有件 ≠ 可用；真通路二选一（补开 NFC_NCI+主线驱动 / 复刻字符设备 ioctl 桥）均未立项。维持单独立项后置、L0 OUT；开工前置（装配判别/绑定裁决/选份/szone 策略/通路定版）缺一不开。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 显示面板选择机制复核批量记账（append-only）

- **新结论**：选供由 ABL cmdline 决定。样本 `msm_drm.ko`（6,038,120 B，`083e5481…133b`，vendor_boot/dlkm 两副本相同）静态解码：模块参数 `msm_drm.dsi_display0=<面板节点名>:<configX>` 注册期解析存名称缓冲；`dsi_display_dev_probe` 有参数时按名在 mdp 节点下查找面板节点，找不到只报错置空、**不回退**；无参数时才走 dtbo `qcom,dsi-default-panel`（nt37801 参考面板）回退。驱动不读 strap/panel-id 选节点，与触控选固件链独立。依据 [PANEL_SELECTION_RECHECK_2026-12-25.md](docs/hardware/PANEL_SELECTION_RECHECK_2026-12-25.md)（70 行，`72dca86e…6251`）。
- **附带解码**：`mi_get_panel_id` 枚举 42 供→11、36 供→12，与 sysfs `panel_id=1` 不同命名空间；PA/PB 对应未解码不反推。
- **L1 含义与残余**：推荐 cmdline 显式带 `msm_drm.dsi_display0=qcom,mdss_dsi_o10u_42_02_0a_dsc_vid:config0`（本机值、全型号按个体生成），备选修正 default-panel；均未实施。L0 探针不加载 msm_drm 不受影响。本机真实 cmdline 未采集（采集包为 SUSFS spoof 值）、ABL 判供方式未知；阻塞降为「机制已明，L1 参数待定版 + cmdline 一采可证」。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性审计 V25 批量记账（append-only）

- **本线实跑全绿**：证据哈希 60 PASS / 0 FAIL / 1 SKIP；静态回归 109/0/17，相对链接 2398/0 断裂；研究包实包 560 条目 / 13,256,060 B / `613cd0ec…7b665`，双索引指针同为 560 不滞后，五看板与包内逐字节一致。依据 [CONSISTENCY_V25_2026-12-25.md](docs/audit/CONSISTENCY_V25_2026-12-25.md)（27 行，`87183abf…f0`）。
- **覆盖与绑定复算**：docs 302/302 在研究包内且入 RESEARCH_INDEX；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致，v5 草案未替换 v4。
- **观察**：EVIDENCE_INDEX 文件名仅命中 132/302，V24「未入双索引 0」为并集口径，后续勿称每份 docs 均入 EVIDENCE；重复记账存量仍 25 条、无新增同文复制，只报不删；V25 本批补收，R-072 结构仍未关闭。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 13 点阶段小结批量记账（append-only）

- **12:31 后增量汇总**：双钥 UKI v5 草案组装（不替换 v4 绑定）、builder 首验清单、U2 草稿、L1/L2 复核一轮（WiFi/btqca/触控 GPIO27/音频·传感器·基带/相机/NFC）、面板选择解明（ABL cmdline 决定）、battery-guard 物化、V25 全绿；研究包当时 561 条目并已同步伊蕾娜，她三线结论未回。依据 [SUMMARY_1300_2026-12-25.md](docs/SUMMARY_1300_2026-12-25.md)（51 行，`d9a71912…db0b`）。
- **关键路径与待拍板**：真机三步顺序不跳步（探针第一段 FD 已授权待主机→WiFi/USB 采 userdata 核心集→第二段 UKI v4 绑哈希授权+`panic=` 秒数）；口令/备用私钥抄存、双钥启用、builder、Mesa M0、CI 公开边界、上游 U2、愿望清单/dsh-Go 沿小结推荐待定。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希，v5 不得沿用）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 GPU kgsl 闭包复核批量记账（append-only）

- **闭包复算一致**：五根逐根重跑 msm_kgsl 55 件/9,557,896 B、msm_drm 79 件、gpucc-tuna 19、governor_msm_adreno_tz 28、governor_gpubw_mon 1，并集 **88 件/17,459,584 B**，missing/problems 空；kgsl∩drm=49，kgsl 独有仅 6 件，反向依赖命中 0。依据 [GPU_KGSL_CLOSURE_RECHECK_2026-12-25.md](docs/hardware/GPU_KGSL_CLOSURE_RECHECK_2026-12-25.md)（79 行，`a5f1b331…acff9`）。
- **来源/vermagic**：并集 vendor_boot 87 + vendor_dlkm 1（唯一 dlkm 件即 msm_kgsl.ko，本地样本 sha256 与清单一致），gpucc-tuna 只在 vendor_boot 且有 kera/sun 同族变体须精确取件；vermagic 两形态 77/11，11 件无 git 后缀恰为图形核心面整簇，登记勿按单形态过滤。
- **签名/固件面收窄与残余**：protected 降级名单 30 件与并集交集 0（名单层逐件核过，符号级仍继承全集）；msm_kgsl 字符串实查 alias 仅 `qcom,kgsl-3d0`、无 MODULE_FIRMWARE、gen80600 引用恰 1 处 gmu.bin（本体 88,964 B 在表），无 sqe/aqe/zap 名；并集固件引用 84 token 中 MISSING 69 绝大多数为他代残留/独立镜像预期，非 onyx 缺口。M0 待拍板、aarch64 builder、运行时全未验、SQE/AQE 形态未知。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 L0 89 件闭包复算复核批量记账（append-only）

- **复算一致**：25 根（供应商 19 + L0 根 6）闭包 **89 件 / 9,534,904 B**，problems/missing/OUT/variant 均空，自测 20/20；静态检查 `PASS_STATIC_ONLY`，导入 4,870、CRC mismatch 0、缺提供方 0、protected 交集双向 0，89 件全 vendor_boot 未签名、vermagic 单形态 89/89。依据 [L0_CLOSURE_RECHECK_2026-12-25.md](docs/kernel/L0_CLOSURE_RECHECK_2026-12-25.md)（38 行，`6f67cebc…d7ae`）。
- **逐件对账**：v3/v4 `l0-module-check.json` 的 load_order 与 modules 与复算完全相同；v3/v4/v5 staging 均 89 件 / 9,534,904 B，v5 未替换 v4 绑定。供应商先于消费者抽查全过。
- **残余与三门不变**：符号闭包 ≠ DT 供应商闭包，运行时 FDT 须含 dtbo 合并；`phy-msm-snps-hs` 缺失接受口径、arm_smmu 晚加载/CFI/glink 等未证。①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 KMI 签名 (a) 残余清单复核批量记账（append-only）

- **已闭合（静态）**：CRC 3905/3905、kmi-check 6344/6344；protected 506/unprotected 8,858 两表入档；vendor 面零命中、340 导出面（30 模块）+22 导入面定版；L0 89 件交集双向 0，(a) 对探针/L0 代价零；配置 `MODULE_SIG_PROTECT/CFI_CLANG` 与 stock 同口径。依据 [KMI_SIGNING_A_RESIDUAL_RECHECK_2026-12-25.md](docs/kernel/KMI_SIGNING_A_RESIDUAL_RECHECK_2026-12-25.md)（55 行，`5360ed90…04c4`）。
- **残余六项**：运行时拒载/CFI 未验；30 模块拒载长期清单（换样本重跑 NZ）；rfkill/libarc4 替代符号覆盖已证但 .ko 本体/precedence 未验；蓝牙靠 btqca 自建绕行、load_uA TODO；(b)/(c) 保留至 L1/L2 前（(c) 仅文件层合成验证）；R-064 运行时与 L1/L2 面仍开放，不得称签名门全关闭。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 恢复骨干清单复核批量记账（append-only）

- **本线实查**：官方同版包在位 10,781,814,919 B 与 PROVENANCE 一致（未重哈希全包）；★A 集 `sha256sum -c` **10/10 OK**；B 集加密件 17,030,865 B 复算 `a93832d2…5238`、异地加密件 112,903,075 B 复算 `c4810f07…854c`，均与登记一致，明文未落 VM、未解密、未读口令。依据 [RECOVERY_BACKBONE_RECHECK_2026-12-25.md](docs/recovery/RECOVERY_BACKBONE_RECHECK_2026-12-25.md)（61 行，`a0bb7516…ffd3`）。
- **缺口口径**：G-D5 已关闭（包内部自洽级，FEC 仅抽样）、G-D8 时点快照级关闭（496 条目时点，现增量未同步）、G-D3 大部关闭残余 userdata 核心集；G-D2 部分（官方包本体仍 VM 单副本）、G-D4 未演；G-D1 设备侧 ARB、G-D6 fastboot 通道、G-D7 U1 本机等同仍开放，☆双槽/GPT 快照未满足。RECOVERY_STATUS.md「B 集仅哈希」登记已被取代，待下批 append-only 回填。
- **结论与三门不变**：文件级就绪大幅推进，但通道零验证、实刷零次、★差 userdata、口令单副本——**恢复骨干仍未成立**，不得承诺刷官方包即可恢复。①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 RECOVERY_STATUS 漂移回填批量记账（append-only）

- **漂移回填完成**：[RECOVERY_STATUS.md](RECOVERY_STATUS.md) 584→626 行 append-only 新增「恢复口径漂移回填」节，取代其末节「B 集仅哈希、用户侧加密备份未勾选」过时登记：B 集加密上云完成（加密件 17,030,865 B `a93832d2…5238`、Drive 私有回读一致、明文未落 VM，残余口令抄存+手机明文待确认删）、★残余仅 userdata 核心集（中继停滞实证、等 WiFi/USB、草案已备）、异地快照 496 条目时点口径、G-D 缺口口径与三门状态同步至签名 (a) 定版/探针第一段已授权。依据 [RECOVERY_BACKBONE_RECHECK_2026-12-25.md](docs/recovery/RECOVERY_BACKBONE_RECHECK_2026-12-25.md)（61 行，`a0bb7516…ffd3`）。历史正文未回改。
- **结论与三门不变**：通道零验证、实刷零次——**恢复骨干仍未成立**，不得承诺刷官方包即可恢复。①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 UEFI FD 静态复核复跑批量记账（append-only）

- **复算一致**：FD 3,145,728 B `c3c51e90…e3f`、img 3,645,440 B `64ae5dd9…31178`，与登记及探针第一段授权绑定一致；既有 `acceptance-sec-hob.json` 未改动。依据 [UEFI_FD_STATIC_RECHECK_2026-12-25.md](docs/boot-chain/UEFI_FD_STATIC_RECHECK_2026-12-25.md)（30 行，`368f7678…b20`）。
- **复跑与附加核查**：`accept-onyx-image.py --fd … --require-dtb …` rc=0，`ACCEPT_STATIC_ONLY` 14/14 PASS，与既有记录逐项一致（header v4、非 gzip、`ARMd`、`text_offset=0`、`image_size=shim+FD`、DTB magic、FD 大小/哈希）；FD 内 `_FVH` 恰 1 处、`FvLength=0x300000` 与全长一致，img 内嵌 FD @0x1070 与独立 FD 逐字节相等，DTB magic 恰 1 处。
- **边界与三门不变**：只证打包形态自洽，ABL/SEC/HOB/GOP/返回全未验；第一段授权绑定仍有效待主机执行，第二段未授权。①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 UKI v4 静态复核复跑批量记账（append-only）

- **复算一致**：v4 目录 `sha256sum -c` 6/6 OK；UKI 40,804,352 B `c4c84aed…83f1b`、initrd 4,580,758 B `4c6dd6b6…f548`、Image `53299cab…87e7c9`，与登记及第二段授权绑定一致；公钥真源 `458d1e23…892e` 未变（仍单钥）。依据 [UKI_V4_STATIC_RECHECK_2026-12-25.md](docs/kernel/UKI_V4_STATIC_RECHECK_2026-12-25.md)（48 行，`f600c4ce…533`）。
- **accept-uki 复跑**：rc=0，`ACCEPT_STATIC_ONLY` 17/17 PASS，与既有 `accept-uki.json` 逐项一致；cmdline 96 B 含 `lsm=bpf`+pstore 双 guard，`.linux/.initrd` 节哈希与独立文件一致，initrd 140 条目、marker `onyx-probe-4` 恰 1 处，L0 闭包 89 件/9,534,904 B。
- **边界与三门不变**：只证打包形态自洽，不证 ABL/UEFI/内核启动/模块加载；v3 保留、v5 草案未替换 v4，第二段仍未授权绑 v4。①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 NixOS minimal 求值复跑复核批量记账（append-only）

- **复跑与登记一致**：便携 Nix 2.36.1、tmpfs 会话 store、`--no-write-lock-file`、pin `b0447f79…`；断言 1534/失败 0，合并 kernelParams `console=tty0 printk.time=1 root=fstab loglevel=7 lsm=bpf`，`security.lsm=["bpf"]`，警告 2（既有），hostPlatform `aarch64-linux`、stateVersion `25.11`；onyx-hardware.nix `74e99c6b…07c`、公钥真源 `458d1e23…892e`（仍单钥）复算一致，stage2 lsm 对齐未漂移、双钥 v5 未接线。依据 [NIXOS_MINIMAL_EVAL_RECHECK_2026-12-25.md](docs/nixos/NIXOS_MINIMAL_EVAL_RECHECK_2026-12-25.md)（36 行，`2fb7f2e8…00f`）。
- **残余与三门不变**：toplevel drvPath 仍被 workspace xattr 写失败挡住（`options.json` 处 EPERM，tmpfs store 未绕开）；只证配置合并/断言门，不证构建（等 aarch64 builder）/启动。①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 R-064 至 R-072 风险复核批量记账（append-only）

- **复核结论**：九条无一整体关闭；编号至 R-072、本文件唯一编号 22 个复算一致，不得称登记 72 条。依据 [RISK_R064_R072_RECHECK_2026-12-25.md](docs/risk/RISK_R064_R072_RECHECK_2026-12-25.md)（17 行，`0b19c1b2…ef84`），未改 RISK_REGISTER 正文。
- **因定版降残余**：R-064 签名 (a) 保留表（探针/L0 代价零，L1/L2 面+运行时拒载/CFI 仍开放）；R-067 SiPolicy 探针期 A 介质纪律（B 补丁留 FD 下次重建）；R-069 pstore 双 guard 定版已入 UKI v4（`panic=` 秒数待第二段授权附带）。
- **子项关闭与不变项**：R-065 只认 ACK r15、R-071 dropbear 版本门子项关闭（残余运行时面）；R-066 super 尾部禁用（GPT 仍缺）、R-068 变量 RAM 仿真但 logfs 写面未排除、R-070 供给 6/7 未满足、R-072 漂移结构未关闭（V25 全绿）。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 R-070 固件供给清单复核批量记账（append-only）

- **复算一致**：merged TSV 370 行 `fc18f085…342`、反向表 1,564 行、JSON/脚本哈希与登记一致，脚本 `--self-test` PASS；两输入 manifest 哈希与 JSON 登记一致，六源 7,102 件。依据 [FIRMWARE_SUPPLY_R070_RECHECK_2026-12-25.md](docs/risk/FIRMWARE_SUPPLY_R070_RECHECK_2026-12-25.md)（33 行，`fcfd6298…9ed`）。
- **口径漂移（只报不改）**：TSV/JSON/脚本仍为改判前形态（`MISSING` 296、子集 19），现行口径以 LM §7 为准（PID 八件 `SUPPLIED-EMBEDDED` 后 `MISSING` 288、子集 11）；脚本分类支持待集成批。
- **子集与验收**：子集 MISSING 11（WiFi 5 中 `config.ini` 已降日志文案、实质未决 10，athwlan/athsetup 潜在阻塞；远程 4；lt9611 装配未知、aw8697 NV 未知）；BO §6 仍 6/7（第 4 项部分：mdt 在表七集静态完整、三集零供给未决）。
- **判定与三门不变**：**R-070 仍未满足、不预关**，关闭须清单全闭+运行时加载实证。①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 分区 PL 门清单复核批量记账（append-only）

- **结论**：PL-01..09 无一整体满足，划区评审仍不可开；设计本体 ESP 1 GiB + linux 64 GiB 仍为设计取值。依据 [PARTITION_PL_GATES_RECHECK_2026-12-25.md](docs/recovery/PARTITION_PL_GATES_RECHECK_2026-12-25.md)（34 行，`8d31f1f3…e5c6`），主机侧只读复核、未实施。
- **子项推进三门**：PL-01 A 集 7/7+异地快照、B 集加密上云完成，残余 userdata 核心集/双槽仅 `_a`/口令单副本；PL-06 求值通+探针 initrd 4,580,758 B 实测，闭包体积仍等 aarch64 builder；PL-07 文件级就绪推进，通道零验证、骨干未成立。
- **不变五门**：PL-02 GPT 快照缺（R-004/R-066 不变）、PL-03 COW 峰值未测、PL-04 OTA 写入清单无真实样本、PL-05 FBE 未实测无演练输入、PL-08 待用户决策、PL-09 未授权（探针第一段授权不覆盖 GPT）。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 决策日志定版项复核批量记账（append-only）

- **用户拍板三项与现行产物一致**：签名 (a) 保留 protected 表（L0 交集双向 0、(b)/(c) 未实施、R-064 不整体关闭）；探针第一段 FD 单次授权（img 3,645,440 B `64ae5dd9…31178` 复算与绑定逐字相同，未执行、第二段未授权、v5 草案未替换 v4）；LSM A/SiPolicy 探针期 A/pstore 双 guard（依据文档哈希复算一致，stage2 `mkForce ["bpf"]` 已落地，SiPolicy B 未落）。依据 [DECISION_LOG_FINALIZED_RECHECK_2026-12-25.md](docs/audit/DECISION_LOG_FINALIZED_RECHECK_2026-12-25.md)（55 行，`f7d47ca0…edbb`），只报不改、未改 DECISION_LOG 正文。
- **设计定版未漂移**：路线层、L0 冻结、分区推荐档（仍设计取值、PL 无一满足）、官改/super 尾部/热管理/面板定版均生效；风险计数以唯一编号 22 个为准，不得称登记 72 条。
- **未定版不冒充**：Mesa M0（overlay 零接线）、双钥（真源仍单钥）、builder（未注册）、CI 公开、U2 发送、battery-guard 接线、第三方先后、GPT 实施、探针第二段——下午草案均未接线登记，待逐项拍板。
- **漂移观察**：12:22 研究包分享规则未入决策日志（协作规则，建议下批决定是否补登记）；早期历史决策队列已被尾三节取代，勿单独引用。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 13 点半阶段小结批量记账（append-only）

- **小结内容**：续 13 点小结，汇总 13:01 后增量（GPU/L0/KMI 复核、恢复骨干+漂移回填、FD/UKI/NixOS 复跑全绿、风险/供给/PL/决策复核；研究包 573 条目、伊蕾娜三线未回）。依据 [SUMMARY_1330_2026-12-25.md](docs/SUMMARY_1330_2026-12-25.md)（51 行，`12db5bfb…a73`）。
- **真机三步顺序**：①有电脑执行探针第一段 FD（已授权单次）→ ②WiFi/USB 采 userdata 核心集 → ③探针第二段 UKI v4 绑哈希授权+`panic=` 秒数；顺序不跳步。
- **待拍板清单附推荐**：口令/备用私钥抄存+B 集明文删除+双钥启用（推荐启用）；builder（推荐 nixbuild.net 首验）；Mesa M0（2027-02 前推荐 A）；CI 公开边界（推荐暂不公开）；上游 U2 逐项批准（推荐先行）；愿望清单/dsh-Go 确认。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性审计 V26 批量记账（append-only）

- **V26 全绿（静态/文件级）**：证据哈希 60 PASS / 0 FAIL / 1 SKIP；静态回归 109/0/17，相对链接 2489/0 断裂；研究包 574 条目双索引指针一致、五看板与包内逐字节一致；docs 316/316 在包内且入 RESEARCH_INDEX；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致，v5 草案未替换 v4。依据 [CONSISTENCY_V26_2026-12-25.md](docs/audit/CONSISTENCY_V26_2026-12-25.md)（27 行，`545d5ec3…a6a9`），只报不改。
- **观察**：EVIDENCE_INDEX 文件名命中 146/316（V25 为 132/302），双索引并集覆盖，勿称每份 docs 均入 EVIDENCE；重复记账存量仍 25 条、无新增同文复制，只报不删；R-072 结构未关闭。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 SBOM 清单复核批量记账（append-only）

- **复跑一致**：manifest 68 条/29,130 B `ab0bf16d…bd0f` 名称唯一；生成器自测 13/13，实跑 CycloneDX 1.5 共 69 组件（68+nixpkgs），两跑字节一致、输出 `4c5edddd…bb85e` 与登记一致，bom-ref 唯一已排序、无时间戳。68 条三 properties 全覆盖，license 恰 7 条（未实读不填未破），sha256 3 条，锚点与回归登记一致。依据 [SBOM_MANIFEST_RECHECK_2026-12-25.md](docs/ci/SBOM_MANIFEST_RECHECK_2026-12-25.md)（55 行，`bba5e3c7…9b43`），只报不改。
- **漂移观察**：manifest 仍为转换时覆盖面，无 Mesa/btqca 等 12-25 增量条目，不得称物料完备；`SBOM.md` 尾节仍记 B 集残余/探针未授权/研究包 513 条目，已被现行口径取代，待下批 append-only 回填；CycloneDX schema 仍未官方校验，CI 未启用、公开边界待拍板。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 SBOM.md 漂移回填批量记账（append-only）

- **漂移回填**：[SBOM.md](SBOM.md) 953→993 行 append-only 新增「SBOM 口径漂移回填」节，取代尾节「残余 B 集内容与 userdata、探针绑哈希授权未给、研究包 513 条目」及 §20「SiPolicy/pstore/LSM 未拍板」过时登记：manifest 68 条/生成器自测 13/13/CycloneDX 69 组件复跑一致、license 7/sha256 3 口径未破；覆盖仍为转换时口径、无 Mesa/btqca 条目不得称物料完备，schema 未官方校验、CI/公开边界/builder 待拍板；三门同步至签名 (a) 定版、B 集加密上云完成残余 userdata、探针第一段已授权待主机/第二段未授权绑 v4，LSM/SiPolicy/pstore 定版同步。历史正文未回改，依据 [SBOM_MANIFEST_RECHECK_2026-12-25.md](docs/ci/SBOM_MANIFEST_RECHECK_2026-12-25.md)（`bba5e3c7…9b43`）。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 路线图 S 阶段复核批量记账（append-only）

- **路线不改线**：S0–S8 编号、依赖与关键路径 `S1→S3→S4→S5→S7→S8` 仍成立；但 ROADMAP 追加停在 §18 V12（2026-12-24 12:25，552 行），当前口径整体滞后约一天（仍记 KMI 候选未出、★缺、探针未授权、flake 未求值），引用阶段位置不得单独引 §9–§18，建议下批 append-only 补现行口径节。依据 [ROADMAP_S_STAGES_RECHECK_2026-12-25.md](docs/audit/ROADMAP_S_STAGES_RECHECK_2026-12-25.md)（59 行，`709b3e8b…d3cd`），只报不改。
- **现行位置**：S0 DONE；S1 DONE 静态级（M1 达成，FD accept 14/14）；S2 CRC 层闭合（3905/3905、签名 (a) 定版）残余运行时；S3 ★大部齐（A 集+B 集上云，残余 userdata）、探针第一段已授权待主机、第二段未授权绑 v4（M2 未达成）；S4 设计/静态闭合待探针；S5 物料齐（UKI v4、L0 89 件）未上机（M3 未达成）；S6 求值通未构建、等 builder；S7 设计未实施、PL 无一满足；S8 设计级。M2–M5 均未达成，瓶颈已转真机三步。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 ROADMAP 现行口径补节批量记账（append-only）

- **漂移回填**：[docs/ROADMAP.md](docs/ROADMAP.md) 552→583 行 append-only 新增「§19 现行口径追加」节（`912fc2c2…d0be`），取代 §9–§18 时点口径（KMI 候选未出、★整镜像缺、探针未授权、flake 未求值、回归 80/0/9、研究包 292–329 条目、风险「至少 72 条」）：路线/关键路径不改线，S0/S1 DONE 静态级、S2 CRC 闭合残余运行时、S3 大部齐探针未执行、S4/S5 待探针上机、S6 等 builder、S7 PL 无一满足、S8 设计级，M2–M5 未达成、瓶颈转真机三步；计数同步回归 109/0/17、研究包 577 条目、风险唯一编号 22 个。历史正文未回改，依据 [ROADMAP_S_STAGES_RECHECK_2026-12-25.md](docs/audit/ROADMAP_S_STAGES_RECHECK_2026-12-25.md)（`709b3e8b…d3cd`）。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 builder/Mesa 结论批量记账（append-only）

- **builder（伊蕾娜核查转达，本地未独立复核原文）**：GitHub Actions 公开仓 arm64 免费不限量（4 CPU/16 GB/14 GB SSD、单 job 6 小时），私有仓 Free 12 美元/月约 2,400 分钟（推断）；nixbuild.net 25 CPU 小时为不绑卡一次性额度，续用须绑卡激活 billing，已标注与本地首验清单「25 小时/月」措辞冲突、后续以落盘文件口径为准待下批回填。既有推荐不变，builder 与 CI 公开边界仍待用户拍板，未注册未上传。依据 [ELAINA_BUILDER_MESA_2026-12-25.md](docs/ELAINA_BUILDER_MESA_2026-12-25.md)（43 行，`48bfca8c…83e2`）。
- **Mesa（伊蕾娜核查转达）**：A825 条目 `955dffdd67` 已进 main、未进 26.3，直接 cherry-pick 大概率不干净（推断，依赖 VPC cache 分组）；推荐 (b) 最小适配，与本地 overlay 草案形态一致。M0 待拍板，未提交上游，赶 26.3.5（2027-01-13）更现实。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 builder 首验清单 nixbuild 口径回填批量记账（append-only）

- **口径回填**：[BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md](docs/nixos/BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md) 54→62 行 append-only 新增「口径回填：nixbuild.net 免费额度为不绑卡一次性」节（`e3171ce4…9cd8`），取代边界节「免费额度 25 CPU 小时/月」措辞：新账户 25 CPU 小时免费免绑卡，初始额度用完须绑卡激活 billing 才能继续（激活后每月至多再给 25 小时），不绑卡按一次性额度理解、不得按月度刷新规划长期构建；首验分级冒烟按一次性预算执行额度纪律，余量登记标注非月度刷新。历史正文未回改，依据 [ELAINA_BUILDER_MESA_2026-12-25.md](docs/ELAINA_BUILDER_MESA_2026-12-25.md) §1（伊蕾娜核查转达，本地未独立复核原文，执行时以官方页与账号页为准）。builder/CI 公开边界待用户拍板，未注册未上传未绑卡。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 Mu-Silicium 结论批量记账（append-only）

- **状态/先例（伊蕾娜核查转达，本地未独立复核原文）**：onyx 仍 Inactive、Linux Boot/USB Host/USB PD ❌，与本地一致；公开未找到 onyx Issue/PR 与 Linux boot 失败官方原因（查不到 ≠ 不存在）；2026-11-21 USB Host Actions 片段未验证、不能宣称已支持。依据 [ELAINA_MU_SILICIUM_2026-12-25.md](docs/ELAINA_MU_SILICIUM_2026-12-25.md)（36 行，`13e4329d…8076`），未提交上游。
- **贡献规范（伊蕾娜核查转达）**：无 CONTRIBUTING、BSD-2-Clause（修正本地 UPSTREAM_PREP 原登记，提交前复核当日上游）；PR 用 Changes/Reason/Checklist、DCO 无强制证据、review 主要 Robotix22；Linux Boot 宣称需实测、未测须明说——本项目仅静态级不得冒充。U2 草稿与规范无冲突、顺序不变，发送仍须用户逐项批准。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 postmarketOS 结论批量记账（append-only）

- **onyx/SM8735（伊蕾娜核查转达，本地未独立复核原文）**：postmarketOS 无公开支持记录（无 wiki 设备页、无 device/SoC/内核包），带 pmaports Anubis 拦截+2026-04 wiki 快照局限，查不到 ≠ 不存在。依据 [ELAINA_POSTMARKETOS_2026-12-25.md](docs/ELAINA_POSTMARKETOS_2026-12-25.md)（33 行，`736b345e…1706`），未提交上游。
- **SM8750 先例/判断（伊蕾娜核查转达）**：仅 pagani testing 初始启动，其余树外 fork/not booting，小米系无条目，仅模板价值、不得推断 onyx 可移植性；pmOS 侧白纸，前置为 SM8735 内核上游化+固件可再分发（与 R-070 一致），downstream 上限低且与 UEFI/mainline 不一致，未推荐、路线不变；更名 Nura 未核实、勿当事实。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 firmware 结论批量记账（append-only）

- **A825/SM8735（伊蕾娜核查转达，本地未独立复核原文）**：linux-firmware 无 sm8735 目录、无 a825 文件，2026-12 Qualcomm relicense 不含 SM8735，vendor 文件名无公开记录——无公开可再分发来源（未查到 ≠ 不存在）；与 R-070 未满足、`gen80600_gmu.bin` 本体在 vendor 登记一致。依据 [ELAINA_FIRMWARE_2026-12-25.md](docs/ELAINA_FIRMWARE_2026-12-25.md)（44 行，`066e2531…b767`），未下载/使用任何 firmware、未提交上游。
- **对照/禁止替代/路径（伊蕾娜核查转达）**：A830/X2/A840/A850+A845 已收录 binary-only 可再分发，A810/A829 仅 vendor，逐代推进、A825 未覆盖；A830 firmware 不能替代 A825（无复用证据，zap 经 PAS/TZ 绑 OEM 签名链，SQE/GMU 每代自有 gen），本地 GPU 路线/M0 不变；路径仅厂商提交 linux-firmware 或自有设备提取个人用不可公开再分发，均未推进、不阻塞真机三步。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 mobile-nixos 结论批量记账（append-only）

- **mobile-nixos/cache（伊蕾娜核查转达，本地未独立复核原文）**：Snapdragon 转 mainline（SDM845/SM8150/SC7280），无 SM8735/onyx 条目（未查到 ≠ 不存在），只保证 Nixpkgs unstable 构建、无发布制品，未见 uefi-aarch64 generic target；NixOS aarch64 stable/unstable cache 均 full set，用户态非瓶颈，瓶颈在内核/DT/firmware 不在 cache 须自建（与 builder/R-070 登记一致）。依据 [ELAINA_MOBILE_NIXOS_2026-12-25.md](docs/ELAINA_MOBILE_NIXOS_2026-12-25.md)（33 行，`539620c5…359e`），未提交上游。
- **判断（伊蕾娜推断）**：UEFI 路径贴合通用 aarch64 UEFI 镜像＋自备内核/DT，不必先做 mobile-nixos device port，与本地路线一致、不变；mobile-nixos 仅 stage-1/先例参考，不得推断 onyx 可移植性。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 ABL/UKI 结论批量记账（append-only）

- **ABL（伊蕾娜核查转达，本地未独立复核原文）**：Poco F7 上 UEFI 本体可运行、Linux Boot ❌，卡点在 OS 引导层非 ABL 签名拒绝（国行覆盖未确认、非本机实证）；peridot 仅 v0 header 被接受、onyx header 要求查不到不得套用；ARB 解锁后仍生效、索引查不到。依据 [ELAINA_ABL_UKI_2026-12-25.md](docs/ELAINA_ABL_UKI_2026-12-25.md)（42 行，`6af1c962…4e7`），未提交上游。
- **UKI/EDK2（伊蕾娜核查转达）**：`.dtb` 机制成熟但自动匹配手机上不成立，建议无条件 `.dtb`/Type 1 entry（建议未实施、不改 UKI v4 绑定）；显示不能作成功判据、串口/USB gadget 日志才可靠，与本地判读一致；未查到 Mu 手机 UKI 启动 Linux 公开成功记录（未查到 ≠ 不存在）。路线不变。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜上游化结论批量记账（append-only）

- **上游化形态（伊蕾娜核查转达，本地未独立复核原文）**：SM8735 按子系统拆分并行 series（DTS/clocks/pinctrl/interconnect/power/SCM/PDC/SMMU/UFS/USB/PHY/GPU/显示），非单一大 series；SM8750 为流程先例（2024-10 多 series 同期、显示/GPU 2025-04 仍 v5），查不到维护者对 SM8735 表态/时间表（未查到 ≠ 不存在）。依据 [ELAINA_UPSTREAMING_2026-12-25.md](docs/ELAINA_UPSTREAMING_2026-12-25.md)（42 行，`a712aae9…b1aa`），未提交上游。
- **纪律/门槛（伊蕾娜核查转达）**：bindings 独立 patch 先行、compatible 先记录；不复用 `qcom,sm8750-*` 冒充，真兼容用 SM8735 compatible+认可 fallback，与本地纪律一致；最大门槛为可审查硬件依据，downstream 搬运多被要求重做，能启动不充分、须 suspend/PM/IOMMU/reserved-memory 建模；建议先最小基础平台、GPU/display/UFS/USB 分批（伊蕾娜判断），路线/上游预备顺序不变。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜音频/WiFi/蓝牙结论批量记账（append-only）

- **WiFi/蓝牙（伊蕾娜核查转达，本地未独立复核原文）**：ath11k/ath12k+hci_qca 已覆盖 WCN6855/WCN7850、固件在 linux-firmware 可再分发；SM8750 用的 WCN7880 未进 ath-next，树外补丁有 resume 固件崩溃/蓝牙 IBS 问题。相邻代先例仅说明主线节奏，不得推断 onyx 无线可直接驱动。依据 [ELAINA_AUDIO_WIRELESS_2026-12-25.md](docs/ELAINA_AUDIO_WIRELESS_2026-12-25.md)（40 行，`d5e13b89…7ea`），未提交上游。
- **口径修正**：伊蕾娜称 onyx 无线芯片公开查不到；本地样本已定 WCN7750（样本实测级，非本机运行时等价证明），其主线驱动/固件可再分发状态仍未知，WiFi 固件五件未决（athwlan/athsetup 潜在阻塞，R-070 未满足）不变。不得称芯片未知，也不得称有现成主线驱动；本地路线（vendor 闭包 75 件+btqca 自建）不变。
- **音频（伊蕾娜核查转达）**：q6apm/AudioReach 在 mainline、SM8750 跑通 PipeWire，但整机逐设备工程（ADSP 签名固件不可再分发、topology/ACDB 校准、codec/功放、UCM），扬声器保护校准未上游化；lpass-cpu 退路只到 SM8650、不得套用 onyx。本地 H-PD-2 BLOCKED、音频 L2 OUT 不变。阻塞排序为伊蕾娜推断（基础平台≫无线确认/DT≫board data/NVM≫音频全链），无线项读作 WCN7750 确认。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜显示/触控+电源结论批量记账（append-only）

- **显示/触控（伊蕾娜核查转达，本地未独立复核原文）**：SoC 侧 DPU/DSI/MDSS 非瓶颈（SM8550/8650/8750 主线先例、SM8750 入 6.17 drm pull），panel 初始化序列/多刷新率/DSC 序列框架与触控 IC 才是瓶颈；DSC topology/LTPO 变刷/FOD 无 mainline 通用机制或仍在补。早期单刷新率/固定亮度/无 FOD·LTPO 点亮+触控为伊蕾娜推断。依据 [ELAINA_DISPLAY_POWER_2026-12-25.md](docs/ELAINA_DISPLAY_POWER_2026-12-25.md)（45 行，`9c1b3efa…5041`），未提交上游。
- **口径修正**：伊蕾娜称 onyx 面板/触控 IC 公开查不到；本地已定面板 `mdss_dsi_o10u_42_02_0a_dsc_vid`、触控 NT38771，面板名含 `dsc_vid`，其「不强制 DSC」前提须按 DSC 路径核实，不得按非 DSC 假设。L0 触控 OUT/framebuffer IN、L1 预备不变。
- **电源（伊蕾娜核查转达）**：SPMI PMIC+RPMh+PMIC GLINK 骨架 mainline 完整、非第一道墙；缺口为 power_now 假值、charge pump 无驱动、suspend wakeup 乱入。90W 快充无 mainline 路径、deep 不可靠为伊蕾娜推断，与本地分级（遥测+guard L0 IN 待标定、suspend/快充 OUT）一致。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 UFS/USB 结论批量记账（append-only）

- **主线状态（伊蕾娜核查转达，本地未独立复核原文）**：SM8750 UFS 6.17/USB 6.19 仅 SoC/MTP 参考板层面、非零售手机验证，DP 状态页过时（MTP DP over USB 已进 7.1）；Pad 3 初始 DTS v3（2026-12，硬件实测、未确认合入）为最强零售先例，OnePlus 13/13s 不算 mainline 零售 USB 验证。依据 [ELAINA_UFS_USB_2026-12-25.md](docs/ELAINA_UFS_USB_2026-12-25.md)（37 行，`8343c493…9282`），未提交上游。
- **最高风险（伊蕾娜核查转达）**：PHY 初始化表，SM8750 v8 sequences 不得套 SM8735（共享表改动曾打挂 PLL 先例）；SM8735 UFS/USB mainline 要素公开查不到（查不到 ≠ 不存在）。DP alt mode/PD/suspend 交互仍在修，ICE 需显式 DT/配置、不随 UFS 节点自动获得。相对顺序（基础平台与 PHY 表就绪后 UFS/USB gadget·host 早于 DP/PD 完整性）为伊蕾娜推断。
- **本地对照**：L0 vendor 闭包路线不变（dwc3-msm、ufs_qcom+phy 在 89 件闭包内，UFS/USB gadget+SSH 为 L0 IN），主线现状不解 DT 供应商闭包与运行时残余；DP/PD 后置与本地分级一致。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜相机/传感器结论批量记账（append-only）

- **相机（伊蕾娜核查转达，本地未独立复核原文）**：近代 Snapdragon mainline 最靠后子系统之一，SM8550/8650 CAMSS raw 采集进主线但整机启用/tuning 在补，SM8750 CAMSS 2026-12 仍 v8 评审未见合入；IFE YUV/stats 74 patch RFC、ICP loose RFC、EVA/CVP 无上游工作。现实路径 raw＋libcamera soft ISP，tuning 缺失只能算能出图。依据 [ELAINA_CAMERA_SENSORS_2026-12-25.md](docs/ELAINA_CAMERA_SENSORS_2026-12-25.md)（35 行，`46eab013…3bc0`），未提交上游。
- **口径修正**：伊蕾娜转达第三方规格称国行主摄 LYT-600；本地样本登记 IMX882/OV08F/OV20B40 双供，以本地为准，LYT-600 未证实不得立项；三颗 sensor 均无 mainline 驱动（转达与本地检索一致，主线 `ov08x40` 与 OV08F 不得混同）。本地 RAW 后置、可用相机排除不变。
- **传感器/指纹/NFC（伊蕾娜核查转达）**：SSC 链（hexagonrpcd＋libssc＋iio-sensor-proxy 3.9）基础项打通、依赖本机 registry/config，与本地 pin 求值一致，传感器 L2 可预备等 H-PD-2 不变；屏下指纹列不支持与本地排除一致；NFC「NCI 读卡可通」前提本地未成立（ST21NFC 与 `qcom,sn-nci` 节点不匹配、双栈判别未知），后置不变。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 modem/GNSS 结论批量记账（append-only）

- **断点（伊蕾娜核查转达，本地未独立复核原文）**：栈上下两端成熟（QRTR/QMI/ModemManager/LOC/lpac），断点在中间——SM8650 以后 IPA 未上游（上游只到 v5.5/SM8550）、SM8735 IPA 版本公开查不到（查不到 ≠ 不存在）；modem 固件 OEM 签名原厂镜像经 PAS、自有提取 staging、镜像不内置，NV/persist 与 HyperOS 共存先例查不到。OnePlus 13 树外 modem 仅 testing，不得当 mainline 证据。依据 [ELAINA_MODEM_GNSS_2026-12-25.md](docs/ELAINA_MODEM_GNSS_2026-12-25.md)（37 行，`6a51fa19…c83`），未提交上游。
- **本地对照**：闭包 77 件、MODEM-FW 530 文件在册但供给≠可打包，`rmtfs` 命中 0、NV 写面未定版；pin 仅 pd-mapper 缺，config 三项未设，只读枚举六门不变。
- **排序（伊蕾娜推断）**：GNSS 先行、数据次之、语音不列近期目标，与本地分级一致；eSIM 国行无 eUICC 为推断未证实。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜指纹/NFC/震动结论批量记账（append-only）

- **排序与口径（伊蕾娜核查转达，本地未独立复核原文）**：震动最易、NFC 中等、指纹最难；onyx 三者芯片公开查不到、SM8750 零售 mainline 实测查不到（查不到 ≠ 不存在）。本地样本已登记，不得称芯片未知——震动 AW8697/SIH6887 双供+PMIC/SWR 四件、装配判别与 NV 来源未知，NFC ST21NFC 与 `qcom,sn-nci` 节点不匹配、双栈判别未知。依据 [ELAINA_FINGERPRINT_NFC_HAPTICS_2026-12-25.md](docs/ELAINA_FINGERPRINT_NFC_HAPTICS_2026-12-25.md)（39 行，`0a543d33…7c7e`），未提交上游。
- **指纹/NFC（伊蕾娜核查转达）**：指纹卡 TEE/QSEE+闭源 HAL，无 mainline 生物识别/QSEECOM TA ABI，上限 fprintd 本地解锁，长期可选建议与本地排除不立项一致；NFC nxp-nci/st-nci/s3fwrn5 有驱动、SN100/SN220/QCA1990/复旦微无，neard 读标签为现实目标，本地前提未成立、后置不变。
- **震动（伊蕾娜核查转达）**：AW86927 已合入、PMIH0108 binding 合入驱动未确认；与本地 AW8697 不同型号不得混同套用，双供判别+NV 为前置未知，分级待定。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜调频/热管理结论批量记账（append-only）

- **框架/策略（伊蕾娜核查转达，本地未独立复核原文）**：框架基本齐备但策略靠固件（SM8550/8650 qcom-cpufreq-hw、SM8750 CPUCP+SCMI，CPU 热限制 LMH/固件闭环、Linux thermal 多为监测/GPU cooling/critical）；与本地温控骨架完整、QMI cooling 有效性未知方向一致，L0 只读遥测+guard、不改 trip 不变。依据 [ELAINA_CPUFREQ_THERMAL_2026-12-25.md](docs/ELAINA_CPUFREQ_THERMAL_2026-12-25.md)（37 行，`03d58f50…522b`），未提交上游。
- **口径修正**：伊蕾娜称 SM8735 DVFS 路径/LUT/TSENS 校准/LMH/A825 OPP 公开查不到、不能照抄 SM8750（查不到 ≠ 不存在）；本地样本已登记 `qcom,cpufreq-epss` 四频率域、无 DT OPP 表、TSENS 映射实测在册，不得称路径未知；校准/LMH 阈值/A825 OPP 仍未知。
- **GPU devfreq/预期（伊蕾娜核查转达）**：A830 Pad 3 实测 14 OPP 不得套 A825，devfreq 显示≠实际时钟；本地 kgsl 闭包+Mesa M0 待拍板、L0 OUT 不变。默认可能固定频率与 M1 口径一致，skin/battery 依赖 dtbo 合并、EAS/EM 未立项。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜结论汇总批量记账（append-only）

- **汇总（伊蕾娜核查转达，本地未独立复核原文）**：14 份 `docs/ELAINA_*_2026-12-25.md`（543 行）阶段小结落盘，公开侧与本地路线一致——onyx/SM8735 在 mainline、postmarketOS、mobile-nixos 均无现成支持，瓶颈在每代专属数据（PHY 表、panel 序列、firmware、校准）与 firmware 可再分发；vendor 闭包+UEFI 探针路线不变，真机三步仍是唯一关键路径。依据 [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（99 行，`011aefcd…ba5e`），未提交上游、未注册外部服务。
- **本地口径修正清单（引用必须带）**：无线 WCN7750（样本级）；面板 `mdss_dsi_o10u_42_02_0a_dsc_vid`、触控 NT38771；主摄 IMX882；震动 AW8697/SIH6887 双供；NFC ST21NFC 与 `qcom,sn-nci` 不匹配；DVFS 为 EPSS 四域。「公开查不到、本地样本已登记」两层分开写，查不到 ≠ 不存在。
- **在跑**：伊蕾娜 TEE/TrustZone、虚拟化/EL2/KVM、NPU/Hexagon CDSP 三线核查中，结论回来后核对、落盘、批量记账并补下一条。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 TEE/NPU/虚拟化三结论批量记账（append-only）

- **TEE（伊蕾娜核查转达，本地未独立复核原文）**：保留原厂 QTEE、NixOS 只做 EL1 客户端，SCM+PAS 加载、LUKS 口令；qcom_qseecom 无用户态 TA ABI，qcomtee/SMCInvoke 已合入但 SM8735 不在 SM8650+ 保证范围内、不得预设可用；KeyMint/Gatekeeper/StrongBox/RPMB 直用/Widevine L1 列不支持，OP-TEE 与共存互斥排除。与本地指纹排除、PAS 登记一致，LUKS 细节未定版。依据 [ELAINA_TEE_NPU_VIRT_2026-12-25.md](docs/ELAINA_TEE_NPU_VIRT_2026-12-25.md)（40 行，`cb1ee16a…2489`），未提交上游。
- **NPU/CDSP（伊蕾娜核查转达）**：CDSP remoteproc+FastRPC+compute-cb 链路成形，卡闭源固件/shell/skeleton 再分发与零售 DTS 滞后；SM8735 Hexagon 代际/TOPS 查不到、不得按 SM8750 v79 假设；llama.cpp Hexagon backend 更现实，定位平台稳定后可选增强。与本地 R-070/H-PD-2 一致，未立项。
- **虚拟化/EL2（伊蕾娜核查转达）**：Gunyah 占 EL2、Linux EL1、无原生 /dev/kvm，上游驱动 2024 年停滞、KVM-Gunyah 仍 RFC；Mu-Silicium 启动 Linux 为 EL1 是转达推断、非实测；Gunyah 在位是 modem/ADSP/Iris PAS 路径前提，虚拟化不列近期目标。本地探针设计未假设 EL2，不受影响。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性审计 V27 批量记账（append-only）

- **V27 全绿（静态/文件级）**：证据哈希 60 PASS / 0 FAIL / 1 SKIP；静态回归 109/0/17，相对链接 2609/0 断裂；研究包 593 条目双索引指针一致、五看板与包内逐字节一致；docs 335/335 在包内且入 RESEARCH_INDEX；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致，v5 草案未替换 v4。依据 [CONSISTENCY_V27_2026-12-25.md](docs/audit/CONSISTENCY_V27_2026-12-25.md)（27 行，`77384344…2756`），只报不改。
- **观察**：EVIDENCE_INDEX 文件名命中 165/335（V26 为 146/316），双索引并集覆盖，勿称每份 docs 均入 EVIDENCE；重复记账存量仍 25 条、无新增同文复制，只报不删；V27 本批入包入索引，R-072 结构未关闭。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜视频编解码结论批量记账（append-only）

- **驱动/用户态（伊蕾娜核查转达，本地未独立复核原文）**：iris 覆盖 SM8550/8650/8750、stateful V4L2 编解码路径基本成形、GStreamer 可用，FFmpeg v4l2m2m seek/DRC 有坑、VA-API 靠 qcom-va-driver 桥接；本地登记 iris compatible 至 sm8750/milos、无 SM8735 资源，一致，不得称驱动已支持 onyx。依据 [ELAINA_VIDEO_CODEC_2026-12-25.md](docs/ELAINA_VIDEO_CODEC_2026-12-25.md)（36 行，`60ed100f…ad2e4`），未提交上游。
- **固件门槛（转达推断）**：通用 vpu 固件可再分发但零售 TZ 大概率只认 OEM 签名版（onyx 接受度未验）；Pad 3 节点 disabled 先例、vpu35_4v 不得当 onyx 固件名；建议默认禁用+staging 启用，与 R-070/不内置专有固件口径一致，本地 EVA/VPU 19 件只登记不判可加载。
- **未知项**：SM8735 VPU 代际/pipe/固件名/HFI 查不到（查不到 ≠ 不存在），SM8750 IOVA 600MB 边界不得照抄；EL1+Gunyah PAS 前提与 TEE 文档同口径。本地未立项、不进 L0/L1/L2、不阻塞真机三步。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 PCIe/SMMU 结论批量记账（append-only）

- **PCIe（伊蕾娜核查转达，本地未独立复核原文）**：pcie-qcom+QMP PHY 在 SM8550/8650 已上游、SM8750 6.18 补齐（MTP 参考板，非零售验证）；手机上价值基本等同无线链路，板级缺口在 PERST#/WAKE#/pwrctrl/校准 variant 与 SAR/coex 通道。依据 [ELAINA_PCIE_SMMU_2026-12-25.md](docs/ELAINA_PCIE_SMMU_2026-12-25.md)（36 行，`612300a0…c470`），未提交上游。
- **口径修正**：无线芯片本地已定 WCN7750、ath12k 无条目，不得称未知/现成，WCN7880 衍生补丁不得套用；本地 WiFi 走 icnss2 集成路径、基座 PCIe disabled，PCIe 板级缺口不阻塞 L1 闭包。
- **SMMU/LLCC（转达）**：主线为 MMU-500（SMMUv2）+arm-smmu-qcom、apps/adreno 两套而非 smmu-v3，本地草案同向未定版；SM8735 数据表/stream 与 LLCC slice/带宽数值不得照抄 SM8750，EL1+Gunyah 简化条件与 TEE 文档同口径（EL1 仍推断）。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜时钟结论批量记账（append-only）

- **框架/成本（伊蕾娜核查转达，本地未独立复核原文）**：GCC/RPMh/TCSR+dispcc/videocc/camcc/gpucc 在 SM8550–8750 先后上游（SM8750 到 2026 年初才补齐子控制器）；每代时钟表数据量极大（偏移/PLL/父时钟/频率表/GDSC），错一项可能 probe 失败、suspend 恢复不了甚至硬复位，SM8750 表不得冒充 SM8735。依据 [ELAINA_CLOCK_2026-12-25.md](docs/ELAINA_CLOCK_2026-12-25.md)（34 行，`7c2eb6b2…ba1d`），未提交上游。
- **本地对照**：vendor 时钟供应商 gcc_tuna/dispcc_tuna/gpucc-tuna 已登记，onyx 时钟形态样本级已知、缺 mainline 驱动数据表，不得称时钟完全未知，也不得称有现成主线驱动。
- **顺序/坑（转达）**：GCC/RPMh/TCSR 与 pinctrl/interconnect 同批第一，dispcc/gpucc 第二，videocc/camcc 第三；`clk_ignore_unused` 只保开机不进长期方案，本地未定版、不改 v4 绑定；频率-corner 映射未建模（clk-dvfs RFC 未合入），照抄下游频率不带 corner 会欠压，本地 corner 未采集、不得按 SM8750 假设。时钟主线化不进 L0、不阻塞真机三步。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 待拍板合并清单批量记账（append-only）

- **合并清单落盘**：已定版单列（签名 (a)、LSM/SiPolicy/pstore、探针第一段授权、研究包分享规则），避免重复拍板；13 项待决分五组——A 真机关键路径（第一段时机、userdata 采集、第二段绑 v4 哈希+`panic=`）、B 安全抄存（两口令+备用私钥离线抄存、手机 B 集明文删除、双钥启用）、C 主机建设（builder 首验、Mesa M0、CI 公开边界、battery-guard 接线）、D 上游（U2 先行、其余逐项批准）、E 非 ONYX（愿望清单、dsh-Go、分享范围）。每项附推荐与延后影响，推荐不等于定版，未实施任何待决项。依据 [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md)（71 行，`91636e22…7082`）。
- **口径**：研究包本批更新为 598 条目、回归 109/0/17（以当批实跑为准）；伊蕾娜下午结论为转达未本地复核、不新增拍板项。等拍板不停工，主机侧继续自动补线。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 pinctrl/TLMM 结论批量记账（append-only）

- **框架/定位（伊蕾娜核查转达，本地未独立复核原文）**：pinctrl-msm 通用驱动、每代一张数据表，SM8550–8750 主线多年，适合作为 SM8735 基础平台第一批上游系列，与时钟线第一批顺序、upstreaming 拆分口径一致。依据 [ELAINA_PINCTRL_TLMM_2026-12-25.md](docs/ELAINA_PINCTRL_TLMM_2026-12-25.md)（31 行，`6e5984a1…8e6e`），未提交上游。
- **本地对照**：vendor 供应商 `pinctrl-msm`/`pinctrl-tuna`+`pinctrl-spmi-gpio/mpp` 已登记，形态样本级已知、缺 mainline 数据表，不得称完全未知，也不得称有现成主线驱动；GPIO27/46 触控选份个例不构成 TLMM 功能表依据。
- **风险（转达）**：功能表漏位域静默失效、保留 pin 写错是 XPU 违例整机挂死级、下游私有属性不直抄、睡眠态丢配置吃待机功耗；egpio/`qcom,remote-owned` 共存敏感、语义未定版，TLMM/PMIC GPIO 逐信号确认归属，本地未定版前不得默认接管。SM8735 pin 数/功能表/PDC 映射/保留清单公开查不到，SM8750 仅结构模板、数值不得套用。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜结论汇总更新批量记账（append-only）

- **汇总更新**：[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) append-only 99→137 行（`aacb83e7…44ff`），新增 5 份结论并入（TEE/NPU/虚拟化、视频编解码、PCIe/SMMU、时钟、pinctrl/TLMM），合计 **19 份 `ELAINA_*` 结论（720 行）**，取代原「14 份/543 行、三线核查中、研究包 591 条目」口径；研究包现 599 条目（本批为既有文件更新，条目数不变）。证据等级不变：伊蕾娜核查转达、本地未独立复核原文，本地口径优先，未提交上游。
- **要点**：TEE 保留原厂 QTEE 只做 EL1 客户端、NPU 可选增强、Gunyah 占 EL2 无原生 KVM；iris 默认禁用+staging；SMMU 为 MMU-500 非 smmu-v3；时钟表错一项可硬复位；pinctrl 适合第一批上游但保留 pin/XPU 风险。本地口径修正（WCN7750/icnss2、tuna 供应商样本级已知等）已带。总览不变：公开侧与本地路线一致，瓶颈在每代专属数据与 firmware 再分发；vendor 闭包+UEFI 探针路线不变。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜电源域/中断结论批量记账（append-only）

- **电源域（伊蕾娜核查转达，本地未独立复核原文）**：rpmhpd 框架与 perf-state 投票成熟，板级 rail 靠 RPMh regulator 投票非 SPMI 直控；domain/corner/GDSC 数据表逐 SoC 不可跨代复制。三个活跃坑（corner clamp、retention 误选、GDSC suspend/GMU 所有权）建议验收单列，本地尚未入 G6 清单。依据 [ELAINA_POWERDOMAIN_IRQ_2026-12-25.md](docs/ELAINA_POWERDOMAIN_IRQ_2026-12-25.md)（33 行，`e2c773d3…b7d8`），未提交上游。
- **口径修正**：伊蕾娜称 onyx PMIC 公开查不到；本地已登记 `spmi@c42d000/pmk8550@0/pon_hlos@1300/pwrkey` 与 `qcom-spmi-pmic`/`spmi-pmic-arb`/`clk-rpmh`/`rpmh-regulator` 供应商，形态样本级已知，不得称完全未知；RPMh 资源 ID 与数据表仍未采集，不得称有现成主线数据。
- **中断（转达）**：GICv3+ITS/qcom-pdc/TLMM/SPMI 链 SM8550–8750 有主线基础，阻塞是 SM8735 数据表（地址/SPI/PDC 路由/PMIC IRQ 索引）不可抄 SM8750，本地草案仅 gic-v3 占位一致；PCIe MSI 坑因本地 PCIe disabled 不阻塞 L1，PDC 模式未采集、唤醒走 PDC、Gunyah watchdog 标 reserved 未实施。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 DMA 结论批量记账（append-only）

- **驱动/路径（伊蕾娜核查转达，本地未独立复核原文）**：GPI DMA 驱动在 mainline 多年、每代通常只加 compatible+节点；三条路径须分清（GPI DMA、SE DMA/FIFO 兜底、LPASS 音频 DMA）。依据 [ELAINA_DMA_2026-12-25.md](docs/ELAINA_DMA_2026-12-25.md)（32 行，`7659f8b0…622`），未提交上游；音频 DMA 与本地 H-PD-2 BLOCKED、音频 L2 OUT 同口径，不因驱动成熟解封。
- **本地对照修正**：onyx 触控 NT38771 挂 QUPv3 SE4 SPI 且 SE4 为 GPI-only（写 FIFO 与固件冲突、未上时钟触碰复位整机），转达「FIFO 兜底先跑通」须逐 SE 核对、不得默认全 SE 可兜底；本地另登记 `qupv3_se11_i2c`，仅样本级两点，不得外推映射表或抄 SM8750 通道表。L0 走 vendor 闭包、触控 L0 OUT，不阻塞真机三步。
- **SE 固件所有权（转达）**：TZ 定每 SE 协议/owner/模式，GSI 固件只 TZ 加载，共存按 TZ 预配置、避开 eSE 占用 SE；本地 eSE 占用哪个 SE 未判明（NFC 双栈未知），避让清单未采集。SM8735 GPI/QUP 映射数据公开查不到（查不到 ≠ 不存在）。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 interconnect/QUP 结论批量记账（append-only）

- **interconnect/NoC（伊蕾娜核查转达，本地未独立复核原文）**：icc-rpmh + bcm-voter 框架成熟、每代一张拓扑表，SM8735 拓扑/节点/BCM 地址全查不到、投错 BCM 不报错；sync_state 零投票、TCU/camnoc 需 1 KBps 保活、CPU 带宽表同批等坑已记。依据 [ELAINA_INTERCONNECT_QUP_2026-12-25.md](docs/ELAINA_INTERCONNECT_QUP_2026-12-25.md)（30 行，`07b39b82…8c38`），未提交上游。
- **本地对照**：vendor 供应商 `icc-rpmh`/`qnoc-tuna` 样本级已知、缺 mainline 拓扑表，不得称完全未知或有现成主线数据，SM8750 节点数/BCM 地址不得套 onyx；本地 PCIe disabled，PCIe 保活项不阻塞 L1，Adreno SMMU/camnoc 保活与 CPU 带宽表未采集未立项。
- **QUP（转达）**：GENI SE 框架与 I2C/SPI/UART 驱动长期 mainline 非首要阻塞，阻塞在 SE 所有权（TZ 加载配置、Linux 侧加载非零售方案），只能用 TZ 已分配给 AP 的 SE、shared SE 只能 GPI，debug UART 物理可达未确认；本地 SE4 GPI-only/SE11 两样本点同向、eSE 避让未采集，不得外推映射表或抄 SM8750，探针判读不依赖串口。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 14 点小结批量记账（append-only）

- **14 点小结**：13:30 后增量以伊蕾娜公开研究线落盘记账为主，未碰设备；结论汇总更新至 19 份/720 行，TEE/NPU/虚拟化、视频/PCIe/SMMU、时钟/pinctrl、电源域/中断/DMA/interconnect/QUP 各线要点均标转达未本地复核原文、本地口径修正已带。依据 [SUMMARY_1400_2026-12-25.md](docs/SUMMARY_1400_2026-12-25.md)（58 行，`6c025ead…f57`）。
- **一致性/待拍板**：V27 全绿（证据哈希 60/0/1、回归 109/0/17、链接 2609/0、docs 335/335 入包，重复记账存量 25 条只报不删，R-072 未关闭）；待拍板合并清单 13 项分五组附推荐与延后影响，未实施、推荐不等于定版。伊蕾娜 remoteproc、SCM、RPMh 三线核查中（小结时点）。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜结论汇总再更新批量记账（append-only）

- **汇总再更新**：伊蕾娜结论汇总 137→170 行，新增 3 份结论并入（电源域/中断、DMA、interconnect/QUP），合计 22 份/815 行，取代 19 份/720 行口径；研究包 603 条目不变（既有汇总文件更新+本批回填，无新增文件）。依据 [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（170 行，`77c8a927…87d`），转达未本地复核原文，未提交上游。
- **要点**：电源域三坑验收单列、本地 pmk8550 样本级已知；DMA 本地 SE4 GPI-only 无 FIFO 兜底须逐 SE 核；interconnect 拓扑表不可抄、QUP 阻塞在 SE 所有权。本地口径修正已带，总览不变。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V28 批量记账（append-only）

- **一致性 V28 全绿**：证据哈希 60 PASS/0 FAIL/1 SKIP，静态回归 109/0/17，相对链接 2673/0 断裂；研究包审计时点 603 条目/13,361,870 B/`5ce775e7…cf94d`，双索引指针同为 603 不滞后，五看板与包内逐字节一致。依据 [CONSISTENCY_V28_2026-12-25.md](docs/audit/CONSISTENCY_V28_2026-12-25.md)（27 行，`dd203dab…5bb7`），只报不改、未碰设备。
- **覆盖/观察**：docs 345/345 入包与 RESEARCH_INDEX，EVIDENCE_INDEX 命中 175/345（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；重复记账存量仍 25 条未增、只报不删，R-072 结构未关闭；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致，v5 未替换 v4。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 remoteproc/SCM 结论批量记账（append-only）

- **remoteproc**：框架三代成熟（转达），阻塞是 SM8735 平台数据（PAS ID/carveout/边表/PD 查不到）与 UEFI 下 Gunyah 预启动状态（冷启动 vs early-attach，最大不确定点）；零售顺序 ADSP→CDSP→MPSS，固件本机 squash。本地 vendor 加载链与固件名样本级已登记、不得称完全未知，交接时 ADSP 状态本地同为未知；`rmtfs` 命中 0，转达「必需」不构成引入授权，H-PD-2/六门不变。依据 [ELAINA_REMOTEPROC_SCM_2026-12-25.md](docs/ELAINA_REMOTEPROC_SCM_2026-12-25.md)（32 行，`0c799786…a44`），转达未本地复核原文，未提交上游。
- **SCM**：接口长期 mainline、缺平台数据；驱动存在 ≠ secure-world 权限（PAS TZ 验签、allowlist、XPU 强制），保留原厂 QTEE/Gunyah、OP-TEE 不默认，与 TEE 文档同口径。本地 vendor `qcom-scm` 在 L0 闭包内；Mu 是否保留 PAS 转发未确认，探针不依赖。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 RPMh 结论批量记账（append-only）

- **RPMh 地基**：rpmhpd/regulator/clk-rpmh/interconnect BCM 全经 RPMh 投票，框架成熟只需 DTS 描述（转达）；本地供应商 `clk-rpmh`、`rpmh-regulator`、`icc-rpmh`/`qnoc-tuna` 样本级已知、缺 mainline 数据表，RPMh 资源 ID 未采集，bring-up 先 dump cmd-db 核对。依据 [ELAINA_RPMH_2026-12-25.md](docs/ELAINA_RPMH_2026-12-25.md)（31 行，`9748ef00…aa4b`），转达未本地复核原文，未提交上游。
- **风险/坑**：cmd-db 区域须与 AOP 填充一致且 UEFI 路径保留不覆盖（本地覆盖未核、探针不依赖）；TCS 写错 sleep/wake 投票失效（本地 suspend 默认禁用）；RPMh readback 非全平台支持、XOB 读可挂死，默认不依赖，cmd-db 映射 XPU 与 VRM 乱序已记。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜结论汇总再更新批量记账（append-only）

- **汇总再更新**：伊蕾娜结论汇总 170→204 行，新增 2 份结论并入（remoteproc/SCM、RPMh），合计 24 份/878 行，取代 22 份/815 行口径；研究包 606 条目不变（既有汇总文件更新+本批回填，无新增文件）。依据 [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（204 行，`28f8bc61…d99e`），转达未本地复核原文，未提交上游。
- **要点**：remoteproc 框架成熟、阻塞在 SM8735 平台数据与 Gunyah 预启动状态，本地 ADSP 交接状态同为未知、`rmtfs` 命中 0 不构成引入授权；SCM 驱动存在 ≠ secure-world 权限，保留 QTEE/Gunyah、Mu PAS 转发未确认探针不依赖；RPMh 框架成熟只需 DTS，cmd-db UEFI 保留本地未核、TCS 写错睡醒投票失效、readback 默认不依赖。本地口径修正已带，总览不变。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 cpuidle 结论批量记账（append-only）

- **cpuidle 框架/分级**：cpuidle-psci + OSI + genpd 层次成熟，启用分级 WFI→单核 power-collapse→cluster domain→s2idle 深状态、不抄 SM8750 完整 idle 表（转达）；与本地 L0/M1 深 idle 关闭、suspend L2/G6 默认禁用一致，分级不构成提前开启深 idle 的授权。依据 [ELAINA_CPUIDLE_2026-12-25.md](docs/ELAINA_CPUIDLE_2026-12-25.md)（30 行，`7f687737…c697`），转达未本地复核原文，未提交上游。
- **口径修正/固件契约**：伊蕾娜称 SM8735 拓扑/suspend-param 缺失；本地样本已实测登记 OSI 层次与 suspend-param 原值（cluster 三态、per-cluster 两态含 latency/residency），不得称完全未知，但未逐项转录复核、U1 未证，不得当 mainline 数据表就绪。UEFI/Gunyah 下 PSCI 暴露/OSI 可用性本地未验，参数错挂死级；探针不依赖深 idle。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 AOSS/QMP 结论批量记账（append-only）

- **AOSS/QMP 驱动/数据**：`qcom_aoss` 驱动长期 mainline、三代 compatible 在上游，SM8735 缺 compatible/节点/mailbox 等平台数据（转达）；本地样本 `qcom,aoss-qmp`（`power-controller@c300000`）与 vendor `qcom_aoss` 闭包在册，候选 `CONFIG_QCOM_AOSS_QMP` 未设，不得称完全未知或有现成主线表，AOP QMP 与 QMP PHY 不得混同。依据 [ELAINA_AOSS_QMP_2026-12-25.md](docs/ELAINA_AOSS_QMP_2026-12-25.md)（31 行，`80e4d1e4…a249`），转达未本地复核原文，未提交上游。
- **职责/验收**：QMP=AOP 信道、cpuidle=PSCI、SoC 深睡=RPMh 投票清零后硬件自动进入，与本地 cpuidle/RPMh 文档同口径，L0 深 idle 关、suspend 默认禁用不变；验收看 `qcom_stats` residency，零售 s2idle 深睡脆弱（LLCC ways 表错误 suspend reset 等），本地未采集、未入 G6 清单。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 SMEM/IPCC/SMP2P 结论批量记账（append-only）

- **驱动/门槛**：三驱动成熟且 SoC 无关，SM8735 大概率只需 DTS 数值；门槛是全部数值公开查不到、EL1 VM 能否拿到 SMEM/TCSR/IPCC 的 stage-2 映射、共存时 outbound SMP2P 单写者所有权（转达）。本地样本 `smem_region@81d00000` 2 MiB no-map 已登记，vendor `smem` 在 L0 闭包内，候选 `QCOM_SMEM` 未设；不得称完全未知或有现成主线数值表，EL1 可见性未验。依据 [ELAINA_SMEM_IPCC_SMP2P_2026-12-25.md](docs/ELAINA_SMEM_IPCC_SMP2P_2026-12-25.md)（30 行，`a4cafd00…e085`），转达未本地复核原文，未提交上游。
- **SMP2P v2/内存图**：SMP2P v2 + irqchip-state 2026-03 已合入，为 remote 预启动 early-attach 设计，前提是 SMEM 在 EL1 可见，与 remoteproc 文档同口径，本地交接状态未知；UEFI 内存图与 DT reserved-memory 须对齐，本地全表已登记、运行时 diff 待探针，双系统切换 SMEM 状态未验。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 watchdog 结论批量记账（append-only）

- **阻塞性质**：不是框架阻塞，是所有权/接口模式——EL1+Gunyah 下 APSS watchdog 归 hypervisor，SM8550/8650/8750 属 SMC-only 一侧，SM8735 归属公开查不到、必须实测（转达）；本地样本 `CONFIG_QCOM_WDT` 未设、watchdog 全未知已登记，不得称归属已知或预设 MMIO 可用。依据 [ELAINA_WATCHDOG_2026-12-25.md](docs/ELAINA_WATCHDOG_2026-12-25.md)（30 行，`b00deb55…4542`），转达未本地复核原文，未提交上游。
- **DTS 姿势/判定顺序**：节点 `status="reserved"` 让 qcom_scm 注册 SMC 版 Gunyah watchdog，可用节点致首次 MMIO 读 external abort 且抑制 SMC 注册；判定顺序 reserved → 查 Gunyah UUID/SMC STATUS → 无设备再受控试 MMIO。本地未实施、不改 UKI v4 绑定，探针回退不依赖 watchdog，未授权任何真机试探。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 hwspinlock 结论批量记账（append-only）

- **驱动/锁号**：驱动长期 mainline、通用 compatible，SMEM 固定用 3 号锁，编号是固件协议常量非动态协商，写错互斥失效/死等（转达）；本地 vendor `qcom_hwspinlock` 在 L0 v3 闭包 89 件内（smem softdep 前置）、候选 `HWSPINLOCK_QCOM` 未设，TCSR 节点/锁号数值本地未登记，不得称锁号已核。依据 [ELAINA_HWSPINLOCK_2026-12-25.md](docs/ELAINA_HWSPINLOCK_2026-12-25.md)（29 行，`5529ef88…54c`），转达未本地复核原文，未提交上游。
- **SSR/所有权**：remoteproc bust 强拆 2024 已合入、SSR 恢复现成，前提各 remote 的 smem_host_id 正确，本地 host_id 未采集未验；owner ID 写死 APPS，双 OS 同身份并发会互相释放锁，共存须先定 AP 侧 SMEM 锁所有权，与 SMEM 单写者问题同类，本地未定版未接管，探针 RAM-only 不受影响。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 SPMI 结论批量记账（append-only）

- **驱动/门槛**：驱动框架成熟，三代（SM8550/8650/8750）已接入；门槛是 onyx PMIC 型号/SID 清单、EL1 可见性与 APID 所有权、双写避免（转达）。本地样本 `spmi@c42d000/pmk8550@0` 形态样本级已知，SID/APID/EL1 未采集未验，不得称完全未知或有现成主线数据表。依据 [ELAINA_SPMI_2026-12-25.md](docs/ELAINA_SPMI_2026-12-25.md)（29 行，`c8623006…d49`），转达未本地复核原文，未提交上游。
- **APID 风险/通道分工**：APID 写不属于 APPS 的外设不是报错而是整机崩，DTS 子节点必须分级、逐个确认所有权，SID 不可照抄；本地未实施、未试写。SPMI、PMIC GLINK、RPMh 三通道分工不同别混，与本地 RPMh/电源文档同口径，资源 ID 未采集。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 RTC 结论批量记账（append-only）

- **读时间/offset**：驱动成熟，读时间可随基础平台落地；时间寄存器常只读、靠 offset 校正，共存时 offset 策略决定双系统时间一致性（转达）。本地 RTC 可读性仍登记未知、节点/SID 未登记、offset 策略未定版，闭源 DXE 写面落点含 RTC 未排除。依据 [ELAINA_RTC_2026-12-25.md](docs/ELAINA_RTC_2026-12-25.md)（29 行，`ffa51cb1…e4a9`），转达未本地复核原文，未提交上游。
- **alarm/所有权**：suspend alarm wakeup 驱动链路齐；关机闹钟 mainline 无等价机制，单 alarm 寄存器双系统无法同时排队，本地定时唤醒不预设、suspend L2/G6 默认禁用、关机闹钟未立项。alarm 所有权由固件配置决定、onyx 归属须实测，退路 `qcom,no-alarm` 只读，本地未采集未验、未实施，不构成试写授权。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 TCSR 结论批量记账（append-only）

- **四角色/clkref 归属**：TCSR 四角色为 syscon、tcsrcc clkref、mutex、secure IO；clkref 归属逐代翻转（SM8550/8650 在 TCSR、SM8750 在 TLMM、下一代回 TCSR），SM8735 不可类推（转达）。本地 `tcsrcc-tuna` 形态样本级已知、草案 compatible 仅 PROPOSAL 且审计有 unit/reg 不一致，clkref 归属未登记，不得按任一代预设。依据 [ELAINA_TCSR_2026-12-25.md](docs/ELAINA_TCSR_2026-12-25.md)（29 行，`e76e5bd3…b505`），转达未本地复核原文，未提交上游。
- **syscon/dload**：整块 syscon 后置，先描述已确认子窗口；clkref provider 与 UFS 同内建/initramfs，否则 rootfs 挂载失败，本地未实施、子窗口未采集、未定版不改 UKI v4 绑定。dload 位双系统共享，偏移确认前禁用 download mode，本地偏移未登记、未实施，与探针永不选 FFU/Mass Storage 纪律同向，不构成试写授权。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 ADC 结论批量记账（append-only）

- **模型/代际**：近代是 Gen3 SDAM+PBS 模型，主驱动已合入；SM8750 混合 Gen4 从属，Gen4 仍在评审未确认合并，是关键不确定项（转达）。本地样本 provider `qcom,spmi-adc5-gen3`（pmk8550 `vadc@9000`）已实测登记、不得称代际完全未知，但主线匹配未验，Gen4 有无未登记，不得按 SM8750 混合形态预设。依据 [ELAINA_ADC_2026-12-25.md](docs/ELAINA_ADC_2026-12-25.md)（29 行，`37bcc1c4…796d`），转达未本地复核原文，未提交上游。
- **SDAM/清洗与启用顺序**：SDAM 数量是 SoC 固件数据不可跨 SoC 抄；downstream DTS 必须逐通道清洗，一个坏通道整 ADC 不 probe，本地通道面已登记、SDAM 拓扑未采集，125 °C 占位 trip 须逐通道剔除、清洗未实施。先即时读验证换算、ADC_TM 最后启用，双系统阈值互相覆盖；本地标定未做、battery-guard 未武装、阈值所有权未定版，不构成试写授权。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 temp-alarm 结论批量记账（append-only）

- **形态/定位**：节点形态固定、报告型 zone 为主，无 ADC 时温度只是阶段估计，适合兜底不适合精细热管理（转达）。本地 `qcom,spmi-temp-alarm` 基底 14 区 + dtbo 2 区（95/115/145 °C trip）样本级已登记、不得称未知，但主线匹配未验，精细热管理靠 VADC NTC/TSENS。依据 [ELAINA_TEMP_ALARM_2026-12-25.md](docs/ELAINA_TEMP_ALARM_2026-12-25.md)（29 行，`7c61eef8…c560`），转达未本地复核原文，未提交上游。
- **父节点 disabled/GEN2 stage2**：父 PMIC 节点 disabled 时 zone 静默缺失，须逐颗核对启用，本地 7 区 disabled 超集形态已登记、本机 zone 对账未完成，不得宣称任一区可读、验收须逐区点名。某些 GEN2 revision 强制保留 stage2 硬件关机、DTS 无法覆盖，子类型/revision 先确认，早期只报告不改阈值；本地 revision 未登记、145 °C trip 与 stage2 关系未验，未实施，不构成试写授权。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 PON 结论批量记账（append-only）

- **框架/模板**：框架三件套齐，近代模板 PON 管按键、SDAM 管 reboot reason；写错通道不报错、只普通重启（转达）。本地 `pon_hlos@1300/pwrkey`（`qcom,pmk8350-pwrkey`、父节点 `qcom,pm8998-pon`、resin 并存）样本级已知、主线匹配未验，SDAM 通道未登记，不得预设 onyx 已走 SDAM 模板。依据 [ELAINA_PON_2026-12-25.md](docs/ELAINA_PON_2026-12-25.md)（29 行，`076c41b3…061`），转达未本地复核原文，未提交上游。
- **reboot reason/按键验收**：reboot reason 三路径（SDAM/PON spare/PSCI）只留一个权威写入者，以固件实际读取位置为准，onyx 通道查不到；本地读取位置未知、权威写入者未定版、未实施，探针回退不依赖。按键混合接线（pwrkey/resin/PMIC GPIO）逐键确认，验收看下一次启动实际落点不看命令退出码；本地其余按键未逐键登记，不构成试写授权。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 PMIC GPIO 结论批量记账（append-only）

- **驱动/SID**：驱动统一、三代 PMIC 组合已支持，大概率只需 DTS 数据；SID 是板级数据，写错 GPIO 读写正常但中断静默失效（转达）。本地 `pinctrl-spmi-gpio/mpp` 与 `pinctrl-msm`/`pinctrl-tuna` 并存、基底 `spmi@c42d000/pmk8550@0` 样本级已知，不得称未知；SID/APID/EL1 未采集未验，验收须逐引脚验中断，不能以 probe/回读代替。依据 [ELAINA_PMIC_GPIO_2026-12-25.md](docs/ELAINA_PMIC_GPIO_2026-12-25.md)（29 行，`3630365d…34ab`），转达未本地复核原文，未提交上游。
- **egpio/func 语义**：egpio 是 TLMM 引脚所有权机制与 PMIC 无关，DTS 表达有缺陷，远程归属引脚早期留空防静默夺权；本地远程归属清单未采集、留空策略未定版。func1-func4 语义逐引脚不同不可抄，只初始化本系统实际使用的引脚；本地 func 表未登记、未实施，不构成试写授权。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 SDAM 结论批量记账（append-only）

- **驱动/布局**：驱动/binding/PMK8550 先例成熟，不需新驱动；风险在实例分配与固件协议，onyx 布局查不到（转达）。本地 `pmk8550@0` 与 pon-log/LPG nvmem 样本级已知、不得称完全未知，SDAM 实例清单未登记。依据 [ELAINA_SDAM_2026-12-25.md](docs/ELAINA_SDAM_2026-12-25.md)（29 行，`5c78f20a…1538`），转达未本地复核原文，未提交上游。
- **共享状态/lemans 案例**：SDAM 是跨重启跨 OS 共享状态，不能当 NixOS 私有 scratch；先只读诊断，写路径待协议确认。本地 reboot/RTC offset/阈值所有权均未定版，未实施写入。lemans 案例 PSCRR 未启用时 reboot-mode 永久 deferred 静默普通重启、配置须同步；本地配置状态未采集，验收须看启动落点，不构成试写授权。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 LPG 结论批量记账（append-only）

- **驱动/接线**：驱动成熟、compatible fallback 先例多，大概率只需 DTS 数据；onyx PMIC/通道接线查不到（转达）。本地基底 `qcom,pm8350c-pwm` 节点（`pmxr2230@1/led-controller`，led@1/2/3 RGB）样本级已知、不得称完全未知，但装配未证、与板级明确的 AW21024 功能重叠未判别，不得按「只需 DTS」预设已接线，不为 LPG 设计通知灯路径。依据 [ELAINA_LPG_2026-12-25.md](docs/ELAINA_LPG_2026-12-25.md)（29 行，`35cbbeb7…13f`），转达未本地复核原文，未提交上游。
- **pattern/所有权/RGB 修复**：呼吸灯 pattern 活在 PMIC、跨固件交接存活，双系统按通道划分所有权、归 HyperOS 的不描述；PPG 变体走 SDAM/PBS，缺一 pattern 静默不可用。本地 nvmem `lpg_chan_sdam/lut_sdam` 已登记，通道所有权未划分未定版，未实施写入。2026-12-11 RGB 颜色缩放等修复合入未确认，基线应含或 cherry-pick 再评估；本地基线是否含修复未核，相关性待装配判别后评估，不构成试写授权。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 LED/闪光灯结论批量记账（append-only）

- **驱动/模块划分**：flash 驱动成熟、PM8550 有 compatible；flash/LPG/WLED 三模块勿混，WLED 对 AMOLED 非目标（转达）。本地 `qcom,qti-pm8350c-flash-led` 节点（pmxr2230 `flash_led@ee00`）样本级已知、不得称完全未知，但主线匹配未验；面板背光 DCS 控制、不走 WLED 本地已登记一致。依据 [ELAINA_LED_FLASH_2026-12-25.md](docs/ELAINA_LED_FLASH_2026-12-25.md)（29 行，`aaf4f95c…4716`），转达未本地复核原文，未提交上游。
- **电流上限/风险顺序**：电流/timeout 上限须来自本机 LED 规格/downstream DT、他机参数不可移植，首 bring-up 保守 torch、保留硬件 safety timer；本地 dtbo 口径已登记（通道 0+3，flash/torch 均 300 mA、torch 5 s 降 150 mA，基底 1500/500 mA 为 SoC 参考值、丢 overlay 禁止点亮），safety timer 形态未验。风险在 SPMI ownership、charger/热联动、双系统残留，顺序只读识别→保守 torch→短 strobe→最后 V4L2 同步；本地 SID/APID/EL1 未采集、`flash_therm` 热区已登记，顺序未实施、点亮须单独授权、相机后置不变，不构成点亮授权。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V29 轻量复核批量记账（append-only）

- **实跑全绿**：证据哈希 60 PASS / 0 FAIL / 1 SKIP；静态回归 109 / 0 / 17（rc=0），相对链接 2769 / 0 断裂；研究包 621 条目双索引指针一致、五看板与包内逐字节一致。依据 [CONSISTENCY_V29_2026-12-25.md](docs/audit/CONSISTENCY_V29_2026-12-25.md)（27 行，`ab30be54…45f`），主机侧只报不改，未碰设备。
- **观察**：docs 363/363 在包内且入 RESEARCH_INDEX，EVIDENCE_INDEX 命中 193/363（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；重复记账存量仍 25 条未增、只报不删；UKI v4 `c4c84aed…83f1b` 与 FD img `64ae5dd9…31178` 复算与授权绑定一致，v5 未替换 v4，R-072 结构未关闭。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜结论汇总再更新批量记账（append-only）

- **汇总更新**：[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) 204→260 行（`8778f536…2230`），新增 15 份结论并入（cpuidle、AOSS/QMP、SMEM/IPCC/SMP2P、watchdog、hwspinlock、SPMI、RTC、TCSR、ADC、temp-alarm、PON、PMIC GPIO、SDAM、LPG、LED/flash），合计 **39 份结论（1318 行）**，取代原「24 份/878 行、研究包 606 条目」口径，研究包现 622 条目。转达未本地复核原文，未提交上游。
- **总览**：框架普遍成熟，阻塞转到每代专属数据、firmware 再分发与 TZ/Gunyah/PMIC 所有权（EL1 映射、单写者、APID/SID 静默失效、SDAM 共享状态）；本地样本级口径修正已并入，不得称完全未知也不得称数据表就绪。伊蕾娜 PMIC MPP/AMUX、WLED/背光、charger/fuel gauge 三线在跑。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 14 点半小结批量记账（append-only）

- **小结内容**：续 14 点小结，14:00 后增量为伊蕾娜 15 份结论并入汇总（合计 39 份/1318 行）、remoteproc/SCM/RPMh 至 LPG/LED 各线要点、一致性 V29 全绿；研究包当时 622 条目 / `288fb868…601f2`，回归 109/0/17、链接 2780/0。依据 [SUMMARY_1430_2026-12-25.md](docs/SUMMARY_1430_2026-12-25.md)（74 行，`9294166a…d587`），主机侧未碰设备，伊蕾娜结论为转达未本地复核原文。
- **三门/待拍板不变**：探针第一段已授权待主机、第二段绑 v4 哈希未授权，userdata 核心集残余；builder/Mesa M0/CI 公开/U2/口令抄存等待拍板项不变，推荐不等于定版。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 待拍板清单复核更新批量记账（append-only）

- **复核结论**：13:51 后无新增用户拍板，A–E 共 13 项与推荐均不变，无一项被实施、接线、发送或注册；已定版项（签名 (a)、LSM/SiPolicy/pstore、探针第一段授权、研究包分享规则）不重复拍板。依据 [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md)（71→86 行，`4dd693f5…9fba1`），主机侧未碰设备。
- **指针/增量**：研究包指针更新为当时 623 条目 / `c120425a…241cf5`（取代 597 口径），回归 109/0/17、相对链接 2785/0，一致性 V29 全绿；伊蕾娜 39 份结论（转达、本地未独立复核原文）不新增即时拍板项，MPP/WLED/charger 三线在跑，所有权类结论为后续 bring-up 前置。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 风险登记复核批量记账（append-only）

- **本体/尾部口径**：`RISK_REGISTER.md` 523 行 `4bf41a6b…6c6b`，编号至 R-072、唯一编号 22 个，不得称登记 72 条，文首「共 63 条」为 12-24 历史口径；正文尾部停在今晨 V23 回填，下午定版未回填——B 集已加密上云、签名 (a) 定版、探针第一段已授权待主机（第二段绑 v4 未授权）、LSM/SiPolicy/pstore 定版、UKI v4 accept 17/17，尾部旧表述引用时以现行口径为准。依据 [RISK_REGISTER_RECHECK_2026-12-25.md](docs/risk/RISK_REGISTER_RECHECK_2026-12-25.md)（25 行，`504ea8b9…e69`），主机侧只读，未改登记正文、未碰设备。
- **残余/缺口**：R-064..R-072 九条无一整体关闭，残余与关闭条件续 13:14 复核不变，仅 R-072 指针更新（V29 全绿、研究包当时 623 条目），结构未关闭；登记缺口只报未编号——所有权类风险面（SMEM 单写者、hwspinlock 双 OS 互释、SPMI APID 整机崩、SDAM 共享状态、watchdog reserved；伊蕾娜转达未本地复核）正文命中 0 未入登记，口令/备用私钥单副本已扩为三件 + 手机 B 集明文待删，builder 上传面未同步，建议下批评估所有权类是否新增编号，不预关任何条目。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 风险登记下午定版回填批量记账（append-only）

- **回填内容**：`RISK_REGISTER.md` 523→599 行 `5bca20ed…ed27`，历史正文未改，新增「2026-12-25 下午定版回填」节、冲突时以新节为准：签名 (a) 09:49 定版（探针/L0 关闭三选一，R-064 残余运行时不预关）；B 集 10:01 加密上云、★残余仅 userdata 核心集；探针第一段 11:41 已授权待主机、第二段绑 v4 `c4c84aed…83f1b` 未授权、v5 不得沿用；LSM/SiPolicy/pstore 11:59 定版、UKI v4 accept 17/17、L3 转绿。依据 [RISK_REGISTER.md](RISK_REGISTER.md)，主机侧未碰设备。
- **缺口/计数**：缺口只报未编号——所有权类风险面（SMEM 单写者/hwspinlock 互释/SPMI APID/SDAM/watchdog reserved，伊蕾娜转达未本地复核）、口令/备用私钥三件单副本+手机 B 集明文待删、builder 上传面待拍板；计数口径不变（编号至 R-072、唯一编号 22 个），新增节 6 条相对链接实查全存在，R-064..R-072 九条无一整体关闭、R-072 结构未关闭。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 决策日志漂移回填批量记账（append-only）

- **回填内容**：`DECISION_LOG.md` 296→327 行 `d7307d68…d2d5bd`，历史正文未改，新增「2026-12-25 决策日志漂移回填」节：补登记用户 12:22 拍板的研究包分享规则（更新包可直接发伊蕾娜、无需每次确认，standing rule；整包内部资料不公开转发，UNVERIFIED 不外传不刷机；协作规则不改变三门/探针授权边界）。依据 [DECISION_LOG.md](DECISION_LOG.md)，主机侧未碰设备。
- **取代口径/无新增定版**：历史「决策队列」已被 12-25 尾三节（签名 (a) 09:49、探针第一段 11:41、LSM/SiPolicy/pstore 11:59）与本节取代，风险计数以唯一编号 22 个为准、不得称登记 72 条；11:59 后除分享规则外无新增技术定版，下午草案均未接线/发送/注册，待拍板 A–E 13 项与推荐不变、推荐不等于定版。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 路线图漂移复核批量记账（append-only）

- **本体/时点口径**：`docs/ROADMAP.md` 583 行 `912fc2c2…d0be`，与 13:26 补 §19 时登记一致、未再追加；§19 为现行口径节，§9–§18 为 12-24 时点口径，引用须带时点、不得当现行。依据 [ROADMAP_DRIFT_RECHECK_2026-12-25.md](docs/audit/ROADMAP_DRIFT_RECHECK_2026-12-25.md)（25 行，`74c6fb32…e19`），主机侧只读，未改路线图正文、未碰设备。
- **§19 后增量/计数漂移**：伊蕾娜结论 24→39 份并入汇总（转达未本地复核原文）、一致性 V29 全绿、风险/决策日志回填、待拍板 A–E 13 项不变，均为登记/公开研究层，不改关键路径、不折算门禁进度；§19.3 计数已滞后（研究包 577→当时 624 条目、相对链接 2515→2814/0，回归 109/0/17 不变），引用计数以登记处现行口径为准，R-072 结构未关闭，建议下批 append 时点行、阶段表无须改（未实施）。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 SBOM 漂移复核批量记账（append-only）

- **本体无漂移**：manifest 68 条/29,130 B `ab0bf16d…bd0f`、生成器 `ff5a1efc…4492` 与 13:22 登记一致；自测 13/13，两跑 CycloneDX 1.5 字节一致（69 组件、输出 `4c5edddd…bb85e`、license 恰 7、bom-ref 69 唯一）。`SBOM.md` 993 行 `bb304c21…ca12`，尾节三门/定版口径与现行一致、历史「513 条目」已由尾节取代。依据 [SBOM_DRIFT_RECHECK_2026-12-25.md](docs/ci/SBOM_DRIFT_RECHECK_2026-12-25.md)（39 行，`1dacabfc…e075`），主机侧只报不改，未碰设备。
- **残余漂移/覆盖**：尾节研究包计数 576 滞后于当时实查 625 条目/`0093fa5c…453b`（双索引指针一致），仅指针层、建议下批 append 时点行（未实施）；覆盖未完备不变（无 Mesa/btqca 条目，草案未接线/未启用待集成批定版），下午新增均为自有代码/文档/转达结论、无新外部二进制物料，不得称物料完备；schema 未官方校验，CI/公开边界/builder 待拍板不变。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 恢复状态漂移复核批量记账（append-only）

- **本体无实质漂移**：`RECOVERY_STATUS.md` 626 行 `904d327b…b08df`，与 13:08 漂移回填后一致、未再追加，包内副本逐字节一致；末节仍为现行口径（B 集加密上云完成、★残余仅 userdata 核心集、签名 (a) 定版/探针第一段已授权），历史正文过时口径已被尾节取代、引用以末节为准。依据 [RECOVERY_DRIFT_RECHECK_2026-12-25.md](docs/recovery/RECOVERY_DRIFT_RECHECK_2026-12-25.md)（52 行，`14bba61f…d5c`），主机侧只报不改，未碰设备、未解密、未读口令。
- **文件级/缺口**：★A 集 manifest 10/10 OK，B 集加密件 `a93832d2…5238`、异地加密件 `c4810f07…854c` 与登记一致、明文未落 VM，官方同版包在位 10,781,814,919 B（未重哈希全包）；残余漂移仅指针层（骨干复核记 565 条目、异地快照 496 条目时点，现行当时 626 条目、异地不含增量，R-072 结构未关闭）；缺口无变化——G-D5 关闭（包内部自洽级、FEC 仅抽样）、G-D3 大部关闭残余 userdata、G-D2 部分、G-D4 未演、G-D1/G-D6/G-D7 开放、☆双槽/GPT 快照未满足，口令单副本、手机 B 集明文待删不变；通道零验证、实刷零次，恢复骨干仍未成立、不得承诺刷官方包即可恢复。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V30 轻量复核批量记账（append-only）

- **实跑全绿**：证据哈希 60 PASS/0 FAIL/1 SKIP；回归 109/0/17（rc=0，25.5s），相对链接 2831/0 断裂；研究包当时 627 条目/13,417,195 B/`eea2a953…ac1513`，双索引指针同为 627 不滞后，五看板与包内逐字节一致。依据 [CONSISTENCY_V30_2026-12-25.md](docs/audit/CONSISTENCY_V30_2026-12-25.md)（27 行，`35689825…8b77a`），主机侧只报不改，未碰设备。
- **覆盖/载荷**：docs 369/369 在包内且入 RESEARCH_INDEX，EVIDENCE_INDEX 命中 199/369（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致，v5 未替换 v4；重复记账存量 25 条未增，V30 本身待本批记账入包、R-072 结构未关闭。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 构建矩阵漂移复核批量记账（append-only）

- **本体/时点口径**：`BUILD_MATRIX.md` 358 行 `3d387eac…8d1f`，包内副本逐字节一致；尾节停在今晨 V23 回填、其后无追加，正文主体为 12-24 V1–V7 变体表与追加节，引用须带时点，V7「nix 缺失/内核未构建」等旧口径已被尾节取代、冲突以尾节及现行口径为准。依据 [BUILD_MATRIX_DRIFT_RECHECK_2026-12-25.md](docs/ci/BUILD_MATRIX_DRIFT_RECHECK_2026-12-25.md)（53 行，`0490b3be…ef47`），主机侧只报不改，未改矩阵正文、未新构建、未碰设备。
- **尾节后增量/无漂移项**：UKI v4 `c4c84aed…83f1b` 复算一致、accept 17/17、第二段绑定未授权，v5 双钥草案不替换 v4、不得沿用授权，FD img `64ae5dd9…31178` 与第一段授权一致，stage2 lsm=bpf 落地、Mesa/battery-guard 草案未接线、CI 本地化、签名 (a)/LSM/SiPolicy/pstore 定版、B 集上云，均未入矩阵、未改变已授权载荷哈希；V3 干净重建/V4 DEBUG/V5 SecureBoot/V6 变体仍未构建，aarch64 builder 未开通、NixOS 全构建仍不可达，矩阵未构建行无漂移；计数指针当时研究包 628 条目/回归 109/0/17/链接 2837/0，矩阵内旧计数为时点量，R-072 结构未关闭，建议下批 append 时点行（未实施）。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 驱动矩阵漂移复核批量记账（append-only）

- **本体/总矩阵滞后行**：`DRIVER_MATRIX.md` 696 行/85,360 B `651ab661…e369c`，研究包（当时 629 条目）内副本逐字节一致；尾节停在今晨 V23 回填（第 694 行）、其后无追加，正文主体为 12-24 总矩阵与 V4–V14 追加节，引用须带时点。总矩阵滞后行：PMIC 仍记「仅 pm7550ba 线索」（本地样本已登记 pmk8550 形态、SID/APID/EL1 未采集）、相机「传感器未知」（已登记 IMX882/OV08F/OV20B40 双供）、显示「双供疑似/选供未知」（面板 `mdss_dsi_o10u_42_02_0a_dsc_vid` 已闭合、选供为 ABL cmdline 静态解码、本机真实 cmdline 未采集）、触控选份已解码为 GPIO27 电平（未采）；均为样本/静态级，不得称本机等同或可用。依据 [DRIVER_MATRIX_DRIFT_RECHECK_2026-12-25.md](docs/hardware/DRIVER_MATRIX_DRIFT_RECHECK_2026-12-25.md)（91 行，`e8e32f39…04bc704a`），主机侧只报不改，未改矩阵正文、未碰设备。
- **尾节后增量/无漂移项**：闭包复算未入矩阵（L0 89 件 CRC/protected 双零、WiFi 75 件基线+固件五件未决、显示/触控 93、GPU 88、音频 H-PD-2 BLOCKED、传感器配置更正 64、基带 77 六门未开、相机 67 RAW 后置、电源 55+guard 草案未接线未武装、NFC ST21NFC 与 `qcom,sn-nci` 节点不匹配）；Mesa pin 26.3.3 无 825、overlay 草案未接线 M0 待拍板，btqca `load_uA` 阻塞降为 L2 功能定版，伊蕾娜 39 份结论（转达未本地复核）所有权类风险未入矩阵，签名 (a)/B 集上云/探针第一段已授权等定版状态滞后；L0 冻结与 L1/L2 分级不变、运行时验证仍为零、R-070 6/7 未满足，计数当时 629 条目/回归 109/0/17/链接 2842/0、R-072 结构未关闭，建议下批 append 时点行（未实施）。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 主线迁移路线漂移复核批量记账（append-only）

- **本体/尾节滞后**：`MAINLINE_MIGRATION_ROADMAP.md` 507 行/74,584 B `a782425a…e8275`，研究包（当时 630 条目）内副本逐字节一致；尾节停在今晨 V23 回填、其后无追加，正文主体为 12-24 §0–§8 与 V4–V14/NM 追加节，引用须带时点。尾节「残余 B 集/签名定版未给/探针授权未给/UKI v3」均已滞后不得再引：B 集已加密上云、★残余仅 userdata，签名 (a) 已定版残余运行时，探针第一段已授权待主机、第二段绑 v4 `c4c84aed…83f1b` 未授权且 v5 不得沿用，btqca `load_uA` 阻塞降为 L2 功能定版。依据 [MAINLINE_MIGRATION_DRIFT_RECHECK_2026-12-25.md](docs/kernel/MAINLINE_MIGRATION_DRIFT_RECHECK_2026-12-25.md)（42 行，`18942700…43b2c`），主机侧只报不改，未改路线图正文、未提交上游、未碰设备。
- **正文滞后行/尾节后增量**：PMIC「仅 pm7550ba 线索」、相机「传感器未知」、显示双供/DDIC、触控 tm/csot、WiFi、SMMU 等行已被本地样本/静态实证或伊蕾娜转达修正方向取代未回填（pmk8550 形态、IMX882/OV08F/OV20B40、面板已闭合且选供为 ABL cmdline 静态解码、触控选份收窄为 GPIO27 电平一采、WCN7750/icnss2、SMMU 按 MMU-500 方向），均为样本/静态级，不得称本机等同或可用；伊蕾娜 39 份结论（转达未本地复核）与本地路线一致，上游化 bindings 先行/不得冒充 compatible，postmarketOS/mobile-nixos 无 onyx 支持，A825 firmware 无可再分发来源，Mesa A825 已进 main 未进 26.3 且 overlay 草案未接线 M0 待拍板，所有权类风险面未入路线图，aarch64 builder 未开通、待拍板 13 项不变；双轨/不混搭/M0–M7 门禁/L0 冻结不变，M0 未关闭、运行时验证仍为零、R-070 6/7 未满足，计数当时 630 条目/回归 109/0/17/链接 2847/0、R-072 结构未关闭，建议下批 append 时点行（未实施）。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 项目状态看板漂移复核批量记账（append-only）

- **本体一致/文首滞后**：五看板（PROJECT_STATUS 1289 行、TASK_BOARD 1321、CHANGELOG 695、EVIDENCE_INDEX 1713、RESEARCH_INDEX 1889）与研究包（当时 631 条目）内副本逐字节一致，包内 docs 373 件与本地同数，看板内相对链接 1287 条 0 断裂，docs 373/373 入 RESEARCH_INDEX、EVIDENCE_INDEX 路径命中 173/373（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）。文首里程碑/任务表停在 12-24（KMI 未完成/BLOCKED、探针未授权、★未满足、旧 FD/img 哈希、nix 缺失），均已被尾部 append 节取代，引用须带时点、旧哈希不得当授权载荷（现行 FD img `64ae5dd9…31178`、UKI v4 `c4c84aed…83f1b`，v5 不得沿用授权）。依据 [PROJECT_STATUS_BOARD_DRIFT_RECHECK_2026-12-25.md](docs/audit/PROJECT_STATUS_BOARD_DRIFT_RECHECK_2026-12-25.md)（31 行，`810af7f6…d813`），主机侧只报不改，未改五看板正文、未碰设备。
- **尾部/计数/无漂移项**：五看板尾节同为 12-25 下午主线漂移记账、三门表述与现行一致；PROJECT/TASK/CHANGELOG 计数指针滞后一批（当时 630 条目/链接 2847/0），631 指针仅在双索引，R-072 结构未关闭；重复长行组数 19/37/11 只报不删（与 V30「25 条」口径不同）；伊蕾娜 39 份结论转达未本地复核、待拍板 13 项不变。三门、L0/L1/L2 分级、M2–M5 未达成、运行时零验证、R-070 6/7、恢复骨干未成立无漂移，建议下批 append 时点指针行（未实施）；计数当时 631 条目/回归 109/0/17/链接 2862/0。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 15 点阶段小结批量记账（append-only）

- **14:30 后增量**：待拍板 A–E 共 13 项与推荐不变、无一项被实施/接线/发送/注册；风险登记/决策日志下午定版 append-only 回填（所有权类风险面只报未编号、口令/备用私钥三件单副本+手机 B 集明文待删）；路线图/SBOM/恢复/构建/驱动/主线/看板漂移复核均为指针层滞后、无实质漂移；一致性 V30 全绿（证据哈希 60/0/1、回归 109/0/17）。依据 [SUMMARY_1500_2026-12-25.md](docs/SUMMARY_1500_2026-12-25.md)（63 行，`e85f18b2…0cc16`），主机侧未碰设备。伊蕾娜 39 份结论为转达未本地复核，MPP/AMUX、WLED/背光、charger/fuel gauge 三线结论未回。
- **计数/三门**：小结时点研究包 632 条目/13,430,074 B/`aad59588…211dc9`、回归 109/0/17、链接 2868/0，R-072 结构未关闭。①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希，v5 不得沿用）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 证据索引漂移复核批量记账（append-only）

- **本体一致/覆盖口径**：`EVIDENCE_INDEX.md` 1719 行 `f71c214a…cc3be` 与研究包（当时 633 条目）内副本逐字节一致，索引内相对链接 151/0，尾部指针已到 633 与 RESEARCH_INDEX 一致不滞后（本复核入包后将滞后一批，R-072 结构未关闭）。docs 375/375 入 RESEARCH_INDEX，EVIDENCE 路径命中 175/375、文件名 205/375，双索引并集覆盖，不得称每份 docs 均入 EVIDENCE；伊蕾娜 40 份结论双索引 40/40，均为转达未本地复核原文。依据 [EVIDENCE_INDEX_DRIFT_RECHECK_2026-12-25.md](docs/audit/EVIDENCE_INDEX_DRIFT_RECHECK_2026-12-25.md)（30 行，`75f56278…37db`），主机侧只报不改，未改索引正文、未碰设备。
- **登记缺口/文首滞后/无漂移项**：根文档现行哈希登记不齐（BUILD_MATRIX/MAINLINE/RECOVERY 与三看板现行哈希未在本索引登记），不得称本索引为现行哈希全集；文首停在 12-24（27+份、旧包名、KMI 尚未入册）已被尾节取代，引用须带时点；重复长行 18 组、一节标题重复，只报不删。证据等级分级与尾节限定一致，三门、L0 冻结与 L1/L2 分级、M2–M5 未达成、运行时零验证、R-070 6/7、恢复骨干未成立无漂移；计数当时 633 条目/回归 109/0/17/链接 2873/0。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 研究索引漂移复核批量记账（append-only）

- **本体一致/覆盖口径**：`RESEARCH_INDEX.md` 1898 行 `ab2e58e5…0552` 与研究包（当时 634 条目）内副本逐字节一致，索引内相对链接 532/0，尾部指针已到 634 与 EVIDENCE_INDEX 一致不滞后（本复核入包后将滞后一批，R-072 结构未关闭）。docs 376/376 入本索引，EVIDENCE 路径命中 176/376，双索引并集覆盖，不得称每份 docs 均入 EVIDENCE；伊蕾娜 40 份结论双索引 40/40，均为转达未本地复核原文。依据 [RESEARCH_INDEX_DRIFT_RECHECK_2026-12-25.md](docs/audit/RESEARCH_INDEX_DRIFT_RECHECK_2026-12-25.md)（29 行，`60d0390a…db67`），主机侧只报不改，未改索引正文、未碰设备。
- **登记缺口/文首滞后/无漂移项**：根文档现行哈希登记不齐（仅 RISK/DECISION/SBOM 短前缀在册），不得称本索引为现行哈希全集；文首停在 12-24（nix 缺失/未求值/探针待授权）已被尾节取代，旧包名 20 处为历史登记，引用须带时点；重复长行 21 组、一节标题重复，只报不删。证据分级/红线与现行一致，三门、L0 冻结与 L1/L2 分级、M2–M5 未达成、运行时零验证、R-070 6/7、恢复骨干未成立无漂移；计数当时 634 条目/回归 109/0/17/链接 2878/0。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 变更日志漂移复核批量记账（append-only）

- **本体一致/计数结构漂移**：`CHANGELOG.md` 703 行 `b5396e19…c140e` 与研究包（当时 635 条目）内副本逐字节一致，日志内相对链接 138/0，尾条与上批记账一致（本复核入包后将再滞后一批，R-072 结构未关闭）。本日志不载现行计数（无「635 条目」，最近为 632 条目时点），计数以双索引指针为准；旧包名 21 处为历史登记，第 456 行后 125 条无日期标题、一节标题重复、长行重复 11 组，只报不删。依据 [CHANGELOG_DRIFT_RECHECK_2026-12-25.md](docs/audit/CHANGELOG_DRIFT_RECHECK_2026-12-25.md)（29 行，`bfc3b07f…0faf5`），主机侧只报不改，未改日志正文、未碰设备。
- **历史口径/无漂移项**：签名三选一/探针未授权/B 集仅哈希等历史口径已被尾部定版条目取代，引用须带时点；docs 链接 123/377 非全量索引，伊蕾娜 40 份结论转达未本地复核。三门、L0 冻结与 L1/L2 分级、M2–M5 未达成、运行时零验证、R-070 6/7、恢复骨干未成立无漂移；计数当时 635 条目/回归 109/0/17/链接 2883/0。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 任务板漂移复核批量记账（append-only）

- **本体一致/计数结构漂移**：`TASK_BOARD.md` 1341 行 `746e3fc6…42281` 与研究包（当时 636 条目）内副本逐字节一致，板内相对链接 218/0，尾节与上批记账一致（本复核入包后将再滞后一批，R-072 结构未关闭）。本板不载现行计数（无「636 条目」，最近为尾节 635 条目时点登记），计数以双索引指针为准；重复节标题 2 组、重复长行 37 组只报不删，「风险登记至少 72 条」15 处为 12-24 历史口径、现行唯一编号 22 个不得称登记 72 条。依据 [TASK_BOARD_DRIFT_RECHECK_2026-12-25.md](docs/audit/TASK_BOARD_DRIFT_RECHECK_2026-12-25.md)（28 行，`1d186a20…8b548e`），主机侧只报不改，未改任务板正文、未碰设备。
- **历史口径/无漂移项**：文首 12-24 任务表（KMI BLOCKED、nix 缺失、探针 WAIT-DEVICE、决策队列）及签名三选一/B 集仅哈希等历史口径已被尾节定版取代，引用须带时点；docs 链接 171/378 非全量索引，伊蕾娜 40 份结论转达未本地复核。三门、L0 冻结与 L1/L2 分级、M2–M5 未达成、运行时零验证、R-070 6/7、恢复骨干未成立无漂移；计数当时 636 条目/回归 109/0/17/链接 2888/0。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 项目状态漂移复核批量记账（append-only）

- **本体一致/计数结构漂移**：`PROJECT_STATUS.md` 1324 行 `0f16c2d1…588b1` 与研究包（当时 637 条目）内副本逐字节一致，文件内相对链接 268/0，尾节与上批记账一致（本复核入包后将再滞后一批，R-072 结构未关闭）。本文件不载现行计数（无「637 条目」，最近为尾节 636 条目时点登记），计数以双索引指针为准；重复节标题 2 组、重复长行 19 组只报不删，「72 条」23 处为历史口径、现行唯一编号 22 个不得称登记 72 条。依据 [PROJECT_STATUS_DRIFT_RECHECK_2026-12-25.md](docs/audit/PROJECT_STATUS_DRIFT_RECHECK_2026-12-25.md)（28 行，`ee63c35b…1ee69`），主机侧只报不改，未改项目状态正文、未碰设备。
- **历史口径/无漂移项**：文首 12-24 里程碑表（KMI 未完成、探针未授权、旧 FD/img 哈希）及签名三选一/B 集仅哈希等历史口径已被尾节定版取代，引用须带时点、旧哈希不得当授权载荷；docs 链接 225/379 非全量索引，伊蕾娜 40 份结论转达未本地复核。三门、L0 冻结与 L1/L2 分级、M2–M5 未达成、运行时零验证、R-070 6/7、恢复骨干未成立无漂移；计数当时 637 条目/回归 109/0/17/链接 2893/0。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V31 轻量复核批量记账（append-only）

- **实跑全绿**：证据哈希 60 PASS/0 FAIL/1 SKIP；回归 109/0/17（rc=0，24.8s），相对链接 2898/0 断裂；研究包当时 638 条目 / 13,437,955 B / `01884ea6…8f327`，双索引指针同为 638 不滞后，五看板与包内逐字节一致。依据 [CONSISTENCY_V31_2026-12-25.md](docs/audit/CONSISTENCY_V31_2026-12-25.md)（27 行，`a77e1113…a933`），主机侧只报不改，未碰设备。
- **观察/载荷复算**：docs 380/380 在包内且入 RESEARCH_INDEX，EVIDENCE_INDEX 命中 210/380，双索引并集覆盖，不得称每份 docs 均入 EVIDENCE；重复记账存量仍 25 条未增，只报不删；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 与授权绑定一致，v5 未替换 v4；V31 本身待本批记账入包，R-072 结构未关闭。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 15 点半阶段小结批量记账（append-only）

- **15 点后增量**：证据/研究双索引、变更日志/任务板/项目状态漂移复核均为本体一致、历史口径已被尾节取代、重复存量只报不删；一致性 V31 全绿（证据哈希 60/0/1、回归 109/0/17、链接 2898/0，UKI v4/FD 复算与授权绑定一致、v5 未替换 v4）。依据 [SUMMARY_1530_2026-12-25.md](docs/SUMMARY_1530_2026-12-25.md)（55 行，`9d53acac…9e71`），主机侧未碰设备、未改门禁、无新增拍板；小结时点研究包 639 条目、回归 109/0/17、链接 2904/0，伊蕾娜 MPP/AMUX、WLED/背光、charger/fuel gauge 三线结论未回（转达限定不变）。
- **无漂移项**：三门、L0 冻结与 L1/L2 分级、M2–M5 未达成、运行时验证仍为零、R-070 6/7 未满足、恢复骨干仍未成立、builder 未开通、NixOS 全构建不可达、待拍板 A–E 共 13 项不变；R-072 结构未关闭。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 待拍板清单复核更新批量记账（append-only）

- **复核结论**：14:27 后无新增用户拍板，A–E 共 13 项与推荐均不变，无一项被实施、接线、发送或注册；已定版项不重复拍板。依据 [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md)（86→105 行，`9af81ee9…516f`），主机侧未碰设备。
- **指针/增量**：研究包指针更新为当时 640 条目（`86768bae…06ea24`），取代 623 口径，回归 109/0/17、相对链接 2909/0，一致性 V31 全绿；其间增量均为登记/复核层，不新增即时拍板项、不折算门禁进度；伊蕾娜 40 份结论在册（转达未本地复核原文），MPP/WLED/charger 三线结论未回，所有权类风险只报未编号。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 风险登记复核更新批量记账（append-only）

- **复核结论**：上轮建议已落地，`RISK_REGISTER.md` 已 append-only 回填下午定版（523→599 行，`5bca20ed…ed27`，历史正文未改），与研究包当时 640 条目（`0728f1e0…f1539`）内副本逐字节一致，登记内相对链接 113/0；编号至 R-072、唯一编号 22 个，不得称登记 72 条，文首「共 63 条」为 12-24 历史口径。依据 [RISK_REGISTER_RECHECK_2026-12-25.md](docs/risk/RISK_REGISTER_RECHECK_2026-12-25.md)（25→33 行，`1bfafe76…5f37`），主机侧未碰设备。
- **残余/缺口**：尾部口径已现行化（签名 (a) 定版残余运行时、B 集已上云★残余仅 userdata、探针第一段已授权待主机/第二段绑 v4 未授权、LSM/SiPolicy/pstore 定版、v4 accept 17/17）；14:27 后无新增拍板、待拍板 13 项不变。R-064..R-072 九条仍无一整体关闭，R-072 仅指针层推进（V31 全绿）结构未关闭；所有权类风险只报登记仍未编号（伊蕾娜 40 份结论转达未本地复核、MPP/WLED/charger 三线未回），口令/备用私钥单副本与 builder 上传面已登记待拍板/抄存，未注册未上传。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 16 点阶段小结批量记账（append-only）

- **15 点半后增量**：待拍板清单复核更新（14:27 后无新增拍板，A–E 共 13 项与推荐不变，无一项被实施/接线/发送/注册；伊蕾娜 40 份结论在册转达未本地复核，MPP/AMUX、WLED/背光、charger/fuel gauge 三线未回）与风险登记复核更新（`RISK_REGISTER.md` 523→599 行、历史正文未改，编号至 R-072 唯一编号 22 个不得称登记 72 条，尾部口径已现行化，R-064..R-072 九条仍无一整体关闭、R-072 仅指针层推进结构未关闭，所有权类风险只报未编号）。依据 [SUMMARY_1600_2026-12-25.md](docs/SUMMARY_1600_2026-12-25.md)（52 行，`b5925623…b5d8`），主机侧未碰设备、未改门禁、无新增拍板；小结时点研究包 640 条目、回归 109/0/17、链接 2921/0。
- **无漂移项**：三门、L0 冻结与 L1/L2 分级、M2–M5 未达成、运行时验证仍为零、R-070 6/7 未满足、恢复骨干仍未成立、builder 未开通、NixOS 全构建不可达、待拍板 A–E 共 13 项不变；R-072 结构未关闭。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 MPP/AMUX、WLED、charger/FG 三结论批量记账（append-only）

- **三线回传落盘**：伊蕾娜已核对 640 条目版研究包为基准，MPP/AMUX、WLED/背光、charger/fuel gauge 三结论落盘，结论总数 39→42 份，汇总 append 增补节（260→297 行，`0963d8c4…25f`）；均为转达、本地未独立复核原文。16 点小结已于上批（641 条目）记账入包，本批不重复记账。依据 [ELAINA_MPP_AMUX_2026-12-25.md](docs/ELAINA_MPP_AMUX_2026-12-25.md)（24 行，`b75dde10…fd4c`）、[ELAINA_WLED_2026-12-25.md](docs/ELAINA_WLED_2026-12-25.md)（24 行，`6226b4b0…a2c4`）、[ELAINA_CHARGER_FG_2026-12-25.md](docs/ELAINA_CHARGER_FG_2026-12-25.md)（24 行，`2f0afc4f…37d6`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：MPP 近代 PM8550 家族无节点、替代 ADC AMUX 经 SDAM 路由，onyx 不预留 MPP（本地 vendor `pinctrl-spmi-gpio/mpp` 形态样本级已知、mainline 节点未验，adc5-gen3 已登记、Gen4/映射未登记，SDAM 所有权未定版）；WLED qcom-wled 停 PM8150L、onyx AMOLED 走 DDIC/DCS，默认不 bring-up（本地 DCS 背光已登记，LPG 装配未证不得混同，点亮须单独授权）；charger/FG 无 SPMI 直驱、走 pmic-glink+battmgr/ADSP charger_pd，90W 非目标先 PD、风险在状态机所有权（本地 H-PD-2 BLOCKED，快充/suspend OUT 不变，ishtar 为他机先例不得冒充 onyx）。伊蕾娜已接补线 USB Type-C/PD、TSENS、DDR devfreq/bwmon 三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V32 轻量复核批量记账（append-only）

- **复核结论**：只报不改、唯一新增文件；证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0），相对链接 2946/0 断裂，研究包当时 644 条目（13,449,610 B，`d0cc935a…64f5`）双索引指针同为 644 不滞后，五看板与包内逐字节一致。依据 [CONSISTENCY_V32_2026-12-25.md](docs/audit/CONSISTENCY_V32_2026-12-25.md)（27 行，`db752031…3def`），主机侧未碰设备。
- **观察/载荷**：docs 386/386 在包内且入 RESEARCH_INDEX，EVIDENCE_INDEX 命中 216/386，双索引并集覆盖、勿称每份 docs 均入 EVIDENCE；重复记账存量仍 25 条未增、只报不删。UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致，v5 双钥草案未替换 v4；伊蕾娜 42 份结论均为转达未本地复核原文；R-072 结构未关闭。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 TSENS、USB Type-C/PD 两结论批量记账（append-only）

- **两线回传落盘**：伊蕾娜已核对 644 条目版研究包为基准，TSENS 热传感器、USB Type-C/PD 两结论落盘，结论总数 42→44 份，汇总 append 增补节（297→333 行，`9390790b…4412`）；均为转达、本地未独立复核原文。依据 [ELAINA_TSENS_2026-12-25.md](docs/ELAINA_TSENS_2026-12-25.md)（25 行，`abb7d983…6036`）、[ELAINA_USB_TYPEC_PD_2026-12-25.md](docs/ELAINA_USB_TYPEC_PD_2026-12-25.md)（26 行，`96339053…34ee`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：TSENS qcom-tsens 成熟、近代 v2 靠 fallback、自校准不需 qfprom cell，DCVS 闭环在 LMH+EPSS、Linux 只留 critical，onyx critical-only 不抄下游降频表（本地 TSENS×4/39 区映射与 EPSS 四域样本级在册，校准/LMH 阈值、SPI/max-reset 未知/未登记，L0 不改 trip 不变）；USB Type-C/PD 非 AP tcpm 直驱、走 PMIC GLINK+ucsi_glink+altmode+battmgr、PD 状态机在固件/aDSP，ishtar 零售先例为他机不得冒充 onyx，suspend 插拔 dwc3 reset 坑与 freezable wq 合入未确认，onyx 顺序固件可见→UCSI→peripheral→保守 PD sink→OTG（本地 H-PD-2 BLOCKED，快充/suspend/DP 后置不变）。伊蕾娜 DDR devfreq/bwmon 在跑，已补 perf PMU/CoreSight、CPU 拓扑与能效模型两线维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 DDR devfreq/bwmon 结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 DDR devfreq/bwmon 线结论落盘，结论总数 44→45 份，汇总 append 增补节（333→368 行，`d8d40334…d8a`）；均为转达、本地未独立复核原文。依据 [ELAINA_DDR_DEVFREQ_BWMON_2026-12-25.md](docs/ELAINA_DDR_DEVFREQ_BWMON_2026-12-25.md)（31 行，`ff962a15…b228`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：主线无 DDR 控制器/PHY 驱动与经典 devfreq 设备，XBL 初始化、interconnect→RPMh BCM 向 AOSS 带宽投票定 DDR/LLCC 频率；两条投票路径为 CPU OPP `opp-peak-kBps` 静态聚合与 icc-bwmon zone 阈值动态投票，下游 memlat/bw_hwmon 不在主线、数值勿搬；坑为投票不回落、sdm845 fallback 封顶、bwmon 缺席 INT_MAX 满速阻 AOSS 睡眠；SM8735 不需新驱动需数据（拓扑/BCM、OPP 带宽表、bwmon 参数、LLCC），门槛在 EL1 投票接受度与 HyperOS 所有权划分（本地 qnoc-tuna/icc-rpmh 与 vendor `qcom-dcvs`/`dcvs_fp`、`llcc-qcom` 样本级在册，memlat 表仅投票锚点非 OPP 定义，拓扑/BCM、OPP 带宽表、bwmon 参数、LLCC slice 表未采集，所有权未定版，suspend 默认禁用不变）。伊蕾娜 perf PMU/CoreSight、CPU 拓扑与能效模型、DSI PHY/MDSS/DPU 三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 CPU 拓扑与能效模型结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜已核对 645 条目版研究包为基准，CPU 拓扑与能效模型线结论落盘，结论总数 45→46 份，汇总 append 增补节（368→401 行，`df5c4020…30e`）；均为转达、本地未独立复核原文。依据 [ELAINA_CPU_TOPOLOGY_EM_2026-12-25.md](docs/ELAINA_CPU_TOPOLOGY_EM_2026-12-25.md)（31 行，`bddb2c99…59a`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：框架成熟、数值是难点（capacity-dmips-mhz + dynamic-power-coefficient + cpufreq OPP，EAS EM+PELT 选核、schedutil 选频，capacity 归一 1024 全有全无漏一核回落）；厂商初始值不可信（SM8550 原始值致游戏误派 A510、2026-01 Odin2 功率计实测修正已 Applied，SM8650 capacity 基准推翻、v3 合入未确认）；SM8735 推断无小核四档（1×3.2+3×3.0+2×2.8+2×2.0），域划分先于数值、勿抄相邻表，公开数值查不到（本地 cpu-map 2+3+2+1、四频率域、capacity cpu0–6=1024/cpu7=1157、prime 3.2064 GHz 样本级在册，样本值近拉平只作锚点，coeff 未登记、各档未逐核实测，L0 不依赖 EAS 数值不变）。伊蕾娜已补 thermal cooling 一线，与 perf PMU/CoreSight、DSI PHY/MDSS/DPU 维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 DSI PHY/MDSS/DPU、perf PMU/CoreSight 两结论批量记账（append-only）

- **两线回传落盘**：伊蕾娜 DSI 显示 PHY 与 MDSS/DPU 线已核对 647 条目版研究包为基准、perf PMU 与 CoreSight 线已核对 648 条目版为基准，两结论落盘，结论总数 46→48 份，汇总 append 增补节（401→465 行，`bd1bc56d…a79`）；均为转达、本地未独立复核原文。依据 [ELAINA_DSI_MDSS_DPU_2026-12-25.md](docs/ELAINA_DSI_MDSS_DPU_2026-12-25.md)（33 行，`563669c7…51a`）、[ELAINA_PERF_PMU_CORESIGHT_2026-12-25.md](docs/ELAINA_PERF_PMU_CORESIGHT_2026-12-25.md)（36 行，`57c0718e…fe67`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：DSI 同 drm/msm 框架、dsi-phy-7nm 家族扩展，但 8750 PHY 与 8650 quite different 不能只改 compatible、PLL/digital top 坑致黑屏无错；零售显示验证薄弱（ishtar 只 bootloader fb、Pad3 初始无 panel、8750 MTP blank/PLL/RCG 坑，catalog 合入≠点亮）；DSC 拓扑/TE/单 slice 除零修复须在基线、LTPO 非通用上游，onyx 先固定 60/120+GOP 保底（本地面板 `mdss_dsi_o10u_42_02_0a_dsc_vid` 已闭合含 `dsc_vid` 按 DSC 核实、选供 ABL cmdline 静态解码、vendor 闭包样本级在册，DDIC/lane/TE/LTPO 未定版，GOP 类型未知、显示不作探针判据，L0 framebuffer IN/触控 OUT 不变）；perf CPU PMU 通用 `arm,armv8-pmuv3`+`arm_pmuv3`、DTS 基本只中断（8650 GIC 4 cells PPI partitions 异构坑），私有事件表查不到、SPE 勿预设，L2/LLCC mainline 无专用 PMU 靠 CPU architected 间接，CoreSight 缺 DTS 拓扑与电源域（8650 ETE+funnel+ETF、8750 ETM sysreg+replicator+funnel+TMC v4，cluster LPM funnel 不可达头号坑），onyx 推断 PMU 先行、CoreSight 后置默认不描述、Gunyah 策略查不到（本地 stock/fragment `ARM_PMUV3=y` 在册但节点/中断未登记未验，vendor `qcom_llcc_pmu` 样本级在册非 mainline 就绪，`CORESIGHT` 未启用、拓扑/电源域/EL1 未验，未定版不描述不盲 probe）。伊蕾娜 Adreno GMU/GPU devfreq、thermal cooling、USB PHY（QMP/eUSB2/HS）三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V33 轻量复核与伊蕾娜 thermal cooling 结论批量记账（append-only）

- **V33 复核结论**：只报不改、唯一新增文件；证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0），相对链接 3002/0 断裂，研究包当时 651 条目（13,468,668 B，`f2925553…8b07a`）双索引指针同为 651 不滞后，五看板与包内逐字节一致；docs 393/393 在包内且入 RESEARCH_INDEX，EVIDENCE_INDEX 命中 223/393，双索引并集覆盖、勿称每份 docs 均入 EVIDENCE；重复记账存量仍 25 条未增、只报不删；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致，v5 双钥草案未替换 v4；R-072 结构未关闭。依据 [CONSISTENCY_V33_2026-12-25.md](docs/audit/CONSISTENCY_V33_2026-12-25.md)（27 行，`72ef8444…1b9f0`），主机侧未碰设备。
- **thermal 一线回传落盘**：伊蕾娜已核对 651 条目版研究包为基准，thermal cooling 线结论落盘，结论总数 48→49 份，汇总 append 增补节（465→501 行，`8700ca2a…20d`）；均为转达、本地未独立复核原文。依据 [ELAINA_THERMAL_COOLING_2026-12-25.md](docs/ELAINA_THERMAL_COOLING_2026-12-25.md)（35 行，`dc4696e6…625`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：分工模型 CPU 交 LMH 硬件闭环、GPU 交 Linux devfreq cooling、其余 hot/critical（SM8650 删 CPU passive 只留 critical、GPU trip 上调 95/115/125、其余 hot110/critical115 去 polling）；cpufreq cooling 框架在但 mainline DTSI CPU 未声明 cooling、维护者不写死 SoC profile，GPU 是唯一 Linux 限频对象、GMU 不管温，GPU 不重负载被压最低 OPP 替罪先例；power_allocator 三代查不到使用、EM 不可信、sustainable_power 无来源，onyx 不上、不抄 HyperOS 多级表；推断 onyx CPU critical+LMH、GPU devfreq+step_wise、其余 hot/critical，skin/整机表面温策略无人管需单独测（本地 vendor 骨架完整 64 zone、cooling-maps 87 条、cpufreq/cpu-pause/BCL 绑定样本级在册，与 mainline 姿势不同层，L0 不删改绑定、不改 trip、8650 数值不抄；框架 config 在册 step_wise 默认、power_allocator 仅编入，coeff/sustainable_power 无来源；skin 区在 dtbo、丢 overlay 缺失 fail-closed，未立项未定版）。伊蕾娜 UFS PHY/host、USB PHY、Adreno GMU/GPU devfreq 三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 USB PHY（QMP/eUSB2/HS）结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 USB PHY 线结论落盘，结论总数 49→50 份，汇总 append 增补节（501→538 行，`e1665656…255`）；均为转达、本地未独立复核原文。依据 [ELAINA_USB_PHY_2026-12-25.md](docs/ELAINA_USB_PHY_2026-12-25.md)（36 行，`b91168cb…fe8a`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：SM8550/8650 是 SNPS eUSB2 + PMIC repeater + QMP combo，SM8750 是 M31 eUSB2 + repeater + QMP v8；框架成熟但 init/tuning/swing 表逐 SoC/PMIC 不可跨代复制，能 probe 出链路≠模拟正确；现代 HS 非经典 D+/D- PHY（SoC eUSB2→PMIC repeater 转 USB2 电气），旧 phy-qcom-qusb2 不套 8550 后，枚举≠眼图裕量；四坑为 warm reboot repeater 残留不重枚举（2026-12-11 补丁合入查不到）、OTG CM.Lx 编程时序、suspend 插拔 dwc3 关时钟访问 reset、QMP suspend 时钟泄漏；推断 onyx 标称 USB2、首确认 SNPS 还是 M31/repeater PMIC/Gunyah EL1 可见性、QMP SS 表非第一阻塞，规格不能证明无 QMP/DP 布线，SM8735 compatible/IP/repeater/QMP/地址时钟复位电源/init 校准全部查不到（本地 dtbo `eusb2-repeater@fd00 qcom,pmic-eusb2-repeater` 节点与 vendor `phy-msm-snps-eusb2`/`phy-msm-ssusb-qmp` 模块名样本级在册、指向 SNPS 形态但非 mainline 表就绪证明、表数值未采集；L0 闭包 dwc3-msm 根、PHY 供应商缺口已登记，`repeater.ko`≠dtbo repeater 驱动、snps-hs 缺失已解释；探针 RAM-only、suspend 默认禁用，四坑未实施未验，PMIC 实例/EL1/QMP 布线未判明）。伊蕾娜已补音频 codec WCD/WSA 一线，与 Adreno GMU/GPU devfreq、UFS PHY/host 维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 Adreno GMU/GPU devfreq 结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 Adreno GMU 与 GPU devfreq 线结论落盘，结论总数 50→51 份，汇总 append 增补节（538→578 行，`d41da960…103f`）；均为转达、本地未独立复核原文。依据 [ELAINA_ADRENO_GMU_DEVFREQ_2026-12-25.md](docs/ELAINA_ADRENO_GMU_DEVFREQ_2026-12-25.md)（36 行，`c09fce4b…2889`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：三代共 drm/msm 框架、a6xx GMU 被 a7xx/a8xx 复用，GMU 固件管 GX 电源/频率电压/DDR 带宽/空闲塌陷、Linux 走 HFI/OOB，A740/A750 主线、A830 2026-08/09 系列 Pad3 实机合入版本未核；SQE/GMU/AQE/zap 分开（gen70500 A7xx、gen80000 A830），SQE/GMU Qualcomm 签名、zap 厂商可能设备专属，zap 走 MDT+PAS、DTS zap-shader 保留内存每 boot 一次；A830 14 OPP 342–1100MHz，rpmhpd sync_state 前 gfx clamp 致 GMU 首启 ACD 实际减半持续、disable_acd 绕过、早期关 ACD 验真实频率；推断 A825 框架复用 a8xx，门槛在 catalog/OPP speedbin/ACD 带宽/GMU 固件命名/zap PAS 保留内存/Gunyah PAS SCM 放行，zap/PAS Gunyah 权限是最大风险，先保守 OPP+disable_acd+关 IFPC 冷启再逐步开；SM8735/A825 内核 catalog/DTS/GMU 固件查不到，Mesa A825 ≠ 内核支持（本地 vendor kgsl 闭包 88 件与 mainline 不同层，`msm_kgsl` 仅 `gen80600_gmu.bin` 一名 88,964 B vendor 本体在表、无 sqe/aqe/zap 文件名、zap 保留区无 `firmware-name`、SQE/AQE 形态未知，OPP/speedbin/ACD 数值未采集、A830 数值不套，Mesa overlay 草案未接线、M0 待拍板，保守 OPP/disable_acd/关 IFPC 未实施未定版，GPU 硬件渲染 L0 OUT 不变）。伊蕾娜已补 WiFi ath12k/WCN 一线，与 UFS PHY/host、音频 codec WCD/WSA 维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜音频 codec WCD/WSA、WiFi ath12k/WCN 两结论批量记账（append-only）

- **两线回传落盘**：伊蕾娜音频 codec 线已核对 653 条目版、WiFi 线已核对 654 条目版研究包为基准，两结论落盘，结论总数 51→53 份，汇总 append 增补节（578→663 行，`7307e567…393`）；均为转达、本地未独立复核原文。依据 [ELAINA_AUDIO_CODEC_WCD_WSA_2026-12-25.md](docs/ELAINA_AUDIO_CODEC_WCD_WSA_2026-12-25.md)（30 行，`9f154677…a2ef`）、[ELAINA_WIFI_ATH12K_WCN_2026-12-25.md](docs/ELAINA_WIFI_ATH12K_WCN_2026-12-25.md)（36 行，`7cc2ccc8…f781`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **音频要点/本地对照**：框架成熟（LPASS RX/TX/VA/WSA macro、SoundWire、WCD/WSA、ADSP AudioReach GPR q6apm/q6prm），零售出声卡在板级型号/port/topology/校准逐机，8550/8650/8750 MTP/QRD 有先例但录音/零售验收不完整；扬声器保护 WSA V/I + ADSP SP/SP_VI/control link/tuning/R0/T0，WSA88xx 系列合入未确认，能出声≠有保护、先低音量限增益；onyx 不预设 WCD9395+WSA8845，ACDB ≠ mainline .tplg、HyperOS ACDB 不推导可复用/再分发，onyx codec/port/topology/校准/Gunyah ADSP 所有权公开查不到（本地口径修正：onyx 样本拓扑已枚举定版 WCD9378+2×AW882xx+2×SIA91xx，WCD939x/WSA 节点 disabled 疑公共超集、不得认定有 WSA 功放，型号不得称未知；WCD9378 疑 mobile 熔丝、主线仅 SDCA 已合并、mobile v3 未合并且 MBHC/EAR 未实现，无 tuna 声卡；AW882xx PID 与双功放分工未知、SIA91xx 无主线驱动，ACF 错配风险与低增益单通道限时门禁在册；H-PD-2 BLOCKED、音频 L2 OUT 不变）。
- **WiFi 要点/本地对照**：SM8550/8650 WCN7850+ath12k PCIe、ishtar WiFi/BT 工作（rfkill quirk），SM8750 Pad3 WCN7880 ath-next 不支持、树外当 7850 衍生；固件/board 匹配坑（旧 board 新内核丢 5GHz、regulatory 拒），SAR/coex 板级无 mainline 通道（ath12k 无 set_sar_specs）、SAR 缺失连上可能超认证功率、验收非只吞吐；Pad3 s2idle 断电无 WoWLAN、resume 冷启偶崩，onyx 先无 WoWLAN 断电重连（本地口径修正：onyx 样本已定 WCN7750+icnss2 集成、PCIe disabled，ath12k 无 7750 条目，转达的 WCN7861/786x 推断不采信、不得称芯片未知；vendor 闭包基线 75 件，固件五件未决、bd_o10u 选份/regdb 取舍未定版，R-070 未满足；SAR/coex 未采集，suspend 默认禁用、WoWLAN 未立项，WiFi L1 预备不变）。伊蕾娜蓝牙 hci_qca/WCN、触控、UFS PHY/host 三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 UFS PHY/host 结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 UFS PHY 与 host 线结论落盘，结论总数 53→54 份，汇总 append 增补节（663→710 行，`8bf1c1e2…cfcf`）；均为转达、本地未独立复核原文。依据 [ELAINA_UFS_PHY_HOST_2026-12-25.md](docs/ELAINA_UFS_PHY_HOST_2026-12-25.md)（38 行，`70e12407…abf1`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：SM8550/8650/8750 `phy-qcom-qmp-ufs` 初始化表 + `ufs-qcom` host + UFS core/UniPro/SCSI/runtime/ICE 框架成熟，8750 为新寄存器布局表非改 compatible、Pad 3 UFS DTS 未合入；QMP 表静态寄存器序列逐 SoC（8750 Rate B 破坏 8550-HDK Gear5 Rate A、8650 Gear4 缺 `PLL_CNTL` 单项决定启动、Gear 同 ≠ Rate 同、错表 timeout）；8550 legacy single-doorbell 无 MCQ、8750 未默认启用 MCQ（支持/启用/零售稳定分开），ICE 端到端有先例、HWKM 6.16、TZ 不可用有 v2 eviction SCM 限；8550/8650 无 PHY retention，suspend 全 power down、resume 重初始化；推断 onyx UFS 4.0 不复用 8650/8750 表、保守 Gear legacy 先行、默认无 retention 全下电全 reinit、ICE 三阶段（不用/标准 key/HWKM）不复用 HyperOS userdata 密钥，SM8735 PHY/host compatible/表/ICE/DTS 全部查不到（本地 L0 vendor 闭包含 `ufs_qcom`+`phy-qcom-ufs`+`phy-qcom-ufs-qmp-v4-niobe`，基底 `ufshc@1d84000` disabled 靠 dtbo 启用、`qcom_ice` 样本在册，运行时零验证；表数值/Gear/Rate/MCQ 未采集不得抄相邻代，PL-05 FBE 未实测、密钥不共享口径一致，suspend 默认禁用按全下电验收，UFS L0 IN 不变）。伊蕾娜已补相机 CAMSS 一线，与蓝牙 hci_qca/WCN、触控维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜蓝牙 hci_qca/WCN、触控两结论批量记账（append-only）

- **两线回传落盘**：伊蕾娜蓝牙线已核对 655 条目版、触控线已核对 657 条目版研究包为基准，两结论落盘，结论总数 54→56 份，汇总 append 增补节（710→837 行，`a951b7f3…b9e9`）；均为转达、本地未独立复核原文。依据 [ELAINA_BLUETOOTH_HCI_QCA_WCN_2026-12-25.md](docs/ELAINA_BLUETOOTH_HCI_QCA_WCN_2026-12-25.md)（37 行，`8762e81c…7356`）、[ELAINA_TOUCH_2026-12-25.md](docs/ELAINA_TOUCH_2026-12-25.md)（32 行，`53ffd1c4…12ef`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **蓝牙要点/本地对照**：SM8550/8650 WCN7850 UART hci_qca serdev H4 IBS、与 WLAN PCIe ath12k 共 PMU pwrseq，ishtar 需用户态 `btmgmt public-addr` 设公开地址；推断 onyx BT 5.4 很可能 WCN786x（7861 fallback bring-up、固件名须显式写、brh 两件缺一失败，固件不在 linux-firmware），IBS 残留快速上电 crash、波特率表无 8 Mbps 静默回落 115200，coex 无 mainline 通道、2.4 GHz 满载 A2DP 断续，LHDC 走 ADSP offload 无通道、SBC/aptX/LDAC 为验收基线（本地口径修正：onyx 样本已定 WCN7750，BTFM 版本串与 `qcom,wcn7750-bt` 实测，786x 推断不采信、7861 compatible/brh*20/3200000 波特率均不套，WiFi 走 icnss2 非 ath12k；orn*10 供给已闭、hmt*20 禁用，btqca 草案构建全过未进主候选、候选自建绕开原厂 bluetooth 54 protected 面，load_uA 维持 0+TODO，oper speed/BD 地址未采集；IBS 快速重上电、波特率回落、2.4 GHz 满载 A2DP 入 L2 验收口径未实施，H-PD-2 BLOCKED/音频 L2 OUT/suspend 默认禁用不变）。
- **触控要点/本地对照**：零售先例薄（ishtar/Pad 3 panel/touch 列后续，Y700 Gen4 NT36536 SPI no-flash 最具体、touch 补丁在审），现代两家 Goodix Berlin GT9916 与 Novatek NT36xxx，其余近代零售查不到；no-flash 上电 SPI 下载 SRAM、blob 不随内核、linux-firmware 无触控固件须原厂提取不可再分发；先确认 IC/总线/flash、固件配置所有权最大风险、先恢复后双击（本地口径修正：onyx 已定 NT38771 SPI + Xiaomi THP，SE4 GPI-only、19.2 MHz、18×39 dtbo 证实，不得称 IC 未知、NT36536 参数不套；主线无 NT38771/THP，SPI transport 不解 THP 解码；flashless 双供 tm/csot 选名只看 GPIO27、Unknown 仍选并告警、禁止试错，电平一采即定、不得反推 42↔tm/csot；93 件闭包已备、运行时零验证，L0 OUT/L1 预备不变）。伊蕾娜 GNSS/定位、相机 CAMSS、modem IPA 数据面三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 modem IPA 数据面结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 modem 数据面 IPA 线已核对 658 条目版研究包为基准，结论落盘，结论总数 56→57 份，汇总 append 增补节（837→894 行，`4a5ff2c8…55d7`）；均为转达、本地未独立复核原文。依据 [ELAINA_MODEM_IPA_2026-12-25.md](docs/ELAINA_MODEM_IPA_2026-12-25.md)（34 行，`52a1bc9d…bf68`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：驱动非空白、缺零售整链（SM8550 IPA v5.5 compatible/寄存器配置 2023-11，SM8650 `qcom,sm8650-ipa` fallback `sm8550-ipa` + QRD DTS，细化此前「8650 以后 IPA 未上游」口径仍非零售整链；SM8750 MPSS remoteproc RFC/PAS 有、`sm8750-ipa` 节点/零售数据查不到，ishtar DTS 无 modem/IPA）；MHI 是 PCIe 外置 SDX 路线错位、内置走 remoteproc/rpmsg/SMP2P/rmnet，控制面 QRTR/QMI 与数据面 IPA/GSI/rmnet QMAP 分层、QRTR≠WDS≠IPA；GSI loader 错则 `rmnet_ipa0` 不出，qrtr-ns/rmtfs/tqftpserv/pd-mapper 缺一服务不全，先单卡单 APN、数据≠电话，IPA resume TX 停滞与 s2idle 唤醒仍 RFC；推断 onyx X75、IPA 数据全查不到、EFS/NV 唯一须备份（本地对照：闭包 77 件/MODEM-FW 530 文件在册供给≠可打包，config `QRTR/MHI_BUS/RMNET` 未设，pin 内仅 pd-mapper 缺、`rmtfs` 命中 0 不构成引入授权、NV 写面须先定版、只读枚举六门不变；X75 本地未证实不得套配置，B 集五分区已加密上云回读一致不得称未备份、口令待抄存；基带 L0/L1 OUT、移动数据后置、语音/IMS 排除、suspend 默认禁用不变）。伊蕾娜已补 NFC 一线，与相机 CAMSS、GNSS/定位维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V34 轻量复核与伊蕾娜 GNSS/定位 LOC 结论批量记账（append-only）

- **V34 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.7s），相对链接 3088/0 断裂；研究包当时 661 条目 / 13,504,904 B / `9a6c8011…c0816`，双索引指针同为 661 不滞后，五看板与包内逐字节一致；docs 当时 404 份、403/404 在包内且入 RESEARCH_INDEX、EVIDENCE_INDEX 命中 233/404（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE），差 1 份为审计中并发落盘的 GNSS 结论；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭。依据 [CONSISTENCY_V34_2026-12-25.md](docs/audit/CONSISTENCY_V34_2026-12-25.md)（27 行，`f51d2deb…9274`），主机侧未碰设备。
- **GNSS 一线回传落盘**：伊蕾娜 GNSS/定位 LOC 线已核对 660 条目版研究包为基准，结论落盘，结论总数 57→58 份，汇总 append 增补节（894→956 行，`751959b6…f68f`）；均为转达、本地未独立复核原文。依据 [ELAINA_GNSS_LOC_2026-12-25.md](docs/ELAINA_GNSS_LOC_2026-12-25.md)（35 行，`ebcc9ed0…a69ed`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **GNSS 要点/本地对照**：GNSS 在 modem 固件、AP 无内核驱动，链路 MPSS → QRTR → QMI LOC (ID16) → libqmi → ModemManager `qcom-soc` → D-Bus → GeoClue，LOC 不依赖 IPA、standalone 可先于数据面，ModemManager 1.24 无 SIM/suspend 低功耗；SM8550/8650/8750 零售/参考主线 GNSS 实测查不到，FP5/FP6/SDM845 先例不得推断 SM8735 可用；SM8735 宣称三频 L1/L2C/L5、onyx 整机双频 L1+L5 无气压计（SoC 三频 ≠ 整机），XTRA/SUPL 注入竞态 MR open、lock 全开 Start 成功可无 NMEA、NI-SUPL 证书查不到，默认链 QRTR LOC → MM → GeoClue2 modem-gps、gpsd 非必经（本地对照：modemmanager 1.24.2/libqmi 1.38.0 在 pin 求值级、geoclue2 接线未核，config 未设/通路未裁决/只读枚举六门未满足，LOC 不依赖 IPA 不绕过 PAS/守护进程/NV 写面门禁，GNSS 不提前立项；频段/气压计本地未登记只作待核线索，Start 成功不得当定位可用；`rmtfs` 命中 0、pd-mapper 不在 pin，suspend 默认禁用，紧急呼叫与定位合规未立项，基带 L0/L1 OUT 不变）。伊蕾娜已补指纹一线，与相机 CAMSS、NFC 维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜相机 CAMSS 结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜相机 CAMSS 线已核对 661 条目版研究包为基准，结论落盘，结论总数 58→59 份，汇总 append 增补节（956→1008 行，`5ae131a0…e71`）；均为转达、本地未独立复核原文。依据 [ELAINA_CAMERA_CAMSS_2026-12-25.md](docs/ELAINA_CAMERA_CAMSS_2026-12-25.md)（33 行，`ee9c3054…f40`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：SM8550 CAMSS v6.15/2026-02 stable（Gen2、CSID780/VFE780、raw RDI），SM8650 match 8550、新增 v3 binding/TPG 2026-11，SM8750 官方 v8 2026-12-02（CSID980/VFE980、6 CSIPHY、CCI/MCLK、QRD/MTP S5KJN1）与 Y700 Gen4 v2（s5kjns+gc08a8 libcamera 全分辨率 30fps）两路线并行、合入/零售验收均未确认；IFE/OPE/ICP 全是 2026 RFC/补丁（ICP HFI very loose RFC 缺 YAML/uAPI，OPE 先例在 Agatti QRB2210 非手机），不承诺 HDR/MFNR/EIS/AI3A/人像调校，CAMX CHI 直通专有；推断 onyx 第一阶段 CSIPHY/CSID/VFE RDI Bayer + libcamera Soft ISP、sensor 是第一关，SM8735 compatible/代际/CCI、供电/OIS/EEPROM、ICP 固件 PAS/Gunyah、8750/8650 IFE 合入公开查不到（本地口径修正：onyx 样本登记主摄 IMX882、超广 OV08F、前摄 OV20B40 双供，以本地为准，转达 LYT-600 未本地证实不得立项、超广不得称未确认；三颗本地公开检索均无主线驱动命中，主线 `ov08x40` 与 OV08F 不同传感器不得混同；闭包 67 件在册、ICP 固件供给≠可加载，RAW 后置、可用相机排除、L0/L1 OUT 不变）。伊蕾娜已补震动马达一线，与 NFC、指纹维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜指纹结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜指纹线结论落盘，结论总数 59→60 份，汇总 append 增补节（1008→1060 行，`978957fa…367a`）；均为转达、本地未独立复核原文，回传未注明所核研究包基准版。依据 [ELAINA_FINGERPRINT_2026-12-25.md](docs/ELAINA_FINGERPRINT_2026-12-25.md)（39 行，`eccd6ebd…2ced`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：SM8550/8650/8750 主线屏下光学录入/验证可用先例查不到，阻塞在传感器 QSEE 独占、缺 QSEECOM 用户态 TA ABI、无生物识别子系统、libfprint 无手机 QSEE 驱动；onyx 屏下光学非超声，厂商/型号公开查不到、不能凭他机认定 Goodix，PixelOS onyx-v-oss 有 DTS compatible/GPIO/供电/LHBM 入口可审阅（本地未核）；Android 路径采集/特征/模板/匹配全在 QTEE 签名 TA、普通世界只得成功/失败/finger ID/HAT、模板加密存 SFS/RPMB，主线 qseecom 只有 uefisecapp、无 TA invoke，qcomtee/SMCInvoke 6.18 与旧 QSEE TA 不兼容、OP-TEE 不能替代；社区 goodix-fp-spi-linux 树外光学全零，Fairphone 5 电容 Broken，OnePlus 6T 光学不可用；推断 onyx 为独立子项目（签名 TA+HAL 协议+transport/listener+电源/IRQ+LHBM+libfprint），短期不可、中期研究、不与主线捆绑、验收不等 Class 3（本地口径修正：样本供给面已收窄为 Goodix FOD + jiiov 双 HAL，与 dtbo 单供声明 `O10U_n2_113_311` 关系未裁决、本机装配未知，不得称供应商完全未知、也不得认定本机 Goodix；`mi_fp` 闭包 5 件在册、无传感器固件供给件、数据通路推定 TEE，排除不立项不变）。伊蕾娜已补视频 Iris 一线，与 NFC、震动维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 NFC 结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 NFC 线已核对 663 条目版研究包为基准，结论落盘，结论总数 60→61 份，汇总 append 增补节（1060→1117 行，`d267681c…985`）；均为转达、本地未独立复核原文。依据 [ELAINA_NFC_2026-12-25.md](docs/ELAINA_NFC_2026-12-25.md)（37 行，`53830ec8…a7a`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：料号是前提（Xiaomi 13 Ultra ishtar ST54K、POCO F7 Pro SN220T 非 F7，SoC 不能推 onyx 料号，onyx 只确认 NFC Yes、料号/总线/eSE 公开查不到）；mainline nxp-nci（PN553/PN557）/st-nci（ST21NFCB/C/NDLC）等家族在但 SN100/110/220/300、ST54J/K/L 无 binding 走厂商 HAL，PN553/PN557 近代零售完整先例非 8550 后、Fairphone 5 ST21NFCD 合入未确认；第一目标读卡 NDEF/LLCP、支付/eSE/HCE 不可达，PN5xx 签名固件私有、linux-firmware 再分发查不到（本地口径修正：样本双栈并存、装配判别未知，`stm_nfc_i2c.ko` 为 ST21NFC 字符设备驱动、alias 仅 `st,st21nfc`，与 dtbo 节点 `qcom,sn-nci` 不匹配绑不上，stock 未开 NFC_NCI/HCI/DIGITAL、HAL 直开字符设备，odm NXP nqnfc+nqx 与 ST st21nfc 双栈、qsn*.bin 18 件选份未知、闭包 26 件唯一拒载面原厂 rfkill，neard 有件不可用、通路二选一未立项，NFC 单独立项后置、L0 OUT 不变）。伊蕾娜已补传感器 SSC 一线，与震动、视频 Iris 维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜震动马达结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜震动马达线已核对 664 条目版研究包为基准，结论落盘，结论总数 61→62 份，汇总 append 增补节（1117→1172 行，`0d06b234…eda0`）；均为转达、本地未独立复核原文。依据 [ELAINA_HAPTICS_2026-12-25.md](docs/ELAINA_HAPTICS_2026-12-25.md)（38 行，`59c67475…d724`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：SM8550/8650/8750 中只有 8750 PMIH0108 HAP530_HV 有 qcom-spmi-haptics binding（binding 已主线、驱动 2026-11-04 v7 RESEND、DTS v2 撤下，非开箱可用），8550 后零售 mainline/pmOS 震动实测查不到；onyx 0809 X 轴线性马达、供应商/谐振/阻抗/电压/驱动 IC 公开查不到、通用参数不套，小米 PMIH 与 AW8697/AW86927 I2C 两路线并存；PMIH0108 DIRECT_PLAY/FIFO、无 brake API，period/vmax 须实测、过压是风险、MTP 量级不套；推断先确认驱动形态，用户态 FF 先 memless RUMBLE/GAIN 再 FIFO/RTP/制动（本地口径修正：样本已登记 AW8697/SIH6887 双供二选一、同总线同 reset/IRQ，加 PMIC/SWR 四件与 LDO vibrator 节点，装配与实际通路判别未知、不得称 IC 完全未知；NV 来源未知、升压编码未知，AW86927 与本地 AW8697 不同型号不得混同套用；震动不进 L0、维持 L2/后置不变）。伊蕾娜已补 PCIe 一线，与视频 Iris、传感器 SSC 维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V35 轻量复核与伊蕾娜视频 Iris 深查、传感器 SSC 两结论批量记账（append-only）

- **V35 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.1s），相对链接 3144/0 断裂；研究包当时 667 条目 / 13,530,606 B / `8d73adaf…0fdbb`，双索引指针同为 667 不滞后，五看板与包内逐字节一致；docs 当时 409/409 在包内且入 RESEARCH_INDEX、EVIDENCE_INDEX 命中 239/409（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭。依据 [CONSISTENCY_V35_2026-12-25.md](docs/audit/CONSISTENCY_V35_2026-12-25.md)（27 行，`cc316701…b507`），主机侧未碰设备。
- **两线回传落盘**：伊蕾娜视频 Iris 深查与传感器 SSC 两线均已核对 667 条目版研究包为基准，结论落盘，结论总数 62→64 份，汇总 append 增补节（1172→1252 行，`3d77eae8…5df`）；均为转达、本地未独立复核原文。依据 [ELAINA_VIDEO_IRIS_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_IRIS_DEEP_2026-12-25.md)（37 行，`410ad62f…2544`）、[ELAINA_SENSORS_SSC_2026-12-25.md](docs/ELAINA_SENSORS_SSC_2026-12-25.md)（37 行，`5e6ff20b…b5e8`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **Iris 要点/本地对照**：SM8550/8650/8750 Iris 主线、VPU3x HFI Gen2、解 H264/HEVC/VP9/AV1 编 H264/HEVC，代际 VPU30/33/35（8750 评审中）、驱动 6.15、8750 platform data 6.18 stable；零售 dtsi 默认 disabled、板级签名固件齐才启用、linux-firmware 通用文件 ≠ 零售 TZ PAS 接受，GStreamer 1.28 解编、FFmpeg v4l2m2m 无 AV1、qcom-va 实验未主线；Gunyah EL2 + Linux EL1 常规 PAS 可用、Linux EL2/KVM 旧 PAS 不可用；SM8735 VPU 代际/pipe/固件签名/PAS/HFI/IOMMU 查不到、不预选 VPU33/35（本地对照：iris compatible 至 sm8750/milos、无 SM8735 资源，EVA/VPU 19 件只登记不判可加载，R-070 未满足，视频未立项、不进分级不变）。
- **SSC 要点/本地对照**：非 AP I2C/SPI 直连，Hexagon LPI/SEE QSH sensor PD + hexagonrpcd/FastRPC + libssc（QRTR/QMI/protobuf）+ iio-sensor-proxy D-Bus，AP suspend 时 hypervisor 禁直访；iio-sensor-proxy 3.9 SSC 支持 accel/ALS/proximity/compass、gyro 无 D-Bus，libssc 与 accel/proximity 默认关须显式启用；SM8550 Pad6SPro sheng 四类实机、8650 查不到、8750 手机实机查不到；推断 SM8550 起无独立 SLPI、sensor PD 静态挂 ADSP，onyx 预期四类、gyro libssc 直连、无 IIO 节点，onyx 芯片/config/registry 与 SM8735 compatible/PAS/保留内存/QRTR 服务号查不到（本地对照：stock 链 sscrpcd/pd-mapper/adsprpcd 在册、odm config 64 件，pin 内 libssc 0.4.4/proxy 3.9 求值级、pd-mapper/fastrpc 不在 pin，H-PD-2 BLOCKED，传感器 L2 可预备、L0 OUT 不变）。伊蕾娜已补 VoLTE/IMS、eSIM/UIM 两线，与 PCIe 维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 PCIe 深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 PCIe 线已核对 667 条目版研究包为基准，结论落盘，结论总数 64→65 份，汇总 append 增补节（1252→1317 行，`b0fb8299…2f8`）；均为转达、本地未独立复核原文。依据 [ELAINA_PCIE_DEEP_2026-12-25.md](docs/ELAINA_PCIE_DEEP_2026-12-25.md)（39 行，`26fc4308…e8a`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：SM8550/8650 双 RC（pcie0 Gen3x2 WiFi、pcie1 Gen4x2 NVMe），SM8750 单 pcie0（PHY Gen3x2、DTS x1、MTP WCN7850）；共用 `qcom,pcie-sm8550` binding + pcie-qcom/DW，8650/8750 fallback，差异在 PHY/GCC/GDSC/interconnect/ITS SID/GPIO/电源，PHY 表 per-SoC、compatible≠校准表可抄；WCN7850（17cb:1107）PCIe ath12k + pwrseq 有 8550/8650 参考，WCN786x PCI 查不到，WCN7880（17cb:110e）ath-next 无、零售树外；上电顺序与 PERST/WAKE 极性、CLKREQ、PMU 电压板级不可抄；SAR/coex 无 mainline 通道、扫描≠合规，suspend 断电冷恢复、无 WoWLAN；`pcie-sm8735` compatible/PHY 表公开查不到（本地口径修正：onyx 已定 WCN7750+icnss2 集成、PCIe disabled、ath12k 无条目，转达「单 RC WiFi、7850 复用/786x 新增支持」推断不采信、不得称芯片未知；无 PCIe 上电面，等价风险在 WPSS/PAS 与固件选份，SAR 未采集、suspend 默认禁用、WoWLAN 未立项，L1 预备不变；与既有 `ELAINA_PCIE_SMMU_2026-12-25.md` 概览互补）。伊蕾娜已补 panel/DDIC 一线，与 VoLTE/IMS、eSIM/UIM 维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V36 轻量复核与伊蕾娜 VoLTE/IMS 结论批量记账（append-only）

- **V36 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.5s），相对链接 3175/0 断裂；研究包当时 671 条目 / 13,538,860 B / `f87925c4…5bad`，双索引指针同为 671 不滞后，五看板与包内逐字节一致；docs 当时并发落盘后 414 份、413/414 在包内且入 RESEARCH_INDEX、EVIDENCE_INDEX 命中 243/414（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE），差 1 份为并发 VoLTE/IMS 结论；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭。依据 [CONSISTENCY_V36_2026-12-25.md](docs/audit/CONSISTENCY_V36_2026-12-25.md)（27 行，`cf6f9b2d…dcf2`），主机侧未碰设备。
- **一线回传落盘**：伊蕾娜 VoLTE/IMS 线已核对 670 条目版研究包为基准，结论落盘，结论总数 65→66 份，汇总 append 增补节（1317→1386 行，`34cac763…535`）；均为转达、本地未独立复核原文。依据 [ELAINA_VOLTE_IMS_2026-12-25.md](docs/ELAINA_VOLTE_IMS_2026-12-25.md)（34 行，`7c99c00f…d6e`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：两条路——用户态 Catcrafts imsd（Linux SIP/IPsec/RTP/PipeWire，Fairphone 6 SM7635 欧洲多运营商通话实测）与 modem 内 81voltd/OpenIMSd（QMI IMS PDN/SIP/RTP/编解码在 modem，ADSP 音频缺）；SM8550/8650/8750 VoLTE 实测查不到、零售多 data-only（8650 RedMagic 9S 数据+短信无 VoLTE、8750 OnePlus 13 LTE data 且 calls/SMS untested、ishtar modem 未描述）；imsd 链为 ModemManager ims PDN + qmicli QRTR UIM AKA/ISIM + P-CSCF PCO + `ip xfrm` IPsec + PipeWire，RTP AMR-WB/AMR/G711，EVS/VoWiFi/VoNR 查不到，nixpkgs/Debian 无 imsd、C++26 需自打包；onyx 中国双 Nano、三网、双 VoLTE，第三方称无 eSIM、官方查不到，mbn/EFS/IMS profile 本机绑定不跨机，中国三网 imsd 注册日志/voice PD/听筒 UCM/SM8735 MPSS PAS/DSDA 查不到（本地对照：**语音/IMS/紧急呼叫排除分级不变**，imsd 只登记远期候选不立项、不绕过基带只读枚举六门；pin 内 modemmanager 1.24.2/libqmi 1.38.0 求值级，H-PD-2 BLOCKED、音频 L2 OUT，前置链 MPSS PAS/IPA/ims bearer 本地全未证；不读身份信息、不枚举 SIM，eSIM 有无待 eSIM/UIM 线核对）。伊蕾娜已补 SMMU 深查一线，与 eSIM/UIM、panel/DDIC 维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 panel/DDIC 结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 panel/DDIC 线已核对 671 条目版研究包为基准，结论落盘，结论总数 66→67 份，汇总 append 增补节（1386→1464 行，`e855952f…fb9`）；均为转达、本地未独立复核原文。依据 [ELAINA_PANEL_DDIC_2026-12-25.md](docs/ELAINA_PANEL_DDIC_2026-12-25.md)（36 行，`6284781e…e81`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：无通用 panel-samsung-drv/xiaomi/boe 驱动，DDIC 按 panel compatible 独立 drm_panel，init/mode/DSC/电源/reset/TE/DTS 逐屏识别，先例 8750 MTP NT37801/37810、Visionox R66451 DSC1.2、NT37705 BOE Fairphone 6 drm-next，ishtar/Pad 3/Y700 DTS panel 未启用靠 framebuffer；DSC/DPU 8550 单 DSI command、8750 bonded dual，slice/vblank/TE bug 在途，LTPO 现实为固定 60/90/120 + self idle、非 1-120 QSync/DFPS，FOD/HBM/DC 无通用 UAPI、DCS 逐屏私有；onyx 规格转达为 6.83" 天马 AMOLED 2772x1280、120Hz 等、LTPO 1Hz 未证疑 LTPS 离散档，推断先 60Hz 中亮冷启动 DSC 再多档、FOD/HBM 后置、splash 交接单独验，onyx dtsi/DDIC/init/mode/TE/DSC slice/PPS/电源/reset 公开查不到（本地对照：面板已闭合 `mdss_dsi_o10u_42_02_0a_dsc_vid`、`panel_id=1`，含 `dsc_vid` 按 DSC 核实、42 变体不硬编码，选供由 ABL cmdline `msm_drm.dsi_display0=` 决定且找不到不回退、无参数才走 dtbo default-panel 回退；DDIC/strap/slice/TE/LTPO 未定版，先例不推断本机，onyx-v-oss/lmdpdg 未核未采用，vendor 闭包 93 件运行时零验证，L0 framebuffer IN/触控 OUT、L1 预备、显示不作探针判据不变）。伊蕾娜已补时钟深查一线，与 eSIM/UIM、SMMU 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 eSIM/UIM 结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 eSIM/UIM 线已核对 671 条目版研究包为基准，结论落盘，结论总数 67→68 份，汇总 append 增补节（1464→1526 行，`c446c422…54e`）；均为转达、本地未独立复核原文。依据 [ELAINA_ESIM_UIM_2026-12-25.md](docs/ELAINA_ESIM_UIM_2026-12-25.md)（35 行，`a8417817…4e65`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：lpac 支持 SGP.22 v2.2.2/v2.3、QMI QRTR 后端自 v2.0.2、lpa-gtk 做 profile/SM-DS/notification；ModemManager 有 Eid/SimType/EsimStatus/primary slot 但无 profile 管理，lpac 经 QRTR QMI UIM 绕 MM；MM Multi SIM 是 Single Standby 切换 reprobe、非 DSDS/DSDA，8550/8650/8750 上 lpac qmi_qrtr eUICC 实测查不到；onyx 中国版 `25053RT47C` 与国际版均双 Nano、无 eSIM，推断双实体卡是验收目标、可拆 eUICC 卡可用 lpac、原生 eSIM 非目标，X75 DSDA/iSIM 是硅能力整机未证（本地对照：pin 内 modemmanager 1.24.2/libqmi 1.38.0 求值级、lpac 在 pin 与否未核，不发 UIM 身份类请求、profile 写面未定版不接入；**口径更新**：此前「国行大概率无 eUICC（推断）」更新为转达已核查双版本无 eSIM、本地未独立复核，先单卡单 APN、只读枚举六门未满足，基带 L0/L1 OUT、移动数据后置不变）。伊蕾娜已补 pinctrl 深查一线，与 SMMU 深查、时钟深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V37 轻量复核与伊蕾娜时钟深查结论批量记账（append-only）

- **V37 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.5s），相对链接 3211/0 断裂；研究包当时 675 条目 / 13,552,562 B / `9005cd05…2e61`，双索引指针同为 675 不滞后，五看板与包内逐字节一致；docs 当时并发落盘后 418 份、417/418 在包内且入 RESEARCH_INDEX、EVIDENCE_INDEX 命中 247/418（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE），差 1 份为并发时钟深查结论；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭。依据 [CONSISTENCY_V37_2026-12-25.md](docs/audit/CONSISTENCY_V37_2026-12-25.md)（27 行，`719ba286…30bf`），主机侧未碰设备。
- **一线回传落盘**：伊蕾娜时钟深查线已核对 674 条目版研究包为基准，结论落盘，结论总数 68→69 份，汇总 append 增补节（1526→1592 行，`ca3ef97c…661`）；均为转达、本地未独立复核原文。依据 [ELAINA_CLOCK_DEEP_2026-12-25.md](docs/ELAINA_CLOCK_DEEP_2026-12-25.md)（43 行，`d3a0a839…f70`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：SM8550/8650/8750 GCC/RPMh/TCSR/dispcc/gpucc compatible 齐，dispcc PLL 代际不同（8550/8650 Lucid OLE；8750 Taycan ELU+Pongo、双 MDSS，先判 PLL 类型再谈表）；corner 坑（MDSS/DSI/DP required-opps MMCX、GPU opp-level RPMH+ACD peak、DTS 缺 LOW_SVS_D1、PLL corner/OPP 未满足时 clk-dvfs 欠压）；splash 交接 shared RCG park 导致 underrun，`clk_ignore_unused` 能保显示 PLL 但掩盖 parking 问题；下游入口 onyx-v-oss tuna DT、XO 76.8MHz，但 tuna 与 SM8735 对应关系查不到，提取顺序 XO→GCC/RPMh→dispcc/gpucc→corner 与 speedbin 学 8650 截断、不挂 8750 fallback 为转达推断；SM8735/onyx compatible/寄存器/PLL/corner、A825 OPP 公开查不到（本地对照：`gcc_tuna`/`dispcc_tuna`/`gpucc-tuna`/`tcsrcc-tuna` 样本级已登记，但 PLL 类型未判别、corner 未采集，不得套任一代时钟表；`clk_ignore_unused` 未定版、不改 UKI v4 绑定，显示不作探针判据；onyx-v-oss 未核未采用、提取推断非实施授权；L0 vendor 闭包路线不变，与既有 `ELAINA_CLOCK_2026-12-25.md` 概览互补）。伊蕾娜已补电源域/regulator 深查一线，与 SMMU 深查、pinctrl 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 SMMU 深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 SMMU 深查线已核对 675 条目版研究包为基准，结论落盘，结论总数 69→70 份，汇总 append 增补节（1592→1666 行，`ba9c9c25…1201`）；均为转达、本地未独立复核原文。依据 [ELAINA_SMMU_DEEP_2026-12-25.md](docs/ELAINA_SMMU_DEEP_2026-12-25.md)（49 行，`939f963c…21d8`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：SM8550/8650/8750 apps/Adreno 均为 MMU-500 SMMUv2（STE/CD/CMDQ/SMR/S2CR/CB），写 SMMUv3 是错的，compatible `qcom,sm8550-smmu-500` 等三代齐、Adreno `qcom,adreno-smmu`；`qcom,compute-cb` 的 stream-id-mask/slice-id 属性与 LLCC `llcc-qcom.c` DTS 实例查不到、compute-cb 靠 reg/session SID 编码；SID/LLCC 写错后果重（零售 Iris pixel unidentified 触发 TZ fatal、8750 ISLAND1 bonus/res 写错 Pad8Pro suspend reset）；`llcc-qcom.c` 三代 data 齐、slice SCID/priority/fixed/bonus/res 逐 SoC 表、8750 ISLAND1 SCID12 7936KB 等不可抄；Gunyah EL2+Linux EL1、stage1 CB 归 Linux、secure VMID/stage2 归 Gunyah，`qcom,skip-init` 主线查不到；推断 onyx 框架绑定可复用，compatible/基址/SID/slice 须从 onyx-v-oss DT 提取、UEFI IORT 与 fault 路径单独验，`sm8735-smmu`/`sm8735-llcc`/`sm8735.dtsi` 与 SID/LLCC slice 全表查不到（本地对照：草案 `qcom,sm8735-smmu-500` 同向未定版、原厂 GPU SMMU `qcom,qsmmu-v500 qcom,adreno-smmu` 样本级在册，compute-cb/SID/slice 未采集，suspend 默认禁用、视频未立项不变，EL1 为推断非实测、探针未假设 EL2，onyx-v-oss 未核未采用、提取推断非实施授权，L0 vendor 闭包路线不变；与既有 `ELAINA_PCIE_SMMU_2026-12-25.md` §2 概览互补）。伊蕾娜已补中断深查一线，与 pinctrl 深查、电源域深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 pinctrl 深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 pinctrl 深查线已核对 677 条目版研究包为基准，结论落盘，结论总数 70→71 份，汇总 append 增补节（1666→1735 行，`10d63a43…fe`）；均为转达、本地未独立复核原文。依据 [ELAINA_PINCTRL_DEEP_2026-12-25.md](docs/ELAINA_PINCTRL_DEEP_2026-12-25.md)（47 行，`61657d1f…216`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：pinctrl-msm 三代表 8550 v6.3、8650 v6.8（211 pin）、8750 v6.13（215+4，gpio-ranges 216），8750 LPASS 用 `sm8650-lpass-lpi` 23 pin；功能表逐代变（8550 egpio、8750 gp_mn、8750 i2c_pull bit13），位定义 pull0/mux2/drv6/oe9/egpio_present11/enable12/i2c_pull13；egpio 是 remote enable 机制，`qcom,remote-owned` 提案查不到合入、bootloader `gpio-reserved-ranges` 才是现行 OS 侧手段；reserved pin 碰了 XPU crash/hang 级（QCS8550、8750 Y700 39/74 LPASS freeze 先例）；sleep state 写法 default/sleep + drive/bias/pull-down/disable、`pinctrl_pm_select_sleep_state`；`sm8735-tlmm`/`tuna-tlmm` driver/binding 与 pinctrl-tuna dtsi、8550/8650/8750/onyx s2idle pin 实测查不到（本地对照：vendor `pinctrl-msm/tuna` 与 `pinctrl-spmi-gpio/mpp` 样本级已登记，但 pin 数/功能表/PDC 映射/保留清单未采集，三代数值不得套 SM8735；remote-owned 不得写进 onyx DT 草案当已支持，远程所有权清单未采集、留空策略未定版，GPIO27/GPIO46 板级个例不构成保留清单依据，suspend 默认禁用、sleep 写法只登记不实施，onyx-v-oss 未核未采用，L0 vendor 闭包路线不变；与既有 `ELAINA_PINCTRL_TLMM_2026-12-25.md` 概览互补）。伊蕾娜已补 DMA 深查一线，与电源域深查、中断深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。
## 2026-12-25 伊蕾娜电源域/regulator 深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜电源域/regulator 深查线已核对 677 条目版研究包为基准，结论落盘，结论总数 71→72 份，汇总 append 增补节（1735→1812 行，`59fe5c68…a5d0`）；均为转达、本地未独立复核原文。依据 [ELAINA_POWERDOMAIN_DEEP_2026-12-25.md](docs/ELAINA_POWERDOMAIN_DEEP_2026-12-25.md)（47 行，`11544e24…d8`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：rpmhpd 三代落地（8550 2022-11、8650 2023-10 v6.7 GMXC、8750 2024-11 v6.13 CX/MX/MMCX 与 GFX/GMXC/GX 分域，8650 LCX、8750 CSIPHY MXC 等逐代差异）；corner 三坑实证（sync_state clamp 使 8750 GPU ACD 实际减半、disable_acd 绕行，OPP power_on 误选 Retention，2026 stable 提案需核树）；GDSC 标志 RETAIN_FF/MEM/PERIPH、PWRSTS_RET_ON、VOTABLE/POLL/HW_CTRL 语义逐项区分，写错 suspend/resume 挂或功耗下不去；板级 rail 走 RPMh VRM（qcom-rpmh-regulator）、SPMI 只管 AP 侧 PMIC 子外设，ARC corner/mode/enable、headroom、XOB 细节；onyx-v-oss kernel_devicetree 有 pm7550/pmiv regulators/pmic 目录线索、90W/22.5W 与 xm_power 相关，8750 pmd8028/pmih0108 不等于 onyx；SM8735/onyx rpmhpd corner/GDSC/PMIC SID/regulator 表、tuna compatible 查不到，8750 fallback 与 Halliday command DB 不可直接套（本地对照：pmk8550 形态样本级已知，但 domain/corner/GDSC/SID/APID/regulator 表未采集、三代分域不套 SM8735，disable_acd 未定版不实施，suspend 默认禁用、快充 L0/L1 OUT、H-PD-2 BLOCKED 不变，onyx-v-oss 未核未采用、pm7550/pmiv 与 pmk8550 关系未判别，L0 vendor 闭包不变；与既有 `ELAINA_POWERDOMAIN_IRQ_2026-12-25.md`/`ELAINA_RPMH_2026-12-25.md` 概览互补）。伊蕾娜已补 interconnect/NoC 深查一线，与中断深查、DMA 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。


## 2026-12-25 伊蕾娜中断深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜中断深查线已核对 679 条目版研究包为基准，结论落盘，结论总数 72→73 份，汇总 append 增补节（1812→1884 行，`9c1d8567…10`）；均为转达、本地未独立复核原文。依据 [ELAINA_IRQ_DEEP_2026-12-25.md](docs/ELAINA_IRQ_DEEP_2026-12-25.md)（41 行，`1a37fcfa…a8`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：`arm,gic-v3`+ITS、qcom-pdc pass-through、TLMM summary/wake 三代框架齐，8650 GIC `0x17100000`、8750 `0x16000000`、pdc-ranges 映射 GPIO→PDC；PDC 版本 8550 v3.0、8650/8750 v3.2，compatible `qcom,sm8550/8650/8750-pdc`，8650 147 个 ranges、8550/8750 ranges/wakeirq 查不到；MSI DeviceID/SID PCIe0 `0x1400/0x1401`、PCIe1 `0x1480/0x1481`、msi-map-mask `0xff00`，2024 swapped BDF/SID 坑与 endpoint/Root Port PME/AER 绕行；wake 路径 DT 写 pdc，PMIC latched、pmic_glink `IRQF_NO_SUSPEND`、PDC hibernation restore 2026-12 系列；SM8735/tuna dtsi 的 pinctrl/PDC/GIC/TLMM 数据、onyx DTB/dtbo（onyx-v-oss 无）、Gunyah 下 PDC/ITS 归属查不到（本地对照：SM8735 GIC 基址/PDC 版本/ranges/wakeirq 未采集、三代数值不套 SM8735；onyx 已定 WCN7750+icnss2、PCIe disabled，MSI 数值只登记不套用；suspend 默认禁用、H-PD-2 BLOCKED 不变，wake/hibernation 只登记不实施；onyx-v-oss 未核未采用，EL1 推断非实测、PDC/ITS 归属未证，L0 vendor 闭包不变；与既有 `ELAINA_POWERDOMAIN_IRQ_2026-12-25.md` 概览互补）。伊蕾娜已补 QUP I2C/SPI/UART 深查一线，与 DMA 深查、interconnect 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 DMA 深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 DMA 深查线已核对 680 条目版研究包为基准，结论落盘，结论总数 73→74 份，汇总 append 增补节（1884→1962 行，`64fc8635…e2b`）；均为转达、本地未独立复核原文。依据 [ELAINA_DMA_DEEP_2026-12-25.md](docs/ELAINA_DMA_DEEP_2026-12-25.md)（47 行，`47e5c2d8…ffa`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：GPI 驱动 `drivers/dma/qcom/gpi.c`、compatible `qcom,sm8x50-gpi-dma` fallback sm6350、ee_offset `0x10000`、dma-coherent，QUP SE 用 gpi_dma0/1+seid、dma-names tx/rx、board 层 enable；SE 所有权由 TZ QUPAC access-control 决定（PeriphID/ProtocolID/NsOwner/bAllowFifo）、Linux DT 不能改，动态加载 SE firmware 合入查不到、零售只能用 TZ 预配置；FIFO 兜底为无 `qcom,enable-gsi-dma`/dmas 即 FIFO PIO，GPI channel 与 SE DMA 分开、lock/unlock TRE；8550/8650/8750 QUPAC SE 表、CDSP owner SE、non-secure Linux SE owner 查询 API 查不到；`sm8735.dtsi`/`tuna.dtsi`、`qcom,sm8735/tuna` compatible、8735 GPI IRQ/QUP wrapper/SE 表查不到，onyx-v-oss kernel_devicetree 有 tuna/onyx/kera 目录、kera-qupv3 待 fetch 对照；推断 onyx 先 DT wrapper/SE/GPI 骨架、SE 默认 FIFO、DMA 后开，SE8 SCRATCH_0 4-bit SE ID 需内核支持（2026-07 系列）（本地对照：NT38771 挂 QUPv3 SE4 SPI 且 SE4 为 GPI-only，写 FIFO 与固件冲突、未上时钟触碰复位整机，FIFO 兜底须逐 SE 核 bAllowFifo、不得默认全 SE 可兜底，转达「SE 默认 FIFO」推断与 SE4 冲突不采信；eSE 占用 SE 未判明、本地仅 SE4/SE11 两样本点，onyx-v-oss 未核未采用，L0 vendor 闭包、触控 L0 OUT/L1 预备不变；与既有 `ELAINA_DMA_2026-12-25.md` 概览互补）。伊蕾娜已补 remoteproc 深查一线，与 interconnect 深查、QUP 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 interconnect/NoC 深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 interconnect/NoC 深查线已核对 681 条目版研究包为基准，结论落盘，结论总数 74→75 份，汇总 append 增补节（1962→2035 行，`1b45724d…eb74`）；均为转达、本地未独立复核原文。依据 [ELAINA_INTERCONNECT_DEEP_2026-12-25.md](docs/ELAINA_INTERCONNECT_DEEP_2026-12-25.md)（47 行，`4751ca0a…7018`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：8550/8650/8750 均 RPMh NoC + BCM voter，`icc-rpmh.c`/`bcm-voter.c` 三代共用，6.19 起 interconnect dynamic node IDs、非 dynamic 路径 ID 须固定；BCM tag0=`QCOM_ICC_TAG_ALWAYS` 参与 sleep bucket，`ACTIVE_ONLY`（2026-12）只投 active、sleep BCM 清零，commit 走 `rpmh_write_batch` WAKE/SLEEP 两套 TCS；sync_state 坑为 get_bw boot floor `INT_MAX`、provider sync 后清 floor，consumer 未齐就 sync 会零投票，GPU TCU/crypto 需 TAG_ALWAYS 保活（2026-12 v5 合入查不到）；拓扑规模 8650 14 provider、8750 14 NoC/120 nodes（U-Boot 2026-12），LLCC 经 gem_noc→SLAVE_LLCC→mc_virt→EBI，MDP 直连 EBI 防 underflow，CPU OPP 与 interconnect 表须同批；SM8735/tuna NoC compatible/ID/links/BCM/LLCC slice 全表查不到；推断 onyx 从 onyx-v-oss DTS 提取 NoC/BCM/LLCC，binding/ID/provider 先行，aggre consumer、GEM/MMSS、CPU-LLCC-DDR OPP、suspend/resume 分步验（本地对照：`qnoc-tuna`/`icc-rpmh` 样本级已知且在 L0 89 件闭包内，但 ID/links/BCM/slice/consumer 清单未采集、三代数值不套 SM8735；suspend 默认禁用，sleep 语义只登记不实施，TAG_ALWAYS/v5 未核不得写进草案；onyx-v-oss 未核未采用、提取非实施授权，L0 vendor 闭包不变；与既有 `ELAINA_INTERCONNECT_QUP_2026-12-25.md` 概览互补）。伊蕾娜已补 SCM/secure monitor 深查一线，与 QUP 深查、remoteproc 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 QUP I2C/SPI/UART 深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 QUP I2C/SPI/UART 深查线已核对 682 条目版研究包为基准，结论落盘，结论总数 75→76 份，汇总 append 增补节（2035→2109 行，`a352caaf…f75d`）；均为转达、本地未独立复核原文。依据 [ELAINA_QUP_DEEP_2026-12-25.md](docs/ELAINA_QUP_DEEP_2026-12-25.md)（41 行，`1f61c489…661a`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：QUPv3 wrapper `qcom,geni-se-qup` 每 wrapper 8 SE，驱动 `qcom-geni-se` + `i2c-qcom-geni`/`spi-geni-qcom`/`qcom_geni_serial`，SE firmware 决定协议（I2C Master Hub 例外）；SE 所有权由 TZ QUPAC policy 决定，DT status/compatible/pinctrl 不能改归属，non-AP SE 访问 external abort/TZ panic；FIFO PIO 与 GPI/GSI DMA 分开、I2C 32B 阈值切 DMA，ICC 投票 qup-core/config/memory，UART console deep idle RX 坑，TLMM I2C13 bias-pull-up 2200；转达重要更正称 onyx SoC 代号是 kera 不是 tuna（`kera-qupv3.dtsi` + `build.config.msm.kera.le`，kera 2 wrapper 16 SE、Debug UART SE13 `0x894000`、HS UART SE5 `0xa94000`，tuna 与 SM8735 对应查不到）；onyx SE 表 overlay、Debug UART GPIO、QUPAC 表、ABL/Gunyah 下 SE 归属查不到（本地口径优先：本地 vendor 供应商命名为 tuna 系 `gcc_tuna`/`dispcc_tuna`/`gpucc-tuna`/`tcsrcc-tuna`、`qnoc-tuna`、`pinctrl-msm/tuna`，且 `gpucc-tuna` 另有 kera/sun 同族变体，tuna 与 kera 本地并存、关系未判别；不改本地 tuna 登记、不把 kera 认定为 SM8735 代号定版，kera SE 表/UART 地址不套写 onyx；本地仅 SE4 SPI 触控 GPI-only 与 SE11 I2C 两样本点，eSE 占用未判明，FIFO 须逐 SE 核 bAllowFifo，vendor `spi_msm_geni` 与主线 `spi-geni-qcom` 不同驱动不得混同；onyx-v-oss 未核未采用，L0 vendor 闭包、触控 L0 OUT/L1 预备不变；与既有 interconnect/QUP 概览及 DMA 深查互补）。伊蕾娜已补 RPMh RSC/cmd-db 深查一线，与 remoteproc 深查、SCM 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 SCM/secure monitor 深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 SCM/secure monitor 深查线已核对 683 条目版研究包为基准，结论落盘，结论总数 76→77 份，汇总 append 增补节（2109→2196 行，`c4397a71…090`）；均为转达、本地未独立复核原文。依据 [ELAINA_SCM_DEEP_2026-12-25.md](docs/ELAINA_SCM_DEEP_2026-12-25.md)（41 行，`a4b12428…6c0`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：SCM binding 三代齐（8550 2023-02-08、8650 2023-12-07、8750 2024-11-05，compatible `qcom,scm-sm8550` 等 + `qcom,scm` fallback）；2026 generic PAS（`qcom_scm_pas`/`qcom_pas`，SCM backend 与 OP-TEE TEE bus 并存），assign_mem、`qcom_pas_is_available` probe，SCM transport 与 PAS/assign_mem 分层；assign_mem 做 HLOS↔子系统 VMID 转移，8750 FastRPC remote heap/LPASS ADSP_HEAP reusable CMA 先例，VMID32 扩展 2026-12；secure IO 走 MMIO allowlist，secure-boot/debug 受限（QCM2290 EUD 先例）；SM8735/tuna SCM compatible、PAS ID/VMID/secure IO allowlist 查不到，转达称 onyx auto-platform 为 sun（`sun_gki_defconfig`，BSP）、tuna 与 8735 对应查不到；推断 onyx DT 先 compatible/clocks/dload/reserved-memory/vmid，`is_available` 逐个探 PAS（modem/VIDEO/IPA/ADSP/CDSP/GPU zap/WCSS/MPSS），QSEECOM 单独验（本地对照：vendor `qcom-scm` 已在 L0 89 件闭包内且 alias 命中、形态样本级已知，但 SM8735 compatible/PAS ID/VMID/carveout/allowlist 未采集、三代数值不套 SM8735，vendor `q6v5_pas` 与主线 generic PAS 不同实现不得混同，逐个探 PAS 未定版未授权真机探测、探针不依赖 PAS；转达「auto-platform 为 sun」按本地口径优先处理——tuna/kera/sun 本地并存关系未判别、不改 tuna 登记不认定代号定版，onyx-v-oss 未核未采用；dload 禁用、QSEECOM allowlist、指纹排除、H-PD-2 BLOCKED、音频 L2 OUT、基带六门不变；与既有 `ELAINA_REMOTEPROC_SCM_2026-12-25.md` §2 概览互补）。伊蕾娜已补 cpuidle/AOSS 深查一线，与 remoteproc 深查、RPMh 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 remoteproc 深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 remoteproc 深查线已核对 684 条目版研究包为基准，结论落盘，结论总数 77→78 份，汇总 append 增补节（2196→2274 行，`f980e1ab…b914`）；均为转达、本地未独立复核原文。依据 [ELAINA_REMOTEPROC_DEEP_2026-12-25.md](docs/ELAINA_REMOTEPROC_DEEP_2026-12-25.md)（38 行，`16592673…c7ae`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：PAS ID 通用表 ADSP 1/CDSP 18/MPSS 4、DTB co-firmware 36/37/38（源码依据），8550/8650/8750 差异在 memory-region/assign/power-domain/IOMMU stream/carveout，8550 DTB co-firmware 成熟、memory-region 与 DTB assign ABI 写错 EINVAL；SMP2P entry 状态机（ready/handover/stop-ack/sysmon-ack/ping）、SMP2P v2 + irqchip-state 2026-03-15、late-attach probe 2026-10 系列；零售先例 ishtar（8550）ADSP+modem、Pad 3（8750）ADSP stop/attach/restart（Gunyah 下），8650/8750 CDSP/MPSS 零售整链查不到；SM8735/tuna compatible、PAS ID 实测、carveout、iommus、power-domain、Gunyah VM 配置查不到；推断 onyx 先 carveout/binding/driver data 骨架，ADSP→CDSP→MPSS，attach/lite shutdown/SoCCP attach 分步（本地对照：vendor 加载链 `qcom_q6v5_pas`+`qcom_q6v5`+`mdt_loader`+`qcom-scm`(PAS)+`rproc_qcom_common` 与固件名/dtb 段集样本级在册，但 PAS ID/carveout/memory-region/power-domain/iommus 未采集，通用表数值不套写定版；UEFI 交接 ADSP 状态未知，不假设冷启动/early-/late-attach 任一，SMP2P 边表未采集；基带只读枚举六门、移动数据后置、语音/IMS 排除不变，`rmtfs` 命中 0 不构成引入授权，EL1 推断非实测、Mu HLOS VM 配置/PAS 转发未确认；tuna/kera/sun 关系未判别、onyx-v-oss 未核未采用，H-PD-2 BLOCKED、音频 L2 OUT、R-070 未满足不变，推断只登记非实施授权；与既有 `ELAINA_REMOTEPROC_SCM_2026-12-25.md` §1 概览互补）。伊蕾娜已补 SMEM/IPCC/SMP2P 深查一线，与 RPMh 深查、cpuidle/AOSS 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V38 轻量复核批量记账（append-only）

- **V38 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，24.5s），相对链接 3317/0 断裂；研究包当时 686 条目 / 13,535,916 B / `bf3e1901…3935`，双索引指针同为 686 不滞后，五看板与包内逐字节一致；docs 428/428 在包内且入 RESEARCH_INDEX、EVIDENCE_INDEX 命中 258/428（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 78 份、汇总 2274 行已入 686 包。依据 [CONSISTENCY_V38_2026-12-25.md](docs/audit/CONSISTENCY_V38_2026-12-25.md)（27 行，`b8af0f99…31e5`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。


## 2026-12-25 伊蕾娜 RPMh/cpuidle/SMEM 三深查结论批量记账（append-only）

- **三线回传落盘**：伊蕾娜 RPMh RSC/cmd-db、cpuidle/AOSS、SMEM/IPCC/SMP2P 三条深查线已核对 686 条目版研究包为基准，结论落盘，结论总数 78→81 份，汇总 append 增补节（2274→2365 行，`5a19670c…4cbf`）；均为转达、本地未独立复核原文。依据 [ELAINA_RPMH_DEEP_2026-12-25.md](docs/ELAINA_RPMH_DEEP_2026-12-25.md)（26 行，`d0d59dee…0282`）、[ELAINA_CPUIDLE_AOSS_DEEP_2026-12-25.md](docs/ELAINA_CPUIDLE_AOSS_DEEP_2026-12-25.md)（27 行，`ca7dd748…627f`）、[ELAINA_SMEM_DEEP_2026-12-25.md](docs/ELAINA_SMEM_DEEP_2026-12-25.md)（26 行，`a46cb456…5246`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：重要更正（转达）：onyx-v-oss Makefile 显示 tuna 是 onyx base DT（`tuna.dtb`/`tuna7.dtb` + `onyx-sm8735-overlay.dtbo`，`CONFIG_ARCH_TUNA`），kera 为 vendor 侧（kera-* boards、`kera-qupv3.dtsi`），此前「kera 非 tuna」修正为 tuna base + onyx overlay、kera 数据供参考（与本地 tuna 命名同向、登记不改，onyx-v-oss 未核未采用、不认定代号定版，旧文档 append-only 不改原件）；RPMh：RSC v3/v4、TCS ACTIVE/SLEEP/WAKE、cmd-db no-map、readback write-only/XOB hang，kera cmd-db `0x81c60000`/`0x20000`，8735/tuna RSC compatible/TCS 查不到（本地供应商样本级已知，资源 ID/RSC/TCS/cmd-db 区域未采集、kera 数值不套写，UEFI 路径 cmd-db 保留未核，suspend 默认禁用不变）；cpuidle/AOSS：cpuidle-psci+OSI、suspend-param、QMP side channel、CXSD/AOSD 深睡为投票清零结果、qcom_stats residency 验收，sync_state/xo.lvl/LLCC ways 坑，8735 idle-states/AOSS 数据查不到（本地样本 OSI/suspend-param 原值已登记、U1 未证不得称完全未知，qcom_stats 未采集未入 G6，L0 深 idle 关、suspend 默认禁用不变）；SMEM：`qcom,smem`+TCSR hwlock3、IPCC、SMP2P v2 irqchip-state early-attach、EL1 stage-2/XPU，kera SMEM `0x81d00000` 2MiB no-map，tuna/onyx SMEM/IPCC/SMP2P 表与 Gunyah assignment 查不到（本地样本 `smem_region@81d00000` 2MiB no-map 与 kera 数值一致、样本级不套写定版，EL1 可见性未验、交接状态未知，单写者所有权未定版不默认接管）。伊蕾娜已补 watchdog/hwspinlock、SPMI、RTC/TCSR 三线深查维持并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V39 轻量复核批量记账（append-only）

- **V39 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，24.2s），相对链接 3343/0 断裂；研究包当时 690 条目 / 13,593,552 B / `c155cb57…cef1a`，双索引指针同为 690 不滞后，五看板与包内逐字节一致；docs 432/432 在包内且入 RESEARCH_INDEX、EVIDENCE_INDEX 命中 262/432（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 81 份、汇总 2365 行已入 690 包。依据 [CONSISTENCY_V39_2026-12-25.md](docs/audit/CONSISTENCY_V39_2026-12-25.md)（27 行，`f7513c54…f117`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 RTC/TCSR 深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 RTC/TCSR 深查线已核对 690 条目版研究包为基准，结论落盘，结论总数 81→82 份，汇总 append 增补节（2365→2404 行，`8177df4d…a3`）；均为转达、本地未独立复核原文。依据 [ELAINA_RTC_TCSR_DEEP_2026-12-25.md](docs/ELAINA_RTC_TCSR_DEEP_2026-12-25.md)（37 行，`de8dbd48…f37`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：8550/8650 PMK8550 RTC `rtc@6100`（`qcom,pmk8350-rtc` fallback）、alarm `0x6200` IRQ wakeup-source，8750 PMIC RTC 查不到；alarm 所有权分化（X1E ADSP 占 alarm 需 `qcom,no-alarm`、Glymur 走 pmic_glink relay、ishtar alarm 未验）；offset 三路（SDAM nvmem cell、UEFI RTCInfo、allow-set-time），写错双系统时间漂移；clkref 归属逐代翻转（8550/8650 TCSRCC、8750 TLMM），dload syscon/SCM、offset 逐代不同；onyx tuna PMIC 线索 `tuna-pm7550ba`/`tuna-pmic-overlay`/`tuna-pmiv0108`、`pm8550ve_f`/`pmk8550_sdam`，tuna/onyx RTC compatible/SID/IRQ/offset、TCSR compatible/clkref 查不到（本地对照：pmk8550 形态样本级已知，但 RTC 节点/SID/IRQ/offset 未登记、可读性未知，不得套写 8550/8650 数值；alarm 归属未验、`qcom,no-alarm` 退路未实施、offset 策略未定版、闭源 DXE 写面未排除，suspend 默认禁用、关机闹钟未立项不变；`tcsrcc-tuna` 样本级已知、clkref 与 dload 偏移未登记、download mode 禁用不变；pm7550/pmiv 与 pmk8550 关系未判别，onyx-v-oss 未核未采用；与既有 RTC、TCSR 概览互补）。伊蕾娜已补 PMIC ADC/temp-alarm 深查一线，与 watchdog/hwspinlock、SPMI 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 SPMI/PMIC arbiter 深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 SPMI/PMIC arbiter 深查线已核对 690 条目版研究包为基准，结论落盘，结论总数 82→83 份，汇总 append 增补节（2404→2444 行，`aeee4556…bfe`）；均为转达、本地未独立复核原文。依据 [ELAINA_SPMI_DEEP_2026-12-25.md](docs/ELAINA_SPMI_DEEP_2026-12-25.md)（37 行，`cbced699…b3f`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：spmi-pmic-arb v3/v5/v7/v8，APID/PPID 映射由固件表决定，DT 只给 compatible/reg/ee/channel/SID；写非 APPS EE 所有 peripheral 为整机 access permission violation 崩溃，IRQ owner 不对 ENODEV；EL1 零售先例 ishtar8550、caihong8650、erhai8750 SPMI 子设备 probe（PON/GPIO/VADC/temp-alarm/eUSB2 repeater），SID 逐板不同（PMK8550 SID0、PM8550VE ishtar5/MTP8、PMIH0108 SID7）不可照抄；onyx PMIC 线索 PMK8550/PM8550VE/PM7550BA/PMIV0108、tuna-pmic-overlay，onyx SID/EE/arbiter 版本、Gunyah SPMI MMIO assignment 查不到（本地对照：pmk8550 形态与 pon/vadc/temp-alarm/pwm/flash 子节点样本级在册，但 SID/APID/EL1 未采集未验、数值不套写，DTS 分级未实施未试写；PM7550/PMIV/PM8550VE 与 pmk8550 关系未判别，onyx-v-oss 未核未采用，EL1 推断非实测、探针未假设 EL2，L0 vendor 闭包不变；与既有 `ELAINA_SPMI_2026-12-25.md` 概览互补）。伊蕾娜已补 PMIC PON/GPIO/SDAM 深查一线，与 watchdog/hwspinlock、PMIC ADC/temp 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V40 与伊蕾娜 watchdog/hwspinlock 深查结论批量记账（append-only）

- **V40 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，27.9s），相对链接 3369/0 断裂；研究包当时 693 条目 / 13,598,816 B / `0553a7e4…e4f0b`，双索引指针同为 693 不滞后，五看板与包内逐字节一致；docs 当时 435/436 在包内且入 RESEARCH_INDEX、EVIDENCE_INDEX 命中 265/436（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE），差 1 份为审计中并发落盘的 watchdog 深查；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭。依据 [CONSISTENCY_V40_2026-12-25.md](docs/audit/CONSISTENCY_V40_2026-12-25.md)（27 行，`0d063fc2…860f`），主机侧未碰设备。
- **watchdog 一线回传落盘**：伊蕾娜 watchdog/hwspinlock 深查线已核对 692 条目版研究包为基准，结论落盘，结论总数 83→84 份，汇总 append 增补节（2444→2488 行，`03b272bf…1e0`）；均为转达、本地未独立复核原文。依据 [ELAINA_WATCHDOG_HWSPINLOCK_DEEP_2026-12-25.md](docs/ELAINA_WATCHDOG_HWSPINLOCK_DEEP_2026-12-25.md)（36 行，`02de46c7…c5f7`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：8550/8650/8750 Gunyah SMC-only watchdog，usable `qcom,kpss-wdt` 节点读 MMIO external abort 且抑制 SMC 注册，DT 先 `status=reserved`；GUNYAH_WATCHDOG v7.2、UID 判定、reserved 节点姿势 2026-10/11 落地 8650/8750；hwspinlock SMEM lock3、TCSR mutex `hwlock@1f40000`（8550/8650），bust 2024 合入，owner ID 硬编码 APPS=1、双 OS 同身份互放风险；推断 onyx 先 reserved+SMC STATUS 探活再受控试 MMIO 不可反序，tuna/onyx watchdog compatible/reg/IRQ、TCSR mutex、Gunyah UID 查不到（本地对照：样本 `CONFIG_QCOM_WDT` 未设、watchdog 状态未知已登记、reserved 未实施，探针回退不依赖 watchdog、第二段 `panic=` 秒数不变，不得据此提前试 MMIO；vendor `qcom_hwspinlock` 在 L0 89 件闭包内、候选 `HWSPINLOCK_QCOM` 未设，TCSR mutex 节点/锁号未登记、`hwlock@1f40000` 不套写 onyx，smem_host_id 未采集、SSR/bust 未验，单写者所有权未定版不默认接管；EL1 推断非实测、顺序推断非实施授权，onyx-v-oss 未核未采用；与既有 watchdog、hwspinlock 概览互补）。伊蕾娜已补 PMIC LPG/LED/flash 深查一线，与 PMIC ADC/temp、PON/GPIO/SDAM 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 PMIC ADC/temp-alarm 深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 PMIC ADC/temp-alarm 深查线已核对 693 条目版研究包为基准，结论落盘，结论总数 84→85 份，汇总 append 增补节（2488→2533 行，`60ec0cc5…2df`）；均为转达、本地未独立复核原文。依据 [ELAINA_PMIC_ADC_TEMP_DEEP_2026-12-25.md](docs/ELAINA_PMIC_ADC_TEMP_DEEP_2026-12-25.md)（41 行，`e9fb14a1…52f`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：Gen3 ADC（`qcom-spmi-adc5-gen3`）+ ADC_TM 主线、SDAM+PBS immediate read，Gen4 2026-11 v2 未合入、8750 Gen3 master + Gen4 slave 混合；temp-alarm stage2 部分 revision 强制保留、DT critical 不能覆盖，父节点 disabled 则 zone 静默缺席；io-channels 缺失 deferred probe 先例、report-only 95/115 trip 姿势；tuna PMIC 全表 PMK8550 SID0 `vadc@9000` Gen3、PMXR2230 SID1、PM8550VS_D3/VE_F5/VS_G6、PMD802X4、PM7550BA7、PMR735D10、PM8010 12/13，tuna-thermal trip 95/115/145；PMXR2230/PMD802X compatible、8735 PBS SDAM 数、onyx thermistor 表查不到（本地对照：`vadc@9000` Gen3、temp-alarm 14+2 区与 trip 数值、PMIC 名称面样本级同向，但 SID 未采集不套写、7 区 disabled 超集装配未逐颗核、zone 对账未完成，revision 未登记、145 °C trip 与 stage2 关系未验，io-channels 未核清洗未实施、report-only 未定版，SDAM 拓扑未采集、thermistor 标定未做，onyx-v-oss 未核未采用；与既有 `ELAINA_ADC_2026-12-25.md`/`ELAINA_TEMP_ALARM_2026-12-25.md` 概览互补）。伊蕾娜已补 PMIC MPP/WLED/charger 深查一线，与 PON/GPIO/SDAM、LPG/LED 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 PMIC PON/GPIO/SDAM 深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 PMIC PON/GPIO/SDAM 深查线已核对 695 条目版研究包为基准，结论落盘，结论总数 85→86 份，汇总 append 增补节（2533→2578 行，`b2ea5869…f0f8b`）；均为转达、本地未独立复核原文。依据 [ELAINA_PON_GPIO_SDAM_DEEP_2026-12-25.md](docs/ELAINA_PON_GPIO_SDAM_DEEP_2026-12-25.md)（41 行，`8c284785…e6e0`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：reboot reason 现代路径 PMK8550 SDAM nvmem cell（`pmk8550_sdam_2 @0x7100 reboot-reason@48 bits1-7`）+ nvmem-reboot-mode，PON spare 为旧路径别双写；mode-* 写错 PON 探针 -17/sysfs 重复先例，lemans PSCI PSCRR 与 nvmem 冲突需 CONFIG 同步；PMIC GPIO6 音量键混合接法（ishtar/erhai 互换），egpio 为 TLMM 所有权、remote-owned 未合入、reserved-ranges 为当前手段；SDAM cell 跨 OS 共享（reboot/RTC offset/charge limit），只读诊断先行；tuna PON/SDAM cell 细节、onyx reboot reason 实际落点查不到（本地对照：`pon_hlos@1300/pwrkey` 与 pon-log/LPG nvmem 样本级已知，但 SDAM cell 落点未登记、转达数值不套写，固件读取位置未知、权威写入者未定版不写任何一路，探针回退不依赖 reboot reason；PSCRR/mode-* 配置未采集、验收看启动落点；按键未逐键登记、GPIO6 不套写，远程归属清单未采集、留空未定版；reboot/RTC offset/charge-limit 所有权均未定版、未实施 SDAM 写入，onyx-v-oss 未核未采用；与既有 PON/PMIC GPIO/SDAM 概览互补）。伊蕾娜已补 reserved-memory/carveout 深查一线，与 LPG/LED、MPP/WLED/charger 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V41 轻量复核批量记账（append-only）

- **V41 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.2s），相对链接 3405/0 断裂；研究包当时 697 条目 / 13,609,952 B / `d751f778…89d3b`，双索引指针同为 697 不滞后，五看板与包内逐字节一致；docs 439/439 在包内且入 RESEARCH_INDEX、EVIDENCE_INDEX 命中 269/439（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 86 份、汇总 2578 行已入 697 包。依据 [CONSISTENCY_V41_2026-12-25.md](docs/audit/CONSISTENCY_V41_2026-12-25.md)（27 行，`812f9415…b5b8`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 LPG/LED/flash 与 PMIC MPP/WLED/charger 深查结论批量记账（append-only）

- **LPG 一线回传落盘**：伊蕾娜 LPG/LED/flash 深查线已核对 697 条目版研究包为基准，结论落盘，结论总数 86→87 份，汇总 append 增补节（2578→2626 行，`02e739e5…3325`）；均为转达、本地未独立复核原文。依据 [ELAINA_LPG_LED_FLASH_DEEP_2026-12-25.md](docs/ELAINA_LPG_LED_FLASH_DEEP_2026-12-25.md)（36 行，`6345b754…b9b3`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **LPG 要点/本地对照**：tuna flash 不在 PM8550 本体而在 PMXR2230（SID1，`flash_led@ee00`，4 通道），LPG 入口 PMK8550 两通道 PWM 无 LED 子节点/pattern、tuna 三文件无 pwm/lpg 节点；pattern 为 PMIC 自治播放，UEFI 交接 PWM 通道残留运行、probe 不清已启用通道，跨重启存活查不到；电流三层取最小（驱动硬钳位 torch 500 mA/通道、flash 1.5 A/通道单 LED ≤2 A、timeout ≤1.28 s），tuna 基础值是模块上限、onyx 板级覆写查不到不得当零售值；零售启用滞后（ishtar/erhai 未描述、Tab S9 只测 torch 未合入）；LED 颗数/channel 映射、PMK8550 pattern 查不到（本地对照：flash 节点 `pmxr2230@1/flash_led@ee00` 样本级同向但 SID 未采集不套写；LPG 本地样本为 pmxr2230 `led-controller` RGB 子节点，与转达 PMK8550 入口不一致、两说并存不裁决，装配未证、与 AW21024 重叠未判别；nvmem `lpg_chan_sdam/lut_sdam` 已登记、通道所有权未划分未实施写入；板级覆写本地样本 dtbo 已登记（通道 0+3、flash/torch 均 300 mA、torch 5 s 降 150 mA），丢 overlay 禁止点亮不变，LED 颗数未登记、主线匹配未验，onyx-v-oss 未核未采用；与既有 `ELAINA_LPG_2026-12-25.md`/`ELAINA_LED_FLASH_2026-12-25.md` 概览互补）。伊蕾娜已补 CMA/ION heap 深查一线，与 MPP/WLED/charger、reserved-memory 深查维持三线并行。
- **MPP 一线回传落盘**：伊蕾娜 PMIC MPP/WLED/charger 深查线已核对 697 条目版研究包为基准，结论落盘，结论总数 87→88 份，汇总 append 增补节（2626→2675 行，`ac7c4b6f…569b`）；均为转达、本地未独立复核原文。依据 [ELAINA_MPP_WLED_CHARGER_DEEP_2026-12-25.md](docs/ELAINA_MPP_WLED_CHARGER_DEEP_2026-12-25.md)（41 行，`a29a6a7b…7638`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **MPP 要点/本地对照**：MPP 否定维持（binding 停旧 8xxx、无 PM8550 家族 compatible 不预留），AMUX 正道 ADC5 Gen3、坏通道拖垮 VADC probe，Gen4 合并查不到；WLED 非目标（binding 止 PM8150L、onyx 链内无 wled），AMOLED regulator 两套最终都禁用、面板电源未明前不启用；charger/battmgr=固件状态机+pmic-glink、AP 只是客户端，固件 property 语义漂移禁止跨机型抄 ID 表；onyx vendor 不用 battmgr（battery_charger disabled，走 Xiaomi MCA+SC8581 电荷泵+BQ27Z561+SMB1500 双路），主线 battmgr 与 MCA 互斥、第一阶段只读、90W 非目标；修正 PM8010_M onyx 最终 disabled、PM8010_N 未见禁用（本地对照：vendor `pinctrl-spmi-gpio/mpp` 形态样本级已知但 mainline 节点未验不预留，adc5-gen3 已登记、通道清洗未实施；DCS 背光已登记、面板电源轨未采集未定版；charger_pd/PDR 已登记、H-PD-2 BLOCKED，属性语义未知待只读枚举；MCA/sc8581/bq27z561 样本级一致，SMB1500 本地未登记、buck 本体仍未知不套写，快充 OUT、battery-guard 未武装不变；`pm8010{m,n}_tz` 已登记但 M/N status 未逐颗核、zone 对账未完成；与既有 MPP/AMUX、WLED、charger/FG 概览互补）。伊蕾娜已补 pinctrl sleep/wakeup 深查一线，与 reserved-memory、CMA/ION heap 深查维持三线并行（CMA 线她已确认接下）。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V42 与伊蕾娜 reserved-memory/carveout 深查结论批量记账（append-only）

- **V42 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.0s），相对链接 3427/0 断裂；研究包当时 700 条目 / 13,654,363 B / `f8d0b98e…fba2`，双索引指针同为 700 不滞后，五看板与包内逐字节一致；打包时点 docs 442/442 在包内，审计中并发落盘 reserved-memory 深查后为 442/443、RESEARCH_INDEX 命中 442/443、EVIDENCE_INDEX 命中 272/443（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭。依据 [CONSISTENCY_V42_2026-12-25.md](docs/audit/CONSISTENCY_V42_2026-12-25.md)（27 行，`2b1e2589…fbe3`），主机侧未碰设备。
- **reserved-memory 一线回传落盘**：伊蕾娜 reserved-memory/carveout 深查线已核对 698 条目版研究包为基准，结论落盘，结论总数 88→89 份，汇总 append 增补节（2675→2729 行，`7fa60170…3fb`）；均为转达、本地未独立复核原文。依据 [ELAINA_RESERVED_MEMORY_DEEP_2026-12-25.md](docs/ELAINA_RESERVED_MEMORY_DEEP_2026-12-25.md)（41 行，`c6394d14…509`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：UEFI 决定 System RAM 全集、DT `/reserved-memory` 在其上再 carve，`/memory` 丢弃、memreserve 删除；最危险形态 UEFI 报 Conventional+DT 漏节点，TZ/hypervisor/XPU 段当普通 RAM、压力下 external abort/挂死无 oops；reusable+assign_mem 冲突（ADSP FastRPC remote heap 整区 assign 未先摘 CMA 页触碰 abort/stall，SM8750 同模式）；tuna 清单近 SM8750 细粒度，三静态 reusable（qdss/trust_ui/oem_vm）+大批动态 heap，PIL mpss `0x88100000`/cdsp `0x98900000`/adspslpi `0x9a300000` 与三代均不同；tuna 无 splash/rmtfs_mem/spss/spu/hwfence，onyx UEFI map 查不到不得用 8550/8650 填空（本地对照：样本基底 `/memory` 全零、reserve map 为空同向，运行时 FDT 未采集；no-map 段已登记但 UEFI 内存图标记未验（R-055）；reusable 池形态同类、assign 顺序未采集，H-PD-2 BLOCKED 不变；三静态 reusable 与 PIL 三地址与本地样本表逐项一致（含 dtbo oem_vm 缩容 56 MiB+shm 修正），样本≠本机；口径修正 splash 在 dtbo fragment@111 注入（`0xfc800000`+43 MiB）、基底无，不得称 onyx 无 splash 区，其余缺项同向，onyx-v-oss 未核未采用）。伊蕾娜已补 timer/clocksource 深查一线，与 CMA/ION heap、pinctrl sleep/wakeup 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 pinctrl sleep-state/wakeup 深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 pinctrl sleep-state/wakeup 深查线已核对 700 条目版研究包为基准，结论落盘，结论总数 89→90 份，汇总 append 增补节（2729→2771 行，`d4b024b6…a02c6`）；均为转达、本地未独立复核原文。依据 [ELAINA_PINCTRL_SLEEP_WAKEUP_DEEP_2026-12-25.md](docs/ELAINA_PINCTRL_SLEEP_WAKEUP_DEEP_2026-12-25.md)（41 行，`bc41c1de…a97c6`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：近代 mainline 不是每外设 default+sleep，SoC 绝大多数单 default、成对主要 CCI 与 SDC2，定义 sleep ≠ 切换、须驱动调 `pinctrl_pm_select_sleep_state()`，缺 sleep 只漏电悬空；推断 8550/8650/8750 TLMM 大概率未挂 `msm_pinctrl_dev_pm_ops`、hog 双态 suspend 不自动切（`.pm` 原文查不到，不得定版 onyx 行为）；TLMM wake 经 dedicated SPI+PDC、summary 非 wake，PDC 8550 v3.0、8650/8750 v3.2 secondary mode，egpio enable1=APPS/0=remote、remote-owned 未合入；onyx 原文 tuna TLMM `qcom,tuna-tlmm` reg `0x0f000000`、irq SPI208、wakeup-parent pdc，`gpios-reserved <54 4 5 6 7 82 83>` 与 QUP 重叠在用、语义 ≠ 不可用不可直译 ranges，PDC `qcom,tuna-pdc` ranges 36 三元组 port≠GPIO；vendor 双态完整 active/sleep，NFC gpio55/114/115 无 wakeup-source 不能宣称唤醒，PMIC GPIO 只有 default（本地对照：suspend L2/G6 默认禁用、s2idle pin 形态未采集，只登记不实施；本地样本 PDC `qcom,tuna-pdc` 形态与 reg 已登记，但版本/mode 未登记不套写、pdc-ranges 长表未转录，远程归属清单未采集、留空未定版；TLMM reg/SPI208/`gpios-reserved` 清单本地未逐项转录复核，保留清单仍未明、碰 reserved pin 为 XPU crash/hang 级不变；NFC 三线与双态 pinctrl 本地离线样本一致，但 `stm_nfc_i2c.ko` 为 ST21NFC 字符设备、与 dtbo 节点 `qcom,sn-nci` 不匹配绑不上，装配未知，NFC 单独立项后置、L0 OUT 不变，双态存在不构成可用/可唤醒证据；与既有 pinctrl TLMM 概览与深查互补）。伊蕾娜已补 USB gadget/configfs 深查一线，与 CMA/ION heap、timer/clocksource 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 CMA/ION/dmabuf heap 深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 CMA/ION/dmabuf heap 深查线已核对 702 条目版研究包为基准，结论落盘，结论总数 90→91 份，汇总 append 增补节（2771→2803 行，`6cc01b60…b739`）；均为转达、本地未独立复核原文。依据 [ELAINA_CMA_ION_HEAP_DEEP_2026-12-25.md](docs/ELAINA_CMA_ION_HEAP_DEEP_2026-12-25.md)（41 行，`c761bdb7…00ed`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：mainline heap 极简（system + default_cma_region + 每 reusable shared-dma-pool 同名 heap；无 system-uncached 合并、无 `qcom,secure-heap`、无 gunyah heap；ION 已移除）；camera/GPU/video/display 全 SMMU 后不需 CMA/secure heap，iris secure stream 不存在、Widevine L1 无整链；mainline 无 gunyah driver，零售 ACK `/dev/gunyah` 只 protected VM，RM parcel 与 SCM assign 两路勿混；onyx 原文 tuna `system_cma` 36 MiB default，`cdsp_eva` 4/`va_md` 16/`vm_comm` 8/`adsp` 12/`cdsp_secure` 72/`display` 200/`qseecom` 20/`ta` 20（MiB）全 reusable，两 include 原文查不到；reusable remote 整区 assign 页仍 allocator 硬锁，改 no-map 或先 claim，onyx 照抄正中（本地对照：动态池数值与本地样本表逐项一致，`linux,cma` 36 MiB 等八池全 shared-dma-pool reusable，样本≠本机、运行时落位与 dtbo overlay 增量仍开，两 include 原文本地亦未核、onyx-v-oss 未核未采用；mainline heap 清单未定版、vendor 池不照搬成 mainline DTS heap 清单，`linux,cma` 是否即 default_cma_region 对应物未定版不套写；assign 顺序未采集、claim/no-map 改法未定版未实施，H-PD-2 BLOCKED 不变，EL1/Gunyah 推断非实测、探针未假设 EL2；与 reserved-memory 深查互补，分级与 UKI v4 绑定不变）。伊蕾娜已补 SDC/microSD 深查一线，与 timer/clocksource、USB gadget 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V43 与伊蕾娜 timer/clocksource、USB gadget/configfs 深查结论批量记账（append-only）

- **V43 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，28.9s），相对链接 3463/0 断裂；研究包当时 704 条目 / 13,638,446 B / `26839ec2…d728f`，双索引指针同为 704 不滞后，五看板与包内逐字节一致；docs 446/446 在包内，RESEARCH_INDEX 命中 446/446、EVIDENCE_INDEX 命中 276/446（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭。依据 [CONSISTENCY_V43_2026-12-25.md](docs/audit/CONSISTENCY_V43_2026-12-25.md)（27 行，`ff71b57c…a74f6`），主机侧未碰设备。
- **timer 一线回传落盘**：伊蕾娜 timer/clocksource 深查线已核对 703 条目版研究包为基准，结论落盘，结论总数 91→92 份；均为转达、本地未独立复核原文。依据 [ELAINA_TIMER_CLOCKSOURCE_DEEP_2026-12-25.md](docs/ELAINA_TIMER_CLOCKSOURCE_DEEP_2026-12-25.md)（40 行，`f3bf9a65…04a4`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **timer 要点/本地对照**：三代 `arm,armv8-timer` 四 PPI 13/14/11/10，tuna 第 4 位 12 非 10、mask 8、clock 19200000、memtimer frame0 启用、onyx 零覆写；PPI12 语义异常（按顺序 hyp-phys vs 标准 hyp-virt）不可照抄、不可未测改 10，EL1 virt11 不影响、KVM/EL2 必踩；19.2 MHz QTimer 56 位 DSP 不停，CNTFRQ/CNTVOFF 查不到勿默认 0；suspend CNTPCT 冻结/offset/wakeup 查不到，分工 PDC 短时、RTC 长时、PPI tick（本地对照：样本 timer PPI 13/14/11/12 与 19.2 MHz 逐项一致、草案写 12 标注禁止无证据改 10，mem frame0 启用本地一致、帧数口径小异未裁决；CNTFRQ/CNTVOFF/冻结本地未采集，suspend L2/G6 默认禁用、RTC offset 未定版，EL1 推断非实测、探针未假设 EL2/KVM，onyx-v-oss 未核未采用）。
- **gadget 一线回传落盘**：伊蕾娜 USB gadget/configfs 深查线已核对 703 条目版研究包为基准，结论落盘，结论总数 92→93 份，汇总 append 增补节（2803→2844 行，`b3ceef18…861b`）；均为转达、本地未独立复核原文。依据 [ELAINA_USB_GADGET_CONFIGFS_DEEP_2026-12-25.md](docs/ELAINA_USB_GADGET_CONFIGFS_DEEP_2026-12-25.md)（44 行，`b9d5f810…5cef`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **gadget 要点/本地对照**：三代 DWC3+HS eUSB2+SS QMP+PMIC-GLINK/UCSI role，gadget 非障碍、分水岭 role/glue/VBUS、peripheral 最稳，零售 HS 先例、SS gadget 实测查不到；configfs ACM/ECM/NCM/RNDIS/mass/FunctionFS，MTP 走 ffs+umtprd，pullup 先 bind；suspend 插拔 GLINK/UCSI 时序、修复合入查不到；onyx HS peripheral/OTG 非 SS/DP，overlay high-speed 禁 QMP，kera 数值不可抄；门序 G0 QMP disabled→G2 ACM+NCM HS→G3 UCSI→G4 host→G5 s2idle（本地对照：L0 闭包含 `dwc3-msm`、gadget/NCM/ACM config `=y` 同向，探针强标记 gadget 枚举+SSH 不变，运行时零验证不得据零售先例宣称 onyx gadget 可用；实机 FDT hsphy okay、ssphy disabled 与 HS 形态一致，L0 NCM 跑 USB2 不依赖 SS PHY，DP 非目标；suspend 默认禁用、H-PD-2 BLOCKED 不变，repeater 映射与 rail 数值未逐项转录复核不套写，onyx-v-oss 未核未采用）。伊蕾娜已补 I3C、QRTR/QMI 两线，与 SDC/microSD 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 SDC/microSD 深查结论批量记账（append-only）

- **一线回传落盘**：伊蕾娜 SDC/microSD 深查线已核对 704 条目版研究包为基准，结论落盘，结论总数 93→94 份，汇总 append 增补节（2844→2870 行，`0b752e81…ea54`）；均为转达、本地未独立复核原文。依据 [ELAINA_SDC_MICROSD_DEEP_2026-12-25.md](docs/ELAINA_SDC_MICROSD_DEEP_2026-12-25.md)（43 行，`72a003fc…f3db`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **要点/本地对照**：onyx 中国版与国际版均无 microSD（双 Nano、无卡槽），SDC2 disabled 非目标、规格/DT/引脚三重互证、无改 DT 启用路径，tuna `sdhc_2` disabled、mtp 启用段注释、onyx 未引用；三代 SDCC v5 binding/`sdhci-msm` 驱动成熟、差异在 DT/板级/时钟电压 level，caps 禁 SDR 根源 RCG 取整超频、移除补丁逐版核不能默认已修，CQ/HS400 驱动齐零售无落点、`supports-cqe` 不写 microSD，sm8735 binding 复用 v5 为推断；UHS/DLL、电源/CD、suspend 通用坑仅登记；onyx 原文 `sdhc2` reg `0x8804000`、IRQ 207/223、bus-width 4、OPP 100/202、无电源/CD/pinctrl，mtp 注释段电源/cd39/level 不生效，CMD gpio51 被 mi_t1 占用、其余引脚去向查不到（本地对照：fstab `8804000.sdhci` voldmanaged 残留条目与 OPP 100/202 样本同向，残留条目不得当有槽证据，样本≠本机；IRQ/时钟/DLL/引脚清单本地未逐项转录复核，gpio51 占用本地未登记只作转达记录；UEFI 侧 SdccDxe 绑定对象本地仍未知，不因 SDC2 非目标排除其存在；L0 UFS IN、SDC2 不立项不写 DTS、suspend 默认禁用不变，onyx-v-oss 未核未采用）。伊蕾娜已补 ramoops/pstore 一线，与 I3C、QRTR/QMI 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V44 与伊蕾娜 I3C 深查结论批量记账（append-only）

- **V44 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.8s），相对链接 3495/0 断裂；研究包当时 708 条目 / 13,645,133 B / `1062ac70…2d35`，双索引指针同为 708 不滞后，五看板与包内逐字节一致；docs 450/450 在包内，RESEARCH_INDEX 命中 450/450、EVIDENCE_INDEX 命中 280/450（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭。依据 [CONSISTENCY_V44_2026-12-25.md](docs/audit/CONSISTENCY_V44_2026-12-25.md)（27 行，`f52accab…995e`），主机侧未碰设备。
- **I3C 一线回传落盘**：伊蕾娜 I3C 深查结论落盘，结论总数 94→95 份，汇总 append 增补节（2870→2895 行，`9c0520db…35e0e`）；她随后确认研究包 708 条目版为准（结论本身未明示基准版）；均为转达、本地未独立复核原文。依据 [ELAINA_I3C_DEEP_2026-12-25.md](docs/ELAINA_I3C_DEEP_2026-12-25.md)（42 行，`15620444…6264`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **I3C 要点/本地对照**：`i3c-qcom-geni` v8（2026-12-21）未合入、binding 质疑（interrupts-extended）未决，master/SDR-only PIO、无 IBI/Hot/HDR，legacy I2C 走 SE-DMA、GPI 不支持、FIFO 禁用则 probe 败，IBI_C 伴随不初始化 SDR 地址不通；TZ QUPAC 决定 SE 归属、onyx 分配查不到，传感器 SSC 在 DSP、AP 走 QMI 不能直访；零售触控 SPI 主、I3C 查不到；onyx AP 无 I3C 节点/从设备/pinctrl，vendor binding 示例非实例过不了 validate，QUP 分配 se4_spi novatek、charger se11、NFC se0（gpio55/114/115）（本地对照：本地无 I3C 驱动/节点登记、L0 89 件不含 I3C，不为未合入驱动写 DTS；NT38771 SPI SE4 GPI-only 与 SE11 I2C 两样本点同向，NFC 引脚一致但 ST21NFC 与 `qcom,sn-nci` 不匹配、后置 L0 OUT 不变，H-PD-2 BLOCKED、QUPAC 未采集不默认改派 SE，aw21024/IR 分配未逐项转录只作转达，onyx-v-oss 未核未采用，AP 无节点不得断言硅上无 I3C 能力，I3C 非 bring-up 前置未立项）。伊蕾娜已补 kdump/crash 一线，与 QRTR/QMI、ramoops/pstore 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V45 批量记账（append-only）

- **V45 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.1s），相对链接 3511/0 断裂；研究包当时 710 条目 / 13,650,247 B / `638cb176…f4d2a`，双索引指针同为 710 不滞后，五看板与包内逐字节一致；docs 452/452 在包内，RESEARCH_INDEX 命中 452/452、EVIDENCE_INDEX 命中 282/452（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭。依据 [CONSISTENCY_V45_2026-12-25.md](docs/audit/CONSISTENCY_V45_2026-12-25.md)（27 行，`73cc00b5…7548a`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 ramoops/pstore、QRTR/QMI 深查结论批量记账（append-only）

- **ramoops 一线回传落盘**：伊蕾娜 ramoops/pstore 深查结论落盘，结论总数 95→96 份；结论本身未明示基准版，她随后确认研究包 710 条目版为准；均为转达、本地未独立复核原文。依据 [ELAINA_RAMOOPS_PSTORE_DEEP_2026-12-25.md](docs/ELAINA_RAMOOPS_PSTORE_DEEP_2026-12-25.md)（44 行，`df6754dd…638c`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **ramoops 要点/本地对照**：tuna 静态固定非 dynamic，ramoops `0xa3500000`+4MiB、console 2MiB+pmsg 2MiB、无 record/ftrace/ecc/no-map，onyx mtdoops/bootmonitor 同址同 2+2 别名、overlay 零覆写；mainline 裸 ramoops、`qcom,ramoops` minidump 非标准；存活 warm/watchdog/panic 可留、冷/关机不保、正常 reboot 被 max-reason=2 过滤，UEFI 分类决定成败、DT 单独不保证，efi-pstore 不可靠；推断首期同址 2+2 改名加 no-map、A/B 对照、删私有消费者、PSTORE built-in，G0–G7 门序，改址/缩容/ECC/ftrace 非目标（本地对照：样本同址 2+2 逐项一致、无 record 不误判已登记，config PSTORE/PSTORE_RAM/CONSOLE/PMSG 内建非阻塞；pstore 双 guard `efi_pstore.pstore_disable=1 pstore.backend=ramoops` 已定版 fail-closed，UEFI 内存图未验（R-055）、运行时 FDT 未采集、warm/冷零实测；改名/no-map/门序未实施未定版，探针判据不依赖 ramoops 单独成立，`panic=` 秒数仍待第二段授权附带、UKI v4 绑定不变，onyx-v-oss 未核未采用）。
- **QRTR 一线回传落盘**：伊蕾娜 QRTR/QMI 深查线已核对 710 条目版研究包为基准，结论落盘，结论总数 96→97 份，汇总 append 增补节（2895→2950 行，`b4555e16…cd3e`）；均为转达、本地未独立复核原文。依据 [ELAINA_QRTR_QMI_DEEP_2026-12-25.md](docs/ELAINA_QRTR_QMI_DEEP_2026-12-25.md)（56 行，`edda74ad…28d`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **QRTR 要点/本地对照**：QRTR/QMI 核心成熟（AF socket/ns/SMD/GLINK/MHI/qmi/libqmi/ModemManager），集成 modem 走 GLINK/SMD IPCRTR 非 MHI；8650/8750 retail 全链查不到、8550 OnePlus 11 modem crash 先例，差距在 DTS/固件/pd/rmtfs/TFTP/IPA/电源；pd-mapper 内核表 8735 查不到不可假设，tqftp/rmtfs 须先于 MPSS/WLAN、rmtfs EFS 最高风险影子不直写；suspend HELLO 丢 40 s crash、验收序 modem 最后；tuna 拓扑 overlay 零覆写、四 PAS pid/intents、smp2p 五边、rmtfs UIO 动态，kera/downstream 数值不可抄（本地对照：vendor qrtr/qrtr-smd/qmi_helpers 等件齐但候选 config `CONFIG_QRTR` 未设、WPSS `wpss_qrtr` 已登记，`qcom,qrtr-mhi-cnss` 不得替代通路裁决；pin 内 qrtr/rmtfs/tqftpserv 在、pd-mapper 不在（求值级），`rmtfs` 三清单命中仍为 0、NV 写面未定版不直写 modemst/fsg/fsc；H-PD-2 BLOCKED、只读枚举六门未满足、suspend 默认禁用，pid/intents 数值未逐项转录、onyx-v-oss 未核未采用，modem/rmtfs 默认关与基带 L0/L1 OUT、移动数据后置、语音/IMS 排除不变）。伊蕾娜已补 GLINK/RPMsg 一线，与 kdump/crash、earlycon/debug UART 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 kdump/crash 深查结论批量记账（append-only）

- **kdump 一线回传落盘**：伊蕾娜 kdump/crash 深查线交付前已确认研究包 711 条目版为准，结论落盘，结论总数 97→98 份，汇总 append 增补节（2950→2979 行，`d8ab1669…47e3`）；均为转达、本地未独立复核原文。依据 [ELAINA_KDUMP_CRASH_DEEP_2026-12-25.md](docs/ELAINA_KDUMP_CRASH_DEEP_2026-12-25.md)（60 行，`4f1d02a7…4581`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **kdump 要点/本地对照**：arm64 kexec/kdump 机制成熟、FILE 优先（legacy 依赖 PM_SLEEP、关 suspend 后消失），墙在平台状态继承（ITS/LPI、SMMU adopt、子系统 DMA、Gunyah 所有权）；8550/8650/8750 retail 完整 kdump 查不到、8750 普通 kexec ITS/LPI 坏、EnableLPIs RES1 -EBUSY 正道 EFI persistent/bootloader 处理；onyx 无 crashkernel 新增、ramoops/dload/gh-watchdog 现成，`256M,high` 预算与 P0 pstore→P1 dload nodump→P2 kdump 极简→P3 minidump 分期、G0–G6 门序为推断（本地对照：本地 kdump/kexec/crashkernel 零登记零实施、config 状态未逐项登记不得称已具备，pstore 双 guard 已定版先行一致，dload 偏移未登记、download mode 禁用不变，MMU-500 v2 同向不默认 adopt，ITS/LPI/PDC 数值未采集，UEFI 内存图未验、运行时 FDT 未采集，256M 数值不写 cmdline、UKI v4 绑定不变，P1–P3 未立项，vmcore 明文纪律待立项先定，探针回退不依赖 watchdog bite/dload）。伊蕾娜已补 simpledrm/framebuffer 一线，与 earlycon/debug UART、GLINK/RPMsg 深查维持三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V46 与伊蕾娜 earlycon/GLINK 深查结论批量记账（append-only）

- **V46 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.8s），相对链接 3543/0 断裂；研究包当时 714 条目 / 13,666,425 B / `80ed98fa…79711`，双索引指针同为 714 不滞后，五看板与包内逐字节一致；docs 456/456 在包内，RESEARCH_INDEX 命中 456/456、EVIDENCE_INDEX 命中 286/456（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭。依据 [CONSISTENCY_V46_2026-12-25.md](docs/audit/CONSISTENCY_V46_2026-12-25.md)（27 行，`ae5761f1…7601`），主机侧未碰设备。
- **earlycon 一线回传落盘**：伊蕾娜 earlycon/debug UART 深查结论落盘，她以研究包 713 条目版为基准，结论总数 98→99 份；均为转达、本地未独立复核原文。依据 [ELAINA_EARLYCON_UART_DEEP_2026-12-25.md](docs/ELAINA_EARLYCON_UART_DEEP_2026-12-25.md)（53 行，`aaeb9106…f2`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **earlycon 要点/本地对照**：SE7 `geni-debug-uart` serial0/stdout 115200、tuna 形态 okay、onyx overlay 零覆盖，SE14 disabled；`qcom_geni_serial` console/tty 同驱动，`earlycon=qcom_geni` 轮询裸靠 stdout-path、SPCR 无 GENI、DT 正道；UEFI 输出≠交接可用、四条件须对齐；QUPAC owner/FIFO 前级预配置、DT 节点不断定所有权；GPIO30/31 引出电平最大未知，G1–G7 门序为推断（本地对照：SE7/SE14/GPIO30/31 本地未登记、仅 SE4 SPI 触控/SE11 I2C 两样本点，数值不套写定版，onyx-v-oss 未核未采用；UKI v4 cmdline `console=tty0` 无 earlycon、绑定不变，`U_SERIAL_CONSOLE` 未设、ttyGS0 gadget serial console 本地不可用，探针强标记 gadget+SSH 不变，引出未决不拆机不猜电平，G1–G7 未立项）。
- **GLINK 一线回传落盘**：伊蕾娜 GLINK/RPMsg 深查结论落盘，她以研究包 713 条目版为基准（caveat：tuna 四 PAS 数值沿用其 QRTR 线原文、本线未独立复核不升级），结论总数 99→100 份，汇总 append 增补节（2979→3029 行，`e867268c…7249`）；均为转达、本地未独立复核原文。依据 [ELAINA_GLINK_RPMSG_DEEP_2026-12-25.md](docs/ELAINA_GLINK_RPMSG_DEEP_2026-12-25.md)（50 行，`dd2f0836…3793`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **GLINK 要点/本地对照**：PAS 通道 glink-edge+SMEM native/ssr 非 smd-edge；pmic_glink 为 ADSP 客户端单通道多路复用 aux/battmgr/UCSI/altmode，ADC 走 SPMI 不走 GLINK；intent 以 `qcom,intents` size/amount 表达、pmic 默认 5×1K；retail modem GLINK 稳定实测查不到、OP11 崩先例，suspend NO_SUSPEND 不唤醒、修复未合入；迁移只搬 edge 结构、门 0–5 与双 OS 单 owner 为推断（本地对照：`pmic_glink/mca,adsp_glink` 与 `qcom,ucsi`/`qcom,altmode` 样本同向，但本地 MCA 拓扑、battery_charger disabled、主线 battmgr 与 MCA 互斥第一阶段只读，H-PD-2 BLOCKED、D-USB-1 依赖未知不平移定论，pid/intents 未转录、onyx-v-oss 未核未采用，suspend 默认禁用、modem 只读枚举六门与门序未立项不变）。伊蕾娜 simpledrm/framebuffer、ACPI/DT 双轨、IOMMU fault 三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 simpledrm/framebuffer 深查结论批量记账（append-only）

- **simpledrm 一线回传落盘**：伊蕾娜 simpledrm/framebuffer 深查结论落盘，她以研究包 714 条目版为基准，结论总数 100→101 份，汇总 append 增补节（3029→3052 行，`47a92ce3…0fc`）；均为转达、本地未独立复核原文。依据 [ELAINA_SIMPLEDRM_FRAMEBUFFER_DEEP_2026-12-25.md](docs/ELAINA_SIMPLEDRM_FRAMEBUFFER_DEEP_2026-12-25.md)（53 行，`dc2dbc2b…c3d2`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **simpledrm 要点/本地对照**：8550 ishtar ABL DT simple-fb、8750 Pad 8 下游 simpledrm，8650/8735 实测查不到；mainline 无 cont-splash 无闪交接、msm reset 黑闪；Mu GOP 经 stub sysfb、DT 写 simple-framebuffer 节点会禁 sysfb 盖 GOP；onyx splash `0xFC800000`+43 MiB 继承、ishtar `0xb8000000` xbl 区禁抄；dispcc park/PLL sweep/SMMU identity 坑，sysfb 不写址与 G0–G4 门序为推断（本地对照：dtbo cont_splash 同址登记但直写已被本地证伪为非 scanout、不得当帧缓冲直写，GOP 几何/交接条件未知不预设 sysfb 可用，UKI v4 无 simple-framebuffer 节点、绑定不变，dispcc PLL 未判别数值不套写、`clk_ignore_unused` 未定版，MMU-500 v2 SID 未采集，面板已闭合 DSC、DDIC/供应商未定版不采天马说，显示不作探针判据、强标记 gadget+SSH 不变，G0–G4 未立项，onyx-v-oss 未核未采用）。伊蕾娜 ACPI/DT 双轨、IOMMU fault、EFI runtime 三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V47 批量记账（append-only）

- **V47 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，24.1s），相对链接 3575/0 断裂；研究包当时 718 条目 / 13,709,523 B / `0e2a59a6…f335`，双索引指针同为 718 不滞后，五看板与包内逐字节一致；docs 460/460 在包内，RESEARCH_INDEX 命中 460/460、EVIDENCE_INDEX 命中 290/460（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 101 份、汇总 3052 行已入 718 包，均为转达未本地复核原文。依据 [CONSISTENCY_V47_2026-12-25.md](docs/audit/CONSISTENCY_V47_2026-12-25.md)（27 行，`6a728e37…c85`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V48 与伊蕾娜 ACPI/DT 双轨深查结论批量记账（append-only）

- **V48 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，25.4s），相对链接 3581/0 断裂；研究包当时 719 条目 / 13,682,567 B / `04b3f1aa…c06d`，双索引指针同为 719 不滞后，五看板与包内逐字节一致；docs 461/461 在包内，RESEARCH_INDEX 命中 461/461、EVIDENCE_INDEX 命中 291/461（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭。依据 [CONSISTENCY_V48_2026-12-25.md](docs/audit/CONSISTENCY_V48_2026-12-25.md)（27 行，`58e76efa…7828`），主机侧未碰设备。
- **ACPI 一线回传落盘**：伊蕾娜 ACPI/DT 双轨深查结论落盘，交付前她最近明确核对研究包 718 条目版、结论本身未明示基准版，结论总数 101→102 份，汇总 append 增补节（3052→3083 行，`57fd226b…728`）；均为转达、本地未独立复核原文。依据 [ELAINA_ACPI_DT_DEEP_2026-12-25.md](docs/ELAINA_ACPI_DT_DEEP_2026-12-25.md)（57 行，`36a131f9…7fa`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **ACPI 要点/本地对照**：arm64 DT 优先、ACPI 兜底，非空 DT 默认忽略 ACPI、`acpi=off` 为保险，墙在 DT 供给 EFI configuration table 而非内核选择；Mu 以 ACPI 为中心不供给 mainline DT，缺口在表内容与驱动绑定非签名，SPCR 不识 GENI、console 走 DT stdout，必需八表+IORT P0，纯 ACPI 可用先例与 Mu 逐表查不到；推断 Mu 只作 UEFI、UKI 单 `.dtb`+`acpi=off`+裸 earlycon、ACPI 只保留最小静态集（本地对照（重要分歧）：本地定版「只发布 DT、不发布 ACPI」、`EnableACPIFallback=0`，DTB 唯一生产来源为运行时 FDT、静态 DTB 禁作运行时 DT，供给靠自备 DtPlatformDtbLoaderLib 从 SEC HOB 取运行时 FDT 净化后以 `EFI_DTB_TABLE_GUID` 发布、fail-closed 不回退静态树，探针打包禁止 `.dtb`/`.dtbauto` 段；转达 UKI `.dtb` 收口与本地定版冲突，不采信不实施，采用须另行设计评审+重打包+重新绑哈希授权、不得沿用 UKI v4 授权，UKI v4 无 `acpi=` token 无 `.dtb` 段、绑定不变；本地 onyx 无 ACPI 表源，厂商 DXE 是否自带 RSDP 未知、探针须枚举全部 configuration table，表集只登记审计参照不立项，onyx-v-oss 未核未采用）。伊蕾娜 IOMMU fault、EFI runtime、Secure Boot 三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 EFI runtime 深查结论批量记账（append-only）

- **EFI 一线回传落盘**：伊蕾娜 EFI runtime 深查结论落盘，结论未明示研究包基准版（caveat：本线未独立打开 tuna 原文逐项复核，ramoops/splash 沿用此前结论不升级，Makefile TUNA/KERA 本轮复核），结论总数 102→103 份，汇总 append 增补节（3083→3111 行，`2ed3ead0…316`）；均为转达、本地未独立复核原文。依据 [ELAINA_EFI_RUNTIME_DEEP_2026-12-25.md](docs/ELAINA_EFI_RUNTIME_DEEP_2026-12-25.md)（59 行，`51b81c28…912e`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **EFI 要点/本地对照**：原厂 variable RPMB/QTEE 与 Mu Gunyah EL1 自建 DXE runtime 两套分开、Mu 自有≠RPMB；Mu 易失/持久未证，不依赖 BootOrder/Token/MOK/db/efi_pstore，ESP fallback/loader/UKI/boot-count 文件权威；capsule 非目标、不能更新 abl/xbl/tz；onyx Mu v3.6 Inactive、release 无 SB；G0–G7 门序为推断（本地对照：uefivarstore 只读永不写、探针前后 diff，Mu RAM 仿真但闭源 DXE/logfs 写面未排除、整机零写未证；pstore 双 guard 定版入 UKI v4、EFIVAR_FS/BOOTLOADER_CONTROL 未设、ESP 文件管理同向但分区仅设计 PL 无一满足；capsule 介质禁止未立项，F-4 永不选，onyx-v-oss 未核未采用，G0–G7 未立项、UKI v4 绑定不变）。伊蕾娜 IOMMU fault、Secure Boot、TPM/measured boot 三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 IOMMU/SMMU fault 深查结论批量记账（append-only）

- **IOMMU 一线回传落盘**：伊蕾娜 IOMMU/SMMU fault 深查结论落盘，她以研究包 719 条目版为基准，结论总数 103→104 份，汇总 append 增补节（3111→3138 行，`bfb94561…ceb4`）；均为转达、本地未独立复核原文。依据 [ELAINA_IOMMU_FAULT_DEEP_2026-12-25.md](docs/ELAINA_IOMMU_FAULT_DEEP_2026-12-25.md)（41 行，`867576ba…26d3d`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **IOMMU 要点/本地对照**：推断 onyx arm-smmu+qcom MMU-500/v2、非 v3；context handler/global 无 SMR 打印，secure TZ fatal 对 Linux 不可见；Adreno stall 关冷却防 GMU wedge；三代 CB 表与 tuna 数值查不到；推断优先级 SID 完整>global/secure>stall，缺 SID 常 fatal（本地对照：草案 `qcom,sm8735-smmu-500` 与样本 `qcom,qsmmu-v500` 同向但形态仍推断非实测、compatible 自拟未定版，CB/SID/slice 表未采集不照抄相邻代；fault 日志未采集，诊断面薄不改变探针判读（强标记 gadget+SSH），不为看 fault 试写 SID/secure；GPU vendor kgsl 闭包、硬件渲染 L0 OUT，stall/冷却数值未采集不套写；优先级只登记不定版，EL1 推断非实测，onyx-v-oss 未核未采用）。伊蕾娜 RAS/SError、Secure Boot、TPM 三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 Secure Boot 深查结论批量记账（append-only）

- **Secure Boot 一线回传落盘**：伊蕾娜 Secure Boot 深查结论落盘，她以研究包 721 条目版为基准（722 条目版已分享待她核对），结论总数 104→105 份，汇总 append 增补节（3138→3164 行，`0395e6ad…0681`）；均为转达、本地未独立复核原文。依据 [ELAINA_SECUREBOOT_DEEP_2026-12-25.md](docs/ELAINA_SECUREBOOT_DEEP_2026-12-25.md)（41 行，`88a8c42c…4ffc`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)，主机侧未碰设备。
- **Secure Boot 要点/本地对照**：Mu v4.2 No SB Builds、onyx 未验收；零售完整 SB PK/shim/MOK 链查不到；UKI 单 PE 签名覆盖内嵌 dtb、SB 开启时外部 cmdline 被忽略；纠偏 SB⇒lockdown 非主线默认、NixOS 须显式配置；推断 AVB/Mu SB/UKI 三层分开、orange 不恢复 green（本地对照：Mu Inactive/FD 静态级、SiPolicy 探针期 A 定版，不假设 SB 存在；本地无 shim/MOK、stub unsigned、ESP 文件权威，模块签名 (a) 与 SB PK/db 两套信任不混同；探针禁 `.dtb`/`.dtbauto` 段、DT 唯一来源固件 `EFI_DTB_TABLE_GUID` 运行时 FDT，转达内嵌 dtb 不采信不实施、采用须评审+重打包+重绑授权，cmdline 内嵌同向、UKI v4 绑定不变；lockdown 未设、LSM bpf-only 定版；R-001 已解锁、绝不为 green 重锁）。伊蕾娜 initramfs/UKI 构建、TPM、RAS/SError 三线并行。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V49 批量记账（append-only）

- **V49 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，26.0s），相对链接 3627/0 断裂；研究包当时 724 条目 / 13,702,101 B / `3691602e…8863`，双索引指针同为 724 不滞后，五看板与包内逐字节一致；docs 466/466 在包内，RESEARCH_INDEX 命中 466/466、EVIDENCE_INDEX 命中 296/466（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 724 包，均为转达未本地复核原文。依据 [CONSISTENCY_V49_2026-12-25.md](docs/audit/CONSISTENCY_V49_2026-12-25.md)（27 行，`b0f1e599…2dc`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V50 批量记账（append-only）

- **V50 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.5s），相对链接 3633/0 断裂；研究包当时 725 条目 / 13,702,377 B / `3d553699…2ec5`，双索引指针同为 725 不滞后，五看板与包内逐字节一致；docs 467/467 在包内，RESEARCH_INDEX 命中 467/467、EVIDENCE_INDEX 命中 297/467（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 725 包，均为转达未本地复核原文。依据 [CONSISTENCY_V50_2026-12-25.md](docs/audit/CONSISTENCY_V50_2026-12-25.md)（27 行，`20ec5308…f3c5`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V51 批量记账（append-only）

- **V51 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.7s），相对链接 3639/0 断裂；研究包当时 726 条目 / 13,703,907 B / `bc90733e…eb3e`，双索引指针同为 726 不滞后，五看板与包内逐字节一致；docs 468/468 在包内，RESEARCH_INDEX 命中 468/468、EVIDENCE_INDEX 命中 298/468（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 726 包，均为转达未本地复核原文。依据 [CONSISTENCY_V51_2026-12-25.md](docs/audit/CONSISTENCY_V51_2026-12-25.md)（27 行，`4a769712…a225`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V52 批量记账（append-only）

- **V52 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.4s），相对链接 3645/0 断裂；研究包当时 727 条目 / 13,705,364 B / `d16a51d3…306b`，双索引指针同为 727 不滞后，五看板与包内逐字节一致；docs 469/469 在包内，RESEARCH_INDEX 命中 469/469、EVIDENCE_INDEX 命中 299/469（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 727 包，均为转达未本地复核原文。依据 [CONSISTENCY_V52_2026-12-25.md](docs/audit/CONSISTENCY_V52_2026-12-25.md)（27 行，`64eb24fd…32b0`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V53 批量记账（append-only）

- **V53 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，25.3s），相对链接 3651/0 断裂；研究包当时 728 条目 / 13,705,124 B / `59ae3955…1ca3`，双索引指针同为 728 不滞后，五看板与包内逐字节一致；docs 470/470 在包内，RESEARCH_INDEX 命中 470/470、EVIDENCE_INDEX 命中 300/470（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 728 包，均为转达未本地复核原文。依据 [CONSISTENCY_V53_2026-12-25.md](docs/audit/CONSISTENCY_V53_2026-12-25.md)（27 行，`c83034ee…28eb`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V54 批量记账（append-only）

- **V54 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.6s），相对链接 3657/0 断裂；研究包当时 729 条目 / 13,705,493 B / `476863c3…53e1a`，双索引指针同为 729 不滞后，五看板与包内逐字节一致；docs 471/471 在包内，RESEARCH_INDEX 命中 471/471、EVIDENCE_INDEX 命中 301/471（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 729 包，均为转达未本地复核原文。依据 [CONSISTENCY_V54_2026-12-25.md](docs/audit/CONSISTENCY_V54_2026-12-25.md)（27 行，`2b6fbc36…b075`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V55 批量记账（append-only）

- **V55 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.9s），相对链接 3663/0 断裂；研究包当时 730 条目 / 13,707,056 B / `ce8f9e2c…33d0`，双索引指针同为 730 不滞后，五看板与包内逐字节一致；docs 472/472 在包内，RESEARCH_INDEX 命中 472/472、EVIDENCE_INDEX 命中 302/472（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 730 包，均为转达未本地复核原文。依据 [CONSISTENCY_V55_2026-12-25.md](docs/audit/CONSISTENCY_V55_2026-12-25.md)（27 行，`fb4e8e17…ebc`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V56 批量记账（append-only）

- **V56 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.8s），相对链接 3669/0 断裂；研究包当时 731 条目 / 13,705,881 B / `ae92c633…e9f2`，双索引指针同为 731 不滞后，五看板与包内逐字节一致；docs 473/473 在包内，RESEARCH_INDEX 命中 473/473、EVIDENCE_INDEX 命中 303/473（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 731 包，均为转达未本地复核原文。依据 [CONSISTENCY_V56_2026-12-25.md](docs/audit/CONSISTENCY_V56_2026-12-25.md)（27 行，`1eae7727…ca20`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V57 批量记账（append-only）

- **V57 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，24.8s），相对链接 3675/0 断裂；研究包当时 732 条目 / 13,707,452 B / `f941e235…3c72`，双索引指针同为 732 不滞后，五看板与包内逐字节一致；docs 474/474 在包内，RESEARCH_INDEX 命中 474/474、EVIDENCE_INDEX 命中 304/474（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 732 包，均为转达未本地复核原文。依据 [CONSISTENCY_V57_2026-12-25.md](docs/audit/CONSISTENCY_V57_2026-12-25.md)（27 行，`a35dd403…a025`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V58 批量记账（append-only）

- **V58 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.7s），相对链接 3681/0 断裂；研究包当时 733 条目 / 13,707,528 B / `415f6857…fb37b`，双索引指针同为 733 不滞后，五看板与包内逐字节一致；docs 475/475 在包内，RESEARCH_INDEX 命中 475/475、EVIDENCE_INDEX 命中 305/475（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 733 包，均为转达未本地复核原文。依据 [CONSISTENCY_V58_2026-12-25.md](docs/audit/CONSISTENCY_V58_2026-12-25.md)（27 行，`73b80a42…9ab`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V59 批量记账（append-only）

- **V59 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.4s），相对链接 3687/0 断裂；研究包当时 734 条目 / 13,707,544 B / `3e99c7d9…52e3`，双索引指针同为 734 不滞后，五看板与包内逐字节一致；docs 476/476 在包内，RESEARCH_INDEX 命中 476/476、EVIDENCE_INDEX 命中 306/476（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 734 包，均为转达未本地复核原文。依据 [CONSISTENCY_V59_2026-12-25.md](docs/audit/CONSISTENCY_V59_2026-12-25.md)（27 行，`a279bb18…be88`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V60 批量记账（append-only）

- **V60 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.7s），相对链接 3693/0 断裂；研究包当时 735 条目 / 13,708,564 B / `c7282f03…c5e6`，双索引指针同为 735 不滞后，五看板与包内逐字节一致；docs 477/477 在包内，RESEARCH_INDEX 命中 477/477、EVIDENCE_INDEX 命中 307/477（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 735 包，均为转达未本地复核原文。依据 [CONSISTENCY_V60_2026-12-25.md](docs/audit/CONSISTENCY_V60_2026-12-25.md)（27 行，`6f559162…ac4`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V61 批量记账（append-only）

- **V61 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.3s），相对链接 3699/0 断裂；研究包当时 736 条目 / 13,708,493 B / `647a5ba6…a8e`，双索引指针同为 736 不滞后，五看板与包内逐字节一致；docs 478/478 在包内，RESEARCH_INDEX 命中 478/478、EVIDENCE_INDEX 命中 308/478（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 736 包，均为转达未本地复核原文。依据 [CONSISTENCY_V61_2026-12-25.md](docs/audit/CONSISTENCY_V61_2026-12-25.md)（27 行，`eff981fc…5396`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V62 批量记账（append-only）

- **V62 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，25.8s），相对链接 3705/0 断裂；研究包当时 737 条目 / 13,709,574 B / `777be11e…e081`，双索引指针同为 737 不滞后，五看板与包内逐字节一致；docs 479/479 在包内，RESEARCH_INDEX 命中 479/479、EVIDENCE_INDEX 命中 309/479（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 737 包，均为转达未本地复核原文。依据 [CONSISTENCY_V62_2026-12-25.md](docs/audit/CONSISTENCY_V62_2026-12-25.md)（27 行，`e3c838a3…dd3`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V63 批量记账（append-only）

- **V63 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，24.8s），相对链接 3711/0 断裂；研究包当时 738 条目 / 13,748,170 B / `9fa70f6e…f632`，双索引指针同为 738 不滞后，五看板与包内逐字节一致；docs 480/480 在包内，RESEARCH_INDEX 命中 480/480、EVIDENCE_INDEX 命中 310/480（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 738 包，均为转达未本地复核原文。依据 [CONSISTENCY_V63_2026-12-25.md](docs/audit/CONSISTENCY_V63_2026-12-25.md)（27 行，`99f17ce6…78a8`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V64 批量记账（append-only）

- **V64 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，25.7s），相对链接 3717/0 断裂；研究包当时 739 条目 / 13,711,579 B / `2a17e789…53c03`，双索引指针同为 739 不滞后，五看板与包内逐字节一致；docs 481/481 在包内，RESEARCH_INDEX 命中 481/481、EVIDENCE_INDEX 命中 311/481（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 739 包，均为转达未本地复核原文。依据 [CONSISTENCY_V64_2026-12-25.md](docs/audit/CONSISTENCY_V64_2026-12-25.md)（27 行，`8d74ef76…ffc4`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V65 批量记账（append-only）

- **V65 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.2s），相对链接 3723/0 断裂；研究包当时 740 条目 / 13,710,341 B / `35168003…9b57`，双索引指针同为 740 不滞后，五看板与包内逐字节一致；docs 482/482 在包内，RESEARCH_INDEX 命中 482/482、EVIDENCE_INDEX 命中 312/482（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 740 包，均为转达未本地复核原文。依据 [CONSISTENCY_V65_2026-12-25.md](docs/audit/CONSISTENCY_V65_2026-12-25.md)（27 行，`648c5597…3d46`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V66 批量记账（append-only）

- **V66 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，24.8s），相对链接 3729/0 断裂；研究包当时 741 条目 / 13,713,464 B / `564d9b01…db8`，双索引指针同为 741 不滞后，五看板与包内逐字节一致；docs 483/483 在包内，RESEARCH_INDEX 命中 483/483、EVIDENCE_INDEX 命中 313/483（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 741 包，均为转达未本地复核原文。依据 [CONSISTENCY_V66_2026-12-25.md](docs/audit/CONSISTENCY_V66_2026-12-25.md)（27 行，`e3340e00…1534`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V67 批量记账（append-only）

- **V67 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，27.8s），相对链接 3735/0 断裂；研究包当时 742 条目 / 13,714,660 B / `783b369f…a3e2`，双索引指针同为 742 不滞后，五看板与包内逐字节一致；docs 484/484 在包内，RESEARCH_INDEX 命中 484/484、EVIDENCE_INDEX 命中 314/484（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 742 包，均为转达未本地复核原文。依据 [CONSISTENCY_V67_2026-12-25.md](docs/audit/CONSISTENCY_V67_2026-12-25.md)（27 行，`64f8b7ad…8cf2`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V68 批量记账（append-only）

- **V68 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，24.4s），相对链接 3741/0 断裂；研究包当时 743 条目 / 13,714,442 B / `5481b969…c261`，双索引指针同为 743 不滞后，五看板与包内逐字节一致；docs 485/485 在包内，RESEARCH_INDEX 命中 485/485、EVIDENCE_INDEX 命中 315/485（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 743 包，均为转达未本地复核原文。依据 [CONSISTENCY_V68_2026-12-25.md](docs/audit/CONSISTENCY_V68_2026-12-25.md)（27 行，`f4b35f2d…4edc`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V69 批量记账（append-only）

- **V69 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.1s），相对链接 3747/0 断裂；研究包当时 744 条目 / 13,715,566 B / `1be88e0e…7622`，双索引指针同为 744 不滞后，五看板与包内逐字节一致；docs 486/486 在包内，RESEARCH_INDEX 命中 486/486、EVIDENCE_INDEX 命中 316/486（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 744 包，均为转达未本地复核原文。依据 [CONSISTENCY_V69_2026-12-25.md](docs/audit/CONSISTENCY_V69_2026-12-25.md)（27 行，`eba0c7cb…7917`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V70 批量记账（append-only）

- **V70 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.6s），相对链接 3753/0 断裂；研究包当时 745 条目 / 13,717,118 B / `229ae571…0a9b`，双索引指针同为 745 不滞后，五看板与包内逐字节一致；docs 487/487 在包内，RESEARCH_INDEX 命中 487/487、EVIDENCE_INDEX 命中 317/487（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 745 包，均为转达未本地复核原文。依据 [CONSISTENCY_V70_2026-12-25.md](docs/audit/CONSISTENCY_V70_2026-12-25.md)（27 行，`5b0c2608…1be5`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V71 批量记账（append-only）

- **V71 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，25.1s），相对链接 3759/0 断裂；研究包当时 746 条目 / 13,718,433 B / `f3422f34…bb2d`，双索引指针同为 746 不滞后，五看板与包内逐字节一致；docs 488/488 在包内，RESEARCH_INDEX 命中 488/488、EVIDENCE_INDEX 命中 318/488（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 746 包，均为转达未本地复核原文。依据 [CONSISTENCY_V71_2026-12-25.md](docs/audit/CONSISTENCY_V71_2026-12-25.md)（27 行，`508bb5c8…620b`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V72 批量记账（append-only）

- **V72 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.8s），相对链接 3765/0 断裂；研究包当时 747 条目 / 13,718,890 B / `ccdb3a40…7d69`，双索引指针同为 747 不滞后，五看板与包内逐字节一致；docs 489/489 在包内，RESEARCH_INDEX 命中 489/489、EVIDENCE_INDEX 命中 319/489（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 747 包，均为转达未本地复核原文。依据 [CONSISTENCY_V72_2026-12-25.md](docs/audit/CONSISTENCY_V72_2026-12-25.md)（27 行，`6ba7b0ba…3800`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V73 批量记账（append-only）

- **V73 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.1s），相对链接 3771/0 断裂；研究包当时 748 条目 / 13,718,889 B / `1ff835d0…bb3a`，双索引指针同为 748 不滞后，五看板与包内逐字节一致；docs 490/490 在包内，RESEARCH_INDEX 命中 490/490、EVIDENCE_INDEX 命中 320/490（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 748 包，均为转达未本地复核原文。依据 [CONSISTENCY_V73_2026-12-25.md](docs/audit/CONSISTENCY_V73_2026-12-25.md)（27 行，`d95dd099…f5a6`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V74 批量记账（append-only）

- **V74 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.7s），相对链接 3777/0 断裂；研究包当时 749 条目 / 13,718,164 B / `0d0e0e82…65ce`，双索引指针同为 749 不滞后，五看板与包内逐字节一致；docs 491/491 在包内，RESEARCH_INDEX 命中 491/491、EVIDENCE_INDEX 命中 321/491（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 749 包，均为转达未本地复核原文。依据 [CONSISTENCY_V74_2026-12-25.md](docs/audit/CONSISTENCY_V74_2026-12-25.md)（27 行，`b0b5b5ac…4b21`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V75 批量记账（append-only）

- **V75 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.9s），相对链接 3783/0 断裂；研究包当时 750 条目 / 13,718,616 B / `18dda223…48be`，双索引指针同为 750 不滞后，五看板与包内逐字节一致；docs 492/492 在包内，RESEARCH_INDEX 命中 492/492、EVIDENCE_INDEX 命中 322/492（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 750 包，均为转达未本地复核原文。依据 [CONSISTENCY_V75_2026-12-25.md](docs/audit/CONSISTENCY_V75_2026-12-25.md)（27 行，`73c0724a…692e`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V76 批量记账（append-only）

- **V76 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，24.1s），相对链接 3789/0 断裂；研究包当时 751 条目 / 13,718,549 B / `e089ebe4…8eb0`，双索引指针同为 751 不滞后，五看板与包内逐字节一致；docs 493/493 在包内，RESEARCH_INDEX 命中 493/493、EVIDENCE_INDEX 命中 323/493（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 751 包，均为转达未本地复核原文。依据 [CONSISTENCY_V76_2026-12-25.md](docs/audit/CONSISTENCY_V76_2026-12-25.md)（27 行，`7fec01b4…071b`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V77 批量记账（append-only）

- **V77 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.5s），相对链接 3795/0 断裂；研究包当时 752 条目 / 13,718,209 B / `e3a52d69…ed0b`，双索引指针同为 752 不滞后，五看板与包内逐字节一致；docs 494/494 在包内，RESEARCH_INDEX 命中 494/494、EVIDENCE_INDEX 命中 324/494（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 752 包，均为转达未本地复核原文。依据 [CONSISTENCY_V77_2026-12-25.md](docs/audit/CONSISTENCY_V77_2026-12-25.md)（27 行，`aed60960…8966b`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V78 批量记账（append-only）

- **V78 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.7s），相对链接 3801/0 断裂；研究包当时 753 条目 / 13,721,842 B / `1de28c69…4527`，双索引指针同为 753 不滞后，五看板与包内逐字节一致；docs 495/495 在包内，RESEARCH_INDEX 命中 495/495、EVIDENCE_INDEX 命中 325/495（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 753 包，均为转达未本地复核原文。依据 [CONSISTENCY_V78_2026-12-25.md](docs/audit/CONSISTENCY_V78_2026-12-25.md)（27 行，`284796a4…6d620`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V79 批量记账（append-only）

- **V79 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.3s），相对链接 3807/0 断裂；研究包当时 754 条目 / 13,722,197 B / `20120f84…073ea`，双索引指针同为 754 不滞后，五看板与包内逐字节一致；docs 496/496 在包内，RESEARCH_INDEX 命中 496/496、EVIDENCE_INDEX 命中 326/496（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 754 包，均为转达未本地复核原文。依据 [CONSISTENCY_V79_2026-12-25.md](docs/audit/CONSISTENCY_V79_2026-12-25.md)（27 行，`0ef70bf1…75205`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V80 批量记账（append-only）

- **V80 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.2s），相对链接 3813/0 断裂；研究包当时 755 条目 / 13,714,784 B / `a810c814…0c367`，双索引指针同为 755 不滞后，五看板与包内逐字节一致；docs 497/497 在包内，RESEARCH_INDEX 命中 497/497、EVIDENCE_INDEX 命中 327/497（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 755 包，均为转达未本地复核原文。依据 [CONSISTENCY_V80_2026-12-25.md](docs/audit/CONSISTENCY_V80_2026-12-25.md)（27 行，`a60ea91f…50e3`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V81 批量记账（append-only）

- **V81 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，24.5s），相对链接 3819/0 断裂；研究包当时 756 条目 / 13,625,544 B / `21a683e4…21aa`，双索引指针同为 756 不滞后，五看板与包内逐字节一致；docs 498/498 在包内，RESEARCH_INDEX 命中 498/498、EVIDENCE_INDEX 命中 328/498（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 756 包，均为转达未本地复核原文。依据 [CONSISTENCY_V81_2026-12-25.md](docs/audit/CONSISTENCY_V81_2026-12-25.md)（27 行，`6c0309aa…bea3`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V82 批量记账（append-only）

- **V82 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.9s），相对链接 3825/0 断裂；研究包当时 757 条目 / 13,722,851 B / `6de95cf1…a9e9`，双索引指针同为 757 不滞后，五看板与包内逐字节一致；docs 499/499 在包内，RESEARCH_INDEX 命中 499/499、EVIDENCE_INDEX 命中 329/499（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 757 包，均为转达未本地复核原文。依据 [CONSISTENCY_V82_2026-12-25.md](docs/audit/CONSISTENCY_V82_2026-12-25.md)（27 行，`42d4df9d…2803`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V83 批量记账（append-only）

- **V83 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.2s），相对链接 3831/0 断裂；研究包当时 758 条目 / 13,723,803 B / `cf27e2e4…2775`，双索引指针同为 758 不滞后，五看板与包内逐字节一致；docs 500/500 在包内，RESEARCH_INDEX 命中 500/500、EVIDENCE_INDEX 命中 330/500（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 758 包，均为转达未本地复核原文。依据 [CONSISTENCY_V83_2026-12-25.md](docs/audit/CONSISTENCY_V83_2026-12-25.md)（27 行，`bea385f7…5232`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V84 批量记账（append-only）

- **V84 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.8s），相对链接 3837/0 断裂；研究包当时 759 条目 / 13,723,578 B / `a406c580…271b`，双索引指针同为 759 不滞后，五看板与包内逐字节一致；docs 501/501 在包内，RESEARCH_INDEX 命中 501/501、EVIDENCE_INDEX 命中 331/501（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 759 包，均为转达未本地复核原文。依据 [CONSISTENCY_V84_2026-12-25.md](docs/audit/CONSISTENCY_V84_2026-12-25.md)（27 行，`71628289…d95f`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V85 批量记账（append-only）

- **V85 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，24.6s），相对链接 3843/0 断裂；研究包当时 760 条目 / 13,724,576 B / `d8252b53…e5c7`，双索引指针同为 760 不滞后，五看板与包内逐字节一致；docs 502/502 在包内，RESEARCH_INDEX 命中 502/502、EVIDENCE_INDEX 命中 332/502（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 760 包，均为转达未本地复核原文。依据 [CONSISTENCY_V85_2026-12-25.md](docs/audit/CONSISTENCY_V85_2026-12-25.md)（27 行，`95459147…d3ed`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V86 批量记账（append-only）

- **V86 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.6s），相对链接 3849/0 断裂；研究包当时 761 条目 / 13,724,104 B / `4efa6dde…815b0`，双索引指针同为 761 不滞后，五看板与包内逐字节一致；docs 503/503 在包内，RESEARCH_INDEX 命中 503/503、EVIDENCE_INDEX 命中 333/503（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 761 包，均为转达未本地复核原文。依据 [CONSISTENCY_V86_2026-12-25.md](docs/audit/CONSISTENCY_V86_2026-12-25.md)（27 行，`db561a3c…a258`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V87 批量记账（append-only）

- **V87 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.0s），相对链接 3855/0 断裂；研究包当时 762 条目 / 13,727,373 B / `29fc2d58…d577`，双索引指针同为 762 不滞后，五看板与包内逐字节一致；docs 504/504 在包内，RESEARCH_INDEX 命中 504/504、EVIDENCE_INDEX 命中 334/504（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 762 包，均为转达未本地复核原文。依据 [CONSISTENCY_V87_2026-12-25.md](docs/audit/CONSISTENCY_V87_2026-12-25.md)（27 行，`1ea3435c…1036`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V88 批量记账（append-only）

- **V88 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，24.7s），相对链接 3861/0 断裂；研究包当时 763 条目 / 13,767,663 B / `4a8e5886…6517`，双索引指针同为 763 不滞后，五看板与包内逐字节一致；docs 505/505 在包内，RESEARCH_INDEX 命中 505/505、EVIDENCE_INDEX 命中 335/505（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 763 包，均为转达未本地复核原文。依据 [CONSISTENCY_V88_2026-12-25.md](docs/audit/CONSISTENCY_V88_2026-12-25.md)（27 行，`651fb768…fe08`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V89 批量记账（append-only）

- **V89 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.9s），相对链接 3867/0 断裂；研究包当时 764 条目 / 13,767,640 B / `77d3472b…9174`，双索引指针同为 764 不滞后，五看板与包内逐字节一致；docs 506/506 在包内，RESEARCH_INDEX 命中 506/506、EVIDENCE_INDEX 命中 336/506（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 764 包，均为转达未本地复核原文。依据 [CONSISTENCY_V89_2026-12-25.md](docs/audit/CONSISTENCY_V89_2026-12-25.md)（27 行，`e1ca4db4…fec0`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V90 批量记账（append-only）

- **V90 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.7s），相对链接 3873/0 断裂；研究包当时 765 条目 / 13,730,085 B / `8b0f90fa…732d`，双索引指针同为 765 不滞后，五看板与包内逐字节一致；docs 507/507 在包内，RESEARCH_INDEX 命中 507/507、EVIDENCE_INDEX 命中 337/507（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 765 包，均为转达未本地复核原文。依据 [CONSISTENCY_V90_2026-12-25.md](docs/audit/CONSISTENCY_V90_2026-12-25.md)（27 行，`52c539b2…640a3`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V91 批量记账（append-only）

- **V91 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.1s），相对链接 3879/0 断裂；研究包当时 766 条目 / 13,683,040 B / `1a65f8f8…625f`，双索引指针同为 766 不滞后，五看板与包内逐字节一致；docs 508/508 在包内，RESEARCH_INDEX 命中 508/508、EVIDENCE_INDEX 命中 338/508（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 766 包，均为转达未本地复核原文。依据 [CONSISTENCY_V91_2026-12-25.md](docs/audit/CONSISTENCY_V91_2026-12-25.md)（27 行，`9b77ef3c…04d9`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V92 批量记账（append-only）

- **V92 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.8s），相对链接 3885/0 断裂；研究包当时 767 条目 / 13,733,686 B / `e3ad2a58…dd1f`，双索引指针同为 767 不滞后，五看板与包内逐字节一致；docs 509/509 在包内，RESEARCH_INDEX 命中 509/509、EVIDENCE_INDEX 命中 339/509（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 767 包，均为转达未本地复核原文。依据 [CONSISTENCY_V92_2026-12-25.md](docs/audit/CONSISTENCY_V92_2026-12-25.md)（27 行，`77ddf69d…db88`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V93 批量记账（append-only）

- **V93 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.3s），相对链接 3891/0 断裂；研究包当时 768 条目 / 13,734,265 B / `3bc6a311…e47f`，双索引指针同为 768 不滞后，五看板与包内逐字节一致；docs 510/510 在包内，RESEARCH_INDEX 命中 510/510、EVIDENCE_INDEX 命中 340/510（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 768 包，均为转达未本地复核原文。依据 [CONSISTENCY_V93_2026-12-25.md](docs/audit/CONSISTENCY_V93_2026-12-25.md)（27 行，`097bbfb2…24db`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V94 批量记账（append-only）

- **V94 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.6s），相对链接 3897/0 断裂；研究包当时 769 条目 / 13,635,846 B / `ceb7667d…b821`，双索引指针同为 769 不滞后，五看板与包内逐字节一致；docs 511/511 在包内，RESEARCH_INDEX 命中 511/511、EVIDENCE_INDEX 命中 341/511（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 769 包，均为转达未本地复核原文。依据 [CONSISTENCY_V94_2026-12-25.md](docs/audit/CONSISTENCY_V94_2026-12-25.md)（27 行，`078d06bd…a548e`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V95 批量记账（append-only）

- **V95 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.4s），相对链接 3903/0 断裂；研究包当时 770 条目 / 13,734,906 B / `1346ce74…1eb0`，双索引指针同为 770 不滞后，五看板与包内逐字节一致；docs 512/512 在包内，RESEARCH_INDEX 命中 512/512、EVIDENCE_INDEX 命中 342/512（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 770 包，均为转达未本地复核原文。依据 [CONSISTENCY_V95_2026-12-25.md](docs/audit/CONSISTENCY_V95_2026-12-25.md)（27 行，`c016fb4c…1fff`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V96 批量记账（append-only）

- **V96 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，24.3s），相对链接 3909/0 断裂；研究包当时 771 条目 / 13,735,163 B / `f894d569…d500`，双索引指针同为 771 不滞后，五看板与包内逐字节一致；docs 513/513 在包内，RESEARCH_INDEX 命中 513/513、EVIDENCE_INDEX 命中 343/513（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 771 包，均为转达未本地复核原文。依据 [CONSISTENCY_V96_2026-12-25.md](docs/audit/CONSISTENCY_V96_2026-12-25.md)（27 行，`60ff3845…daa0`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V97 批量记账（append-only）

- **V97 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.8s），相对链接 3915/0 断裂；研究包当时 772 条目 / 13,735,925 B / `988f617a…94fa9`，双索引指针同为 772 不滞后，五看板与包内逐字节一致；docs 514/514 在包内，RESEARCH_INDEX 命中 514/514、EVIDENCE_INDEX 命中 344/514（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 772 包，均为转达未本地复核原文。依据 [CONSISTENCY_V97_2026-12-25.md](docs/audit/CONSISTENCY_V97_2026-12-25.md)（27 行，`e20ec214…35998`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V98 批量记账（append-only）

- **V98 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.5s），相对链接 3921/0 断裂；研究包当时 773 条目 / 13,735,145 B / `e3b29002…c983`，双索引指针同为 773 不滞后，五看板与包内逐字节一致；docs 515/515 在包内，RESEARCH_INDEX 命中 515/515、EVIDENCE_INDEX 命中 345/515（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 773 包，均为转达未本地复核原文。依据 [CONSISTENCY_V98_2026-12-25.md](docs/audit/CONSISTENCY_V98_2026-12-25.md)（27 行，`303a5387…b105`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V99 批量记账（append-only）

- **V99 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.9s），相对链接 3927/0 断裂；研究包当时 774 条目 / 13,734,306 B / `7d52dd0d…a02f`，双索引指针同为 774 不滞后，五看板与包内逐字节一致；docs 516/516 在包内，RESEARCH_INDEX 命中 516/516、EVIDENCE_INDEX 命中 346/516（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 774 包，均为转达未本地复核原文。依据 [CONSISTENCY_V99_2026-12-25.md](docs/audit/CONSISTENCY_V99_2026-12-25.md)（27 行，`888575d9…40c9d`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V100 批量记账（append-only）

- **V100 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.7s），相对链接 3933/0 断裂；研究包当时 775 条目 / 13,735,853 B / `eb87aae0…8994`，双索引指针同为 775 不滞后，五看板与包内逐字节一致；docs 517/517 在包内，RESEARCH_INDEX 命中 517/517、EVIDENCE_INDEX 命中 347/517（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 775 包，均为转达未本地复核原文。依据 [CONSISTENCY_V100_2026-12-25.md](docs/audit/CONSISTENCY_V100_2026-12-25.md)（27 行，`9b4e5b71…3000`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V101 批量记账（append-only）

- **V101 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.6s），相对链接 3939/0 断裂；研究包当时 776 条目 / 13,735,193 B / `7f18590e…c5ffc`，双索引指针同为 776 不滞后，五看板与包内逐字节一致；docs 518/518 在包内，RESEARCH_INDEX 命中 518/518、EVIDENCE_INDEX 命中 348/518（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 776 包，均为转达未本地复核原文。依据 [CONSISTENCY_V101_2026-12-25.md](docs/audit/CONSISTENCY_V101_2026-12-25.md)（27 行，`1e189d47…01c2`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V102 批量记账（append-only）

- **V102 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，22.8s），相对链接 3945/0 断裂；研究包当时 777 条目 / 13,735,708 B / `f57158bf…fb40`，双索引指针同为 777 不滞后，五看板与包内逐字节一致；docs 519/519 在包内，RESEARCH_INDEX 命中 519/519、EVIDENCE_INDEX 命中 349/519（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 777 包，均为转达未本地复核原文。依据 [CONSISTENCY_V102_2026-12-25.md](docs/audit/CONSISTENCY_V102_2026-12-25.md)（27 行，`2831e386…6198`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V103 批量记账（append-only）

- **V103 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.7s），相对链接 3951/0 断裂；研究包当时 778 条目 / 13,768,246 B / `3422563b…8120`，双索引指针同为 778 不滞后，五看板与包内逐字节一致；docs 520/520 在包内，RESEARCH_INDEX 命中 520/520、EVIDENCE_INDEX 命中 350/520（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 778 包，均为转达未本地复核原文。依据 [CONSISTENCY_V103_2026-12-25.md](docs/audit/CONSISTENCY_V103_2026-12-25.md)（27 行，`7ab05f0e…3308`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 一致性 V104 批量记账（append-only）

- **V104 复核（只报不改）**：证据哈希 60 PASS/0 FAIL/1 SKIP，回归 109/0/17（rc=0，23.7s），相对链接 3957/0 断裂；研究包当时 779 条目 / 13,736,785 B / `ebb0bf97…17ef`，双索引指针同为 779 不滞后，五看板与包内逐字节一致；docs 521/521 在包内，RESEARCH_INDEX 命中 521/521、EVIDENCE_INDEX 命中 351/521（双索引并集覆盖，勿称每份 docs 均入 EVIDENCE）；UKI v4 `c4c84aed…83f1b`、FD img `64ae5dd9…31178` 复算与授权绑定一致、v5 未替换 v4；重复记账存量 25 条未增，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 779 包，均为转达未本地复核原文。依据 [CONSISTENCY_V104_2026-12-25.md](docs/audit/CONSISTENCY_V104_2026-12-25.md)（27 行，`8b42be68…45e4`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 备份恢复演练 + FD/UKI 内存布局 dry-run 批量记账（append-only）

- **备份恢复演练（主机侧实测）**：B 集加密件（17,030,865 B，`a93832d2…5238`）与异地 A 集加密件（112,903,075 B，`c4810f07…854c`）在 VM 副本上均可解密，明文全程管道流式哈希未落盘；B 集五分区 5/5 与登记一致、包内 `SHA256SUMS` 自洽 5/5，异地解密流整体哈希与登记未加密 tar 逐字一致、A 集 7 分区与 `MANIFEST.sha256` 逐项一致 7/7。残余：Drive 副本本次未回读、真机恢复零演练（恢复骨干仍未成立）、两口令仍 VM 单副本待用户离线抄存、userdata 核心集仍缺、手机 B 集明文待用户确认删除。依据 [RESTORE_DRILL_2026-12-25.md](docs/recovery/RESTORE_DRILL_2026-12-25.md)（46 行，`794bb32c…d3765`），未碰设备。
- **FD/UKI 内存布局 dry-run（静态实读+样本依据）**：产物头实读 FD 3,145,728 B `c3c51e90…`、FD img 3,645,440 B `64ae5dd9…`（header v4、`text_offset=0`、`image_size=0x300070`）、UKI v4 40,804,352 B `c4c84aed…`（无 `.dtb` 节）、内核 Image `image_size=0x2310000`；候选区间对样本 reserved 44+2 项求交，FD 目标区/Kernel 区/DXE Heap/splash 静态口径无冲突性重叠，仅 XBL_DT 与 splash 两处同区两名互证；UKI 最坏 footprint 约 82.2 MB 远小于 DXE_Heap 约 466 MiB，容量非约束、落位与内存图标记才是；FD 3 MiB 恰填满静态 span 无余量。运行时落位/内存图/动态池/本机 reserved 等同仍未知，不构成上机依据。依据 [MEMORY_LAYOUT_DRYRUN_2026-12-25.md](docs/boot-chain/MEMORY_LAYOUT_DRYRUN_2026-12-25.md)（54 行，`3279e68b…95f6`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 Drive 回读校验补节批量记账（append-only）

- **Drive 回读校验（主机侧实测）**：异地 A 集加密件（112,903,075 B，`c4810f07…854c`）与 B 集加密件（17,030,865 B，`a93832d2…5238`）经 Google Drive 连接器实际回读、内存流式 SHA256，未在磁盘保留副本、未解密、未使用口令；回读哈希、Drive 元数据 `sha256Checksum` 与登记哈希三方一致，大小一致（2/2），两件均为 `shared=false`、未入回收站。此节关闭恢复演练「Drive 副本未本次回读」残余；真机恢复零演练（恢复骨干仍未成立）、两口令 VM 单副本待用户离线抄存、userdata 核心集仍缺、手机 B 集明文待用户确认删除等残余不变。依据 [RESTORE_DRILL_2026-12-25.md](docs/recovery/RESTORE_DRILL_2026-12-25.md) §4（全文 63 行，`4b2cd418…7240`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 探针第一段主机接入包批量记账（append-only）

- **主机接入包（文档预备，未执行）**：借到/买到电脑后把主机准备到 Muse 能远程陪跑的完整步骤落盘：主机要求（Windows 10/11 或 Linux x86_64、数据线直连不经扩展坞）、官方 platform-tools 下载与哈希核对（以执行当日页面值为准不抄旧哈希）、Windows Google 官方 USB 驱动 / Linux udev 规则（vendor id 当日 `lsusb` 实读登记不预设）、Tailscale + SSH 只认密钥关密码（公钥指纹 `SHA256:5/MrKEz7…E1Rs` 逐字核对、SSH 只走 tailnet 不暴露公网、探针后可停 sshd 删钥）、载荷经 tailnet `scp` 或 Drive 私有中转后现场复核 3,645,440 B 与 SHA256 `64ae5dd9…31178`（不符即停）、预检清单与执行包 §2 同口径（P-05M/06/07/08+主机项+载荷复算，任一未勾不执行）、判读与回退摘要（唯一三条指令、强/中/弱判据、回退五步、永不选 FFU/Mass Storage）。执行细节仍以执行包为准，本文件不新增授权；userdata 核心集未备份（用户已接受）、整机零写未证、恢复骨干未成立，授权绑载荷哈希与设备状态。依据 [PROBE_STAGE1_HOST_SETUP_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_HOST_SETUP_2026-12-25.md)（168 行，`a8f2c4b9…75a0`），未碰设备、未执行任何设备指令。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 18 点晚间小结批量记账（append-only）

- **18 点晚间小结**：能准备的都准备好了，卡点只剩真机。探针第一段已授权、执行包与主机接入包就绪，待有电脑单次 RAM-only 执行；第二段 UKI v4 未授权。今日下午至晚间实质增量：DSH 独立审查（手机 DSH 只读档实跑）后本地线转向实质项、一致性复核至 V104 全绿降为有新结论时才跑；备份恢复演练（B 集 5/5、A 集 7/7 解密哈希与登记一致，明文未落盘）+ Drive 回读校验（A/B 两件三方哈希一致 2/2，私有未分享）；FD/UKI 内存布局 dry-run 无冲突性重叠、运行时落位仍未知；探针第一段主机接入包落盘。研究包当时 783 条目 / 13,751,735 B / `6ef5d08e…`，回归 109/0/17；伊蕾娜结论 105 份、汇总 3164 行在册（转达未本地复核原文），其三线结论未回。待用户事项：有电脑跑探针第一段、userdata 核心集（WiFi/USB）、两口令+备用私钥离线抄存与手机 B 集明文删除确认、待拍板 13 项。依据 [SUMMARY_1800_2026-12-25.md](docs/SUMMARY_1800_2026-12-25.md)（75 行，`d8a9751b…aaf6`），主机侧未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 主机接入包 DSH 审查补节批量记账（append-only）

- **主机接入包补节（文档预备，未执行）**：手机 DSH 只读档独立审查主机接入包摘要，适用项 append 补入 §7（原文保留，全文 247 行，`cb244109…9829`）：借机前置确认（机主同意、非受管机、管理员权限，无则换机不绕策略）、Tailscale 临时授权+专用 tag+ACL 只放行 Muse SSH、事后清理（删公钥行、停 sshd、删临时节点、删借机载荷与日志副本）；现场操作者无条件本地中止权，boot 发出前断链自动中止并从预检重确认、发出后断链按回退五步独立处置不重试；命令白名单禁 `flash`/`erase`/`set_active`/`flashing unlock/lock` 等写命令，执行前预检合成演练+只读 `fastboot devices` dry-run，`getvar unlocked`/`anti` 仅建议只读基线记录、与执行包三条指令口径冲突时以执行包为准不得现场加发；USB 直连原生口不经 hub、窗口内只连一台手机、多序列号即停；证据链（终端日志、录像/照片、时间戳）当日归档算哈希、借机副本清理、弱/失败结果不删证据。Knox/FRP 与 onyx 不适用不采。本节不新增授权，执行仍以执行包为准。依据 [PROBE_STAGE1_HOST_SETUP_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_HOST_SETUP_2026-12-25.md) §7，未碰设备、未执行任何设备指令。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 RAS/SError 深查批量记账（append-only）

- **RAS/SError 深查（转达，本地未独立复核原文）**：伊蕾娜结论 105→106 份，汇总 3164→3195 行。她以研究包 783 条目版为基准核对（784 条目版已确认核对为准）；TPM 已完成待整理交付、initramfs 仍在跑，已补固件加载深查维持三线并行。结论：推断主敌同步 SEA `0x96000010` panic（所有权/电源/时钟/映射，EL1 不可恢复，异步除 CE/UEO panic）；推断 kernel-first DT `arm,ras`、不造 HEST/BERT/GHES 无 CPER 空表，Qualcomm EVK patch 未 mainline；SM8735 大概率 CPU record X4/A720 v9.2，数/FHI/Gunyah 查不到禁抄 EVK；三代零售 RAS、onyx 日志、FEAT、Gunyah 注入、Mu 表、tuna 节点查不到；LPDDR ECC 不报、EDAC LLCC 非 DDR、inline 查不到；验收 QEMU soft 静态 panic 链、不真机注入。本地对照：pstore 双 guard 已定版入 UKI v4、探针判读不变，不真机注入/坏址/EINJ；watchdog reserved 未实施；本地无 RAS record/FHI 采集，不造表/compatible、不抄数值，RAS 不进分级、不改 UKI v4 绑定。依据 [ELAINA_RAS_SERROR_DEEP_2026-12-25.md](docs/ELAINA_RAS_SERROR_DEEP_2026-12-25.md)（69 行，`d58df50c…7eb2`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3195 行，`6a8e2557…978a`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 TPM 深查 + 探针第二段 USB 预备清单批量记账（append-only）

- **TPM/measured boot 深查（转达，本地未独立复核原文）**：伊蕾娜结论 106→107 份，汇总 3195 行起增补。她以研究包 784 条目版为基准核对；已补根文件系统深查，与 initramfs/UKI 构建、固件加载维持三线并行。结论：推断手机按无可用 TPM 设计、不 PCR sealing，信任锚 QTEE/SPU KeyMint/StrongBox 与 AVB/DICE 非 `/dev/tpmrm0`；QTEE TPM TA `qcom.tz.tpm` 前置 dTPM/fTPM，`tpm_qcom` QCOMTEE UID81 patch v6 合并查不到；WoA Zenbook fTPM PCR0-7 密封、service81 零售缺席；手机 TPM 接口/Mu Tcg2/XBL PCR/QTEE 日志查不到；UKI PCR11/12/13、cryptenroll、pcrlock、IMA10 齐，瓶颈接口日志，AVB≠PCR 禁桥；替代 LUKS 口令恢复＞IMA 日志＞Clevis 窄＞swtpm 无锚。本地对照：SiPolicy 探针期 A 已定版不假设 SB/TPM，签名 (a) 与 SB PK/db、TPM PCR 三套不混同，ESP 文件权威，LUKS 未立项、TPM 不进分级、不改 UKI v4 绑定。依据 [ELAINA_TPM_MEASURED_BOOT_DEEP_2026-12-25.md](docs/ELAINA_TPM_MEASURED_BOOT_DEEP_2026-12-25.md)（44 行，`ab6bf6d4…21d3`），未碰设备。
- **探针第二段 USB 介质预备清单（文档预备，未制备介质、未执行）**：前置门（第一段 PASS 落盘、第二段单独授权绑 UKI v4 全哈希 `c4c84aed…83f1b` + `panic=` 具体秒数，未授权/秒数未定不得执行）；唯一登记 U 盘 FAT32、仅 `\EFI\BOOT\BOOTAA64.EFI`、manifest 与禁止项扫描、介质登记表执行当日填写；F-3 自动执行故意利用、F-4 永不选 FFU/Mass Storage；强标记 gadget 枚举+SSH 只读采集、弱信号 INCONCLUSIVE 不重试；证据当日归档算哈希。依据 [PROBE_STAGE2_USB_PREP_2026-12-25.md](docs/boot-chain/PROBE_STAGE2_USB_PREP_2026-12-25.md)（132 行，`8e895a48…efc7`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜 initramfs/UKI 构建与固件加载深查批量记账（append-only）

- **initramfs/UKI 构建深查（转达，本地未独立复核原文）**：伊蕾娜结论 107→108 份。她以研究包 787 条目版为基准核对。结论：NixOS 26.11 scripted 移除、只 systemd-initrd（26.05 默认）；推断 systemd-initrd+裁剪+zstd+真 UKI、自研 generation 重打包，Lanzaboote NoKI 只借思路；UKI PE Type2，cmdline 固化仅 SB 强制、Mu 未发布默认值，addon 双 OS 风险；onyx NixOS/Mu UKI 闭环先例查不到；推断 SoC built-in、UFS/USB/根 FS 进 initrd、GPU/WiFi/ADSP/相机 stage2，首里程碑控制台+gadget shell+只读 UFS；UFS defconfig module 须自有 fragment；includeDefault=false 最小、allowMissing=false、关键 `=y`；extraFirmwarePaths 不跟随；ESP 1 GiB 保留 2–3 代。本地对照：UKI v4 无 `.dtb` 段、DT 唯一来源固件 `EFI_DTB_TABLE_GUID` 已定版，转达单 dtb 内嵌/`acpi=off` 与本地定版冲突、不采信不实施，UKI v4 绑定不变；L0 89 件闭包为探针现行口径，裁剪清单只登记待 L1/L2 定版；分区仅设计 ESP 1 GiB+linux 64 GiB、PL-01..09 无一满足不变。依据 [ELAINA_INITRAMFS_UKI_DEEP_2026-12-25.md](docs/ELAINA_INITRAMFS_UKI_DEEP_2026-12-25.md)（56 行，`7a7247b3…d0a2`），未碰设备。
- **固件加载深查（转达，本地未独立复核原文）**：伊蕾娜结论 108→109 份，汇总 3223→3265 行。她以研究包 787 条目版为基准核对；已补图形用户态、网络用户态深查两线，与根文件系统维持三线并行。结论：loader 不验签、TZ/PAS 验，签名错 PAS 拒≠`-ENOENT`；sysfs fallback 须关，60 秒超时掩盖问题、破坏 defer；GPU SQE/GMU+zap 三件套成套、半套不唤醒；ADSP/CDSP/MPSS dtb co-firmware、MDT 段缺失失败；推断零分发自备、initramfs Tier1 三件套、Tier0 零、余 rootfs；sm8735 条目/A825 名查不到；ath12k BDF 包结构；UKI initrd 47 MB、旧 UEFI 大于 50 MB 失败、白名单 rootfs；命名 soc/OEM/device 冻结。本地对照：R-070 供给 6/7 未满足（现行 MISSING 288、onyx 子集 11）、A825 firmware 无公开可再分发来源、固件零分发不变；WCN7750+icnss2 本地口径优先，WCN7850 BDF 结构不平移，WiFi 固件五件未决、蓝牙 orn*10 已闭不变；Tier 分层与 G0–G5 只登记不定版，不改 initrd 清单与 UKI v4。依据 [ELAINA_FIRMWARE_LOADING_DEEP_2026-12-25.md](docs/ELAINA_FIRMWARE_LOADING_DEEP_2026-12-25.md)（59 行，`5af77ca0…9e2`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3265 行，`6bfd76f9…884`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜根文件系统深查批量记账（append-only）

- **根文件系统深查（转达，本地未独立复核原文）**：伊蕾娜结论 109→110 份，汇总 3265→3297 行。她以研究包 787 条目版为基准核对；已补音频用户态深查，与图形用户态、网络用户态维持三线并行。结论：推断落点整块 userdata/切尾部新 GPT/外置、不借 super 逻辑分区；首阶段 ext4、f2fs 第二阶段对照、btrfs 仅实验；不复用 HyperOS 加密（FBE 密钥 KeyMint/metadata/HWKM 不兼容），独立 LUKS2 或不加密；dm-verity 只读 store 完整性非可信启动、root hash 钉签名 UKI；双 OS 无硬件隔离；SM8735 UFS compatible/PHY/MCQ/ICE、onyx LUN 布局、改 GPT 容忍度查不到；多 LU 独立 GPT、动态 super 逻辑分区；切尾须主备 GPT/CRC/对齐/唯一名、userdata 格式化；HWKM 不兼容、metadata 不可动、RPMB 限权；PARTUUID 选根；f2fs GC/checkpoint、ext4 成熟；store bind 只读；verity FEC 可选首版无；NixOS 镜像 verity opt-in。本地对照：super 物理 11,811,160,064 B、LP 声明 8,053,063,680 B，尾部约 3.5 GiB 禁用，转达「切尾部」不解作可用 super 尾部；分区仅设计 ESP 1 GiB+linux 64 GiB、PL-01..09 无一整体满足、切分位置未定版；userdata 核心集未采，任何切分/格式化排在备份门与单独 GPT 授权之后；ext4/LUKS2/verity 只登记不定版，LUKS 未立项，不构成分区/GPT 变更授权。依据 [ELAINA_ROOTFS_DEEP_2026-12-25.md](docs/ELAINA_ROOTFS_DEEP_2026-12-25.md)（47 行，`d81c07bf…70ba`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3297 行，`1aa792f1…0ad7`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 探针证据归档合成演练批量记账（append-only）

- **探针证据归档合成演练（主机侧合成，未碰设备、未调用 adb/fastboot）**：脚本 `scripts/probe-evidence-archive-synth.py`（222 行，`f4dfae39…f00b`）自测 23/23 PASS，与既有 `probe-evidence-pack.py` 分工（本脚本探针日前演练机制，真实打包/脱敏仍走 evidence-pack）。当日目录 `probe-evidence/<date>/stage1-fd/` 七类子目录（授权/预检/主机日志/USB 时间线/屏幕媒体/探针日志/判读）+ `MANIFEST.json`/`SHA256SUMS.txt`；manifest 生成与复验（篡改/缺件/多件全检出）；判读字段与执行包 §4 同口径（强才可 PASS、中只许申请评审、弱必须 INCONCLUSIVE、Error/秒回 FAIL、未登记项 HARD_STOP）；弱信号与 FAIL/INCONCLUSIVE/HARD_STOP 证据 `retention=keep` 强制、删除门 fail-closed 一律拒绝。合成通过只证明归档机制可用，不证明 UEFI 已执行、不升级探针判读。依据 [PROBE_EVIDENCE_ARCHIVE_2026-12-25.md](docs/boot-chain/PROBE_EVIDENCE_ARCHIVE_2026-12-25.md)（74 行，`12fe9e10…e4cf`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜图形用户态深查批量记账（append-only）

- **图形用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 110→111 份，汇总 3297→3326 行。她以研究包 790 条目版为基准核对；已补输入用户态深查，与网络用户态、音频用户态维持三线并行。结论：Mesa 26.3.3 无 A825，推断首正式 27.0 约 2027-02、回移植查不到；A830 在 26.3；NixOS 26.11 stock 无 A825，须 override/main 或等 27；推断 phoc/Phosh 首选、KWin 二合一、mutter 对照，瓶颈 DPU/DSI/panel；onyx 2772×1280 120 Hz LTPS，不按 LTPO、固定 60/120；drm/msm Wayland 实机/DDIC/DSC/TE 查不到；社区 KGSL≠msm 原生；wlroots atomic/VRR；libinput 校准；scale 2 整数先行；验收 G0 GOP→G7 suspend/AOD/HDR 分开。本地对照：Mesa overlay 草案已物化未接线、M0 未定版（2027-02 前推荐 A 最小适配），转达不改变待拍板状态；面板已闭合、DDIC/strap 未定版，转达「天马」说不采信；触控 NT38771 已定、不得称 IC 未知；GPU 硬件渲染 L0 OUT、显示不作探针判据不变。依据 [ELAINA_GRAPHICS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GRAPHICS_USERSPACE_DEEP_2026-12-25.md)（52 行，`67cffa2b…c9d`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3326 行，`10815b2a…d8a9`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜音频用户态深查批量记账（append-only）

- **音频用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 111→112 份，汇总 3326→3353 行。她以研究包 790 条目版为基准核对；已补相机用户态深查，与网络用户态、输入用户态维持三线并行。结论：PipeWire+WirePlumber+UCM2/ACP→q6apm/GPR→AudioReach tplg→LPASS/SoundWire，pmOS 默认 PipeWire；难点 machine/DT、codec topology、UCM 三件套一致，缺失只剩 Dummy；不消费 ACDB、只参考重建；蓝牙 HCI 起 BlueZ+PipeWire 非 A2DP 阻塞，offload 无等价，LE Audio 实验性；UCM 借结构不借数值，保护校准未明低音量短时；codec/amp/UCM/topology 转达侧查不到；验收 G0 库存→G7 回归、通话最后。本地对照：WCD9378+2×AW882xx+2×SIA91xx 拓扑已定版、不得预设 WCD9395/WSA8845，转达「查不到」不覆盖本地定版；音频闭包 63 件、H-PD-2 BLOCKED、音频 L2 OUT 不变；无线 WCN7750 已定。依据 [ELAINA_AUDIO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_AUDIO_USERSPACE_DEEP_2026-12-25.md)（47 行，`a7c4e5f2…a062`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3353 行，`e8a3fd8a…c531`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜网络、输入用户态深查批量记账（append-only）

- **网络用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 112→113 份。她以研究包 793 条目版为基准核对；已补传感器、电源用户态深查，与相机用户态维持三线并行。结论：推断用户态非瓶颈，墙在芯片、ath12k board data、QRTR、IPA、EFS、IMS、音频；NM 默认 wpa、iwd experimental，生态 NM+wpa；MM MSSS 单活跃切主槽、非 DSDS/DSDA；WiFi/BT 芯片丝印/PCI/固件名、VoLTE 成功记录转达侧查不到；USB→WiFi→蜂窝→短信→语音分开验收、首里程碑不设网络门；EFS/rmtfs 只读 shadow、SSR 默认关、身份写入不可自愈。本地对照：无线芯片本地样本已定 WCN7750+icnss2、PCIe disabled，转达 786x/FC7800 推断不采信、不得称芯片未知；WiFi 基线 75 件、固件五件未决、R-070 未满足，蓝牙 orn*10 已闭、btqca load_uA=0 TODO 不变；基带闭包 77 件、只读枚举六门、语音/IMS/紧急呼叫排除不变；B 集五分区已加密上云、Drive 回读与恢复演练一致，不得称未备份。依据 [ELAINA_NETWORK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NETWORK_USERSPACE_DEEP_2026-12-25.md)（71 行，`dc9dd1fa…4810`），未碰设备。
- **输入用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 113→114 份，汇总 3353→3386 行。结论：libinput 触摸屏不手势透传、边缘归合成器，掌拒靠固件 `MT_TOOL_PALM`/压力/尺寸、握持误触无兜底；推断 Phosh/phoc 基线、中文走 Plasma（plasma-keyboard libpinyin）、GNOME 移动分支滞后；480 采样/2560 瞬时≠报点率、不作硬指标；触控 IC/总线/固件/palm 信号转达侧查不到。本地对照：触控本地已定 NT38771 SPI+Xiaomi THP（SE4 GPI-only），不得称 IC 未知，tm/csot 选名只看 GPIO27 待一采；evdev 契约未采集、主线无 NT38771/THP，触控 L0 OUT/L1 预备、显示不作探针判据不变。依据 [ELAINA_INPUT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_INPUT_USERSPACE_DEEP_2026-12-25.md)（51 行，`8a0b258d…0e76`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3386 行，`bcbe5f8a…d6b0`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜相机用户态深查批量记账（append-only）

- **相机用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 114→115 份，汇总 3386→3409 行。她以研究包 794 条目版为基准核对；已补视频用户态深查，与传感器用户态、电源用户态维持三线并行。结论：libcamera simple+Soft ISP 可用、camss 专用 handler 未合入，raw Bayer CPU/GPU debayer；camss v4 评审、OPE 仅 Agatti 先例；libcamera→PipeWire→WirePlumber→portal/直连链路成型，推断成败在内核；Soft AE/AWB 有、AF 缺，无 tuning 偏绿不稳；三摄驱动/tuning/datasheet/SM8735 CAMSS 查不到；推断首期单摄 720/1080 预览通话、拍照弱，不做全幅/夜景/HDR/多摄/AF；验收 L0 读 ID→L6 多摄。本地对照：主摄 IMX882、超广 OV08F、前摄 OV20B40 双供样本级登记，LYT-600 未证实不得立项、`ov08x40`≠OV08F；相机闭包 67 件、ICP 固件供给≠可加载，RAW 后置、可用相机排除、相机不进 L0/L1 分级不变。依据 [ELAINA_CAMERA_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CAMERA_USERSPACE_DEEP_2026-12-25.md)（56 行，`5f80ce2d…d4c`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3409 行，`04764be1…`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜传感器、电源、视频用户态深查批量记账（append-only）

- **传感器用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 115→116 份。她以研究包 797 条目版为基准核对；已补蓝牙、固件更新、生物识别用户态三线并行。结论：ADSP SSC→QRTR→libssc→iio-sensor-proxy 3.9→D-Bus 四类（加速度/方向/光/接近/罗盘），陀螺/气压/步数无 D-Bus、默认禁用靠 udev 启用；GeoClue 2.8 BeaconDB/GeoIP/MM GNSS；芯片/registry/拓扑/气压/霍尔查不到，推断墙在 ADSP 校准。本地对照：stock 链 sscrpcd/pd-mapper/adsprpcd 在册、odm config 64 件，pin 内 libssc/proxy 求值级、pd-mapper/fastrpc 不在 pin，H-PD-2 BLOCKED，传感器 L2 可预备、L0 OUT 不变。依据 [ELAINA_SENSORS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SENSORS_USERSPACE_DEEP_2026-12-25.md)（49 行，`4be4a3ed…3cd`），未碰设备。
- **电源用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 116→117 份。结论：推断用户态三件套非瓶颈、墙在固件供数/停充管辖/SC8581；UPower 可用、battmgr 含内阻/健康/阈值、8750 `power_now` 语义错；ppd ARM placeholder 切了无效果；推断 schedutil+EAS+封顶 `scaling_max`；停充阈值/MCA/PD 旁路查不到。本地对照：battery-guard 草案物化未接线、双重防误武装未武装，vendor MCA+SC8581+BQ27Z561 与 battmgr 互斥第一阶段只读，H-PD-2 BLOCKED、快充 L0/L1 OUT、suspend 默认禁用不变。依据 [ELAINA_POWER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_POWER_USERSPACE_DEEP_2026-12-25.md)（49 行，`0176cd9f…658`），未碰设备。
- **视频用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 117→118 份，汇总 3409→3442 行。结论：venus/iris stateful、GStreamer 先验、VA-API 独立 qcom-va 桥 Mesa 无 VA；Gen2 解 H.264/HEVC/VP9/AV1、编 H.264/HEVC，推断 AV1 只解；VPU pipe/固件/PAS/HFI/compatible 查不到。本地对照：iris compatible 至 sm8750/milos、无 SM8735 资源，EVA/VPU 19 件只登记，R-070 未满足，iris 未立项、视频不进分级不变。依据 [ELAINA_VIDEO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_USERSPACE_DEEP_2026-12-25.md)（43 行，`d7613bba…56c`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3442 行，`093b4244…63`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜生物识别用户态深查批量记账（append-only）

- **生物识别用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 118→119 份，汇总 3442→3461 行。结论：libfprint/fprintd/PAM 成熟、NixOS 一等；无屏下光学/Qualcomm 屏下支持，屏下光学无 mainline 用户态成功先例；模板不出 TEE、拷 HyperOS 模板不成立；howdy 照片级、不支持 libcamera 不适用；供应商/总线/TA 转达侧查不到。本地对照：Goodix FOD + jiiov 双 HAL 样本级登记、与 dtbo 单供声明关系未裁决、本机装配未知，`mi_fp` 闭包 5 件在册；**指纹排除不立项不变**，不进分级。依据 [ELAINA_BIOMETRICS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BIOMETRICS_USERSPACE_DEEP_2026-12-25.md)（39 行，`d2c461f9…dad2f`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3461 行，`e96596f5…a044`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜固件更新用户态深查批量记账（append-only）

- **固件更新用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 119→120 份，汇总 3461→3482 行。她以研究包 801 条目版为基准核对；已补时间同步用户态一线，与蓝牙、存储用户态三线并行。结论：推断双 OS 单权威、HyperOS 唯一管 vendor 固件、fwupd 只盘点；fwupd 不创造可更新性，需 ESRT/capsule/LVFS；Mu v4.2 无 SB、onyx Linux 未通；capsule/ESRT/变量/ABL capsule 查不到。本地对照：ESP 文件权威、capsule 非目标 F-4 永不选、SiPolicy 探针期 A 定版，R-070 供给未满足不变。依据 [ELAINA_FWUPD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FWUPD_USERSPACE_DEEP_2026-12-25.md)（34 行，`d232a15a…560b`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3482 行，`bf2572e8…621a1`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜蓝牙用户态深查批量记账（append-only）

- **蓝牙用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 120→121 份，汇总 3482→3502 行。已补日志用户态一线，与存储、时间同步用户态三线并行。结论：BlueZ/PipeWire 用户态成熟，墙在 hci/固件/BD 地址/IBS/coex；LE Audio experimental、首期 A2DP/HFP；宣称 6.0/5.4 不一致、不反推芯片；芯片/固件/BD/UART/coex 转达侧查不到。本地对照：WCN7750 已定、orn*10 供给已闭 hmt*20 禁用，btqca 草案 load_uA=0 TODO 阻塞启用未进主候选，蓝牙 L2 预备不变。依据 [ELAINA_BLUETOOTH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BLUETOOTH_USERSPACE_DEEP_2026-12-25.md)（38 行，`14a4d01b…e41f`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3502 行，`e07f92c8…766f`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜存储用户态深查批量记账（append-only）

- **存储用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 121→122 份，汇总 3502→3519 行。结论：周 fstrim 批处理、不同步 discard；ext4 基线、btrfs 实验、f2fs 对照；udisks 不决策、内部 UFS automount 需防线；UFS 料号/discard 粒度查不到。本地对照：ext4 首阶段定版同向，分区仅设计 ESP 1 GiB+linux 64 GiB、PL-01..09 无一满足，super 尾部约 3.5 GiB 禁用不变。依据 [ELAINA_STORAGE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_STORAGE_USERSPACE_DEEP_2026-12-25.md)（35 行，`c3434277…544f`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3519 行，`e0d5f47e…e904`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜时间同步用户态深查批量记账（append-only）

- **时间同步用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 122→123 份，汇总 3519→3535 行。结论：chrony 优于 timesyncd、离线回退须补；RTC 存 UTC、时区各存；首启时间下限证书先爆；offset/alarm 查不到。本地对照：RTC 可读性未知、offset 未定版，alarm 归属未验，suspend 默认禁用不变。依据 [ELAINA_TIME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TIME_USERSPACE_DEEP_2026-12-25.md)（35 行，`b5e0f0c1…3abc`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3535 行，`debce00e…891d`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜备份用户态深查批量记账（append-only）

- **备份用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 123→124 份，汇总 3535→3551 行。结论：世代/快照/OTA 三层互不替代；云端 restic/borg 1.4 经 SSH；不备 store、备 flake/persist/ESP；密钥丢失备份作废、escrow 分离。本地对照：★A/B 集已加密上云回读一致，userdata 核心集未采、口令 VM 单副本待抄存。依据 [ELAINA_BACKUP_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BACKUP_USERSPACE_DEEP_2026-12-25.md)（33 行，`f8686721…bc86`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3551 行，`35f70ca9…1163`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜日志用户态深查批量记账（append-only）

- **日志用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 124→125 份，汇总 3551→3568 行。结论：用户态成熟墙在保留/reset/内存图；journald persistent 双上限转发关脱敏；动态 ramoops 合入查不到；禁写 HyperOS 先取证。本地对照：pstore 双 guard 定版入 UKI v4、ramoops 同址样本已登记、探针证据归档演练完成。依据 [ELAINA_LOG_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LOG_USERSPACE_DEEP_2026-12-25.md)（35 行，`a8e9c387…3eec`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3568 行，`e6c4eb8e…8ce4`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜安全用户态深查批量记账（append-only）

- **安全用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 125→126 份，汇总 3568→3584 行。结论：AppArmor/Landlock 优先 SELinux 远期；NixOS MAC 非开箱；沙箱默认关覆盖低；补不了启动/LUKS/root。本地对照：LSM bpf-only 定版、SiPolicy 探针期 A、签名 (a) 保留表，MAC 留 L1/L2 后评审不改 UKI v4 绑定。依据 [ELAINA_SECURITY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SECURITY_USERSPACE_DEEP_2026-12-25.md)（37 行，`c24966ff…db47`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3584 行，`6e7e6e6b…72f6`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜应用生态用户态深查批量记账（append-only）

- **应用生态用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 126→127 份，汇总 3584→3601 行。结论：应用非主阻塞离线优先；nixpkgs/Flatpak/Waydroid 分工；aarch64 非障碍；中文高风险、Waydroid 内核条件查不到；推送非 Android 等价。本地对照：用户态非瓶颈与分级一致、中文输入风险已登记、Waydroid 未立项。依据 [ELAINA_APPS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_APPS_USERSPACE_DEEP_2026-12-25.md)（32 行，`bbf23662…bfbe`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3601 行，`5a95f702…09a2`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜通知用户态深查批量记账（append-only）

- **通知用户态深查（转达，本地未独立复核原文）**：伊蕾娜结论 127→128 份，汇总 3601→3618 行。结论：成熟拼图门槛在硬件通路与 suspend；suspend 推送不可达；勿扰三套默认放行须逐层收紧；PMIC/马达/AOD 查不到。本地对照：suspend 默认禁用、震动 AW8697/SIH6887 双供装配未判别、flash 电流 dtbo 已登记丢 overlay 禁止点亮。依据 [ELAINA_NOTIFICATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NOTIFICATION_USERSPACE_DEEP_2026-12-25.md)（36 行，`3c6eddde…88a5`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3618 行，`cbce4bb8…8f5f16`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜远程访问+无障碍用户态深查批量记账（append-only）

- **远程访问用户态深查（转达，本地未独立复核原文）**：结论 128→129 份。顺序 console→USB→受限 LAN→WG/Tailscale 二选一不开放公网；CGNAT 入站不可达；无 TPM/SB 时 LUKS 为根、私钥不进 store/ESP。本地对照：SSH 只走 tailnet 只认密钥、suspend 禁用、LUKS 未立项。依据 [ELAINA_REMOTE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_REMOTE_USERSPACE_DEEP_2026-12-25.md)（27 行，`283cb8d1…bbe7`），未碰设备。
- **无障碍用户态深查（转达，本地未独立复核原文）**：结论 129→130 份，汇总 3652 行。AT-SPI2/Orca 成熟缺 TalkBack 式手势层；中文语音 sherpa-onnx+Fcitx5。本地对照：phoc/Phosh 登记、触控 L0 OUT/L1 预备、无障碍未立项。依据 [ELAINA_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md)（26 行，`fb401e42…573a`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3652 行，`d7eec787…6b14`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜剪贴板共享用户态深查记账（append-only）

- **剪贴板共享用户态深查（转达，本地未独立复核原文）**：结论 130→131 份，汇总 3670 行。与 SM8735 解耦；历史需 data-control；无 Share portal/Sheet；局域网 SFTP/SSHFS；HyperOS FBE 不可直挂。本地对照：FBE 不复用定版、独立交换区未立项、分区仅设计。依据 [ELAINA_CLIPBOARD_SHARE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CLIPBOARD_SHARE_USERSPACE_DEEP_2026-12-25.md)（29 行，`ecd2f79d…8b03`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3670 行，`e3425999…e61d`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜国际化用户态深查记账（append-only）

- **国际化用户态深查（转达，本地未独立复核原文）**：结论 131→132 份，汇总 3687 行。Noto CJK SC+emoji 基线、MiSans 不进镜像；Fcitx5/IBus 成熟、竖屏 OSK 中文短板；locale zh_CN+英文回退；initramfs/TTY 中文不可行。本地对照：中文输入高风险登记、RTC 约定未知。依据 [ELAINA_I18N_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_I18N_USERSPACE_DEEP_2026-12-25.md)（33 行，`3a9b5a09…1dd`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3687 行，`3df24677…ca5`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜容器用户态深查记账（append-only）

- **容器用户态深查（转达，本地未独立复核原文）**：结论 132→133 份，汇总 3706 行。Podman/nspawn/Waydroid 分工；瓶颈内核 USER_NS/cgroups/binder；隔离补不了 ESP/无 SB；Waydroid 硬依赖 Wayland 后段。本地对照：6.6.77 GKI、USER_NS/PID_NS 黑名单不补、binder 仅 defconfig 依据、Waydroid 未立项。依据 [ELAINA_CONTAINER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CONTAINER_USERSPACE_DEEP_2026-12-25.md)（32 行，`c86844f0…0b6d`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3706 行，`ae7cd202…099e`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 伊蕾娜游戏用户态深查记账（append-only）

- **游戏用户态深查（转达，本地未独立复核原文）**：结论 133→134 份，汇总 3724 行。四道门 MSM/A825 固件/Turnip/Steam 4K 页；Proton 需 FEX；模拟器三档；反作弊逐游戏 opt-in 内核级无解。本地对照：Mesa M0 未定、GPU L0 OUT。依据 [ELAINA_GAMING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GAMING_USERSPACE_DEEP_2026-12-25.md)（32 行，`ee8bb38b…4415`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（3724 行，`e88400d4…bbf6`），未碰设备。
- **三门不变**：①KMI CRC 闭合+签名 (a) 定版，残余运行时验证；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷，未碰设备。

- 2026-12-25 晚间伊蕾娜办公用户态深查落盘（转达未本地复核原文，结论 134→135 份、汇总 3742 行）：LibreOffice/ONLYOFFICE aarch64 可用，摩擦竖屏/中文 OSK/CJK/WiFi/相机，打印 driverless IPP/eSCL，默认 LibreOffice+Noto+Fcitx5 候选；本地中文高风险、WiFi R-070、办公未立项，三门/NO-GO 不变。依据 [ELAINA_OFFICE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_OFFICE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜开发用户态深查落盘（转达未本地复核原文，结论 135→136 份、汇总 3759 行）：aarch64 非障碍，Remote-SSH/终端+外接键盘，缓存为主远程 builder 为辅，OSK terminal layout 关键；本地 builder 首验待拍板未注册、开发未立项，三门/NO-GO 不变。依据 [ELAINA_DEV_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DEV_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜媒体用户态深查落盘（转达未本地复核原文，结论 136→137 份、汇总 3777 行）：软件栈齐墙在 A825 MSM 与视频 IP，Firefox 成本最低，V4L2 stateful/VA 靠桥/FFmpeg 无 AV1 硬解，Widevine L3 封顶；本地 Mesa M0 未定、iris 未立项、Widevine L1 不支持，三门/NO-GO 不变。依据 [ELAINA_MEDIA_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MEDIA_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜导航用户态深查落盘（转达未本地复核原文，结论 137→138 份、汇总 3794 行）：GeoClue 假 NMEA 先行解耦 modem，Pure Maps+OSM Scout 离线栈，短板中国数据路况与中文 TTS，BeaconDB 实验 MLS 停服；本地 GNSS 六门未满足不提前立项，三门/NO-GO 不变。依据 [ELAINA_NAVIGATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NAVIGATION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜通信用户态深查落盘（转达未本地复核原文，结论 138→139 份、汇总 3812 行）：墙在推送保活/中文输入/通话路由，IM 开放协议基线、Telegram/微信/QQ 备选，邮件 Geary+Thunderbird，VoIP 先行 VoLTE 后置；本地语音/IMS 排除、基带六门未满足，三门/NO-GO 不变。依据 [ELAINA_COMMS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_COMMS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜健康与穿戴用户态深查落盘（转达未本地复核原文，结论 139→140 份、汇总 3829 行）：数据层可先行、BLE 采集依赖控制器与 suspend，Gadgetbridge Android-only、Amazfish 窄路，SSC 无步数；本地传感器 L2 可预备、proxy 四类、H-PD-2 BLOCKED，三门/NO-GO 不变。依据 [ELAINA_HEALTH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HEALTH_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜支付与金融用户态深查落盘（转达未本地复核原文，结论 140→141 份、汇总 3845 行）：瓶颈在授权与信任链，Waydroid 未认证银行应用不可用，NFC 上限只读卡，金融留 HyperOS；本地 NFC 后置、指纹排除不立项，三门/NO-GO 不变。依据 [ELAINA_PAYMENT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PAYMENT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜阅读与教育用户态深查落盘（转达未本地复核原文，结论 141→142 份、汇总 3861 行）：应用不缺缺移动形态，Foliate/KOReader/Anki 基线候选，DRM 无原生路径留 HyperOS；本地触控 L0 OUT/L1 预备、中文输入高风险，三门/NO-GO 不变。依据 [ELAINA_READING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_READING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜创作用户态深查落盘（转达未本地复核原文，结论 142→143 份、汇总 3878 行）：图像绘画先行、视频/DAW 等链排后，Blender 无 Adreno Cycles，REAPER 有 aarch64 版，压感不押注；本地 GPU 渲染 L0 OUT、Mesa M0 未定、音频 H-PD-2 BLOCKED，三门/NO-GO 不变。依据 [ELAINA_CREATIVE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CREATIVE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜生活服务与出行用户态深查落盘（转达未本地复核原文，结论 143→144 份、汇总 3894 行）：查询可达闭环靠容器，微信 Linux ARM 扫码受限、支付宝无原生，交易闭环留 HyperOS；本地 Waydroid 未立项未认证、NFC 只读卡，三门/NO-GO 不变。依据 [ELAINA_LIFESTYLE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LIFESTYLE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间技术交接文档落盘：[HANDOVER_ONYX_LINUX_2026-12-25.md](docs/HANDOVER_ONYX_LINUX_2026-12-25.md)（553 行，`a678ed3b…6c9a`），按六部分整理既有资料（背景/硬件需求/资料获取计划/工作状态/技术研究/交接输出），未知标 UNKNOWN、区分样本级/转达未复核/真机实测/静态，不含探针执行步骤；三门/NO-GO/UNVERIFIED 不变，未碰设备。

- 2026-12-25 晚间伊蕾娜 AI 助手用户态深查落盘（转达未本地复核原文，结论 144→145 份、汇总 3911 行）：llama.cpp Qwen3-4B、sherpa-onnx、Piper 本地栈可拼，NPU 路径查不到、息屏常听无路径；本地 NPU 未立项、音频 H-PD-2 BLOCKED、suspend 默认禁用，三门/NO-GO 不变。依据 [ELAINA_AIASSISTANT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_AIASSISTANT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜日历任务与联系人用户态深查落盘（转达未本地复核原文，结论 145→146 份、汇总 3927 行）：Nextcloud 为同步中枢，闹钟坎在 RTC/suspend，拼音/农历/关机闹钟不承诺；本地 RTC 可读性未知、alarm 未验，三门/NO-GO 不变。依据 [ELAINA_PIM_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PIM_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜摄影与相册用户态深查落盘（转达未本地复核原文，结论 146→147 份、汇总 3943 行）：相册+云中枢先行、拍照等 CAMSS，libcamera Soft ISP 为现实路径，Immich/Ente/Syncthing 三候选；本地相机后置、RAW 后置可用相机排除，三门/NO-GO 不变。依据 [ELAINA_PHOTO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PHOTO_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜笔记与文档用户态深查落盘（转达未本地复核原文，结论 147→148 份、汇总 3959 行）：Markdown 文件夹迁移、云端真相源，Papers/Okular 候选，Joplin 不支持坚果云、小米云无 API；本地 FBE 不可直挂、userdata 核心集未采，三门/NO-GO 不变。依据 [ELAINA_NOTES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NOTES_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜文件管理用户态深查落盘（转达未本地复核原文，结论 148→149 份、汇总 3977 行）：Nautilus/Portfolio 或 Dolphin/Index 随 shell 定版，userdata 不直挂，NCM+SSH 先行、LocalSend/Syncthing 次之、MTP 后置；本地 FBE 不可直挂、独立交换区未立项、userdata 核心集未采，三门/NO-GO 不变。依据 [ELAINA_FILES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FILES_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜视频播放用户态深查落盘（转达未本地复核原文，结论 149→150 份、汇总 3993 行）：Clapper/Showtime+GStreamer V4L2 硬解，Widevine L3 上限，坎在 iris/A825 驱动层；本地 iris 未立项、Mesa M0 未定、音频 L2 OUT，三门/NO-GO 不变。依据 [ELAINA_VIDEO_PLAYBACK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_PLAYBACK_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜浏览器用户态深查落盘（转达未本地复核原文，结论 150→151 份、汇总 4008 行）：Firefox 扩展隐私主力+Chromium PWA 硬解对照双策略；本地 Mesa M0 未定、iris 未立项、中文输入高风险，三门/NO-GO 不变。依据 [ELAINA_BROWSER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BROWSER_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜音乐与音频用户态深查落盘（转达未本地复核原文，结论 151→152 份、汇总 4024 行）：用户态齐备、播客 gpodder 可先行，门槛声卡/蓝牙/suspend 息屏续播，通话录音不承诺；本地音频 L2 OUT、H-PD-2 BLOCKED，三门/NO-GO 不变。依据 [ELAINA_MUSIC_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MUSIC_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜主屏启动器用户态深查落盘（转达未本地复核原文，结论 152→153 份、汇总 4040 行）：Phosh 概览求稳、Plasma Folio 求习惯，缺边缘返回，坎在显示/触摸链；本地触控 L0 OUT/L1 预备、shell 未定版，三门/NO-GO 不变。依据 [ELAINA_LAUNCHER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LAUNCHER_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜系统设置与个性化用户态深查落盘（转达未本地复核原文，结论 153→154 份、汇总 4056 行）：选壳即选设置栈、锁屏 PIN+PAM+faillock、AOD/指纹不承诺；本地 shell 未定版、指纹排除、suspend 默认禁用，三门/NO-GO 不变。依据 [ELAINA_SETTINGS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SETTINGS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜应用商店与软件更新用户态深查落盘（转达未本地复核原文，结论 154→155 份、汇总 4071 行）：Nix 管系统、商店只管 Flatpak，OTA 独占固件、fwupd 只读盘点；本地 builder 未定、R-070 未满足，三门/NO-GO 不变。依据 [ELAINA_APPSTORE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_APPSTORE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜输入法与键盘用户态深查落盘（转达未本地复核原文，结论 155→156 份、汇总 4087 行）：选 shell 即选框架、无成熟中文+OSK，Rime 同步现成、语音可落地、手写不现成；本地 shell 未定版、触控 L0 OUT/L1 预备、音频 L2 OUT，三门/NO-GO 不变。依据 [ELAINA_IME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_IME_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜密码与密钥管理用户态深查落盘（转达未本地复核原文，结论 156→157 份、汇总 4103 行）：无 autofill/passkey、TEE 密钥不可导出，KeePassXC 或 Bitwarden 扩展基线，长期密钥不提前上机；本地指纹排除、PIN+PAM+faillock，三门/NO-GO 不变。依据 [ELAINA_PASSWORD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PASSWORD_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜电话与短信用户态深查落盘（转达未本地复核原文，结论 157→158 份、汇总 4119 行）：UI 收敛 ModemManager，门槛 MPSS/AudioReach 语音与来电唤醒，双卡/紧急呼叫不承诺；本地基带只读枚举前置、语音/IMS 排除、音频 L2 OUT，三门/NO-GO 不变。依据 [ELAINA_TELEPHONY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TELEPHONY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜智能家居与物联网用户态深查落盘（转达未本地复核原文，结论 158→159 份、汇总 4135 行）：HA 客户端+Matter controller 服务器外置、Thread 按 dongle 规划、蓝牙等 bring-up；本地蓝牙 L2 预备 load_uA TODO、WiFi L1 预备，三门/NO-GO 不变。依据 [ELAINA_SMARTHOME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SMARTHOME_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜天气、时钟与小组件用户态深查落盘（转达未本地复核原文，结论 159→160 份、汇总 4151 行）：手动城市天气/世界时钟现成、闹钟卡 RTC/suspend、AOD 未成熟关键闹钟归 HyperOS；本地 suspend 默认禁用、定位未立项，三门/NO-GO 不变。依据 [ELAINA_WEATHER_CLOCK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WEATHER_CLOCK_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜终端与 Shell 用户态深查落盘（转达未本地复核原文，结论 160→161 份、汇总 4167 行）：最易迁移层 Phosh+Stevia 证据闭合、ProxyJump+mosh+tmux 基线；本地 shell 未定版、L0 SSH 设计已定，三门/NO-GO 不变。依据 [ELAINA_TERMINAL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TERMINAL_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜扫码与二维码用户态深查落盘（转达未本地复核原文，结论 161→162 份、汇总 4185 行）：不阻塞 UEFI、生成与图片解码先行，相机扫码卡相机栈、NFC 卡控制器，ZXing-C++ 覆盖 DataMatrix/PDF417，支付归 HyperOS；本地可用相机排除、ST21NFC 不匹配，三门/NO-GO 不变。依据 [ELAINA_QR_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_QR_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜运动与健身记录用户态深查落盘（转达未本地复核原文，结论 162→163 份、汇总 4202 行）：不阻塞 UEFI、自动步数断 SSC，GPS 瓶颈 modem 功耗保活，BLE 心率可拼、无 Health Connect 等价；本地传感器 L2 预备等 H-PD-2、suspend 默认禁用，三门/NO-GO 不变。依据 [ELAINA_FITNESS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FITNESS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜计算器与小工具用户态深查落盘（转达未本地复核原文，结论 163→164 份、汇总 4219 行）：不阻塞 UEFI 分层，录音卡麦克风、手电筒卡 flash、指南针卡 SSC，转写与通话录音归 HyperOS；本地音频 L2 OUT、H-PD-2 BLOCKED，三门/NO-GO 不变。依据 [ELAINA_UTILITIES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_UTILITIES_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜桌面模式与外接显示用户态深查落盘（转达未本地复核原文，结论 164→165 份、汇总 4236 行）：不阻塞 UEFI，瓶颈视频通路 USB2.0/无 DP、原生外屏不成立，仅内屏横屏+蓝牙键鼠+无线镜像绕行；本地显示触控 L1 预备、外接显示未立项，三门/NO-GO 不变。依据 [ELAINA_DESKTOP_MODE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DESKTOP_MODE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜语音备忘录音用户态深查落盘（转达未本地复核原文，结论 165→166 份、汇总 4252 行）：不阻塞 UEFI，录音卡采集链、中文转写可拼，蜂窝通话录音结构缺口、VoIP 先行、HyperOS 承担；本地音频 L2 OUT、H-PD-2 BLOCKED，三门/NO-GO 不变。依据 [ELAINA_VOICE_MEMO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VOICE_MEMO_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜壁纸与锁屏个性化用户态深查落盘（转达未本地复核原文，结论 166→167 份、汇总 4268 行）：不阻塞 UEFI，静态/幻灯片/每日壁纸现成、动态卡硬解，AOD 结构性缺失、HyperOS 承担；本地显示触控 L1 预备、suspend 默认禁用，三门/NO-GO 不变。依据 [ELAINA_WALLPAPER_LOCKSCREEN_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WALLPAPER_LOCKSCREEN_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜游戏模式与性能调度用户态深查落盘（转达未本地复核原文，结论 167→168 份、汇总 4284 行）：不阻塞 UEFI，无一体化靠拼装、卡 OPP/EM/thermal 数据，HyperOS 重度游戏闭环；本地 GPU L0 OUT、电源遥测待标定，三门/NO-GO 不变。依据 [ELAINA_GAMING_MODE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GAMING_MODE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜多用户与访客模式用户态深查落盘（转达未本地复核原文，结论 168→169 份、汇总 4300 行）：不阻塞 UEFI、仅登出换用户，访客/儿童拼装弱于 HyperOS、双系统扩绕过面；本地 NixOS minimal 单用户口径、分区仅设计，三门/NO-GO 不变。依据 [ELAINA_MULTIUSER_GUEST_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MULTIUSER_GUEST_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜截图与录屏用户态深查落盘（转达未本地复核原文，结论 169→170 份、汇总 4317 行）：不阻塞 UEFI，用户态成熟、门槛 GPU/编码器/音频/P2P，无长截图、软编兜底、硬编卡 iris、权限弱于 Android；本地 GPU L0 OUT、Mesa 825 缺失，三门/NO-GO 不变。依据 [ELAINA_SCREENSHOT_RECORD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SCREENSHOT_RECORD_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜分屏与多窗口用户态深查落盘（转达未本地复核原文，结论 170→171 份、汇总 4334 行）：不阻塞 UEFI，合成器策略、无一键分屏，KWin 最接近、HyperOS 成熟分屏梯度推进；本地显示触控 L1 预备、GPU L0 OUT，三门/NO-GO 不变。依据 [ELAINA_SPLITSCREEN_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SPLITSCREEN_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜查找设备与防丢失用户态深查落盘（转达未本地复核原文，结论 171→172 份、汇总 4350 行）：不阻塞 UEFI，拼图缺 daemon 通路，无激活锁、无系统级唤醒、HyperOS 查找激活锁；本地基带只读枚举前置、suspend 默认禁用，三门/NO-GO 不变。依据 [ELAINA_FINDMY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FINDMY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜快捷方式与自动化用户态深查落盘（转达未本地复核原文，结论 172→173 份、汇总 4367 行）：无统一 Shortcuts 引擎靠拼装，Phosh 锁屏最强、Folio 最接近 Android，HyperOS 成熟模式、NixOS 梯度自建；本地 HA 客户端口径、suspend 默认禁用，三门/NO-GO 不变。依据 [ELAINA_SHORTCUTS_AUTOMATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SHORTCUTS_AUTOMATION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜应用双开与工作资料用户态深查落盘（转达未本地复核原文，结论 173→174 份、汇总 4383 行）：无一键双开，浏览器可真双开、GTK 单实例无解，隔离拼装、HyperOS 双账号；本地 NixOS minimal 单用户口径，三门/NO-GO 不变。依据 [ELAINA_DUAL_APPS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DUAL_APPS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜显示色彩与护眼用户态深查落盘（转达未本地复核原文，结论 174→175 份、汇总 4400 行）：协议成熟、门槛 DPU LUT/面板表征/DDIC 调光未确认，phoc gamma+sRGB、KWin/Mutter P3/HDR，HyperOS 色彩护眼；本地面板已闭合、DDIC 未知，三门/NO-GO 不变。依据 [ELAINA_DISPLAY_COLOR_EYECARE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DISPLAY_COLOR_EYECARE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜手势与按键用户态深查落盘（转达未本地复核原文，结论 175→176 份、汇总 4416 行）：基础手势有、边缘返回等无原生，libinput 不解释手势、拼装无跟手，HyperOS 全套手势；本地按键 L0 IN、suspend 默认禁用，三门/NO-GO 不变。依据 [ELAINA_GESTURES_BUTTONS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GESTURES_BUTTONS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜字体与排版用户态深查落盘（转达未本地复核原文，结论 176→177 份、汇总 4432 行）：Noto 可再分发、MiSans 不可打包，scale 3 逻辑宽约 427、分数缩放重采样；本地面板宽 1280 算术一致、思源/Noto CJK 候选，三门/NO-GO 不变。依据 [ELAINA_FONTS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FONTS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜铃声与震动反馈用户态深查落盘（转达未本地复核原文，结论 177→178 份、汇总 4448 行）：feedbackd 骨架成熟、门槛音频/震动/suspend 未确认，勿扰缺策略层；本地音频 L2 OUT、H-PD-2 BLOCKED，三门/NO-GO 不变。依据 [ELAINA_RINGTONE_VIBRATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_RINGTONE_VIBRATION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜全局搜索用户态深查落盘（转达未本地复核原文，结论 178→179 份、汇总 4464 行）：Folio 下滑最接近 HyperOS、GNOME provider 最完整，拼音首字母需自补、中文全文 Recoll 最强；本地 shell 未定版，三门/NO-GO 不变。依据 [ELAINA_GLOBAL_SEARCH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GLOBAL_SEARCH_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜主题与图标用户态深查落盘（转达未本地复核原文，结论 179→180 份、汇总 4480 行）：手动深色/默认图标/取色现成，定时/per-app/统一形状/完整 Material You 结构缺口；本地 shell 未定版，三门/NO-GO 不变。依据 [ELAINA_THEME_ICONS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_THEME_ICONS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜状态栏与通知中心用户态深查落盘（转达未本地复核原文，结论 180→181 份、汇总 4496 行）：Phosh 贴挖孔插件化、Plasma 通知最全，无 Channels/snooze、分组历史 shell 私有，HyperOS 日常基线；本地 shell 未定版，三门/NO-GO 不变。依据 [ELAINA_STATUSBAR_NOTIFICATIONS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_STATUSBAR_NOTIFICATIONS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜电池与充电管理用户态深查落盘（转达未本地复核原文，结论 181→182 份、汇总 4512 行）：UPower 正门押 ADSP charger_pd/battmgr 在线，阈值接口有、90W 私有旁路不承诺，无 per-app 电量排行、无 Doze 式冻结；本地遥测 guard 待标定、suspend 默认禁用，三门/NO-GO 不变。依据 [ELAINA_BATTERY_CHARGING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BATTERY_CHARGING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜应用权限与隐私指示器用户态深查落盘（转达未本地复核原文，结论 182→183 份、汇总 4528 行）：无统一运行时权限、native 应用不受门控，隐私指示 GNOME 最全，撤销双层无仅本次/闲置自动撤销；本地 LSM bpf-only、shell 未定版，三门/NO-GO 不变。依据 [ELAINA_PERMISSIONS_PRIVACY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PERMISSIONS_PRIVACY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜存储管理与清理用户态深查落盘（转达未本地复核原文，结论 183→184 份、汇总 4544 行）：无 HyperOS 式分类统计/一键清理、拼装口径不可相加，Nix GC 保守删代失回滚，userdata FBE 不能普通挂载清理；本地分区仅设计、super 尾部禁用，三门/NO-GO 不变。依据 [ELAINA_STORAGE_CLEANUP_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_STORAGE_CLEANUP_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜亮度与自动亮度用户态深查落盘（转达未本地复核原文，结论 184→185 份、汇总 4559 行）：手动亮度链现成押面板 backlight 语义/scale 与 DDIC 行为，自动亮度算法前提 ALS lux 经 SensorProxy 可用，HBM 无通用接口；本地面板已闭合、DDIC 未知，三门/NO-GO 不变。依据 [ELAINA_BRIGHTNESS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BRIGHTNESS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜屏幕旋转与方向锁定用户态深查落盘（转达未本地复核原文，结论 185→186 份、汇总 4574 行）：成败在传感器链/mount matrix/panel orientation/touch transform 四对齐、SSC accel 默认禁用，横屏 scale 3 逻辑约 924×427 极矮，HyperOS 横屏全套；本地传感器 L2 预备、显示触控 L1 预备，三门/NO-GO 不变。依据 [ELAINA_ROTATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ROTATION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜飞行模式与网络切换用户态深查落盘（转达未本地复核原文，结论 186→187 份、汇总 4589 行）：无单一飞行模式开关需自有状态机组合 rfkill/NetworkManager/ModemManager/BlueZ，Wi-Fi 优先靠 metric+portal 惩罚、双卡 MSSS 单活切换需 reprobe，热点卡 AP 并发/监管；本地 WiFi L1 预备、基带只读枚举前置，三门/NO-GO 不变。依据 [ELAINA_AIRPLANE_NETWORK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_AIRPLANE_NETWORK_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜音量与音频输出切换用户态深查落盘（转达未本地复核原文，结论 187→188 份、汇总 4604 行）：PipeWire/WirePlumber 两层 sink/route 切换成形卡 SM8735 声卡 topology/UCM profile 与功放保护，分轨音量初步、LHDC 缺席，音频 focus 无强制仲裁；本地音频 L2 OUT、H-PD-2 BLOCKED，三门/NO-GO 不变。依据 [ELAINA_VOLUME_AUDIO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VOLUME_AUDIO_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜锁屏与解锁用户态深查落盘（转达未本地复核原文，结论 188→189 份、汇总 4619 行）：无独立 LSKF、PIN 纯数字密码走 PAM+faillock 短 PIN 不等同 HyperOS，屏下指纹 QSEE TA ABI 缺失长期阻塞，先 PIN+faillock+LUKS 长口令；本地指纹排除不立项、分区仅设计，三门/NO-GO 不变。依据 [ELAINA_LOCKSCREEN_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LOCKSCREEN_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜 VPN 与代理用户态深查落盘（转达未本地复核原文，结论 189→190 份、汇总 4634 行）：NetworkManager 原生 WireGuard 骨架成熟但缺移动语义，分应用无 Android per-UID 等价、NM 无 kill switch 掉线默认直连，DNS/IPv6 泄漏与开机窗口为主要风险先 WireGuard 全隧道；本地 WiFi L1 预备、基带只读枚举前置，三门/NO-GO 不变。依据 [ELAINA_VPN_PROXY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VPN_PROXY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜勿扰与专注模式用户态深查落盘（转达未本地复核原文，结论 190→191 份、汇总 4649 行）：三 shell 手动勿扰现成但无一等日程/统一模式抽象、定时勿扰需自组 timer 协调器，星标联系人/重复来电例外查不到、小区广播强制发声查不到为安全缺口，先手动+定时+闹钟放行；本地 shell 未定版、suspend 默认禁用，三门/NO-GO 不变。依据 [ELAINA_DND_FOCUS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DND_FOCUS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜蓝牙配对与连接管理用户态深查落盘（转达未本地复核原文，结论 191→192 份、汇总 4664 行）：用户态与 SoC 解耦、HCI 起来后 BlueZ+PipeWire 提供配对与 A2DP/AVRCP/HFP/HID，门槛是控制器料号/传输/固件/BD_ADDR，双系统同 BD_ADDR bond 互顶需重配，LE Audio 缺 UI 先经典蓝牙+HID；本地 WCN7750 样本级、btqca load_uA TODO，三门/NO-GO 不变。依据 [ELAINA_BLUETOOTH_PAIRING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BLUETOOTH_PAIRING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜 Wi-Fi 连接管理用户态深查落盘（转达未本地复核原文，结论 192→193 份、汇总 4679 行）：NetworkManager profile/portal 与 wpa/iwd 关联成熟，墙是芯片/驱动/固件/board/regdb 且 onyx 均查不到，保存/随机 MAC 与 Android 对等但默认 UI 差、GNOME/Phosh 扫码查不到，autoconnect 不抢占已激活连接、企业网 EAP-SIM/AKA 是差距；本地 WCN7750 样本级、WiFi L1 预备，三门/NO-GO 不变。依据 [ELAINA_WIFI_CONNECTION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WIFI_CONNECTION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜移动数据与 SIM 管理用户态深查落盘（转达未本地复核原文，结论 193→194 份、汇总 4694 行）：用户态与 SoC 解耦、胜负在 modem 固件/QRTR/QMI/IPA/UIM 且 onyx 均查不到，ModemManager 只有 MSSS 单活无 DSDS、切卡要重探测另一张卡离线，home-only 默认 FALSE 即漫游放行模板须显式改 true、流量限额无原生分账需自建 vnStat 账本；本地基带只读枚举前置、移动数据后置，三门/NO-GO 不变。依据 [ELAINA_MOBILE_DATA_SIM_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MOBILE_DATA_SIM_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜热点与共享网络用户态深查落盘（转达未本地复核原文，结论 194→195 份、汇总 4709 行）：零件齐、墙在并发/UDC/modem，NM 无 WPA3 并发需 hostapd 自备，设备管理落差、先 NM+USB；本地 WiFi L1 预备、移动数据后置，三门/NO-GO 不变。依据 [ELAINA_HOTSPOT_SHARING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HOTSPOT_SHARING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜 USB 连接模式用户态深查落盘（转达未本地复核原文，结论 195→196 份、汇总 4724 行）：墙在 DWC3/PHY/充电/固件，不复刻 MTP+ADB 改用 NCM/ACM/SSH 互斥，OTG 受固件门限制、门未过前先充电/MTP/NCM/ACM 基线；本地 L0 USB gadget+SSH、充电遥测待标定，三门/NO-GO 不变。依据 [ELAINA_USB_MODE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_USB_MODE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜账号与同步用户态深查落盘（转达未本地复核原文，结论 196→197 份、汇总 4739 行）：无小米账号等价物、账号同步靠自托管拼装，备份五件套且根密钥离线保存，接力文件有现成零件但小米妙享封闭无等价；本地 ★A/B 集加密上云、口令 VM 单副本待抄存、userdata 核心集残余，三门/NO-GO 不变。依据 [ELAINA_ACCOUNT_SYNC_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ACCOUNT_SYNC_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜位置定位权限用户态深查落盘（转达未本地复核原文，结论 197→198 份、汇总 4754 行）：墙在 modem LOC 暴露、无精确/模糊分档等价，MLS 退役、BeaconDB 实验，GeoClue 收紧单源关网络源；本地基带只读枚举前置、移动数据后置，三门/NO-GO 不变。依据 [ELAINA_LOCATION_PERMISSION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LOCATION_PERMISSION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜设备管理与企业管控用户态深查落盘（转达未本地复核原文，结论 198→199 份、汇总 4769 行）：墙在注册/命令通道/设备证明，attestation 缺口合规只能自报，企业面留 HyperOS、NixOS 作研究机；本地多用户访客拼装弱、权限无统一运行时，三门/NO-GO 不变。依据 [ELAINA_DEVICE_MANAGEMENT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DEVICE_MANAGEMENT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜屏幕使用时间与数字健康用户态深查落盘（转达未本地复核原文，结论 199→200 份、汇总 4782 行）：数字健康零件分三家、ActivityWatch 为拼装零件之一，无单一现成套件等价 HyperOS 闭环；本地运动自动步数断 SSC、suspend 默认禁用、勿扰定时需协调器，三门/NO-GO 不变。依据 [ELAINA_SCREEN_TIME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SCREEN_TIME_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜键鼠与外设用户态深查落盘（转达未本地复核原文，结论 200→201 份、汇总 4795 行）：键鼠接入三路零件现成，墙在设备枚举与 host 角色成立与否；本地桌面 USB2.0/无 DP、USB 墙 DWC3/PHY/role、蓝牙先经典+HID，三门/NO-GO 不变。依据 [ELAINA_KEYBOARD_MOUSE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_KEYBOARD_MOUSE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜家长控制用户态深查落盘（转达未本地复核原文，结论 201→202 份、汇总 4808 行）：家长控制本地零件齐、远程管控需自建，双系统切换可绕过单侧限制；本地多用户访客拼装弱、设备管理 attestation 自报、权限无统一运行时，三门/NO-GO 不变。依据 [ELAINA_PARENTAL_CONTROL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PARENTAL_CONTROL_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜系统监控诊断用户态深查落盘（转达未本地复核原文，结论 202→203 份、汇总 4821 行）：墙在传感器注册、GPU 指标分叉与日志限容，journal/coredump 限容且硬崩丢日志，基线先 htop 枚举限容；本地传感器等 H-PD-2、GPU Mesa 缺表、pstore 双 guard，三门/NO-GO 不变。依据 [ELAINA_SYSTEM_MONITORING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SYSTEM_MONITORING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜文件压缩归档校验用户态深查落盘（转达未本地复核原文，结论 203→204 份、汇总 4834 行）：CLI 齐、7z 加密分卷可用，墙在中文文件名编码，RAR 只解、ZipCrypto 不保密，基线 CLI 为主单 GUI 辅助；本地文件管理浏览整理、★加密上云 gpg AES256、终端最易迁移，三门/NO-GO 不变。依据 [ELAINA_ARCHIVE_COMPRESSION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ARCHIVE_COMPRESSION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜远程桌面远程协助用户态深查落盘（转达未本地复核原文，结论 204→205 份、汇总 4847 行）：被控随 shell、GRD 唯一覆盖登录屏，主控 Remmina、投屏 AirPlay 可拼，portal 授权分离、uinput 门控；本地 shell 未定版、桌面模式 USB2.0/无 DP、权限无统一运行时，三门/NO-GO 不变。依据 [ELAINA_REMOTE_DESKTOP_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_REMOTE_DESKTOP_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜打印扫描用户态深查落盘（转达未本地复核原文，结论 205→206 份、汇总 4860 行）：网络 driverless 打印、eSCL 扫描现成，墙在多播发现与 USB host 枚举；本地 WiFi L1 WCN7750、USB 墙 DWC3/PHY/role、suspend 默认禁用，三门/NO-GO 不变。依据 [ELAINA_PRINT_SCAN_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PRINT_SCAN_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜任务管理习惯用户态深查落盘（转达未本地复核原文，结论 206→207 份、汇总 4873 行）：CalDAV VTODO 同步现成，习惯打卡格式锁定，墙在提醒唤醒；本地账号自托管拼装、suspend 默认禁用、闹钟卡 RTC，三门/NO-GO 不变。依据 [ELAINA_TASK_HABIT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TASK_HABIT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜会议视频通话用户态深查落盘（转达未本地复核原文，结论 207→208 份、汇总 4886 行）：浏览器 WebRTC 主线、原生无 aarch64，硬编 Iris 实验软编先行、摄像头最大不确定，RNNoise 常开；本地相机可用排除、音频 H-PD-2 BLOCKED、浏览器双策略，三门/NO-GO 不变。依据 [ELAINA_MEETING_VIDEO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MEETING_VIDEO_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜思维导图白板用户态深查落盘（转达未本地复核原文，结论 208→209 份、汇总 4899 行）：墙在竖屏打包协作、无主动笔，Minder 互通、Excalidraw 竖屏，tldraw 非开源排除；本地显示触控 L1、NT38771 THP、账号自托管拼装，三门/NO-GO 不变。依据 [ELAINA_MINDMAP_WHITEBOARD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MINDMAP_WHITEBOARD_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜个人记账发票管理用户态深查落盘（转达未本地复核原文，结论 209→210 份、汇总 4912 行）：墙在竖屏多币种发票解析，Actual 单币种、Firefly 多币种，发票结构化优先 OCR 兜底；本地账号自托管拼装、支付闭环留 HyperOS、扫码图片解码先行，三门/NO-GO 不变。依据 [ELAINA_ACCOUNTING_INVOICE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ACCOUNTING_INVOICE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜翻译词典用户态深查落盘（转达未本地复核原文，结论 210→211 份、汇总 4925 行）：离线可拼、墙在拍照划词，Argos 中英首选，GoldenDict 格式全移动缺；本地相机可用排除、中文 OSK 无成熟组合、扫码图片解码先行，三门/NO-GO 不变。依据 [ELAINA_TRANSLATION_DICTIONARY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TRANSLATION_DICTIONARY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜日记手账用户态深查落盘（转达未本地复核原文，结论 211→212 份、汇总 4938 行）：墙在竖屏打包 ML E2EE，Simple Diary Markdown 首选，照片手账 Immich 与 Ente 二选一；本地显示触控 L1、中文 OSK 无成熟组合、账号自托管拼装，三门/NO-GO 不变。依据 [ELAINA_DIARY_JOURNAL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DIARY_JOURNAL_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜播客制作音频编辑用户态深查落盘（转达未本地复核原文，结论 212→213 份、汇总 4951 行）：墙在麦克风 Codec USB 竖屏，USB 麦 PipeWire Audacity ffmpeg 链，蓝牙麦不作主麦；本地音频 L2 OUT、H-PD-2 BLOCKED、语音备忘卡采集链，三门/NO-GO 不变。依据 [ELAINA_PODCAST_AUDIO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PODCAST_AUDIO_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜电子证件票夹用户态深查落盘（转达未本地复核原文，结论 213→214 份、汇总 4964 行）：条码票券可拼墙验签锁屏，电子证件不可迁移，NFC 读卡可行模拟受限；本地扫码图片解码先行、锁屏无 LSKF、NFC ST21NFC 不匹配后置，三门/NO-GO 不变。依据 [ELAINA_DIGITAL_ID_WALLET_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DIGITAL_ID_WALLET_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜宠物植物养护用户态深查落盘（转达未本地复核原文，结论 214→215 份、汇总 4977 行）：墙在提醒唤醒竖屏许可，宠物 EinVault Grocy Immich，植物 HortusFox、识别 Pl@ntNet；本地 suspend 默认禁用、闹钟卡 RTC、账号自托管拼装，三门/NO-GO 不变。依据 [ELAINA_PET_PLANT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PET_PLANT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜菜谱烹饪用户态深查落盘（转达未本地复核原文，结论 215→216 份、汇总 4990 行）：Mealie Grocy PWA 首选、Mealie 简体中文查不到中文导入须解析加人工校对、KClock 多计时常亮；本地账号自托管拼装、中文 OSK 无成熟组合、suspend 默认禁用，三门/NO-GO 不变。依据 [ELAINA_RECIPE_COOKING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_RECIPE_COOKING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜家庭共享亲情关怀用户态深查落盘（转达未本地复核原文，结论 216→217 份、汇总 5003 行）：家庭三选 Nextcloud 省事 Ente E2EE Immich 体验，位置须自写守护、远程协助 Phosh 被控受阻，长辈模式不可一键等价；本地账号自托管拼装、定位权限与 suspend 默认禁用、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_FAMILY_SHARING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FAMILY_SHARING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜车辆出行记录用户态深查落盘（转达未本地复核原文，结论 217→218 份、汇总 5016 行）：账本解耦墙 GNSS 功耗，LubeLogger May 竖屏 PWA，轨迹三选采集端自写；本地定位权限、suspend 默认禁用、账号自托管拼装，三门/NO-GO 不变。依据 [ELAINA_VEHICLE_TRAVEL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VEHICLE_TRAVEL_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜儿童育儿用户态深查落盘（转达未本地复核原文，结论 218→219 份、汇总 5029 行）：墙在提醒唤醒、儿童模式双系统可绕过，Baby Buddy CalDAV Ente/Immich，疫苗三元组、曲线双标准；本地 suspend 默认禁用、账号自托管拼装、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_CHILD_PARENTING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CHILD_PARENTING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜健身运动训练用户态深查落盘（转达未本地复核原文，结论 219→220 份、汇总 5042 行）：墙在蓝牙/SSC/GNSS 采集未证，Liftosaur 离线 PWA、wger 常开服务器，FIT 母本归档、BLE RR 是 HRV 前提；本地传感器 L2 可预备、蓝牙先经典+HID、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_FITNESS_TRAINING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FITNESS_TRAINING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜医疗健康记录用户态深查落盘（转达未本地复核原文，结论 220→221 份、汇总 5055 行）：墙在提醒唤醒、BLE 私有协议，Paperless-ngx 档案、ntfy 三态推送，血压血糖手动 CSV、BLE 逐台核；本地 suspend 默认禁用、账号自托管拼装、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_MEDICAL_HEALTH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MEDICAL_HEALTH_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜睡眠作息用户态深查落盘（转达未本地复核原文，结论 221→222 份、汇总 5068 行）：墙在闹钟唤醒链、整夜功耗，作息长表 Syncthing、Gadgetbridge 入库，打鼾非诊断；本地 suspend 默认禁用、传感器 L2 可预备、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_SLEEP_SCHEDULE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SLEEP_SCHEDULE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜饮食营养记录用户态深查落盘（转达未本地复核原文，结论 222→223 份、汇总 5081 行）：墙在中文食物数据、竖屏缺位、BLE 秤协议，wger/NutriTrace 竖屏 PWA、USDA CC0+OFF 补充，体重平滑原始不覆盖；本地账号自托管拼装、suspend 默认禁用、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_NUTRITION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NUTRITION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜经期生殖健康记录用户态深查落盘（转达未本地复核原文，结论 223→224 份、汇总 5094 行）：墙在原生应用缺位中文算法深度，drip 英文深中文基础，排卵预测不高于 21% 不作避孕、孕期开源缺位；本地 suspend 默认禁用、账号自托管拼装、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_PERIOD_REPRODUCTIVE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PERIOD_REPRODUCTIVE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜情绪心理健康用户态深查落盘（转达未本地复核原文，结论 224→225 份、汇总 5107 行）：拼装 moodiary 等无单一应用满足原生中文 E2EE，PHQ-9/GAD-7 筛查非诊断，危机入口常驻；本地账号自托管拼装、中文 OSK 无成熟组合、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_MOOD_MENTAL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MOOD_MENTAL_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜习惯打卡戒断用户态深查落盘（转达未本地复核原文，结论 225→226 份、汇总 5120 行）：mhabit 双系统同装唯一不用自写客户端，戒断事件日志不作诊断戒酒就医提示，原生应用 nixpkgs 查不到；本地 suspend 默认禁用、账号自托管拼装、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_HABIT_QUIT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HABIT_QUIT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜老年与无障碍关怀用户态深查落盘（转达未本地复核原文，结论 226→227 份、汇总 5133 行）：无一键简易模式读屏触摸缺位，跌倒疑似告警，Phosh 紧急拨号实验 SOS 留 HyperOS；本地显示触控 L1 预备、suspend 默认禁用、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_ELDERLY_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ELDERLY_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜求职与简历用户态深查落盘（转达未本地复核原文，结论 227→228 份、汇总 5146 行）：Reactive Resume Typst 双轨，投递手动自动违规，国内平台 ATS 口径未知；本地账号自托管、中文 OSK 无成熟组合、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_JOB_RESUME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_JOB_RESUME_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜工作协作与项目管理用户态深查落盘（转达未本地复核原文，结论 228→229 份、汇总 5159 行）：Nextcloud/Vikunja 任务真源，Vikunja CalDAV alpha，闭源生态不可迁移；本地账号自托管、CalDAV VTODO、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_WORK_COLLABORATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WORK_COLLABORATION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜租房与搬家用户态深查落盘（转达未本地复核原文，结论 229→230 份、汇总 5172 行）：找房手动不爬取，Paperless/Actual/Homebox 记录层，租赁条例 2025-09-15 口径已核（转达）；本地账号自托管、suspend 默认禁用、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_RENTAL_MOVING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_RENTAL_MOVING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜二手闲置与回收用户态深查落盘（转达未本地复核原文，结论 230→231 份、汇总 5185 行）：成交闭源 Linux 准备层，闲鱼网页转转关停 C2C，自擦除 NIST 锚；本地账号自托管、★备份口径、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_SECOND_HAND_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SECOND_HAND_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜婚礼与活动策划用户态深查落盘（转达未本地复核原文，结论 231→232 份、汇总 5198 行）：通用件拼装专用低熟，红包分离加密，触达留 HyperOS；本地账号自托管、敏感件不进研究包、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_WEDDING_EVENT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WEDDING_EVENT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜装修与家居改造用户态深查落盘（转达未本地复核原文，结论 232→233 份、汇总 5211 行）：Vikunja/Actual 拼装，保修 2 年厨卫防渗漏 5 年（转达），签约付款本人确认；本地账号自托管、敏感件不进研究包、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_HOME_RENOVATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HOME_RENOVATION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜园艺与阳台种植用户态深查落盘（转达未本地复核原文，结论 233→234 份、汇总 5224 行）：HortusFox/Pl@ntNet 拼装，传感器每盆校准，自动浇水四安全缺一不无人值守；本地账号自托管、suspend 默认禁用、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_GARDENING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GARDENING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜宠物医疗与保险用户态深查落盘（转达未本地复核原文，结论 234→235 份、汇总 5237 行）：EinVault/Paperless 档案台账，理赔三对应，投保理赔留 HyperOS；本地账号自托管、敏感件不进研究包、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_PET_MEDICAL_INSURANCE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PET_MEDICAL_INSURANCE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜露营与户外活动用户态深查落盘（转达未本地复核原文，结论 235→236 份、汇总 5250 行）：Homebox/GPX/离线图拼装，坐标系不可混用，卫星消息不假设；本地账号自托管、定位/suspend、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_CAMPING_OUTDOOR_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CAMPING_OUTDOOR_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜收藏品与贵重物品管理用户态深查落盘（转达未本地复核原文，结论 236→237 份、汇总 5263 行）：Homebox/Koillection 拼装，特别约定逐件列明，清单加密分离；本地账号自托管、敏感件不进研究包、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_COLLECTIBLES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_COLLECTIBLES_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜家庭应急与防灾用户态深查落盘（转达未本地复核原文，结论 237→238 份、汇总 5276 行）：Grocy/Homebox 应急台账，小区广播待核，地震预警留 HyperOS；本地账号自托管、敏感件不进研究包、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_HOME_EMERGENCY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HOME_EMERGENCY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜钓鱼与水上活动用户态深查落盘（转达未本地复核原文，结论 238→239 份、汇总 5289 行）：台账/GPX 拼装，潮汐常数许可待核，长江禁渔口径与坐标 EXIF 纪律；本地账号自托管、定位/suspend、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_FISHING_WATER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FISHING_WATER_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜观鸟与自然观察用户态深查落盘（转达未本地复核原文，结论 239→240 份、汇总 5302 行）：台账 GPX/BirdNET 批处理，Merlin 中国鸟鸣不能押，敏感位置不公开；本地账号自托管、定位/suspend、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_BIRDWATCHING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BIRDWATCHING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜天文与观星用户态深查落盘（转达未本地复核原文，结论 240→241 份、汇总 5315 行）：Stellarium 离线拼装，传感器指向与相机长曝光 RAW 为硬件墙，现场留 HyperOS；本地账号自托管、相机可用排除、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_ASTRONOMY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ASTRONOMY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜骑行与自行车维护用户态深查落盘（转达未本地复核原文，结论 241→242 份、汇总 5328 行）：FIT 主档+GPX 派生、BRouter 离线算路，实时导航不押 NixOS；本地账号自托管、定位/suspend、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_CYCLING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CYCLING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜登山徒步与越野跑用户态深查落盘（转达未本地复核原文，结论 242→243 份、汇总 5341 行）：FIT 主档+GPX 派生、BRouter 算路，爬升滤波敏感，保护区核心区穿越违法；本地账号自托管、定位/suspend、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_HIKING_TRAIL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HIKING_TRAIL_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜棋牌与桌游用户态深查落盘（转达未本地复核原文，结论 243→244 份、汇总 5354 行）：引擎外挂棋谱归档，象棋 GUI 薄、麻将闭源，商业桌游须授权；本地账号自托管、中文 OSK、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_BOARD_GAMES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BOARD_GAMES_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜滑雪与冬季活动用户态深查落盘（转达未本地复核原文，结论 244→245 份、汇总 5367 行）：轨迹归档离线雪道图装备台账，寒冷电池手套触控，购票救援留 HyperOS；本地账号自托管、定位/suspend、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_SKIING_WINTER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SKIING_WINTER_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜手工与 DIY 制作用户态深查落盘（转达未本地复核原文，结论 245→246 份、汇总 5380 行）：离线库台账日志，图纸授权不可再分发，找图纸买材料留 HyperOS；本地账号自托管、中文 OSK、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_DIY_CRAFT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DIY_CRAFT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜电影剧集与影音收藏用户态深查落盘（转达未本地复核原文，结论 246→247 份、汇总 5393 行）：Jellyfin 台账自托管，Widevine L3 限分辨率，豆瓣无官方导出；本地账号自托管、视频硬解未验、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_FILM_TV_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FILM_TV_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 晚间伊蕾娜电影剧集、摄影后期、音乐乐器、写作出版、视频剪辑五份用户态深查批量落盘（转达未本地复核原文，结论 246→251 份、汇总 5445 行；电影一份先行登记、本批补齐其余四份）：Jellyfin 台账 Widevine L3 豆瓣无导出；Immich 非备份原图 XMP restic；低延迟墙离线曲谱节拍调音；Markdown Git Pandoc Typst 投稿墙；Iris 硬编 Kdenlive Shotcut Olive alpha；本地账号自托管、闭环留 HyperOS，三门/NO-GO 不变。依据 [ELAINA_FILM_TV_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FILM_TV_USERSPACE_DEEP_2026-12-25.md)、[ELAINA_PHOTO_POST_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PHOTO_POST_USERSPACE_DEEP_2026-12-25.md)、[ELAINA_MUSIC_INSTRUMENT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MUSIC_INSTRUMENT_USERSPACE_DEEP_2026-12-25.md)、[ELAINA_WRITING_PUBLISHING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WRITING_PUBLISHING_USERSPACE_DEEP_2026-12-25.md)、[ELAINA_VIDEO_EDITING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_EDITING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 夜 aarch64 builder 首验完成（nixbuild.net，未绑卡）：ssh-ng 分级冒烟全过，onyx-minimal toplevel 全构建 EXIT 0，outPath vnavaik0…、闭包 581 paths/1,613,163,680 B，drvPath 与基线一致，免费额度显示仍 25.0。卡点为 mount-ns setns EPERM + overlay tainted xattr，LD_PRELOAD shim 换路。产物 UNVERIFIED 禁刷，三门/NO-GO 不变。依据 [BUILDER_FIRST_TRIAL_RESULT_2026-12-25.md](docs/nixos/BUILDER_FIRST_TRIAL_RESULT_2026-12-25.md)。

- 2026-12-26 Mesa M0 选 A 定版并构建验证完成（用户批准按推荐）：独立模块+onyx-graphics host 接线，minimal 基线不变（断言 1534/0，graphics 1536/0）；mesa-onyx 26.3.3 在 nixbuild 远程 store 构建 EXIT 0，outPath 1dad559w…，额度 25.0→21.7 未绑卡。构建不证 Turnip 枚举/渲染，产物 UNVERIFIED 禁刷，三门/NO-GO 不变。依据 [MESA825_BUILD_RESULT_2026-12-26.md](docs/hardware/MESA825_BUILD_RESULT_2026-12-26.md)。

- 2026-12-26 U-Boot 双轨主机侧推进：HakiOS onyx 公开研究+路线评估+host prep 三件落盘。payload 窗三件套零 reserved 交集，但 64MiB 窗声明与 trust_ui_vm 重叠 12MiB，有效上限修正 56MiB；x0 运行时 FDT 转交机制可行、HakiOS 未现成实现；booti 静态验收合成 14/14。真机声称自述级，UNVERIFIED 禁刷，三门/NO-GO 不变。依据 [UBOOT_HOST_PREP_2026-12-26.md](docs/boot-chain/UBOOT_HOST_PREP_2026-12-26.md)。

- 2026-12-26 U-Boot 升首启主线（用户确认 HakiOS 已有人复现，公开证据仍自述级）：定版落 DECISION_LOG，booti 打包草案+静态验收 14/14 实跑；U-Boot 构建因第三方源码执行风险检查未做，等批准隔离构建。UNVERIFIED 禁刷，三门/NO-GO 不变。依据 [UBOOT_MAINLINE_PREP_2026-12-26.md](docs/boot-chain/UBOOT_MAINLINE_PREP_2026-12-26.md)。

- 2026-12-26 真机只读采集分析（用户上传，零写入）：GPT 原始条目补齐，6 LUN 主 GPT CRC 6/6、131 分区、39 对 A/B、super/userdata/槽位/anti=1 与本地口径一致，fastboot `unlocked:yes` 复证 R-001，`max-download-size` 768 MiB。PL-02 子项大部补齐不整体满足，R-004/R-066 不整体关闭、super 尾部禁用不变；原始包私有存档脱敏不进研究包。依据 [LIVE_PROBE_ANALYSIS_2026-12-26.md](docs/boot-chain/LIVE_PROBE_ANALYSIS_2026-12-26.md)。
