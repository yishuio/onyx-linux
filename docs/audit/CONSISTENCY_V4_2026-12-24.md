# ONYX-LINUX 一致性审计 V4（V3 集成批后 + 官改系统说明）

- 日期：2026-12-24（Asia/Shanghai），审计时点约 12:01 CST。
- 性质：主机侧只读审计；未碰设备、未 ADB/Fastboot、未刷写、未改共享看板与历史正文。本文件为新增审计，判定以最新专门报告与最新追加段为准。
- 范围：[CONSISTENCY_V3_2026-12-24.md](CONSISTENCY_V3_2026-12-24.md)（约 11:51 CST）之后落盘的集成批与并行专题——索引补收 DA、决策/风险 V3 登记 DB、构建/恢复 V3 段 DG、状态 V3 段 DM、证据哈希同步 DN/DY、研究包重打包 DO、回归接线 DF/DJ/DR 等、Mesa 回移草案与 overlay 落地设计、staging 模板/物化、启动链哈希比对与区段采集清单、hashtree 执行准备、dtbo 热区/reserved 补扫、desktop host 与输入/缩放材料、OTA 解析器与参考名单——与根目录状态/索引/风险/决策/构建/证据文档互核；并纳入用户 2026-12-24 11:59 CST 的新说明（见 V4-01）。
- 审计时点快照（并行线仍在落盘，引用须带时点）：排除 `backups/research/firmware/edk2/artifacts` 后 Markdown 139 份、20,965 行（V3 时 117 份/约 17,045 行；本文件落盘后为 140 份）。本线未复跑全套静态回归以免与并行接线竞写；最新文档化实跑为 DR 线 2026-12-24 11:59 CST 首跑 **74 pass / 1 fail / 7 skip、相对链接 640 条 0 断裂**（[CI_STATIC_CHECKS.md](../ci/CI_STATIC_CHECKS.md) DR 节），唯一 FAIL 为当时证据哈希登记漂移；文中「预期 75/0/7」为推算、**尚未见复跑实测登记**，不得当作已实跑口径引用。本线另只读复跑 `scripts/check-evidence-hashes.py`：**48 PASS / 1 FAIL / 1 SKIP**，FAIL 为 `scripts/run-static-checks.py` 登记哈希再次漂移（登记 `f0cc2986…` vs 实算 `9807139a…`），SKIP 为 10.78 GB 专有固件包 SKIP-LARGE 未复算。

## 1. 总体结论

核心路线仍一致，未发现推翻路线的新冲突：R-001、vendor ACK r15/GKI + 原厂模块、DT 单发布禁 ACPI 双发布、RAM-only 优先（零写入为目标表述）、L0 冻结、super/整槽禁区、官方包唯一恢复骨干、第三方 REC 仅辅助、CN/Global 不混用、产物 UNVERIFIED 禁止刷写、探针 NO-GO。

V3 的 13 条中，**登记层大半已关闭**：索引补收（V3-01 主体）、决策/风险登记（V3-07/V3-12，新增 R-067..R-072）、构建/恢复/状态 V3 追加段（V3-05/V3-10 的表述滞后）、研究包指针（V3-11，DO/DY 同步后实测与登记一致）。V4 的主要问题转为四类：

1. **用户新说明尚未入档**：本机为官改系统（只改很少、底层与官方通用）可解释 super metadata 形态，但全仓 Markdown 尚无此记录，旧「成因未知/形态像重建」表述与用户说明并存未对账（V4-01）；
2. **计数与登记哈希再次漂移**（V3-04/V3-11 的同类问题以新形态复发：回归多口径、证据哈希 1 FAIL）；
3. **关键路径仍无结果**：ACK 候选目录与 vendor/odm 供给清单审计时点仍为空/不存在，新专题（Mesa/staging/desktop/OTA 工具层）易被误读为门禁推进；
4. **新专题子项关闭未回填决策/风险/状态**（dtbo 热区/reserved、启动链区段哈希、hashtree 执行准备），与 V3 时同类、量级较小。

## 2. 冲突/滞后清单

| 编号 | 主题 | 旧/冲突表述 | 新定版/实查 | 判定与建议 |
|---|---|---|---|---|
| V4-01 | 官改系统说明未入档（super 成因） | [SUPER_CAUSE_2026-12-24.md](../hardware/SUPER_CAUSE_2026-12-24.md) 排名「非官方 metadata 重建」为首选理论假设、成因未证；PROJECT_STATUS DM 段、DECISION_LOG、RISK_REGISTER 均记「尾部成因未知、不得指认」；审计时点全仓 Markdown 检索「官改」零命中 | 用户 2026-12-24 11:59 CST 说明：super 形态「可能是因为我是官改系统的原因……只修改了很少的东西，底层仍然与官方系统通用」 | **成因解释层更新、门禁层不变。** 官改（官方底包小改）与 7.5 GiB metadata 声明、动态分区普遍缩小、启动链整分区哈希与官方包不等（V4-08）相容，是目前最可能的成因说明，证据等级为用户确认的系统来源说明，非工具/时点/逐项改动清单的实证。由此：①「底层与官方通用」支持同版本官方样本作为 KMI/DT/驱动离线基线的相关性，但**不等于逐字节等同**，U1、逐分区比对、ARB 仍开放，小改恰是差异的可能来源；② 尾部 3.5 GiB 与组内余量禁用、不得改 metadata 扩域、R-004 不整体关闭、PL-02 未满足，全部不变；③ OTA 评估须新增一问：官改系统接受官方 OTA 的路径与 metadata 扩域行为未知，不得假设与纯官方一致。建议集成批把本说明 append-only 记入 DEVICE_COLLECTION/SUPER_CAUSE 追加段与状态/风险口径，取代「成因完全未知」为「官改小改为用户说明的最可能成因、改动清单未证」 |
| V4-02 | 回归计数多口径（V3-04 复发） | PROJECT_STATUS DM 段、TASK_BOARD DM 段、STAGE_REPORT V3 记 70/0/4（11:47 CST）；CI 文档 DF 节预期 71/0/5、DJ 节首跑 72/1/6 预期 73/0/6、DR 节首跑 74/1/7 预期 75/0/7 | 最新文档化实跑为 DR 首跑 74/1/7（11:59 CST，链接 640 条 0 断裂），唯一 FAIL 为证据哈希登记漂移；75/0/7 仅为同步后预期，未见复跑登记 | 属时点快照不冲突，但**当前可引用口径只有「74/1/7 首跑 + 预期 75/0/7 待复跑确认」**；70/0/4 引用必须带 11:47 时点。SKIP 增至 7（固件包 SKIP-LARGE、mdt 真实供给、hashtree 真实六分区、calibration 真实录制、OTA 真实样本等）均不得折入 PASS。集成批复跑后同批更新状态看板计数，避免预期值被当实测传播 |
| V4-03 | 证据哈希登记再次漂移（R-072 未关闭） | DN/DY/DR 多次同步后证据哈希曾达 48 PASS / 0 FAIL / 1 SKIP | 本线 12:01 CST 只读复跑为 48 PASS / **1 FAIL** / 1 SKIP，FAIL 为 `run-static-checks.py` 登记 `f0cc2986…` vs 实算 `9807139a…`（并行接线续改脚本所致） | 漂移机制与 V3 时相同：接线线改脚本/CI 文档后登记未同批同步。哈希吻合只证登记与字节一致，此 FAIL 不推翻任何专题结论，但使「证据哈希 PASS」表述在同步前不成立。建议接线收尾纪律落到实处：改 `run-static-checks.py`/CI 文档的线在同一批更新 EVIDENCE_INDEX 登记并复跑；R-072 残余低、不关闭 |
| V4-04 | 索引覆盖再次滞后（V3-01 小复发） | DA 补收段称覆盖缺漏 0（补收时点）；DY 追加研究包指针 | 审计时点 RESEARCH_INDEX 未收 11 份（不计其自身）：`docs/ci/EVIDENCE_HASH_CHECK.md`、BOOT_CHAIN_HASH_COMPARE、BOOT_HASH_COLLECT、THERMAL_DTBO、RESERVED_DTBO、DESKTOP_HOST、INPUT_SCALE、MESA_OVERLAY_LANDING、STAGING_TEMPLATE、HASHTREE_EXEC_PREP、`patches-draft/mesa-825-backport.md` | 量级远小于 V3 的 45 份，属并行落盘的正常滞后；其中启动链哈希比对、dtbo 两补扫为证据级新件，宜优先入册。CHANGELOG 止于 DO/DY 节，同期专题（Mesa/staging/desktop/OTA/dtbo 补扫）未批量补记。建议下一集成批一次性补收，不逐线改共享文件 |
| V4-05 | 关键路径仍无结果 | 状态 DM 段已登记候选/供给无结果；其后 Mesa、staging、desktop、OTA 等工具/设计专题密集落盘，易被误读为整体推进 | 审计时点实查：`artifacts/kmi-candidate-2026-12-24/` 仍为空（无 symvers、无 protected/unprotected 两表）；`firmware/vendor-odm-manifest.tsv` 仍不存在（W/J 供给清单未落盘，mdt 真实对账 SKIP） | 三道未跨之门（候选 symvers+protected 交集、★备份+异地、绑哈希探针授权）与供给未闭包（R-070）**全部不变**。工具层/设计层完成度不得折算为 KMI、供给、恢复或探针门禁进度；汇报时须把关键路径无结果与专题进展分开陈述 |
| V4-06 | Mesa 825 表述范围须收窄 | DECISION_LOG V3「Turnip 设备识别」行记「yupei 一行补丁不再必需」；DRIVER_MATRIX/GPU_OFFLINE 旧行仍留「可能需补丁」 | pin Mesa 26.3.3 设备表 86 条无 825、checker FAIL 6/3（[MESA_PIN_2026-12-24.md](../nixos/MESA_PIN_2026-12-24.md)）；回移草案单文件 +28 行、三处适配，/tmp 试打后 checker PASS_STATIC_ONLY 9/0（[mesa-825-backport.md](../../patches-draft/mesa-825-backport.md)）；落地契约定版「一个补丁、零选项改动」，M0 路径 A 回移 vs B 整 pin 升级待决（[MESA_OVERLAY_LANDING_2026-12-24.md](../nixos/MESA_OVERLAY_LANDING_2026-12-24.md)） | 「补丁不再必需」只对含 825 条目的 Mesa 主线成立，对 pin 26.3.3 不成立——决策行引用时必须带版本范围，否则与 CM/DH/DP 冲突。等价性残余（主线属性组演进未回移）、运行时 chip_id patch 字节、GMU/zap 均未关闭；checker PASS 只关设备识别逻辑面。选 A 须 DECISION_LOG 明示理由变更，L0 GPU OUT 不变 |
| V4-07 | staging 模板状态推进 | [STAGING_TEMPLATE_2026-12-24.md](../nixos/STAGING_TEMPLATE_2026-12-24.md)（DL）为设计 only、明示「未创建模板文件」；DE 登录清单定版时真实 staging 不存在 | 模板已入仓 `nixos/stage1/staging-login/`（passwd/shells/group + MANIFEST 模式契约），materializer 脚本已落盘（自测口径见脚本线汇报），模式契约由 MANIFEST + 生成端保证、不靠 umask | DL「未创建」为其落盘时点表述，已被后续落地取代，引用 staging 状态以模板目录与 materializer 为准。仍未关闭：合成端到端、derivation 消费（待 nix）、dropbear ≥2026.95 冒烟与版本断言（R-071）、真实钥注入（用户动作）、空钥 fail-closed。物化 PASS 不证 SSH 登录可用 |
| V4-08 | 启动链哈希与 U1 | 采集回填曾记「逐分区字节比对未做」；vbmeta 离线链为样本内部一致性 | 整分区比对完成：本机 5 个启动链分区整分区哈希与官方包镜像（零填充口径）均不等，但对尾部残留字节敏感、**不能判定有效内容被改**（[BOOT_CHAIN_HASH_COMPARE_2026-12-24.md](../evidence/BOOT_CHAIN_HASH_COMPARE_2026-12-24.md)）；区段哈希采集清单已设计（image/tail/file_span 四区段 + 1 MiB 块图，[BOOT_HASH_COLLECT_2026-12-24.md](../evidence/BOOT_HASH_COLLECT_2026-12-24.md)），未授权未执行 | U1 逐字节等同仍未证，且官改小改（V4-01）使部分分区有效内容与官方不同成为合理预期——区段哈希的判定目标应是「差异定位与归因」而非「全 MATCH 才正常」；`init_boot`（KSU）/`vbmeta`（flags）差异为预期项。采集仍须单独批准，哈希不替代整镜像备份，★门禁不变 |
| V4-09 | hashtree 执行准备 vs 2/8 | DECISION_LOG/RISK 记 hashtree 2/8、剩余 6/8 为设计；回归中真实六分区记 SKIP | 执行准备清单已定版（[HASHTREE_EXEC_PREP_2026-12-24.md](../recovery/HASHTREE_EXEC_PREP_2026-12-24.md)）：输入盘点、执行门 E-1..E-5、四步顺序、禁三个降级开关、与 W 线共用 sparse super；唯一缺口为 `super.img` 未解出、W manifest 未产出 | 准备完成 ≠ 执行完成：hashtree 仍 2/8、G-D5 部分关闭、FEC 未验。执行成功上限仍为样本内部自洽，不证信任根/U1/ARB。执行线跑完前，任何「8/8」表述均不成立 |
| V4-10 | dtbo 补扫子项关闭未回填 | THERMAL（AP）§7「dtbo 板级热区全表」未关闭；RESERVED_MEM（BF）「dtbo reserved 专项扫描」缺口；DECISION_LOG 热管理行与 R-034 依据未含补扫 | 热区全表落盘：dtbo 注入 23 个新热区，板级 NTC 12 区 trip 全 125 °C 占位、无 cooling-maps，纯 Linux 不构成自动保护；电池温度候选 `batt_therm` 与 `charger_therm` 为两个量（[THERMAL_DTBO_2026-12-24.md](../hardware/THERMAL_DTBO_2026-12-24.md)）。reserved 补扫：142 fragment 全扫、仅三个 fragment 动 reserved-memory，rdump 为 splash 区 soc 侧别名而非 reserved 子节点（[RESERVED_DTBO_2026-12-24.md](../hardware/RESERVED_DTBO_2026-12-24.md)） | 两子项在离线样本层关闭，强化既有结论（丢 overlay 即丢板级热区、battery-guard 温度输入须认 `batt_therm`、splash/RamManager 门禁不变），不改变 L0/L1 只读纪律与 R-034/R-055 残余。建议集成批把依据指针补入 DECISION_LOG 热管理行与 RISK R-034 行；U1 本机等同、Linux 热功能仍零验证 |
| V4-11 | desktop/输入设计与门禁 | DESKTOP_UPDATE 冻结整数缩放 2、G1..G6 门序；L0 桌面/触摸/GPU OUT | desktop host 分档设计（D0 骨架→D1 显示探针→D2 GNOME→D3 日常，档位开启以 G 门实测为前置，[DESKTOP_HOST_2026-12-24.md](../nixos/DESKTOP_HOST_2026-12-24.md)）；中文输入三方案与缩放候选表做成用户勾选材料，默认 Fcitx5+Rime + 缩放 2 起步实测、定版须实测+用户确认（[INPUT_SCALE_2026-12-24.md](../nixos/INPUT_SCALE_2026-12-24.md)） | 设计与冻结/门序一致，未提前启用、未改构建输入；OSK×输入法框架共存、pin 包形态、用户勾选均开放。不得把分档设计叙述为桌面已可构建/可用；Mesa M0 未定版前骨架不引用 overlay 的约束须保留 |
| V4-12 | super 组内余量双口径（V3-02 残留） | DEVICE_COLLECTION/PROJECT_STATUS/RISK 记组内约 67 MiB（extent 求和距 maximum）；SUPER_METADATA/SUPER_CAUSE 记声明域内约 62 MiB（末端差 64,921,600 B） | 两数字口径不同（求和差 vs 末端差，差额为 extent 间间隙），V3 已指出、RISK V3 段已登记待统一标注，至今未统一 | 非事实冲突，但并行引用易误读为数据打架。建议集成批统一标注为「末端余量约 62 MiB（extent 求和差约 67 MiB，含间隙）」或等价口径；两者均禁用不变（R-066） |
| V4-13 | OTA 工具层 vs L-006 | OTA_RISK 建议备份—探针窗口冻结 OTA；DECISION 队列未含 OTA 样本解析 | 解析器落盘（自测 22/22、blob 永不读、签名恒不验、L-006/PL-04 恒 false）并已接回归，参考名单备齐（Fastboot stem 98、vbmeta 链 15、super 逻辑 8 名，EVIDENCE_INDEX DR 节）；无真实 OTA 样本下载/解析 | 工具就绪不关闭 L-006：onyx OTA 写入集、固件分区归属、官改系统 OTA 路径（V4-01）仍未知；清单无某名不证明运行时不触碰。冻结 OTA 建议不变，接受 OTA 仍按新基线全量重采 |

## 3. 数字与哈希复核（一致项）

- 研究包：审计时点实测 `onyx-linux-research-2026-12-24.tar.gz` 10,965,410 B、SHA256 `dced20bca5ed6c0df733b5bff0870443c476e6f0cb9f58c761f468cbcbaf3daa`，与 DO/DY 登记逐字一致（V3-11 指针已修复）；快照时点 11:56:31 CST，其后落盘文件不在包内，同卷不满足异地门禁。
- KMI 样本侧数字（925 条 .ko、3905/3905、6344/6344、protected 351/unsigned 4189）各文档一致，候选侧无新数字、未被预称通过。
- 设备采集包哈希、super 算术（11,811,160,064 − 8,053,063,680 = 3,758,096,384 B = 3.5 GiB）、面板身份三字段，各引用一致；官改说明（V4-01）与这些实测值无冲突。
- 证据哈希 48 PASS 项与登记一致，1 FAIL 为登记漂移（V4-03），1 SKIP-LARGE 不折入 PASS。
- FD 三代哈希、14/14 静态验收、UNVERIFIED 标注一致；SiPolicy 禁用回调草案与 Mesa 回移草案均明示未应用/未构建，未被任何文档叙述为已消除风险。

## 4. 证据等级提醒

1. 官改说明为用户确认的系统来源，等级高于成因推论，但改动清单、metadata 重写工具/时点仍未证；「底层通用」不得升级为逐字节等同或 OTA 行为等同。
2. Mesa 回移 checker PASS、staging materializer 自测、OTA 解析器自测、回归接线 PASS 均为合成/静态层，不证渲染、SSH 登录、OTA 写入集或真机行为。
3. dtbo 热区/reserved 补扫为离线样本解析，U1 本机等同未证；板级热区占位 trip 意味着纯 Linux 自动热保护缺位，battery-guard 与只读纪律不因此放松。
4. 启动链整分区哈希不等在官改背景下属预期可能，区段哈希未采前不得指认改动来源，也不得反向宣称与官方一致。
5. 回归 SKIP 已增至 7 项，静态/合成 PASS 的覆盖面须连同 SKIP 清单一起引用。

## 5. 建议的最小同步动作（集成批，不改历史正文）

1. 官改说明入档：DEVICE_COLLECTION/SUPER_CAUSE 追加段 + PROJECT_STATUS/RISK_REGISTER 口径更新（成因解释更新、门禁不变、OTA 路径新增未知项），关闭 V4-01。
2. 回归复跑确认 75/0/7（或实测值）后同批更新 PROJECT_STATUS/TASK_BOARD 计数与 EVIDENCE_INDEX 登记哈希，关闭 V4-02/V4-03 的当前漂移；接线收尾同批同步登记成纪律。
3. RESEARCH_INDEX 补收 11 份 + CHANGELOG 批量补记同期专题，关闭 V4-04。
4. DECISION_LOG 追加/收窄：Turnip 行版本范围（V4-06）、热管理行补 dtbo 依据（V4-10）；Mesa M0、SiPolicy 二选一、pstore 三选一、签名三选一维持待决登记，不默认。
5. super 组内余量口径统一标注（V4-12）；候选 ACK 与供给清单落盘后按既定标准同步各看板，在此之前汇报须明示关键路径无结果（V4-05）。

## 6. 未发现冲突的核心结论

R-001 与属性伪装纪律、vendor 路线与 r15 基线、DT 单发布、RAM-only 优先（零写入目标不变、P-05M 与变量基线为探针前置）、super/整槽禁区（尾部 3.5 GiB 同禁，官改说明不改变）、L0 冻结、官方包唯一恢复骨干、第三方 REC 辅助、CN/Global 不混用、generation 回滚边界、UNVERIFIED 产物禁止刷写、探针须 ★备份 + 异地 + 绑哈希单独授权——新旧文档一致，探针 NO-GO 不变。
