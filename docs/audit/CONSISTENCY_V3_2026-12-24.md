# ONYX-LINUX 一致性审计 V3（V2 后并行批 + 设备采集回填）

- 日期：2026-12-24（Asia/Shanghai），审计时点约 11:51 CST。
- 性质：主机侧只读审计；未碰设备、未 ADB/Fastboot、未刷写、未改共享看板与历史正文。本文件为新增审计，判定以最新专门报告与最新追加段为准。
- 范围：[CONSISTENCY_AUDIT_V2.md](../CONSISTENCY_AUDIT_V2.md) 之后落盘的并行文档（硬件/NixOS/恢复/启动链专题、回归接线 AU–CB、面板身份 CL、设备只读采集 CE 与口径回填 CP 等），与根目录状态/索引/风险/决策/构建/证据文档互核。
- 审计时点快照（并行线仍在落盘，引用须带时点）：排除 `backups/research/firmware/edk2/artifacts` 后 Markdown 117 份、约 17,045 行（V2 时 72 份/9,920 行）。本线未复跑全套回归以免与并行接线/哈希登记冲突；最新实跑口径引 CB 线 2026-12-24 11:47 CST 记录：**70 pass / 0 fail / 4 skip、相对链接 336 条 0 断裂**（[CI_STATIC_CHECKS.md](../ci/CI_STATIC_CHECKS.md) CB 节）。其后新文档已改变链接总数，集成批须复跑后才可引用新计数。

## 1. 总体结论

核心路线仍一致，未发现推翻路线的新冲突：R-001、vendor ACK r15/GKI + 原厂模块、DT 单发布禁 ACPI 双发布、RAM-only 优先、L0 冻结、super/整槽禁区、官方包唯一恢复骨干、第三方 REC 仅辅助、CN/Global 不混用、产物 UNVERIFIED 禁止刷写、探针 NO-GO。

V2 的 12 条滞后中，基线/KMI 样本侧/固件文件级/面板节点身份/super 块设备大小等**事实层已大半关闭**；V3 的主要问题转为三类：

1. **索引与流水再次滞后于并行产出**（V2-10 复发且量级更大）；
2. **新证据推翻了两条旧推论的表述**（super「1.46 GiB 未分配/lpdump 疑误读」、RAM-only「什么都没写」前提），旧表述仍散落在入口文档中段；
3. **若干新专题结论尚未进入决策/风险/门禁登记**（SiPolicy 回调、EFI 变量写入面、Gallium 无 KGSL 后端、dropbear 版本门），只存在于专题文档内，探针/构建集成时易漏。

## 2. 冲突/滞后清单

| 编号 | 主题 | 旧/冲突表述 | 新定版 | 判定与建议 |
|---|---|---|---|---|
| V3-01 | 索引覆盖复发 | [RESEARCH_INDEX.md](../../RESEARCH_INDEX.md) 补收段称覆盖缺漏 0（补收时点）；[EVIDENCE_INDEX.md](../../EVIDENCE_INDEX.md) 只追加到 CL 面板行；[CHANGELOG.md](../../CHANGELOG.md) 止于 CL 批 | 审计时点 RESEARCH_INDEX 未收 45 份（不计其自身），含设备采集、super metadata、vbmeta 链、hashtree、SiPolicy、EFI 变量面、ramoops、固件闭包、Turnip/Gallium/Zink、触摸三件套、热管理等；CHANGELOG 未记 CP/CB 及同期专题 | **当前最大可发现性风险。** EVIDENCE_INDEX 本为选择性入册、不要求全覆盖，但证据级新件（设备采集包、vbmeta 链、super metadata）未入册属真缺口。建议集成批一次性补收索引+CHANGELOG 批量补记，不逐线改共享文件 |
| V3-02 | super 口径推翻 | PROJECT_STATUS 并行 T 段、RESEARCH_INDEX 当前口径段、RISK_REGISTER 并行 L 段：LP maximum 约 10.99 GiB、A 槽求和约 9.53 GiB、约 1.46 GiB 未分配、lpdump 7.5 GiB「疑误读」 | 本机实测（[DEVICE_COLLECTION_2026-12-24.md](../evidence/DEVICE_COLLECTION_2026-12-24.md)、[SUPER_METADATA_2026-12-24.md](../hardware/SUPER_METADATA_2026-12-24.md)）：块设备 11,811,160,064 B = 11.0 GiB 关闭子项；metadata 8,053,063,680 B = 7.5 GiB 为本机真实值且内部自洽，尾部 3.5 GiB 未被 metadata 覆盖、成因未知；R-004 不整体关闭、PL-02 未满足 | 旧「1.46 GiB」与「疑误读」**已作废，不得再引用**；误用对象更新为尾部 3.5 GiB + 组内约 67 MiB（R-066 加强，CP 段已回填 PROJECT_STATUS/TASK_BOARD/RISK_REGISTER）。RESEARCH_INDEX 中段仍为旧口径，补收时须加取代指针。另 CE 记组内余量约 67 MiB、CF 记声明域内约 62 MiB，口径（extent 求和差 vs 末端差）须在集成批统一标注，避免两个数字并行引用 |
| V3-03 | 面板身份残留旧行 | RESEARCH_INDEX/EVIDENCE_INDEX 的 dtbo 行、DRIVER_MATRIX 显示行、DESKTOP_UPDATE、TOUCH_CALIBRATION 仍写「本机双供身份未知」 | 本机面板节点定版 `o10u_42_02_0a`（`panel_id=1`、`cell_id=<panel-cell-id>`，三字段互证，[PANEL_IDENTITY_2026-12-24.md](../hardware/PANEL_IDENTITY_2026-12-24.md)）；tm/csot 对应、触摸固件选择、strap 电平、DDIC 仍未知 | 面板分句已由 CL/CP 追加段取代，旧行仅作历史时点；引用身份以追加段为准。DRIVER_MATRIX 哈希已登记（本审计复算 `8cf9aaa9…` 与 EVIDENCE_INDEX 一致），改写须与哈希登记同批，勿单独改 |
| V3-04 | 回归/链接计数多口径 | PROJECT_STATUS/TASK_BOARD 并行 T 段与 RESEARCH_INDEX 记 54/0/2、链接 168；STAGE_REPORT V2 记 53/0/2、链接 157；EVIDENCE_INDEX BY 行记 68/0/3 | CB 线 11:47 实跑 70/0/4、链接 336（新增 mdt/thp 自测 PASS + mdt 真实供给 SKIP） | 属时点快照不冲突，但**当前口径只有 70/0/4**；54/53/68 引用必须带时点。SKIP 由 2→4 的增项（固件包 SKIP-LARGE、mdt 真实供给）不得折入 PASS 叙述。静态/合成 PASS 仍非构建/启动/KMI/恢复验证 |
| V3-05 | 候选 ACK 构建仍无结果 | [BUILD_MATRIX.md](../../BUILD_MATRIX.md) V7 行仍写「内核未构建、KMI CRC 门禁未跑」、顶部称 V2 为当前唯一候选、状态汇总称工具链缺失不能执行 V3–V5 | 候选构建已批准进行中，但审计时点 `artifacts/kmi-candidate-2026-12-24/` 仍为空，无 stock/fragment symvers、无 protected 两表；UEFI 侧实际候选已是 SEC HOB 代（V6b 追加行），工具链缺失表述已被 V6a/V6b 构建取代 | KMI 门状态不变：样本侧 PASS、候选侧未证、不得预称。BUILD_MATRIX 顶部/V7 行滞后于其自身追加行，集成批应追加当前口径段（候选构建状态、V6b 为当前 FD 候选、SBOM §7 回填待办），不改历史行 |
| V3-06 | 固件供给侧未闭包 | 专题文档已齐需求侧：369 个文件名 token（[FIRMWARE_CLOSURE_2026-12-24.md](../hardware/FIRMWARE_CLOSURE_2026-12-24.md)）、mdt 分段契约与对账脚本自测 22/22、hashtree 剩余 6 分区复算设计 | `firmware/vendor-odm-manifest.tsv` 审计时点不存在，vendor/odm 供给清单未落盘；mdt 真实对账在回归中记 SKIP；hashtree 仅 2/8 复算、6/8 为设计；vbmeta 链（[VBMETA_CHAIN_2026-12-24.md](../recovery/VBMETA_CHAIN_2026-12-24.md)）关闭 G-D5 的逐分区哈希链部分，但 RECOVERY_STATUS/EVIDENCE_INDEX 未回填 | 「需求清单齐」≠「供给满足」，不得宣称固件闭包/分段闭包/hashtree 全过。W 线清单落盘后须按 BO/BV 契约跑对账并回填恢复状态；在此之前 L0 远程处理器 OUT、恢复骨干「文件级就绪未成立」不变 |
| V3-07 | RAM-only 零写入前提弱化 | 探针手册/清单与多份文档以「RAM-only = 什么都没写」为前提 | 三条写入面新登记：SiPolicy 文件系统回调在 `ENABLE_SECUREBOOT=0` 时仍注册，特定卷组合下可删 `SiPolicy.p7b`（[SIPOLICY_CALLBACK_2026-12-24.md](../boot-chain/SIPOLICY_CALLBACK_2026-12-24.md)）；EDK2 变量写入者 V-1..V-9 后端持久性未知（[EFI_VARS_SURFACE_2026-12-24.md](../boot-chain/EFI_VARS_SURFACE_2026-12-24.md)）；内核 `EFI_VARS_PSTORE=y` 默认启用可写 EFI 变量（[RAMOOPS_2026-12-24.md](../boot-chain/RAMOOPS_2026-12-24.md)） | **探针门禁新增前置**：介质纪律 vs 禁用回调补丁二选一、pstore 三选一、变量面 H 项复核，须在探针授权前定版并记 DECISION_LOG；现 DECISION_LOG（17 行）未收此三项。NO-GO 不变，但「零写入」表述此后只能作目标、不能作已证事实 |
| V3-08 | GPU 用户态路线修正 | DRIVER_MATRIX/GPU_OFFLINE 仍写裸 id 匹配待验、可能需 yupei 一行补丁；桌面文档留有 Gallium 原生 GL 备选表述空间 | 裸 id `0x44030000` 经通配 fuse-id 匹配主线 825 条目，补丁不再必需（源码依据，[TURNIP_ID_2026-12-24.md](../hardware/TURNIP_ID_2026-12-24.md)）；上游 Gallium 无 KGSL 后端，GL 维持 Zink→Turnip（[GALLIUM_ID_2026-12-24.md](../hardware/GALLIUM_ID_2026-12-24.md)、[ZINK_ROUTE_2026-12-24.md](../hardware/ZINK_ROUTE_2026-12-24.md)） | 旧「可能需补丁/Gallium 备选」降级为历史表述；残余为运行时 chip_id 低字节、pin 版 Mesa 复核、GMU 固件/zap。L0 GPU OUT 冻结不变，源码匹配 ≠ 渲染已验证 |
| V3-09 | fragment 口径 | [ACK_FRAGMENT.md](../kernel/ACK_FRAGMENT.md) 顶部/§2 仍以 8d05 为基线、TMPFS 三项 pin「无风险」 | 追加段已修正：基线 r15、7 新增 + 1 pin，`TMPFS_XATTR/TMPFS_POSIX_ACL` 样本为关降级普通新增，处置预登记（保留出 symvers、mismatch 二分） | 引用 fragment 风险以追加段为准，顶部仅历史。候选构建输入冻结未改是对的；构建结果出来后按预登记处置，不临场改口径 |
| V3-10 | 恢复状态顶部滞后 | [RECOVERY_STATUS.md](../../RECOVERY_STATUS.md) §4/§6 仍写官方包「T1 线索未升级、未下载」、演练未产出 | 官方包已核验下载（文件级就绪）、恢复演练纸面 S1–S8 已完成、vbmeta 哈希链已离线核对（hashtree 6/8 待复算）；设备采集只有启动链/敏感分区哈希、无整镜像 | 以文末追加段 + 专题为准；「文件级就绪」仍 ≠ 恢复成立：★备份、异地、ARB 设备侧、逐分区与本机字节比对、真实恢复演练均缺。哈希登记不得误读为备份满足 |
| V3-11 | 研究包哈希漂移 | CHANGELOG P 行记研究包 10,073,982 B、SHA256 `81a6ff97…`；EVIDENCE_INDEX 以「SHA256 见 CHANGELOG」指向该行 | 审计时点实测 `onyx-linux-research-2026-12-24.tar.gz` 为 10,815,889 B、SHA256 `876089ce…`（并行重打包后未回填） | 指针已断：引用研究包必须用实测大小/哈希并带时点；集成批重打包后同批回填 CHANGELOG/EVIDENCE_INDEX，避免自引用。研究包仍为同卷快照，不满足异地门禁 |
| V3-12 | 风险计数与新观察登记 | [RISK_REGISTER.md](../../RISK_REGISTER.md) 顶部仍「共 63 条」；CP 段新观察（电池不自洽、COW 时变、面板定版）以「不新增编号」登记 | 实际至少 66 条（R-064 残余高）；SiPolicy 回调、EFI 变量面、pstore 默认启用、super 尾部成因等新风险面散在专题，未编号也未明确父条映射 | 计数口径以「至少 66」为准，顶部 63 为历史。建议集成批决定：新风险面或编号（R-067 起）或显式挂父条（R-034/R-051 等）并在登记中列映射，防重复计权也防漏计；最高残余集合（R-034/R-051/R-055/R-064/R-033 + 恢复未成立）暂不变 |
| V3-13 | 设备采集证据等级 | 采集包带来槽位/版本/面板/电池/COW/super 等本机值，易被当作静态定版 | 采集为 2026-12-24 11:39 快照：电量 74%、COW `none`、userdata 可用约 246.51 GiB（报告值、无独立原始文件）均为时变/报告值；boot indicator `unknown slot` 与槽位 `_a` 并存；`charge_full` 6479 mAh 与循环 5/健康 Good 不自洽 | 静态项（版本同版、面板节点、super 块设备、电池型号/设计容量）可作基线；时变项探针当天复测、非 `none` 即停；不得宣称电池衰减或据此标定 battery-guard；U1 逐分区字节等同、ARB、strap 电平、供应商/DDIC 仍开放 |

## 3. 数字与哈希复核（一致项）

- KMI：925 条 .ko、必需集 3905/3905、kmi-check 6344/6344、protected 351/unsigned 4189，各文档一致；候选侧无新数字，未被任何文档预称通过。
- 设备采集：包 SHA256 `33b999da…`、包内证据 13/13 OK，CE/CL/CP 三处引用一致；super 算术 11,811,160,064 − 8,053,063,680 = 3,758,096,384 B = 3.5 GiB 自洽。
- 登记哈希抽查：DRIVER_MATRIX `8cf9aaa9…`、STAGE_REPORT `4dba5bda…`、CI_STATIC_CHECKS `b6324c63…`、`run-static-checks.py` `da785297…` 与 EVIDENCE_INDEX 登记一致（审计时点实算）。
- FD 三代哈希、14/14 静态验收、UNVERIFIED 标注在 BUILD_MATRIX/EVIDENCE_INDEX/PROJECT_STATUS 追加段一致。
- L0 冻结、stage1 dropbear :2222 / NCM 172.16.42.1/24、ESP 1 GiB + linux 64 GiB 设计值，专题与决策日志一致；dropbear `-D` 语义已核对（[DROPBEAR_KEYS_2026-12-24.md](../nixos/DROPBEAR_KEYS_2026-12-24.md)），但 ≥2025.87 版本门为新增硬条件，接线批须断言，未进入 DECISION_LOG 前易漏（并入 V3-07 同类问题）。

## 4. 证据等级提醒

1. 设备采集是本机只读快照，等级高于离线样本推论，但只覆盖采集项与采集时刻；哈希清单不等于镜像备份。
2. vbmeta 链/hashtree 2/8 为离线样本内部一致性，不是设备信任根证据；ARB 设备侧未核。
3. Turnip/Gallium 结论为 Mesa 主线源码依据，pin 版本须复核；运行时 chip_id 与渲染正确性零验证。
4. 回归 70 pass 为静态/合成检查；其中 mdt 真实供给、固件包大文件复算为 SKIP，不得叙述为已验。
5. 触摸校准/拟合/回放、热管理、输入杂项等专题均为离线/设计/合成层，Linux 功能验证仍为零，L0 OUT 项不因专题完成而自动入选。

## 5. 建议的最小同步动作（集成批，不改历史正文）

1. RESEARCH_INDEX 补收 45 份 + 当前口径段更新（super 新口径、回归 70/0/4、面板定版）；EVIDENCE_INDEX 入册设备采集/vbmeta/super metadata 并修正研究包指针；CHANGELOG 批量补记 CP/CB 与同期专题、回填研究包实测哈希。
2. DECISION_LOG 追加：SiPolicy 二选一、pstore 三选一、dropbear 版本门、Gallium/Zink 路线降级表述（或明确挂接既有决策行）。
3. RISK_REGISTER 顶部计数指针 + 新风险面编号/父条映射决定（V3-12）。
4. BUILD_MATRIX 追加当前口径段（V6b 当前候选、候选 ACK 待结果、工具链表述取代）；RECOVERY_STATUS 追加 vbmeta/演练/采集哈希回填段。
5. 候选 ACK 结果落盘后，按既定标准（两版 symvers + protected 两表）同步 PROJECT_STATUS/TASK_BOARD/BUILD_MATRIX/SBOM/EVIDENCE_INDEX，并定版签名三选一。

## 6. 未发现冲突的核心结论

R-001 与属性伪装纪律（采集包再实证 SUSFS 伪装 uname/cmdline）、vendor 路线与 r15 基线、DT 单发布、RAM-only 优先（零写入目标不变、实现面新增门禁）、super/整槽禁区（尾部 3.5 GiB 同禁）、L0 冻结、官方包唯一恢复骨干、第三方 REC 辅助、CN/Global 不混用、generation 回滚边界、UNVERIFIED 产物禁止刷写、探针须 ★备份 + 异地 + 绑哈希单独授权——新旧文档一致，探针 NO-GO 不变。
