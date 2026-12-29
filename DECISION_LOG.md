# ONYX-LINUX 决策日志

| 日期 | 决策 | 依据 | 状态 |
|---|---|---|---|
| 2026-12-24 | R-001：Bootloader 已解锁（用户确认），属性伪装不判锁，不重锁验证 | 用户更正+KSU/SUSFS config | 生效 |
| 2026-12-24 | UEFI 先行，RAM-only 优先，不写关键分区 | 交接包+可行性报告 | 生效 |
| 2026-12-24 | 内核路线 ACK 基线自建 GKI+fragment+vendor modules | KERNEL_REUSE_FEASIBILITY | 生效 |
| 2026-12-24 | 主线不作近期路线，作中长期迁移 | DRIVER_FEASIBILITY（平台层缺失） | 生效 |
| 2026-12-24 | 存储不放 super、不占整槽 | super 余量/OTA 写非活动槽 | 生效 |
| 2026-12-24 | DT 单发布，禁 ACPI/双发布，运行时 FDT 唯一来源 | DT_ACPI_PUBLICATION_DESIGN | 设计定版 |
| 2026-12-24 | 相机/调制解调器排除首发；无声 L0 可接受 | 驱动/音频深挖 | 生效 |
| 2026-12-24 | 桌面先 GNOME 后 KDE，挂起默认禁用 | DESKTOP_PREREQUISITES | 设计 |
| 2026-12-24 | 构建放行后 FD 构建，补丁 text_offset=0/image_size=FD+112/none 压缩 | BUILD_RESULT | 已执行 |
| 待定 | 固件样本包、备份采集、探针授权、存储布局 | — | 等用户 |
| 2026-12-24 | L0 首发子集冻结：IN=UFS、USB gadget NCM/ACM+SSH、充电只读遥测+battery-guard、按键、帧缓冲级显示、功放静默/无声；OUT=触摸、WiFi、蓝牙、音频播放、GPU 硬件渲染、传感器、相机、调制解调器、指纹、NFC、suspend、快充。OUT 项不得“顺手”进首发镜像，变更须先记本日志；L0 未全过不进 L1 桌面投入，验收以功能实测为准 | DRIVER_MATRIX §7.3（并行线 D） | 冻结生效 |
| 2026-12-24 | 分区布局推荐档（设计取值，非实测、未实施）：ESP `linux-boot` 1 GiB FAT32 + `linux` 64 GiB ext4，userdata 约 479→414 GiB；下限 0.5+32 GiB、宽裕 2+96 GiB。ESP 禁放私钥/密钥；不新增 swap（zram）、排除 hibernation；LUKS 首发不预设、须划区前定版。实施仍须 PL-01..09 门禁（☆全量备份、GPT 快照、COW 实测、FBE 演练、闭包实测、第三方顺序决策）+ GPT 单独授权 | DUAL_BOOT_PARTITION_LAYOUT（并行线 G，DESIGN ONLY） | 设计推荐，待实施门禁 |
| 2026-12-24 | 签名/protected 三选一待决（不得默认，候选构建后定版）：(a) 保留 protected 表——先与 4189 unsigned 导出 + 351 降级 signed 导出求交，交集即预知拒载清单；(b) 构建时移除/清空 protected 清单——关闭防冒充层，须明示；(c) 候选密钥重签 system_dlkm——改专有二进制、仅本机不分发，且不解决 unsigned vendor 导出命中。背景：system_dlkm 96/96 一次性构建密钥签名、vendor 829 全未签名，签名是独立于 CRC 的第二道门；KMI 门关闭标准追加两张生成表（unprotected/protected）条数与交集入档 | PROTECTED_SIGNING_2026-12-24 §6（并行线 F） | 待决，等候选构建生成表 |

## 2026-12-24 并行 DB：决策登记 V3（append-only）

> 本节为追加登记，不改写上方历史行。依据：[CONSISTENCY_V3_2026-12-24.md](docs/audit/CONSISTENCY_V3_2026-12-24.md) §2/§5、[STAGE_REPORT_V3_2026-12-24.md](docs/STAGE_REPORT_V3_2026-12-24.md) 及下表各专题。主机侧登记 only，未碰设备；「待决」项不得默认、不得以专题建议冒充用户已定版。探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。上方「待定：固件样本包…」一行中固件样本包已下载核验（文件级就绪），其余待定项以本节末行队列为准。

| 日期 | 决策 | 依据 | 状态 |
|---|---|---|---|
| 2026-12-24 | SiPolicy 删除回调二选一（探针授权前必须定版登记）：(A) 介质纪律——探针 ESP/介质及探针期间插入的任何介质不得含 `\EFI\Microsoft\Boot\bootmgfw.efi`+`SiPolicy.p7b` 同卷组合，执行面为探针介质清单（禁止组合/登记/前后 diff）；(B) 禁用回调补丁——单文件、推荐长期形态，草案在 `patches-draft/`、未构建，落 B 后 A 降为纵深防御。背景：`ENABLE_SECUREBOOT=0` 时文件系统回调仍注册，触发条件窄但删除静默；SecureBoot 字符串已归因、非启用证据 | [SIPOLICY_CALLBACK_2026-12-24.md](docs/boot-chain/SIPOLICY_CALLBACK_2026-12-24.md)、[PROBE_MEDIA_2026-12-24.md](docs/boot-chain/PROBE_MEDIA_2026-12-24.md)（并行 CA/BU 及介质清单线） | 待决，二选一未定版前探针不放行 |
| 2026-12-24 | 「RAM-only = 什么都没写」降级为目标表述、非已证事实：SiPolicy 回调、EFI 变量写入者 V-1..V-9、内核 pstore 三条写入面登记后，引用 RAM-only 须同时引用介质清单勾选与变量前后 diff；无基线/diff 不得宣称零写入或无副作用 | [EFI_VARS_SURFACE_2026-12-24.md](docs/boot-chain/EFI_VARS_SURFACE_2026-12-24.md)、[RAMOOPS_2026-12-24.md](docs/boot-chain/RAMOOPS_2026-12-24.md)、一致性审计 V3-07 | 生效（表述纪律） |
| 2026-12-24 | EFI 变量面处置：不得假设变量后端不落盘；厂商 DXE（V-3）为最大未知面。探针前须执行 H-1..H-4（禁止项扫描/预期写集登记/基线元数据/复读 diff 口径）；非预期变量变化须专项归因后才谈下一次探针，基线缺失记未知/INCONCLUSIVE。显式接受变量写入属改变 RAM-only 前提，须单独批准 | [EFI_VARS_SURFACE_2026-12-24.md](docs/boot-chain/EFI_VARS_SURFACE_2026-12-24.md) | 设计定版，H 项未执行 |
| 2026-12-24 | pstore/ramoops 三选一（探针镜像放行前定版，禁止默认）：(1) cmdline 禁用 efivars 后端（首选）；(2) ramoops 后端确认注册且为唯一后端后接受 efivars 存在但无记录落入（须后端优先级源码依据）；(3) 显式接受 EFI 变量写入（须单独批准）。样本 `EFI_VARS_PSTORE=y` 且默认启用、`PSTORE_BLK` 未设（不得设计 pstore 分区路线）；`ramoops_region 0xa3500000+4 MiB` 位置已离线关闭，但 overlay 合并完整性/RamManager 踩踏未证，不得挪用 splash 区。`panic=` 须显式定版；无 KPSS 看门狗回退假设，探针预案必须人工在场 | [RAMOOPS_2026-12-24.md](docs/boot-chain/RAMOOPS_2026-12-24.md)、[RESERVED_MEM_2026-12-24.md](docs/hardware/RESERVED_MEM_2026-12-24.md) | 待决，未定版前探针镜像不默认放行 |
| 2026-12-24 | dropbear 版本门为硬条件：stage1 `-D` 语义要求 dropbear ≥2025.87，建议下限直接定 ≥2026.95（避开 2025.87–2026.94 权限检查回归口径）；接线/构建期必须断言 `dropbear -V` 版本且 `-h` 含 `-D`，authorized_keys 路径只许绝对路径。nixpkgs pin 未求值、未实测前不得宣称版本已满足；空钥 fail-closed、真源文件未创建、真实注入为用户动作不变 | [DROPBEAR_KEYS_2026-12-24.md](docs/nixos/DROPBEAR_KEYS_2026-12-24.md)（并行 CH） | 设计定版，断言待接线批落地 |
| 2026-12-24 | 图形 GL 路线定版：vendor KGSL 内核下 GL 唯一路径为 Zink→Turnip；「Gallium 原生 GL 备选」表述作废（上游 Gallium 无 KGSL 后端，`freedreno-kmds=kgsl` 不产生该后端）；第三方 Gallium-KGSL fork 若评估须单独来源/维护/安全审查并登记本日志，不得默认引入。llvmpipe 仅 G2 失败诊断降级、日志必须明示回退，禁止静默软件渲染冒充硬件 PASS。Mesa pin 变更须三复跑：Turnip 设备表匹配、Gallium-KGSL 后端存在性、Zink/Turnip 构建选项名 | [GALLIUM_ID_2026-12-24.md](docs/hardware/GALLIUM_ID_2026-12-24.md)、[ZINK_ROUTE_2026-12-24.md](docs/hardware/ZINK_ROUTE_2026-12-24.md)（并行 BP/CD） | 设计定版，L0 GPU OUT 冻结不变 |
| 2026-12-24 | Turnip 设备识别：裸 chip-id `0x44030000` 经 fuse-id 通配匹配 Mesa 主线 Adreno 825 条目，yupei 一行补丁不再必需（源码依据+逻辑模拟，非上机验证）；运行时 patch 字节非零仍会不命中，pin 版 Mesa 须复跑 `scripts/check-turnip-id.py`。禁止以伪造 chip-id 类 debug 覆盖作正式配置 | [TURNIP_ID_2026-12-24.md](docs/hardware/TURNIP_ID_2026-12-24.md)（并行 AY/BH） | 源码依据定版，运行时待 L1 |
| 2026-12-24 | 本机面板身份定版 `o10u_42_02_0a`（`panel_id=1`、`cell_id=<panel-cell-id>`，三字段互证），G1/校准以 42 变体 on-command 为准；不得写死 42 为全机型事实、不得删 36 双供支持；tm/csot 对应、DDIC、strap 电平、触摸固件选择仍未知，不得由 `PC0`/身份反推厂商。换屏/换机/面板维修后结论失效须重采 | [PANEL_IDENTITY_2026-12-24.md](docs/hardware/PANEL_IDENTITY_2026-12-24.md)（并行 CL/CE/CP） | 本机实测快照定版，Linux 显示/触摸零验证 |
| 2026-12-24 | super 尾部处置不变且加强：块设备 11.0 GiB 子项已实测关闭，LP metadata 7.5 GiB 为本机真实值，尾部 3.5 GiB + 组内约 67 MiB 均不得计入 Linux 可用空间；不得为「回收」改 metadata 扩域、不得缩 GPT super；尾部成因未知、不得指认，不得假设 OTA 能自动修好口径或为 OTA 预留尾部写入。R-004 不整体关闭（GPT 原始表项未采、PL-02 未满足） | [SUPER_CAUSE_2026-12-24.md](docs/hardware/SUPER_CAUSE_2026-12-24.md)、设备采集回填（并行 CE/CF/CP） | 生效，实施仍须 PL 门禁+GPT 单独授权 |
| 2026-12-24 | 热管理 L0/L1 纪律：只读遥测 + battery-guard；禁止写 trip、禁止关 cooling、禁止 thermal emulation/模拟实验（原厂配置开启恰为误操作面）；Linux 侧唯一自动温控为内核 step_wise + DT trip，QMI/display 类有效性须上机逐项观察，不得假设与 Android thermal-engine 等效；守护不得把射频区/`charger_therm` 当电池温度可信输入 | [THERMAL_2026-12-24.md](docs/hardware/THERMAL_2026-12-24.md)（并行 AP） | 设计定版，Linux 热功能零验证 |
| 2026-12-24 | 固件供给口径：需求侧清单（369 token、mdt 契约/对账脚本）齐 ≠ 供给满足；`firmware/vendor-odm-manifest.tsv` 未落盘、mdt 真实对账为 SKIP 前，不得宣称固件闭包/分段闭包满足，SKIP 不得折入 PASS。专有固件不打包不分发，persist 类只登记不提取 | [FIRMWARE_CLOSURE_2026-12-24.md](docs/hardware/FIRMWARE_CLOSURE_2026-12-24.md)、一致性审计 V3-06 | 生效（宣称纪律），供给闭包未满足 |
| 2026-12-24 | vbmeta/hashtree 口径：离线样本 AVB 链与 hashtree 2/8 复算通过只算 G-D5 部分关闭，剩余 6/8 复算为设计未执行；离线一致性 ≠ 设备信任根/ARB 已验，不得假设 AVB 会保护或校验 Linux 分区，禁止以试刷验证 ARB/可刷性 | [VBMETA_CHAIN_2026-12-24.md](docs/recovery/VBMETA_CHAIN_2026-12-24.md)、[HASHTREE_REST_2026-12-24.md](docs/recovery/HASHTREE_REST_2026-12-24.md)（并行 BK/CJ） | 部分关闭，恢复骨干仍未成立 |
| 2026-12-24 | fragment 处置预登记重申：口径为 7 新增 + 1 pin，`TMPFS_XATTR/TMPFS_POSIX_ACL` 为普通新增待 CRC 洗清；构建输入冻结，保留两项出 symvers，mismatch 时以去 TMPFS 两项变体二分归因，不临场改口径、不静默换基线。候选关闭标准仍为 stock+fragment 两版 symvers 对 3905 必需集全等且 protected/unprotected 两表交集入档 | 一致性审计 V3-09、阶段报告 V3 §3 | 预登记生效，候选结果未出不得预称 |
| 2026-12-24 | 计数/指针引用纪律：静态回归、链接数、研究包大小/哈希引用必须带时点（V3 时点回归 70/0/4、研究包快照以实测为准）；SKIP（固件包大文件、mdt 真实供给）不得叙述为已验；风险计数以 RISK_REGISTER V3 段为准，不得再称 63 条全集 | 一致性审计 V3-04/V3-11/V3-12 | 生效 |
| 待定 | 决策队列（顺序不变）：① 候选构建结果→symvers/protected 交集→签名三选一定版；② ★备份采集+异地快照授权；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy 二选一与 pstore 三选一先行定版，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权） | 阶段报告 V3 §6 | 等候选结果与用户逐项授权 |

## 2026-12-24 并行 EJ：官改口径登记（append-only）

> 本节为追加登记，不改写上方历史行。依据：[SUPER_CAUSE_2026-12-24.md §8](docs/hardware/SUPER_CAUSE_2026-12-24.md)、[SUPER_METADATA_2026-12-24.md §8](docs/hardware/SUPER_METADATA_2026-12-24.md)。主机侧登记 only，未碰设备；探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。

| 日期 | 决策 | 依据 | 状态 |
|---|---|---|---|
| 2026-12-24 | 当前系统口径登记为官改系统（用户自述：官方基础少量修改、底层与官方通用）；super 7.5 GiB 声明域按官改制作/刷入重建 LP metadata 为最可信解释理解，成因不再单独深究、只读区分证据降为可选。具体环节未证，不得升级为已证实成因；官改不等同 AOSP/移植类第三方 ROM | 用户 2026-12-24 11:59 Asia/Shanghai 说明；SUPER_CAUSE §8、SUPER_METADATA §8（并行 EF） | 生效（口径登记） |
| 2026-12-24 | 「改动很少、底层通用、不必在意」的适用边界：官方同版本样本继续作分析基线；但不证明 U1 逐字节等同，不解除 super 尾部禁用（R-066）、OTA 前单独评估、★备份/异地门禁与探针单独授权；不构成 OTA、恢复、刷写、分区或任何设备动作授权。R-004 不整体关闭（GPT/PL-02 仍缺） | SUPER_CAUSE §8.2 | 生效（表述与门禁纪律） |

## 2026-12-24 并行 EY：决策登记 V4（append-only）

> 本节为追加登记，不改写上方历史行。依据：[CONSISTENCY_V4_2026-12-24.md](docs/audit/CONSISTENCY_V4_2026-12-24.md) §2/§5、[STAGE_REPORT_V4_2026-12-24.md](docs/STAGE_REPORT_V4_2026-12-24.md)、[DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md) 及下表各专题。主机侧登记 only，未碰设备；「待决」项不得默认、不得以专题建议冒充用户已定版。官改口径已由 EJ 段登记，本节不重复。探针 NO-GO、产物 UNVERIFIED 禁止刷写不变；工具/设计层完成度不得折算为门禁进度。

| 日期 | 决策 | 依据 | 状态 |
|---|---|---|---|
| 2026-12-24 | Turnip 设备识别表述收窄（更正 DB 段引用口径，不改历史行）：「裸 chip-id 通配匹配 825、yupei 一行补丁不再必需」只对含 825 条目的 Mesa 主线成立；pin Mesa 26.3.3 设备表无 825 条目、checker FAIL，该表述对 pin 不成立。回移草案（单文件 +28 行）checker PASS_STATIC_ONLY 9/0，未应用未构建；落地契约「一个补丁、零选项改动」，M0 路径 A 回移 vs B 整 pin 升级待决，选 A 须本日志明示理由变更。checker PASS 只关识别逻辑面，不证渲染；禁止伪造 chip-id debug 覆盖作正式配置不变 | [MESA_PIN_2026-12-24.md](docs/nixos/MESA_PIN_2026-12-24.md)、[mesa-825-backport.md](patches-draft/mesa-825-backport.md)、[MESA_OVERLAY_LANDING_2026-12-24.md](docs/nixos/MESA_OVERLAY_LANDING_2026-12-24.md)（一致性 V4-06） | 表述收窄生效；M0 待决，未定不物化 overlay，L0 GPU OUT 不变 |
| 2026-12-24 | 热管理依据补齐（DB 段纪律不变）：dtbo 板级热区全表已落盘——注入 23 区、板级 NTC 12 区 trip 全 125 °C 占位无 cooling-maps，纯 Linux 不构成自动保护；battery-guard 电池温度只认 `batt_therm`，`charger_therm` 为另一量禁止混用，125 °C 占位 trip 禁作电池温度。阈值三类分表（原厂锚点/策略占位/禁止混用），45/50 °C 保守占位、登记 ≠ 标定。只读+guard、禁写 trip/关 cooling/emulation 不变 | [THERMAL_DTBO_2026-12-24.md](docs/hardware/THERMAL_DTBO_2026-12-24.md)、[BATTERY_GUARD_THRESHOLDS_2026-12-24.md](docs/hardware/BATTERY_GUARD_THRESHOLDS_2026-12-24.md)（一致性 V4-10） | 设计定版，Linux 热功能零验证 |
| 2026-12-24 | reserved-memory 依据补齐：dtbo 全扫关闭（142 fragment 仅三个动保留区，qseecom 动态池 20→200 MiB、新增 shm/splash，合并固定区 46 项，离线样本层）；不改变 R-034/R-055 残余与 RamManager 门禁，overlay 合并完整性/运行时落位仍须探针观测，不得以离线关闭宣称交接成立 | [RESERVED_DTBO_2026-12-24.md](docs/hardware/RESERVED_DTBO_2026-12-24.md)（一致性 V4-10） | 离线子项关闭，探针门禁不变 |
| 2026-12-24 | stage1 staging 状态推进登记：登录模板已入仓、materializer 与 T3 合成端到端三项验收实测满足（临时钥不入仓），DL「未创建」表述已被落地取代；但 dropbear T5 冒烟本机无 ≥2026.95 二进制记 `SMOKE_BLOCKED`、自建路线仅评估未执行，derivation 消费待 nix，真实钥注入为用户动作。物化/合成 PASS 不证 SSH 登录可用，版本断言未齐不得宣称 stage1 SSH 就绪，空钥 fail-closed 不变 | [STAGING_T3_E2E_2026-12-24.md](docs/nixos/STAGING_T3_E2E_2026-12-24.md)、[DROPBEAR_SMOKE_2026-12-24.md](docs/nixos/DROPBEAR_SMOKE_2026-12-24.md)、[DROPBEAR_BUILD_2026-12-24.md](docs/nixos/DROPBEAR_BUILD_2026-12-24.md)（一致性 V4-07） | 合成层满足，T5/真实钥开放 |
| 2026-12-24 | hashtree/启动链口径重申：执行准备定版（执行门 E-1..E-5、禁 `--no-hash-super`/`--allow-no-regression`/`--no-expect-table` 降级开关）≠ 执行完成，hashtree 仍 2/8、G-D5 部分关闭、FEC 未验，执行成功上限为样本内部自洽；启动链样本区段冻结表已备、本机采集未授权，整分区哈希不等不能判定改动，判定目标为差异定位与归因（`init_boot`/`vbmeta` 差异为预期项）。哈希/冻结表不替代整镜像备份 | [HASHTREE_EXEC_PREP_2026-12-24.md](docs/recovery/HASHTREE_EXEC_PREP_2026-12-24.md)、[BOOT_SEGMENT_FREEZE_2026-12-24.md](docs/evidence/BOOT_SEGMENT_FREEZE_2026-12-24.md)、[VBMETA_CHAIN_2026-12-24.md](docs/recovery/VBMETA_CHAIN_2026-12-24.md) §7（一致性 V4-08/V4-09） | 部分关闭，恢复骨干仍未成立 |
| 2026-12-24 | OTA 工具层口径：payload 解析器与参考名单就绪（自测 22/22、blob 永不读、签名恒不验）不关闭 L-006/PL-04，onyx 写入集/固件分区归属/官改 OTA 路径仍未知；★备份—探针窗口冻结 OTA 建议不变，接受 OTA 按新基线全量重采，OTA 前单独评估、不得预先手改 metadata | 一致性 V4-13、阶段报告 V4 §3 | 工具就绪，L-006 未关闭 |
| 2026-12-24 | 桌面/输入设计口径：desktop host 分档 D0 骨架→D1 显示探针→D2 GNOME→D3 日常，档位开启以 G 门实测为前置；整数缩放 2 冻结，中文输入默认 Fcitx5+Rime 起步实测、定版须实测+用户确认。未改构建输入，不得叙述为桌面可构建/可用；Mesa M0 未定版前骨架不引用 overlay | [DESKTOP_HOST_2026-12-24.md](docs/nixos/DESKTOP_HOST_2026-12-24.md)、[INPUT_SCALE_2026-12-24.md](docs/nixos/INPUT_SCALE_2026-12-24.md)（一致性 V4-11） | 设计定版，用户勾选开放 |
| 2026-12-24 | 计数/指针引用纪律更新：回归引用带时点（EB 11:59 CST 实跑 75/0/7 为已确认口径，其后接线首跑含登记漂移 FAIL、预期值不得当实测）；SKIP（固件包大文件、mdt 真实供给、hashtree 真实六分区、calibration 真实录制、OTA 真实样本等）连同 PASS 一起引用、不得折入；研究包引用带快照时点（292 条目快照，同卷不满足异地门禁）；风险计数至少 72 条不变 | 一致性 V4-02/V4-03、阶段报告 V4 §4 | 生效 |
| 待定 | 决策队列（顺序不变，承 DB/EJ 段）：① 候选构建结果→symvers/protected 交集→签名三选一定版（本线时点候选目录仍空，不得预称）；② ★备份采集+异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy 二选一与 pstore 三选一先行定版，P-05M 已挂门禁，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。可延后：Mesa M0、中文输入/缩放勾选、只读补采范围（可与 ② 合并授权）、真实公钥注入 | [DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md)、阶段报告 V4 §7 | 等候选结果与用户逐项授权 |

## 2026-12-24 并行 FO：决策登记 V5（append-only）

> 本节为追加登记，不改写上方历史行。依据：[CONSISTENCY_V5_2026-12-24.md](docs/audit/CONSISTENCY_V5_2026-12-24.md)（V5-01..08）、[STAGE_REPORT_V5_2026-12-24.md](docs/STAGE_REPORT_V5_2026-12-24.md)、[BRIEFING_V5_2026-12-24.md](docs/BRIEFING_V5_2026-12-24.md) 及下表各专题。主机侧登记 only，未碰设备；「待决」项不得默认、不得以专题建议或回复模板冒充用户已定版/已授权。探针 NO-GO、产物 UNVERIFIED 禁止刷写不变；登记/工具层完成度不得折算为门禁进度。

| 日期 | 决策 | 依据 | 状态 |
|---|---|---|---|
| 2026-12-24 | 供给口径更新（DB/EY 段纪律不变）：vendor/odm 音频子清单落盘（提取链自校验、370 行、odm Fluence 双套 ACDB、AW+SIA 双功放同路径协同）只关闭音频清单子项；全量 `firmware/vendor-odm-manifest.tsv` 本线 12:09 CST 实查仍不存在，供给闭包 R-070 未满足，mdt 真实对账 SKIP 不折入 PASS。禁止跨机型/跨 SKU 替代 ACDB/ACF（vendor tuna_mtp 套不得替代 odm Fluence 套），ACDB 选套逻辑/保护参数/AW PID 未知，L0 音频 OUT 不变 | [VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)、一致性 V5-03 | 子清单关闭，供给闭包未满足 |
| 2026-12-24 | hashtree 执行中口径：真实六分区执行已开始选择性解出 super（本线 12:09 CST 实查 scratch 约 2.87 GB 仍增长），执行中/部分文件/烟雾子集不构成 8/8 或 G-D5 关闭证据，部分文件不得作对账输入；仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关、回归向量先行）才记 8/8，成功上限为样本内部自洽，FEC 未验不变 | 一致性 V5-06、[HASHTREE_EXEC_PREP_2026-12-24.md](docs/recovery/HASHTREE_EXEC_PREP_2026-12-24.md) | 执行中，未关闭，恢复骨干仍未成立 |
| 2026-12-24 | 计数/指针引用纪律再更新：现行可引用口径为带时点实跑（V5 审计：EU 79/1/9、唯一 FAIL 登记漂移，9 项 SKIP 连同 PASS 引用）；预期 80/0/9 在集成批终局复跑定版前不得当作已实测引用，其后并行登记时点互异更须带时点。证据哈希全 PASS 只在同步后窗口成立（R-072 结构性复发），建议集成批「冻结追加→同步→复跑→只报数字」终局同步。研究包引用带快照时点（已滚动至 299 条目、登记待集成批，同卷不满足异地）；V4 简报/阶段报告数字已被取代，不得单独引用。风险计数至少 72 条不变 | 一致性 V5-01/V5-02/V5-05、阶段报告 V5 §2 | 生效 |
| 2026-12-24 | 决策队列/回复模板效力边界登记：[DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md) 与 [USER_REPLY_TEMPLATES_2026-12-24.md](docs/USER_REPLY_TEMPLATES_2026-12-24.md) 仅为回复格式材料，报选项不连带探针/刷写授权，未绑哈希与范围的口语不构成授权；用户未回复时默认继续主机侧并行、设备侧不动 | 一致性 V5-08 | 生效（效力边界） |
| 2026-12-24 | dropbear 状态重申（EY 段不变）：自建路线定版不等于物料到位，源码未下载、T5 仍 `SMOKE_BLOCKED`，x86_64 自建成功上限 `SMOKE_LOGIC_ONLY`；执行批落盘须同批回填 SBOM 来源/哈希/开关。版本断言（≥2026.95 且 `-h` 含 `-D`）与真实钥注入未齐不得宣称 stage1 SSH 就绪 | 一致性 V5-07 | 路线定版，执行未开始 |
| 待定 | 决策队列（顺序不变，承 DB/EJ/EY 段）：① 候选构建结果→symvers/protected 交集→签名三选一定版（本线 12:09 CST 实查候选目录仍空，不得预称）；② ★备份采集+异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy 二选一与 pstore 三选一先行定版，P-05M 已挂门禁，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。可延后：Mesa M0、中文输入/缩放勾选、只读补采范围（可与 ② 合并授权）、真实公钥注入 | [DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md)、阶段报告 V5 §5 | 等候选结果与用户逐项授权 |

## 2026-12-24 并行 GD：决策登记 V6（append-only）

> 本节为追加登记，不改写上方历史行。依据：[STAGE_REPORT_V6_2026-12-24.md](docs/STAGE_REPORT_V6_2026-12-24.md)、[BRIEFING_V6_2026-12-24.md](docs/BRIEFING_V6_2026-12-24.md) 及下表各专题。主机侧登记 only，未碰设备；「待决」项不得默认、不得以专题建议或回复模板冒充用户已定版/已授权。探针 NO-GO、产物 UNVERIFIED 禁止刷写不变；登记层完成度不得折算为门禁进度。

| 日期 | 决策 | 依据 | 状态 |
|---|---|---|---|
| 2026-12-24 | dropbear 状态推进登记（更正 FO 段「源码未下载、执行未开始」时点口径，不改历史行）：EQ-1 执行批关闭——上游 2026.95 取源、签名钥指纹与独立登记一致、双签名 Good、清单/实算/第三方哈希三方一致、bundled-libtom 首建 rc=0、`-V` 原文 `Dropbear v2026.95` 且 `-h` 含 `-D` 实查，源码/产物仓外、不入仓不进 initrd。EQ-2/EQ-3 逻辑冒烟未跑（上限 `SMOKE_LOGIC_ONLY`，冒烟根须新建不得沿用构建目录），pin aarch64 最终件/`SMOKE_PASS_T5` 未关闭；x86_64 自建不证 aarch64/设备 SSH，真实钥注入为用户动作，空钥 fail-closed 不变 | [DROPBEAR_EQ1_2026-12-24.md](docs/nixos/DROPBEAR_EQ1_2026-12-24.md) | EQ-1 关闭，T5 开放 |
| 2026-12-24 | hashtree 执行中口径重申（FO 段不变）：本线 12:11 CST 实查 scratch super.img 约 4.0G 仍增长，执行中/部分文件不构成 8/8 或 G-D5 关闭证据；仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关）才记 8/8，FEC 未验，scratch 专有内容不入研究包、不分发 | 阶段报告 V6、[HASHTREE_EXEC_PREP_2026-12-24.md](docs/recovery/HASHTREE_EXEC_PREP_2026-12-24.md) | 执行中，未关闭，恢复骨干仍未成立 |
| 2026-12-24 | 供给口径重申（FO 段不变）：本线 12:11 CST 实查全量 `firmware/vendor-odm-manifest.tsv` 仍不存在，音频子清单 370 行不替代全量 manifest，供给闭包 R-070 未满足，mdt 真实对账 SKIP 不折入 PASS，禁止跨 SKU 替代 ACDB/ACF 不变 | 阶段报告 V6 | 子清单关闭，供给闭包未满足 |
| 2026-12-24 | 计数/指针引用纪律再更新：现行回归口径为 DV 约 12:07 CST 实跑 **80/0/9**（链接 880/0，取代 FO 段「预期 80 待复跑」表述），引用带时点、9 项 SKIP 连同 PASS 引用；证据哈希 55/0/1 只在同步后窗口成立（R-072 结构性复发，含本节追加即再漂移，集成批同批同步）。研究包引用带快照时点（304 条目/11,166,359 B/`be2f9a7f…2965`，登记待集成批，同卷不满足异地）；V5 简报/阶段报告数字已被 V6 取代，不得单独引用。风险计数至少 72 条不变 | 阶段报告 V6、简报 V6 | 生效 |
| 待定 | 决策队列（顺序不变，承 DB/EJ/EY/FO 段）：① 候选构建结果→symvers/protected 交集→签名三选一定版（本线 12:11 CST 实查候选目录仍空，不得预称）；② ★备份采集+异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy 二选一与 pstore 三选一先行定版，P-05M 已挂门禁，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。可延后：Mesa M0、中文输入/缩放勾选、只读补采范围（可与 ② 合并授权）、真实公钥注入 | [DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md)、阶段报告 V6 | 等候选结果与用户逐项授权 |

## 2026-12-24 并行 GP：决策登记 V7（append-only）

> 本节为追加登记，不改写上方历史行。依据：[STAGE_REPORT_V7_2026-12-24.md](docs/STAGE_REPORT_V7_2026-12-24.md)、[BRIEFING_V7_2026-12-24.md](docs/BRIEFING_V7_2026-12-24.md)、[CONSISTENCY_V6_2026-12-24.md](docs/audit/CONSISTENCY_V6_2026-12-24.md) 及下表各专题。主机侧登记 only，未碰设备；「待决」项不得默认、不得以专题建议或回复模板冒充用户已定版/已授权。探针 NO-GO、产物 UNVERIFIED 禁止刷写不变；登记层完成度不得折算为门禁进度。

| 日期 | 决策 | 依据 | 状态 |
|---|---|---|---|
| 2026-12-24 | 一致性 V6 口径登记：核心路线无新冲突；V5-01（80/0/9 实测落定）、V5-04（索引补收）、V5-05 主体（V6 汇报引用现行数字）关闭，V5-02 登记漂移未关闭且量级放大（一度 52/3/1），V5-03/06/07/08 不变。汇报件研究包指针指向登记处现行口径、不以内嵌哈希定版（V6-04 建议生效为引用纪律） | [CONSISTENCY_V6_2026-12-24.md](docs/audit/CONSISTENCY_V6_2026-12-24.md) | 生效（引用纪律） |
| 2026-12-24 | dropbear 状态重申（GD 段不变）：EQ-1 关闭不等于 T5，EQ-2/EQ-3 逻辑冒烟未见结果登记（上限 `SMOKE_LOGIC_ONLY`），pin aarch64/`SMOKE_PASS_T5` 未关闭；真实钥注入为用户动作，空钥 fail-closed 不变，不得宣称 stage1 SSH 就绪 | [DROPBEAR_EQ1_2026-12-24.md](docs/nixos/DROPBEAR_EQ1_2026-12-24.md)、阶段报告 V7 | EQ-1 关闭，T5 开放 |
| 2026-12-24 | hashtree 执行中口径重申（FO/GD 段不变）：本线 12:13 CST 实查 scratch super.img 5,443,112,448 B 仍增长，执行中/部分文件不构成 8/8 或 G-D5 关闭证据；仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关）才记 8/8，FEC 未验，scratch 专有内容不入研究包、不分发 | 阶段报告 V7、[HASHTREE_EXEC_PREP_2026-12-24.md](docs/recovery/HASHTREE_EXEC_PREP_2026-12-24.md) | 执行中，未关闭，恢复骨干仍未成立 |
| 2026-12-24 | 供给口径重申（FO/GD 段不变）：本线 12:13 CST 实查全量 `firmware/vendor-odm-manifest.tsv` 仍不存在，音频子清单 370 行不替代全量 manifest，供给闭包 R-070 未满足，mdt 真实对账 SKIP 不折入 PASS，禁止跨 SKU 替代 ACDB/ACF 不变 | 阶段报告 V7、[VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md) | 子清单关闭，供给闭包未满足 |
| 2026-12-24 | 计数/指针引用纪律再更新：回归 80/0/9 已多跑实测落定（约 12:07–12:09 CST，引用带时点、9 项 SKIP 连同 PASS 引用）；证据哈希 55/0/1 只在同步后窗口成立（漂移一度 52/3/1，R-072 结构性复发，含本节追加即再漂移，集成批终局同步）。研究包引用带快照时点（308 条目/11,184,943 B/`9c8e914f…98d3`，指针以登记处为准，同卷不满足异地）；V6 简报/阶段报告数字已被 V7 取代，不得单独引用。风险计数至少 72 条不变 | 一致性 V6、阶段报告 V7、简报 V7 | 生效 |
| 待定 | 决策队列（顺序不变，承 DB/EJ/EY/FO/GD 段）：① 候选构建结果→symvers/protected 交集→签名三选一定版（本线 12:13 CST 实查候选目录仍空，不得预称）；② ★备份采集+异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy 二选一与 pstore 三选一先行定版，P-05M 已挂门禁，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。可延后：Mesa M0、中文输入/缩放勾选、只读补采范围（可与 ② 合并授权）、真实公钥注入 | [DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md)、阶段报告 V7 | 等候选结果与用户逐项授权 |

## 2026-12-24 并行 GZ：决策登记 V8（append-only）

> 本节为追加登记，不改写上方历史行。依据：[STAGE_REPORT_V8_2026-12-24.md](docs/STAGE_REPORT_V8_2026-12-24.md)、[BRIEFING_V8_2026-12-24.md](docs/BRIEFING_V8_2026-12-24.md)、[CONSISTENCY_V7_2026-12-24.md](docs/audit/CONSISTENCY_V7_2026-12-24.md) 及下表各专题。主机侧登记 only，未碰设备；「待决」项不得默认、不得以专题建议或回复模板冒充用户已定版/已授权。探针 NO-GO、产物 UNVERIFIED 禁止刷写不变；登记层完成度不得折算为门禁进度。

| 日期 | 决策 | 依据 | 状态 |
|---|---|---|---|
| 2026-12-24 | 一致性 V7 口径登记：核心路线无新冲突、探针 NO-GO 不变；回归 80/0/9 口径定版，dropbear EQ-1 实质推进，登记漂移一度 53/2/1（R-072 不关闭）其后同步回 55/0/1（约 12:13 CST 窗口口径）。汇报件研究包指针指向登记处现行口径、不以内嵌哈希定版，引用纪律不变 | [CONSISTENCY_V7_2026-12-24.md](docs/audit/CONSISTENCY_V7_2026-12-24.md) | 生效（引用纪律） |
| 2026-12-24 | dropbear 状态推进登记（更正 GP 段「EQ-2/EQ-3 未见结果登记」时点口径，不改历史行）：EQ-2/EQ-3 逻辑面关闭，判定上限 `SMOKE_LOGIC_ONLY`——SMK-01..09/11/12 全过（双钥/错钥/无钥/三处权限负例恢复复登/forced-command/chroot 正负例/清理），SMK-10 按定版记 BLOCKED（无 sk 钥定版）；S-C pin aarch64 身份未闭合、不是 `SMOKE_PASS_T5`，busybox 形态以 dash 代行、pin 件 NSS 面未证。真实钥注入为用户动作，空钥 fail-closed 不变，不得宣称 stage1 SSH 就绪 | [DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)、阶段报告 V8 | EQ-2/EQ-3 逻辑面关闭，T5 开放 |
| 2026-12-24 | hashtree 执行中口径重申（FO/GD/GP 段不变）：本线约 12:15 CST 实查 scratch super.img 6,430,709,248 B 仍增长，执行中/部分文件不构成 8/8 或 G-D5 关闭证据；仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关）才记 8/8，FEC 未验，scratch 专有内容不入研究包、不分发 | 阶段报告 V8、[HASHTREE_EXEC_PREP_2026-12-24.md](docs/recovery/HASHTREE_EXEC_PREP_2026-12-24.md) | 执行中，未关闭，恢复骨干仍未成立 |
| 2026-12-24 | 供给口径重申（FO/GD/GP 段不变）：本线约 12:15 CST 实查全量 `firmware/vendor-odm-manifest.tsv` 仍不存在，音频子清单 370 行不替代全量 manifest，供给闭包 R-070 未满足，mdt 真实对账 SKIP 不折入 PASS，禁止跨 SKU 替代 ACDB/ACF 不变 | 阶段报告 V8、[VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md) | 子清单关闭，供给闭包未满足 |
| 2026-12-24 | 计数/指针引用纪律再更新：回归 80/0/9 已多跑实测落定（约 12:07–12:09 CST，引用带时点、9 项 SKIP 连同 PASS 引用）；证据哈希 55/0/1 只在同步后窗口成立（漂移一度 53/2/1，R-072 结构性复发，含本节追加即再漂移，集成批终局同步）。研究包引用带快照时点（本线实测 312 条目/11,214,391 B/`cb676176…4157`，指针以登记处为准，同卷不满足异地）；V7 简报/阶段报告数字已被 V8 取代，不得单独引用。风险计数至少 72 条不变 | 一致性 V7、阶段报告 V8、简报 V8 | 生效 |
| 待定 | 决策队列（顺序不变，承 DB/EJ/EY/FO/GD/GP 段）：① 候选构建结果→symvers/protected 交集→签名三选一定版（本线约 12:15 CST 实查候选目录仍空，不得预称）；② ★备份采集+异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy 二选一与 pstore 三选一先行定版，P-05M 已挂门禁，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。可延后：Mesa M0、中文输入/缩放勾选、只读补采范围（可与 ② 合并授权）、真实公钥注入 | [DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md)、阶段报告 V8 | 等候选结果与用户逐项授权 |

## 2026-12-24 并行 HL：决策登记 V9（append-only）

> 本节为追加登记，不改写上方历史行。依据：[STAGE_REPORT_V9_2026-12-24.md](docs/STAGE_REPORT_V9_2026-12-24.md)、[BRIEFING_V9_2026-12-24.md](docs/BRIEFING_V9_2026-12-24.md)、[CONSISTENCY_V8_2026-12-24.md](docs/audit/CONSISTENCY_V8_2026-12-24.md) 及下表各专题。主机侧登记 only，未碰设备；「待决」项不得默认、不得以专题建议或回复模板冒充用户已定版/已授权。探针 NO-GO、产物 UNVERIFIED 禁止刷写不变；登记层完成度不得折算为门禁进度。

| 日期 | 决策 | 依据 | 状态 |
|---|---|---|---|
| 2026-12-24 | 一致性 V8 口径登记：核心路线无新冲突、探针 NO-GO 不变；V7-06 dropbear 实质推进（EQ-2/EQ-3 关闭 `SMOKE_LOGIC_ONLY`），登记漂移同步窗口关闭但结构未关闭（R-072 不关闭），关键路径仍无结果。汇报件研究包指针指向登记处现行口径、不以内嵌哈希定版，引用纪律不变 | [CONSISTENCY_V8_2026-12-24.md](docs/audit/CONSISTENCY_V8_2026-12-24.md) | 生效（引用纪律） |
| 2026-12-24 | dropbear 状态重申（GZ 段不变）：EQ-2/EQ-3 逻辑面关闭上限 `SMOKE_LOGIC_ONLY`，S-C pin aarch64 身份未闭合、不是 `SMOKE_PASS_T5`，busybox 真件/pin 件 NSS 面未证；真实钥注入为用户动作，空钥 fail-closed 不变，不得宣称 stage1 SSH 就绪 | [DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)、阶段报告 V9 | EQ-2/EQ-3 逻辑面关闭，T5 开放 |
| 2026-12-24 | hashtree 执行中口径重申（FO/GD/GP/GZ 段不变）：本线 12:16 CST 实查 scratch super.img 7,185,745,408 B 仍增长，执行中/部分文件不构成 8/8 或 G-D5 关闭证据；仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关）才记 8/8，FEC 未验，scratch 专有内容不入研究包、不分发 | 阶段报告 V9、[HASHTREE_EXEC_PREP_2026-12-24.md](docs/recovery/HASHTREE_EXEC_PREP_2026-12-24.md) | 执行中，未关闭，恢复骨干仍未成立 |
| 2026-12-24 | 供给口径重申（FO/GD/GP/GZ 段不变）：本线 12:16 CST 实查全量 `firmware/vendor-odm-manifest.tsv` 仍不存在，音频子清单 370 行不替代全量 manifest，供给闭包 R-070 未满足，mdt 真实对账 SKIP 不折入 PASS，禁止跨 SKU 替代 ACDB/ACF 不变 | 阶段报告 V9、[VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md) | 子清单关闭，供给闭包未满足 |
| 2026-12-24 | 计数/指针引用纪律再更新：回归 80/0/9 多跑实测（约 12:07–12:14 CST，GR 链接 1070/0，引用带时点、9 项 SKIP 连同 PASS 引用）；证据哈希 55/0/1 只在约 12:15 CST 同步后窗口成立（R-072 结构性复发，含本节追加即再漂移，集成批终局同步）。研究包引用带快照时点（本线复算 312 条目/11,214,391 B/`cb676176…4157`，指针以登记处为准，同卷不满足异地）；V8 简报/阶段报告数字已被 V9 取代，不得单独引用。风险计数至少 72 条不变 | 一致性 V8、阶段报告 V9、简报 V9 | 生效 |
| 待定 | 决策队列（顺序不变，承 DB/EJ/EY/FO/GD/GP/GZ 段）：① 候选构建结果→symvers/protected 交集→签名三选一定版（本线 12:16 CST 实查候选目录仍空，不得预称）；② ★备份采集+异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy 二选一与 pstore 三选一先行定版，P-05M 已挂门禁，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。可延后：Mesa M0、中文输入/缩放勾选、只读补采范围（可与 ② 合并授权）、真实公钥注入 | [DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md)、阶段报告 V9 | 等候选结果与用户逐项授权 |

## 2026-12-24 并行 HV：决策登记 V10（append-only）

> 本节为追加登记，不改写上方历史行。依据：[STAGE_REPORT_V10_2026-12-24.md](docs/STAGE_REPORT_V10_2026-12-24.md)、[BRIEFING_V10_2026-12-24.md](docs/BRIEFING_V10_2026-12-24.md)、[CONSISTENCY_V9_2026-12-24.md](docs/audit/CONSISTENCY_V9_2026-12-24.md) 及下表各专题。主机侧登记 only，未碰设备；「待决」项不得默认、不得以专题建议或回复模板冒充用户已定版/已授权。探针 NO-GO、产物 UNVERIFIED 禁止刷写不变；登记层完成度不得折算为门禁进度。

| 日期 | 决策 | 依据 | 状态 |
|---|---|---|---|
| 2026-12-24 | 一致性 V9 口径登记：核心路线无新冲突、探针 NO-GO 不变；V9 后无实质增量，登记漂移同步窗口后当场复发（R-072 不关闭），关键路径仍无结果；研究包重打包短暂 0 B 竞写窗口登记，后续重打包宜临时文件+原子改名。汇报件研究包指针指向登记处现行口径、不以内嵌哈希定版，引用纪律不变 | [CONSISTENCY_V9_2026-12-24.md](docs/audit/CONSISTENCY_V9_2026-12-24.md) | 生效（引用纪律） |
| 2026-12-24 | dropbear 状态重申（GZ/HL 段不变）：EQ-2/EQ-3 逻辑面关闭上限 `SMOKE_LOGIC_ONLY`，S-C pin aarch64 身份未闭合、不是 `SMOKE_PASS_T5`，busybox 真件/pin 件 NSS 面未证；真实钥注入为用户动作，空钥 fail-closed 不变，不得宣称 stage1 SSH 就绪 | [DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)、阶段报告 V10 | EQ-2/EQ-3 逻辑面关闭，T5 开放 |
| 2026-12-24 | hashtree 执行中口径重申（FO/GD/GP/GZ/HL 段不变）：本线 12:18 CST 实查 scratch super.img 8,570,131,968 B 仍增长，执行中/部分文件不构成 8/8 或 G-D5 关闭证据；仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关）才记 8/8，FEC 未验，scratch 专有内容不入研究包、不分发 | 阶段报告 V10、[HASHTREE_EXEC_PREP_2026-12-24.md](docs/recovery/HASHTREE_EXEC_PREP_2026-12-24.md) | 执行中，未关闭，恢复骨干仍未成立 |
| 2026-12-24 | 供给口径重申（FO/GD/GP/GZ/HL 段不变）：本线 12:18 CST 实查全量 `firmware/vendor-odm-manifest.tsv` 仍不存在，音频子清单 370 行不替代全量 manifest，供给闭包 R-070 未满足，mdt 真实对账 SKIP 不折入 PASS，禁止跨 SKU 替代 ACDB/ACF 不变 | 阶段报告 V10、[VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md) | 子清单关闭，供给闭包未满足 |
| 2026-12-24 | 计数/指针引用纪律再更新：回归 80/0/9 多跑实测（约 12:07–12:14 CST，GR 链接 1070/0，引用带时点、9 项 SKIP 连同 PASS 引用）；证据哈希约 12:16–12:17 CST 一度 53/2/1、55/0/1 只在同步后窗口成立（R-072 结构性复发，含本节追加即再漂移，集成批终局同步）。研究包引用带快照时点（本线复算 316 条目/11,176,820 B/`d59e4ca9…cd20`，指针以登记处为准，同卷不满足异地）；V9 简报/阶段报告数字已被 V10 取代，不得单独引用。风险计数至少 72 条不变 | 一致性 V9、阶段报告 V10、简报 V10 | 生效 |
| 待定 | 决策队列（顺序不变，承 DB/EJ/EY/FO/GD/GP/GZ/HL 段）：① 候选构建结果→symvers/protected 交集→签名三选一定版（本线 12:18 CST 实查候选目录仍空，不得预称）；② ★备份采集+异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy 二选一与 pstore 三选一先行定版，P-05M 已挂门禁，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。可延后：Mesa M0、中文输入/缩放勾选、只读补采范围（可与 ② 合并授权）、真实公钥注入 | [DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md)、阶段报告 V10 | 等候选结果与用户逐项授权 |

## 2026-12-24 并行 IL：决策登记 V11（append-only）

> 本节为追加登记，不改写上方历史行。依据：[STAGE_REPORT_V11_2026-12-24.md](docs/STAGE_REPORT_V11_2026-12-24.md)、[BRIEFING_V11_2026-12-24.md](docs/BRIEFING_V11_2026-12-24.md)、[STAGE_REPORT_V12_2026-12-24.md](docs/STAGE_REPORT_V12_2026-12-24.md)、[BRIEFING_V12_2026-12-24.md](docs/BRIEFING_V12_2026-12-24.md)、[CONSISTENCY_V10_2026-12-24.md](docs/audit/CONSISTENCY_V10_2026-12-24.md) 及下表各专题。主机侧登记 only，未碰设备；「待决」项不得默认、不得以专题建议或回复模板冒充用户已定版/已授权。探针 NO-GO、产物 UNVERIFIED 禁止刷写不变；登记层完成度不得折算为门禁进度。

| 日期 | 决策 | 依据 | 状态 |
|---|---|---|---|
| 2026-12-24 | 一致性 V10 口径登记：核心路线无新冲突、探针 NO-GO 不变；汇报件互指/索引补收/研究包指针同步时点关闭，登记漂移同步后再次复发（R-072 不关闭），关键路径仍无候选结果，V10 后唯一实质增量为全量 manifest 落盘。汇报件研究包指针指向登记处现行口径、不以内嵌哈希定版，引用纪律不变；看板版本号错位时引用须带文件+版本+时点 | [CONSISTENCY_V10_2026-12-24.md](docs/audit/CONSISTENCY_V10_2026-12-24.md) | 生效（引用纪律） |
| 2026-12-24 | 供给口径推进登记（更正 HV 段「manifest 仍不存在」时点口径，不改历史行）：全量 `firmware/vendor-odm-manifest.tsv` 已落盘，本线 12:21 CST 复算 719,991 B、6,196 行、SHA256 `ee15659f…e3ae` 与 GI/ID 登记一致，音频 370/370 被覆盖、`gen80600_gmu.bin` 在表，蓝牙/WiFi 板级件不在 vendor/odm 表内不得宣称 MISSING，跨源 14 处哈希不一致禁止默认 odm 覆盖。但 369 token 求交、独立镜像成员清单、`.mdt` 枚举、反向表未做，manifest 存在 ≠ 供给闭包，R-070 不关闭；manifest 是否入研究包由集成线定版，专有内容不转录、不打包分发 | [VENDOR_ODM_MANIFEST_2026-12-24.md](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md)、阶段报告 V12 | manifest 本体关闭，供给闭包未满足 |
| 2026-12-24 | dropbear 状态重申（GZ/HL/HV 段不变）：EQ-2/EQ-3 逻辑面关闭上限 `SMOKE_LOGIC_ONLY`，S-C pin aarch64 身份未闭合、不是 `SMOKE_PASS_T5`，busybox 真件/pin 件 NSS 面未证；真实钥注入为用户动作，空钥 fail-closed 不变，不得宣称 stage1 SSH 就绪 | [DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)、阶段报告 V12 | EQ-2/EQ-3 逻辑面关闭，T5 开放 |
| 2026-12-24 | hashtree 口径重申（FO/GD/GP/GZ/HL/HV 段不变）：本线 12:21 CST 实查 scratch super.img 10,196,658,420 B 且短时大小稳定，但未见全六结果登记，大小稳定/部分文件不构成 8/8 或 G-D5 关闭证据；仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关）才记 8/8，FEC 未验，scratch 专有内容不入研究包、不分发 | 阶段报告 V12、[HASHTREE_EXEC_PREP_2026-12-24.md](docs/recovery/HASHTREE_EXEC_PREP_2026-12-24.md) | 未见结果，未关闭，恢复骨干仍未成立 |
| 2026-12-24 | 计数/指针引用纪律再更新：HN 约 12:18–12:19 CST 回归实跑 79/1/9（链接 1229/0，唯一 FAIL 为登记漂移），GR 80/0/9 与证据哈希 55/0/1 只在同步窗口成立、引用带时点、9 项 SKIP 连同 PASS 引用（R-072 结构性复发，含本节追加即再漂移，集成批终局同步）。研究包 HX 版 324 条目/11,248,506 B/`468ad3e5…22e98` 已临时文件+原子改名落盘（消除 0 B 竞写窗口），指针以登记处为准，同卷不满足异地；V10/V11 简报与阶段报告数字已被 V12 取代，不得单独引用。风险计数至少 72 条不变 | 一致性 V10、阶段报告 V12、简报 V12 | 生效 |
| 待定 | 决策队列（顺序不变，承 DB/EJ/EY/FO/GD/GP/GZ/HL/HV 段）：① 候选构建结果→symvers/protected 交集→签名三选一定版（本线 12:21 CST 实查候选目录仍空，不得预称）；② ★备份采集+异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy 二选一与 pstore 三选一先行定版，P-05M 已挂门禁，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。可延后：Mesa M0、中文输入/缩放勾选、只读补采范围（可与 ② 合并授权）、真实公钥注入 | [DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md)、阶段报告 V12 | 等候选结果与用户逐项授权 |

## 2026-12-24 并行 IZ：决策登记 V12（append-only）

> 本节为追加登记，不改写上方历史行。依据：[STAGE_REPORT_V13_2026-12-24.md](docs/STAGE_REPORT_V13_2026-12-24.md)、[BRIEFING_V13_2026-12-24.md](docs/BRIEFING_V13_2026-12-24.md)、[STAGE_REPORT_V14_2026-12-24.md](docs/STAGE_REPORT_V14_2026-12-24.md)、[CONSISTENCY_V12_2026-12-24.md](docs/audit/CONSISTENCY_V12_2026-12-24.md) 及下表各专题。主机侧登记 only，未碰设备；「待决」项不得默认、不得以专题建议或回复模板冒充用户已定版/已授权。探针 NO-GO、产物 UNVERIFIED 禁止刷写不变；登记层完成度不得折算为门禁进度。

| 日期 | 决策 | 依据 | 状态 |
|---|---|---|---|
| 2026-12-24 | 一致性 V12 口径登记：核心路线无新冲突、探针 NO-GO 不变；登记漂移窗口性关闭但结构未关闭（R-072 不关闭），关键路径仍无候选结果，V11 后唯一实质增量为 369 对账完成。汇报件研究包指针指向登记处现行口径、不以内嵌哈希定版，引用纪律不变；看板版本号错位时引用须带文件+版本+时点 | [CONSISTENCY_V12_2026-12-24.md](docs/audit/CONSISTENCY_V12_2026-12-24.md) | 生效（引用纪律） |
| 2026-12-24 | 供给口径推进登记（更正 IL 段「369 token 求交/反向表未做」时点口径，不改历史行）：对账已执行，判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`——SUPPLIED 23 / AMBIG 0 / MISSING 323 / TEMPLATE-INST 10 / PERSIST-ONLY 2 / OUT-OF-SCOPE 11，反向表命中 54/未命中 302，BO §6 满足 4/7（限 vendor/odm）；MISSING 只表示 vendor/odm 内无同名，27 件 onyx 子集预期独立镜像不得宣称真缺失，aw882xx PID monitor 八件全无为新未决（L1/L2 阻塞、L0 静默不受影响）。但独立镜像成员清单+重跑求交、`.mdt` 枚举、PID monitor 供给源、RTP 映射证明与三处分叉未做，对账完成 ≠ 供给闭包，R-070 不关闭；manifest/对账本体是否入研究包由集成线定版，专有内容不转录、不打包分发 | [FIRMWARE_INTERSECTION_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md)、阶段报告 V14 | 对账子项关闭，供给闭包未满足 |
| 2026-12-24 | dropbear 状态重申（GZ/HL/HV/IL 段不变）：EQ-2/EQ-3 逻辑面关闭上限 `SMOKE_LOGIC_ONLY`，S-C pin aarch64 身份未闭合、不是 `SMOKE_PASS_T5`，busybox 真件/pin 件 NSS 面未证；真实钥注入为用户动作，空钥 fail-closed 不变，不得宣称 stage1 SSH 就绪 | [DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)、阶段报告 V13 | EQ-2/EQ-3 逻辑面关闭，T5 开放 |
| 2026-12-24 | hashtree 口径重申（FO/GD/GP/GZ/HL/HV/IL 段不变）：本线约 12:23 CST 实查 scratch super.img 10,196,658,420 B，未见全六结果登记，大小稳定/部分文件不构成 8/8 或 G-D5 关闭证据；仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关）才记 8/8，FEC 未验，scratch 专有内容不入研究包、不分发 | 阶段报告 V13、[HASHTREE_EXEC_PREP_2026-12-24.md](docs/recovery/HASHTREE_EXEC_PREP_2026-12-24.md) | 未见结果，未关闭，恢复骨干仍未成立 |
| 2026-12-24 | 计数/指针引用纪律再更新：IE 约 12:21–12:22 CST 回归实跑 **80/0/9**（链接 1298/0，9 项 SKIP 不折入）为现行实跑口径，证据哈希 55/0/1 只在同步窗口成立、引用带时点（R-072 结构性复发，含本节追加即再漂移，集成批终局同步）。研究包 IO 版 329 条目/11,280,999 B/`2940ef89…f85` 原子落盘，指针以登记处为准，同卷不满足异地；V11/V12 简报与阶段报告数字已被 V13/V14 取代，不得单独引用。风险计数至少 72 条不变 | 一致性 V12、阶段报告 V14、简报 V13 | 生效 |
| 待定 | 决策队列（顺序不变，承 DB/EJ/EY/FO/GD/GP/GZ/HL/HV/IL 段）：① 候选构建结果→symvers/protected 交集→签名三选一定版（本线约 12:23 CST 实查候选目录仍空，不得预称）；② ★备份采集+异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy 二选一与 pstore 三选一先行定版，P-05M 已挂门禁，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。可延后：Mesa M0、中文输入/缩放勾选、只读补采范围（可与 ② 合并授权）、真实公钥注入 | [DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md)、阶段报告 V13 | 等候选结果与用户逐项授权 |

## 2026-12-24 并行 JN：决策登记 V13（append-only）

> 本节为追加登记，不改写上方历史行。依据：[STAGE_REPORT_V15_2026-12-24.md](docs/STAGE_REPORT_V15_2026-12-24.md)、[BRIEFING_V15_2026-12-24.md](docs/BRIEFING_V15_2026-12-24.md)、[STAGE_REPORT_V16_2026-12-24.md](docs/STAGE_REPORT_V16_2026-12-24.md)、[CONSISTENCY_V13_2026-12-24.md](docs/audit/CONSISTENCY_V13_2026-12-24.md)、[CONSISTENCY_V14_2026-12-24.md](docs/audit/CONSISTENCY_V14_2026-12-24.md) 及下表各专题。主机侧登记 only，未碰设备；「待决」项不得默认、不得以专题建议或回复模板冒充用户已定版/已授权。探针 NO-GO、产物 UNVERIFIED 禁止刷写不变；登记层完成度不得折算为门禁进度。

| 日期 | 决策 | 依据 | 状态 |
|---|---|---|---|
| 2026-12-24 | 一致性 V13–V14 口径登记：核心路线无新冲突、探针 NO-GO 不变；V12 后无实质增量、无门禁跨越，登记漂移同步窗口后再次复发（R-072 不关闭），关键路径仍无候选结果。汇报件研究包指针指向登记处现行口径、不以内嵌哈希定版，引用纪律不变；看板版本号错位时引用须带文件+版本+时点 | [CONSISTENCY_V14_2026-12-24.md](docs/audit/CONSISTENCY_V14_2026-12-24.md) | 生效（引用纪律） |
| 2026-12-24 | 供给口径重申（IZ 段不变）：对账判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`——SUPPLIED 23 / AMBIG 0 / MISSING 323 / TEMPLATE-INST 10 / PERSIST-ONLY 2 / OUT-OF-SCOPE 11，反向表命中 54/未命中 302，BO §6 满足 4/7（限 vendor/odm）；MISSING 只表示 vendor/odm 内无同名，27 件 onyx 子集预期独立镜像不得宣称真缺失，aw882xx PID monitor 八件全无（L1/L2 阻塞、L0 静默不受影响）。但独立镜像成员清单+重跑求交、`.mdt` 枚举、PID monitor 供给源、RTP 映射证明与三处分叉未做，对账完成 ≠ 供给闭包，R-070 不关闭；manifest/对账本体是否入研究包由集成线定版，专有内容不转录、不打包分发 | [FIRMWARE_INTERSECTION_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md)、阶段报告 V16 | 对账子项关闭，供给闭包未满足 |
| 2026-12-24 | dropbear 状态重申（GZ/HL/HV/IL/IZ 段不变）：EQ-2/EQ-3 逻辑面关闭上限 `SMOKE_LOGIC_ONLY`，S-C pin aarch64 身份未闭合、不是 `SMOKE_PASS_T5`，busybox 真件/pin 件 NSS 面未证；真实钥注入为用户动作，空钥 fail-closed 不变，不得宣称 stage1 SSH 就绪 | [DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)、阶段报告 V15 | EQ-2/EQ-3 逻辑面关闭，T5 开放 |
| 2026-12-24 | hashtree 口径重申（FO/GD/GP/GZ/HL/HV/IL/IZ 段不变）：本线约 12:25 CST 实查 scratch super.img 10,196,658,420 B，未见全六结果登记，大小稳定/部分文件不构成 8/8 或 G-D5 关闭证据；仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关）才记 8/8，FEC 未验，scratch 专有内容不入研究包、不分发 | 阶段报告 V16、[HASHTREE_EXEC_PREP_2026-12-24.md](docs/recovery/HASHTREE_EXEC_PREP_2026-12-24.md) | 未见结果，未关闭，恢复骨干仍未成立 |
| 2026-12-24 | 计数/指针引用纪律再更新：IE 约 12:21–12:22 CST 回归实跑 **80/0/9**（链接 1298/0，9 项 SKIP 不折入）为现行实跑口径，证据哈希 55/0/1 只在同步窗口成立、本线约 12:25 CST 复跑 54/1/1 漂移复发、引用带时点（R-072 结构性复发，含本节追加即再漂移，集成批终局同步）。研究包 IO 版 329 条目/11,280,999 B/`2940ef89…f85` 原子落盘，指针以登记处为准，同卷不满足异地；V13/V14 简报与阶段报告数字已被 V15/V16 取代，不得单独引用。风险计数至少 72 条不变 | 一致性 V14、阶段报告 V16、简报 V15 | 生效 |
| 待定 | 决策队列（顺序不变，承 DB/EJ/EY/FO/GD/GP/GZ/HL/HV/IL/IZ 段）：① 候选构建结果→symvers/protected 交集→签名三选一定版（本线约 12:25 CST 实查候选目录仍空，不得预称）；② ★备份采集+异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy 二选一与 pstore 三选一先行定版，P-05M 已挂门禁，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。可延后：Mesa M0、中文输入/缩放勾选、只读补采范围（可与 ② 合并授权）、真实公钥注入 | [DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md)、阶段报告 V15 | 等候选结果与用户逐项授权 |

## 2026-12-24 并行 KZ：决策登记 V14（KH/KI 回填，append-only）

> 本节为追加登记，不改写上方历史行。依据：[EFI_VARIABLE_BACKEND_2026-12-24.md](docs/boot-chain/EFI_VARIABLE_BACKEND_2026-12-24.md)（KH）、[PSTORE_EFI_VARS_DECISION_2026-12-24.md](docs/boot-chain/PSTORE_EFI_VARS_DECISION_2026-12-24.md)（KI）。主机侧登记 only，未碰设备；「待决」项不得默认、不得以专题推荐冒充用户已定版/已授权。探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。

| 日期 | 决策 | 依据 | 状态 |
|---|---|---|---|
| 2026-12-24 | EFI 变量标准后端口径更新（取代上方「不得假设变量后端不落盘」中标准后端部分，历史行保留）：本树 onyx 配置下标准 EDK2 变量服务为 RAM 仿真 NV 后端（`PcdEmuVariableNvModeEnable=TRUE`、Reserved=0、Flash NV/FTW PCD 全 0、FV 无 FTW/FVB；64 KiB runtime pool 空库初始化、不读不回写 `uefivarstore`），源码+配置+构建报告三方一致（源码依据，非真机实测）。BDS/`Loader*`/pstore 经标准服务只进 RAM、跨重启不保留。但闭源厂商 DXE 二进制可绕过变量服务直写持久介质，行为仍未知；整机零写入仍未证，H-1..H-4 基线/diff 不取消，无基线记未知/INCONCLUSIVE。候选 FD 验收新增四项静态断言（EmuNvMode=1/Reserved=0/Flash NV·FTW PCD 全 0/FV 无 FTW·FVB），漂移须重做审计；探针观测增补 K-1..K-6 | KH §0/§6/§7 | 生效（表述纪律+构建护栏）；R-068 范围收窄、残余中不变 |
| 待定 | pstore/ramoops 三选一：KI 默认推荐**选 1 双保险** `efi_pstore.pstore_disable=1 pstore.backend=ramoops`（fail-closed，宁可无 pstore 不写变量）；选 2 fail-open 不推荐作首次探针默认；选 3 默认不选。ramoops 仅 console+pmsg、无 dmesg record 为布局预期。放行门禁 KI-1..KI-10：候选 `.config` PSTORE 复核、cmdline exact-token fail-closed 扫描（现扫描器 token 错误/过弱仅 WARN、须收紧）、stage-1 后端/DT/清单/哈希/pmsg 标记、变量基线 diff、`panic=` 定版。**推荐不等于拍板**，用户选择须绑定镜像哈希与 cmdline 后才生效 | KI §0/§5/§6 | 待用户拍板，未定版探针镜像不默认放行；R-069 残余中不变 |
| 待定 | 决策队列（顺序不变，承 JN 段）：① 候选构建结果→symvers/protected 交集→签名三选一定版（本线约 12:35 CST 实查候选目录仍空，不得预称）；② ★备份采集+异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy 二选一与 pstore 三选一先行定版——pstore 现有 KI 推荐选 1 待拍板，P-05M 已挂门禁，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权） | KI、KH、[DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md) | 等候选结果与用户逐项授权 |

## 2026-12-24 并行 LY：决策登记 V15（Mesa KJ 材料回填，append-only）

> 本节为追加登记，不改写上方历史行（追加前 190 行 /
> 61,074 B，SHA256 `ca0fe793…1757`）。依据：
> [MESA_825_BUILD_COST_KJ_2026-12-24.md](docs/nixos/MESA_825_BUILD_COST_KJ_2026-12-24.md)
> （KJ）、[DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md)
> V6 节。主机侧登记 only，未碰设备、未改构建输入；
> 「待决」项不得默认、不得以 KJ 条件式推荐冒充用户已定版。
> 探针 NO-GO、产物 UNVERIFIED 禁止刷写、L0 GPU OUT 冻结不变。

| 日期 | 决策 | 依据 | 状态 |
|---|---|---|---|
| 2026-12-24 | Mesa 825 决策材料更新登记（M0 本身仍待定）：路径 A 为单文件 +28 行 backport、零选项/零依赖，M0 定版后按 DP M1–M3 推进，隔离形态重建面仅 `mesa-onyx` 一包；路径 B 当前无可升目标——2026-12-24 实测 Mesa tag 最高 `mesa-26.3.3`、无 27.x tag、主线 HEAD `afe44173…`，825 只在主线，二手排期（26.3.4 计划 2026-12-30、27.0.0-rc1 计划 2027-01-27）下 B 可用点不早于 2027 年 2 月且须以 tag/pin 实测复核；路径 C（只抬 Mesa src 快照）KJ 不推荐，仅 A 在 G2 因条目面等价性残余失败时重估。KJ 条件式推荐「G2 准备需在 2027 年 2 月前推进则选 A」只登记为材料，**不等于已选 A**，不回复默认暂缓、不物化 overlay | KJ §1/§4/§6、决策队列 V6 | 材料已备齐至可拍板，M0 待用户拍板（A/B/暂缓） |
| 2026-12-24 | Mesa codegen 实证登记（证据等级上限写死）：KJ 对 Mesa 26.3.3 稀疏源码实际执行 freedreno 设备表 codegen——DH diff 抽取哈希与登记逐字一致、`git apply --check` 通过、补丁后 checker PASS_STATIC_ONLY 9/0、生成头 111,161 B（`dbbcf287…e250`）825 记录指向 `__info33`（chip=8/ccu=4/slices=2、VPC 六值内联覆盖实证）、未打补丁负对照无 825；上游原样 `freedreno_dev_info.c`+生成头 x86_64 运行裸/msm id 同命中、patch 探针 NULL、exit 0，aarch64 交叉编译目标文件成立，checker 自测 10/10。stub 头边界下只证明设备表数据/codegen/`dev_id_compare` 语义/字段对齐，**不**证明完整 Mesa 构建、ICD 加载、KGSL 枚举或渲染；未求值 Nix，DH §4 等价性残余仍以 G2 像素校验判定。最小可验证构建四级（L-codegen 已完成→L-eval 待 nix→可选 L-build-proof→L-build-full）登记为选 A 时的执行细节，证明构建产物不得冒充最终包 | KJ §2/§3/§5 | 静态/codegen 面关闭，构建与上机面开放 |
| 待定 | 决策队列（顺序不变，承 KZ 段）：① 候选构建结果→symvers/protected 交集→签名三选一定版（不得预称）；② ★备份采集+异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy 二选一与 pstore 三选一先行定版，P-05M 已挂门禁，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。可延后：Mesa M0（材料见上两行，报 A/B/暂缓只登记该子决策、不连带设备授权）、中文输入/缩放、只读补采范围、真实公钥注入 | [DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md) V6、KJ | 等候选结果与用户逐项授权 |

## 2026-12-24 并行 ML：决策登记 V16（Nix/hashtree/供给口径取代段，append-only，约 12:46 CST）

> 本节为追加登记，不改写上方历史行。主机侧登记 only，
> 未碰设备；本节无新用户决策，「待决」项不得默认、
> 不得以专题结论冒充用户已定版/已授权。探针 NO-GO、
> 产物 UNVERIFIED 禁止刷写不变。

| 日期 | 决策/口径登记 | 依据 | 状态 |
|---|---|---|---|
| 2026-12-24 | Nix 阻塞口径取代：便携 Nix 2.36.1 已落地并求值成功（KV，官方 tarball 哈希与官方 `.sha256` 一致、bwrap bind `tools/nix-kv/` 为规范 `/nix`、不建系统用户/服务）；pin 内 dropbear 求值为 **2026.95 达标**（KF 未证项关闭，attr 路径修正为 `legacyPackages.aarch64-linux.dropbear`）；`nixos/flake.lock` 已落仓（593 B，SHA256 `4495f180…965f`，rev `b0447f79…515c`，narHash 已登记）。不得再以「无 nix/未求值」述阻塞：现阻塞为可写 store 的 xattr 方案、A2 产物获取与 S-C 身份/运行未闭合，`SMOKE_LOGIC_ONLY` 上限、T5 未关闭、空钥 fail-closed 不变。依据 [NIX_ACQUISITION_KV_2026-12-24.md](docs/nixos/NIX_ACQUISITION_KV_2026-12-24.md)。 | KV、MG V19-08 | 生效（表述纪律）；A2/S-C/T5 开放 |
| 2026-12-24 | hashtree 口径取代上方「未见全六结果、仍 2/8」：hashtree **8/8**（EC 六分区+回归两分区真实复算全部 PASS、全量 `PASS_STATIC_ONLY` exit 0，LT 已回填），G-D5 hashtree 部分关闭；`fec_verified=false` 边界保留（FEC 只登记哈希、未复算纠错），G-D5 另一半包内 CRC/MD5 清单仍未关闭、G-D5 不整体关闭；只证同版官方样本内部自洽，不证信任根/U1/ARB/可刷。依据 [HASHTREE_EXEC_RESULT_2026-12-24.md](docs/recovery/HASHTREE_EXEC_RESULT_2026-12-24.md)。 | EC、LT、MG V19-05 | 生效；FEC/CRC-MD5 开放，G-D5 不整体关闭 |
| 2026-12-24 | 供给口径取代旧对账：供给口径更新（IW/LM/LZ）：369 token × 六源 7,102 条合并求交 SUPPLIED 48 / AMBIG 2 / MISSING 296，LZ 将 aw882xx PID 八 token 改判 **SUPPLIED-EMBEDDED 8**（ACF 内嵌 type-0xa monitor 条目 2 条实证，不并入 SUPPLIED 冒充独立文件）后 MISSING **288**，分布 48/2/8/288/10/2/11；onyx 子集 49 项为 SUPPLIED 27 / AMBIG 2 / PERSIST 1 / EMBEDDED 8 / MISSING **11**（WiFi 5+远程 4+lt9611+NV）。R-070 由 4/7 推进至 **6/7 仍未满足**：子集 MISSING 11 归宿、RTP 映射、AMBIG/bd 分叉、mdt 完整性、`/lib/firmware` 布局、未清单化来源未决；供给存在 ≠ 运行时加载。依据 [FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md) §7。 | IW、LM、LZ、MG V19-03 | 生效；R-070 未满足，入包口径待显式定版 |
| 2026-12-24 | 回归口径取代 IE 80/0/9：静态回归现行口径为 KT 约 12:40–12:42 CST 全套 **87 pass / 0 fail / 10 skip**、相对链接 1632/0，取代 IE 80/0/9；10 SKIP（含 env:nix 系回归未接 KV 路径、非 nix 不存在）须连同 PASS 引用、不折入 PASS，计数为时点量、R-072 不关闭。依据 [CI_STATIC_CHECKS.md](docs/ci/CI_STATIC_CHECKS.md) KT 节。 | KT、MG V19-01 | 生效（时点量）；R-072 不关闭 |
| 待定 | 决策队列（顺序不变）：① 候选构建结果→symvers/protected 交集→签名三选一定版（本节实查候选目录仍空，不得预称）；② ★备份采集+异地快照授权（当前唯一需用户拍板项）；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy 二选一与 pstore 三选一先行定版，P-05M 已挂门禁）；④ 第三方 ROM/REC 刷写与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。可延后：Mesa M0、中文输入/缩放、真实公钥注入 | [DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md)、MG V19 | 等候选结果与用户逐项授权 |

## 2026-12-24 并行 NB：决策登记 V17（Nix 链回填，append-only，约 12:58 CST）

- **Nix 链增量（取代 ML「可写 store/A2/S-C 未闭合」口径）**：ME `flake.lock` 落仓并只读求值成功，MM 三修复（删失效 `boot.initrd.systemd.enable`、journald 新名、`loglevel` 去重至单个 7）后断言失败 3→2、余两条均为空钥同根 fail-closed；MD 定版 tmpfs 会话 store（xattr 阻塞根因实查，不伪造移除）；MO dropbear A2 substitute 本体执行成功，身份 `SC_IDENTITY_READY_RUNTIME_NOT_RUN`（pin 2026.95、src 与上游 tarball 967/967 逐文件相同、bundled libtom 排除法成立），**非 `SMOKE_PASS_T5`**，runtime `-V`/`-h`（A4）与 reproducibility（A5）未跑。依据 [FLAKE_FIX_MM_2026-12-24.md](docs/nixos/FLAKE_FIX_MM_2026-12-24.md)、[NIX_WRITABLE_STORE_MD_2026-12-24.md](docs/nixos/NIX_WRITABLE_STORE_MD_2026-12-24.md)、[DROPBEAR_A2_MO_2026-12-24.md](docs/nixos/DROPBEAR_A2_MO_2026-12-24.md)。
- **busybox**：MF 实证 pin 默认动态链接、裸拷不成立；MU 已获取 `pkgsStatic.busybox` 1.37.0 静态件（1 路径 substitute、applet 并集 15/15 缺失 0），但 `grep -E`/`od -An -tx1`/busybox `ip` 语法冒烟未实跑（无 qemu-aarch64），applet 存在 ≠ 语法已证，形态定版归接线批。依据 [BUSYBOX_STATIC_FETCH_MU_2026-12-24.md](docs/nixos/BUSYBOX_STATIC_FETCH_MU_2026-12-24.md)。
- **LSM 待拍板（新）**：MR 实证合并 `lsm=landlock,yama,bpf` 净效果为仅 bpf（+capability）、**SELinux 被禁用**（landlock/yama 未编译、死名静默忽略），非无害默认；候选 A `mkForce ["bpf"]`（与现净效果等效、建议项）/ B `mkForce []` / C `mkForce ["selinux" "bpf"]` 待用户拍板，未代选、未改构建输入，不得保留隐式默认。`root=fstab` 与探针打包禁词冲突，探针 cmdline 须与 stage2 分线定版。依据 [CMDLINE_DEFAULTS_MR_2026-12-24.md](docs/nixos/CMDLINE_DEFAULTS_MR_2026-12-24.md)。
- **无钥残余关闭**：MT 试装发现打包器默认调用可产无钥镜像，MV 已修复为三入口默认 require 唯一钥源、无 opt-out（自测 79/79、变异校验真能失败）；真实钥注入仍为用户动作，空钥 fail-closed 不变。依据 [PACKAGER_DEFAULT_REQUIRE_MV_2026-12-24.md](docs/nixos/PACKAGER_DEFAULT_REQUIRE_MV_2026-12-24.md)。
- **mdt/供给**：LQ 判在表七集（adsp/cdsp/modem/wpss/三 dtb）分段完整、编号跳号对应 `p_filesz==0` 空段，wcnss/slpi/spss1t 六源零供给仍未决；BO §6.4 推进，**R-070 仍 6/7 未满足**，分段完整 ≠ PAS/加载证明。依据 [MDT_COMPLETENESS_LQ_2026-12-24.md](docs/hardware/MDT_COMPLETENESS_LQ_2026-12-24.md)。
- **写面**：LP 闭源 DXE 实为 FV 内 54 件、blackbox/logfs 日志写面新登记，MJ 观测纪律已回填 runbook §12；RAM-only 零写入仍为目标表述、未证，SFN PASS 不替代 P-05M/探针授权。依据 [CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md](docs/boot-chain/CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md)。
- **回归（取代 KT 87/0/10）**：LV/MS 终跑约 12:52–12:56 CST **99 pass / 0 fail / 14 skip**（total 113，链接 1772→1798/0，证据哈希 57/0/1），时点量、SKIP 不折入 PASS、R-072 不关闭。依据 [CI_STATIC_CHECKS.md](docs/ci/CI_STATIC_CHECKS.md) LV 节。
- 三道未跨之门不变：① 候选 symvers CRC + protected 交集（本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍空 0 项，不预称 KMI、签名三选一不得默认）；② ★备份整镜像 + 异地快照（当前唯一需用户拍板项，LSM 为可延后子决策、不连带）；③ 绑镜像哈希的探针单独授权。探针 **NO-GO**、全部产物 UNVERIFIED 禁止刷写不变；本段不授权任何设备动作。依据 [CONSISTENCY_V20_2026-12-24.md](docs/audit/CONSISTENCY_V20_2026-12-24.md) V20-01/03/07/08。

| 待定 | LSM 定版子决策（新登记，不代选）：A `security.lsm = lib.mkForce [ "bpf" ]`（与现净效果等效、MR 建议，SELinux 关闭须记本表）/ B `mkForce [ ]`（回退 selinux permissive+bpf，行为未知）/ C `mkForce [ "selinux" "bpf" ]`（同 B 净效果、意图显式）；无论选哪个不得保留隐式默认，回复「LSM 选 A/B/C」只登记子决策、不连带探针/刷写/②授权 | MR、NA V20-07 | 待用户拍板（可延后） |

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

## 2026-12-25 今晨口径回填（V23 修复，append-only）

FAIL-5 已用官方 clang r510928 清零（3905/3905、kmi-check 6344/6344）；探针 UKI v3（89 件供应商闭包）静态 ACCEPT；★A 集 7/7 整镜像采集+异地 Drive 加密快照完成，残余 B 集内容与 userdata 核心集（中继停滞，等 WiFi/USB）；L1 WiFi 推荐基线 75 件、显示/触控 93 件、音频 63 件、btqca .ko 静态通过；NixOS minimal 断言 2→0、全构建等 aarch64 builder。三门：①KMI CRC 闭合残余签名定版+运行时 ②★残余 B 集+userdata ③探针绑哈希授权未给。探针 NO-GO，UNVERIFIED 禁刷；本节取代此前「候选目录仍空/★为唯一待拍板」口径，历史正文保留不改。决策队列现行：签名三选一（推荐探针/L0 (a)、L1/L2 前定 (b)/(c)）、B 集用户侧备份、userdata WiFi 采集、探针两段各自绑哈希授权、备用公钥、aarch64 builder 来源。

## 2026-12-25 签名定版 (a)（用户拍板，append-only）

用户 2026-12-25 09:49 Asia/Shanghai 定版：**签名选 (a) 保留 protected 表**，适用于探针/L0；L1/L2 前再议 (b) 清表 / (c) 重签。此前工作假设 (a) 转为正式决策，签名三选一在探针/L0 范围关闭。依据 OE 推荐（L0 代价零：89 件供应商闭包 protected 交集 0；rfkill/libarc4 用候选替代件）。残余：CFI/运行时可加载未验，(b)/(c) 决策保留至 L1/L2 前。三门①更新：KMI CRC 闭合 + 签名 (a) 定版，残余仅运行时验证；②★残余 B 集内容+userdata 核心集；③探针绑哈希授权未给。探针 NO-GO，UNVERIFIED 禁刷不变；本节不授权任何设备动作。

## 2026-12-25 探针第一段 FD 授权（用户拍板，append-only）

用户 2026-12-25 11:41 Asia/Shanghai 点选「接受 userdata 残余授权探针第一段」：**授权单次 RAM-only 探针第一段**，载荷 `Mu-onyx-sec-hob-UNVERIFIED.img`（3,645,440 B，SHA256 `64ae5dd9…31178`），零外接介质、观测上限 180 s、不写分区/不切槽/不改 vbmeta/AVB/不重锁；明示接受 userdata 核心集未备份残余及 R-033/ramdisk-FDT/观测返回/整机零写未证风险。B 集已加密上 Drive 私有，不再残余。**仅第一段单次，第二段 UKI 另行授权**；用户暂无电脑/U盘，执行待有主机时，现场须勾 P-05M/06/07/08，载荷哈希或设备状态重大变化授权作废重确认。执行包 [PROBE_STAGE1_FD_EXECUTION_PACKAGE_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_FD_EXECUTION_PACKAGE_2026-12-25.md)。三门③更新：第一段已授权待执行，第二段未授权；探针未执行，UNVERIFIED 禁刷不变。

## 2026-12-25 LSM/SiPolicy/pstore 定版（用户拍板，append-only）

用户 2026-12-25 11:59 Asia/Shanghai 点选「按推荐定版LSM/SiPolicy/pstore」：**LSM 选 A 显式 bpf-only**（探针与 stage2 同选；探针下次重组 cmdline 加 `lsm=bpf` 并重新登记哈希，第二段授权绑新哈希，第一段 FD 授权不受影响）；**SiPolicy 探针期选 A 介质纪律**（P-04 已按 A 冻结，B 禁用回调补丁留 FD 下次重建顺带落、A 降为纵深防御）；**pstore 双 guard 定版** `efi_pstore.pstore_disable=1 pstore.backend=ramoops`（fail-closed，UKI v3 cmdline 已含双 token，定版不改镜像不换哈希；`panic=` 秒数第二段授权前附带确认）。依据 [LSM_ABC_DECISION_2026-12-25.md](docs/nixos/LSM_ABC_DECISION_2026-12-25.md)（SHA256 `093ab926…1433`）、[SIPOLICY_PSTORE_DECISION_2026-12-25.md](docs/boot-chain/SIPOLICY_PSTORE_DECISION_2026-12-25.md)（SHA256 `407b65b4…80ed`）。三项均不阻塞已授权第一段 FD（零介质、无内核）；**本节不改现镜像哈希、不授权第二段、不授权任何设备动作**。三门不变：①KMI CRC 闭合+签名 (a) 定版残余运行时；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权。探针 NO-GO，UNVERIFIED 禁刷。

## 2026-12-25 决策日志漂移回填（append-only）

> 本节补登记 13:18 定版复核指出的漂移，历史正文不改；
> 依据 [DECISION_LOG_FINALIZED_RECHECK_2026-12-25.md](docs/audit/DECISION_LOG_FINALIZED_RECHECK_2026-12-25.md)、
> [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md)。
> 主机侧登记 only，未碰设备；本节不新增技术定版、
> 不授权任何设备动作。

- **研究包分享规则（用户 2026-12-25 12:22 Asia/Shanghai
  拍板，补登记）**：用户点选「以后更新包都可直接发」，
  研究包更新版可直接分享给伊蕾娜分担、无需每次确认，
  已存为该连接的 standing sharing rule；整包为内部资料、
  不公开转发，UNVERIFIED 产物不外传、不用于刷机。此为
  协作规则非技术决策，不改变三门与探针授权边界；
  分享范围如需调整由用户再定，现行规则不变。
- **历史决策队列取代口径**：日志内多节历史「决策队列」
  （候选目录仍空、★为唯一待拍板、签名三选一待定等）
  已被 2026-12-25 尾三节（签名 (a) 09:49、探针第一段
  11:41、LSM/SiPolicy/pstore 11:59）与本节取代，引用
  须以尾节+待拍板清单为准，不得单独引用早期队列称待决；
  风险计数以唯一编号 22 个为准，不得称登记 72 条。
- **无新增定版确认**：11:59 后至本节，除上列分享规则外
  无新增用户技术拍板；下午草案/清单/复核（Mesa overlay、
  双钥 v5、builder 清单、U2 草稿、battery-guard 等）均
  未接线、未发送、未注册，不构成定版。待拍板 A–E 共
  13 项与推荐不变（14:27 复核），推荐不等于定版。
- 三门不变：①KMI CRC 闭合+签名 (a) 定版残余运行时；
  ②★残余 userdata 核心集；③探针第一段已授权待主机
  执行、第二段绑 v4 哈希未授权。探针 NO-GO，全部产物
  UNVERIFIED 禁刷；本回填待下批批量记账入研究包。

## 2026-12-26 Mesa M0 选 A 定版（用户批准，append-only）

用户 2026-12-26 00:23 Asia/Shanghai 说「你按你自己推荐的来」，批准推荐路线：**Mesa M0 选 A 最小适配**（pin Mesa 26.3.3 单文件 +28 行 backport 补 Adreno 825 设备表，不等含 825 的 release 整 pin 升级；pin 含条目后删补丁）。接线形态按 [MESA825_WIRING_PREP_2026-12-26.md](docs/hardware/MESA825_WIRING_PREP_2026-12-26.md)：独立模块 `nixos/modules/mesa-onyx-graphics.nix` + 独立 host `onyx-graphics`，不进 onyx-minimal、不污染 builder 首验基线 drvPath。构建验证走 nixbuild.net 免费额度（不绑卡、额度纪律见首验结果）。边界：构建成功只证 Mesa 可编译，不证 Turnip 枚举/渲染，GPU 真机验证仍为后续门；产物 UNVERIFIED 禁刷，探针 NO-GO 不变；本节不授权任何设备动作。

## 2026-12-26 U-Boot 升首启主线定版（用户确认，append-only）

用户 2026-12-26 09:59 Asia/Shanghai 说「把这个项目当成真的就行，我这边已经有人复现成功了」，确认 HakiOS onyx 按真机已复现成功对待：**U-Boot 路线升为首启主线**（RAM-only booti 入口），Mu-Silicium EDK2 保留常驻双系统形态，双轨不押注替代、EDK2 不停线。公开证据仍自述级（本地与伊蕾娜独立核查：无原始日志/视频、无第三方公开实证），用户确认不写成公开实证；自有真机证据仍缺。主机侧推进：U-Boot 构建（第三方源码构建须隔离+批准）、booti 打包草案、x0 FDT 转交自研。依据 [UBOOT_MAINLINE_PREP_2026-12-26.md](docs/boot-chain/UBOOT_MAINLINE_PREP_2026-12-26.md)。本节不授权任何设备动作，探针 NO-GO、产物 UNVERIFIED 禁刷、三门不变。
