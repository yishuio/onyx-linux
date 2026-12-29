# ONYX-LINUX 一致性审计 V20（V19 后回填与 Nix 链增量期）

- 日期：2026-12-24（Asia/Shanghai），审计时点约 12:57 CST。
- 性质：主机侧只读审计；未碰设备、未 ADB/Fastboot、未刷写、未改共享看板与历史正文。本文件为唯一新增审计，判定以最新专门报告与最新追加段为准。
- 范围：[CONSISTENCY_V19_2026-12-24.md](CONSISTENCY_V19_2026-12-24.md)（约 12:44–12:46 CST）之后落盘的增量——ML/MN/MP 看板回填、ME/MM flake、MD/MO dropbear A2、MF/MQ/MU busybox、MR LSM、MT/MV 无钥镜像与修复、LP/MJ/MA/MK 写面与 SFN、LQ mdt 完整性、LR 蓝牙电压轨（文档已落盘）、LV/MS 回归与登记、阶段/简报 V22——与根目录看板互核。
- 审计时点实查（并行线仍在落盘，引用须带时点）：候选目录 `artifacts/kmi-candidate-2026-12-24/` 仍空（0 项）；研究包实算 11,523,076 B、SHA256 `8aef23df…dd73` 与 LS/MC 登记一致（重打包线执行中，指针可能随即变更）；`nixos/flake.lock` 593 B、SHA256 `4495f180…965f` 复算一致；证据哈希本线复跑 57 PASS / 0 FAIL / 1 SKIP（total 58，SKIP-LARGE 未复算）。本线未复跑全套静态回归。

## 1. 总体结论

核心路线仍一致，未发现推翻路线的新冲突：R-001、vendor ACK r15/GKI + 原厂模块、DT 单发布禁 ACPI 双发布、RAM-only 优先（零写入为目标表述）、L0 冻结、super/整槽禁区、官方包唯一恢复骨干、第三方 REC 仅辅助、CN/Global 不混用、产物 UNVERIFIED 禁止刷写、探针 NO-GO。

V19 的最大口径差（看板述 Nix 未求值）已被 ML/MN/MP 回填关闭；V19 后实质增量继续密集但**三道门仍无一跨越**：

1. **Nix 链推进到产物身份**：flake.lock 落仓 + 求值 + MM 三修复，dropbear A2 本体执行成功、身份 `SC_IDENTITY_READY_RUNTIME_NOT_RUN`（非 T5），静态 busybox 已获取且 applet 并集 15/15（语法冒烟未实跑）；
2. **两项新实质发现**：`lsm=` 默认净效果禁用 SELinux 须显式定版（MR）；打包器默认调用可产无钥镜像（MT），MV 已在打包层修复为默认 require、无 opt-out；
3. **mdt 完整性判读**（LQ）：在表七集分段完整、编号跳号为空段正常形态，三集零供给未决，R-070 仍未满足；
4. **关键路径仍无结果**：ACK 候选目录本线实查仍空，无 symvers/两表。

## 2. V19 清单处置

| 编号 | 处置 | 依据 |
|---|---|---|
| V19-01 回归口径 | **已回填、再取代（V20-01）** | ML/MN/MP 更新至 KT 87/0/10；LV/MS 终跑 99/0/14（12:52–12:56 CST）再取代，看板最新段尚无 99/0/14（本线 grep 0 命中） |
| V19-02 登记漂移（R-072） | **窗口全绿、结构未关闭（V20-02）** | MS 同步后 57/0/1，本线复跑同数；并行续改（MV 脚本哈希等）仍可再漂移 |
| V19-03 供给推进、候选仍空 | **回填完成、mdt 推进（V20-03）** | EMBEDDED 口径已入十看板；LQ mdt 在表集完整；候选仍空 |
| V19-04 研究包与入包口径 | **指针一致、入包口径仍待定版（V20-04）** | LS 402 条目复算一致；manifest/对账表本体仍未入包；重打包执行中 |
| V19-05 hashtree 关闭与残余 | **已关闭回填** | ML/MN 为 DECISION V16/BUILD V12/SBOM·RECOVERY V12 追加取代段，8/8 与 FEC/CRC-MD5 边界一致保留 |
| V19-06 版本号错位 | **错位形态变化（V20-05）** | 阶段/简报 V22、一致性 V20、决策 V16、构建/SBOM/恢复 V12、路线三件 V13、风险 MJ 节 |
| V19-07 索引补收 | **部分补收、再滞后（V20-06）** | MI 补收 19 件；V19 后新文档多件索引 0 命中 |
| V19-08 Nix/dropbear 口径滞后 | **已关闭回填、增量再滞后（V20-07）** | ML/MN/MP 回填求值/2026.95/flake.lock；A2/busybox/LSM 等更新增量未入看板 |

## 3. V20 新清单

| 编号 | 主题 | 实查/冲突 | 判定与建议 |
|---|---|---|---|
| V20-01 | 回归口径 | LV 终跑与 MS 复跑均为 **99 pass / 0 fail / 14 skip**（total 113，链接 1772→1798/0，证据哈希 57/0/1，时点量）；十看板最新段仍引 KT 87/0/10 或更早，99/0/14 本线 grep 0 命中。14 SKIP 含 env:nix/env:qemu 与真实样本项 | 现行口径以 99/0/14 带时点为准；env:nix SKIP 系回归未接 KV 便携路径、env:qemu 系冒烟未接，均非「工具不存在」的结论。看板引用滞后留集成批，不折算门禁 |
| V20-02 | 登记漂移（R-072） | MS 同步收尾与本线 12:57 CST 复跑均为 57/0/1（total 58）；MV 改 `package-probe-image.py`、MZ 重打包、并行文档落盘均可能使登记再漂移 | 窗口性全绿不关闭 R-072。终局冻结追加后同步复跑；引用须带时点，SKIP-LARGE 不折入 PASS |
| V20-03 | 供给与候选 | 369 分布 48/2/8/288/10/2/11、onyx 子集 MISSING 11 已入十看板（EMBEDDED 全命中）；LQ 判 `PRESENT_SETS_COMPLETE_STATIC_ONLY`：adsp/cdsp/modem/wpss/三 dtb 七集分段完整、跳号对应 `p_filesz==0` 空段，wcnss/slpi/spss1t 六源零供给仍未决。候选目录仍空，签名三选一未默认 | BO §6.4 推进为「在表集完整、三集零供给未决」，R-070 仍 6/7 未满足：子集 MISSING 11、RTP 映射、AMBIG/bd 落位、`/lib/firmware` 布局、未清单化来源未决。分段完整 ≠ PAS/加载证明；供给存在 ≠ 运行时加载。三道门不变，②★备份+异地仍唯一需用户拍板项 |
| V20-04 | 研究包与入包口径 | LS 包 402 条目/11,523,076 B/`8aef23df…dd73` 本线复算与登记一致，`tools/`（nix 树）与专有 `firmware/` 排除一致；manifest/独立镜像清单/对账表本体仍未入包、入包与否未显式定版；MZ 重打包执行中 | 指针以 EVIDENCE_INDEX 最新登记为准，简报/阶段内嵌数字仅快照。同卷≠异地，快照后文件不在包内。入包口径须显式定版并登记，不得默认 |
| V20-05 | 版本号错位 | 阶段 V22、简报 V22、一致性 V20、决策 V16、构建/SBOM/恢复 V12、路线三件 V13、驱动 §20、风险 MJ 节 | 登记层滞后不对称，无实质冲突；引用须带文件+版本号+时点，不得以版本号跨序列推断新旧 |
| V20-06 | 索引补收 | MI 补收至 ME 等 19 件；RESEARCH_INDEX 对 NIX_WRITABLE_STORE_MD、BUSYBOX_SYSTEMD_PIN_MF、FLAKE_FIX_MM、BT_VREG_DT_LR、DROPBEAR_A2_MO、BUSYBOX_STATIC_DRYRUN_MQ、CMDLINE_DEFAULTS_MR、STAGE1_STAGING_TRIAL_MT、BUSYBOX_STATIC_FETCH_MU、STAGE_REPORT_V22、BRIEFING_V22、PACKAGER_DEFAULT_REQUIRE_MV、MDT_COMPLETENESS_LQ 及两脚本均 0 命中（本线实查） | 登记层滞后（时点口径）；并行续落盘将再滞后，留下一轮补收，不折算门禁进度 |
| V20-07 | Nix 链增量未入看板（新） | ME/MM 求值与三修复、MD tmpfs store、MO A2 身份就绪、MF/MQ/MU busybox、MR LSM、MT/MV 无钥修复均已落专题文档；十看板对 `SC_IDENTITY_READY`、`pkgsStatic`、`lsm=` 及上述专题名本线 grep 均 0 命中。DECISION_QUEUE/RISK_REGISTER 对 LSM/SELinux 亦 0 命中 | 实质增量未回填看板为本轮最大口径差，但方向为「看板低估进展」而非放大宣称。LSM 候选 A/B/C 待拍板、不得保留隐式默认，须入 DECISION_QUEUE/LOG 与风险登记；A2≠T5、applet≠语法、MV 修复≠真实钥注入。建议集成批优先回填 BUILD/PROJECT/TASK 与决策队列 |
| V20-08 | 写面口径（新） | LP 闭源 DXE 54 件/logfs 写面、MJ 观测纪律、MA/MK SFN 扫描接回归已落专题与 runbook；RECOVERY V12 已增补 F-3/菜单/logfs/SFN，PROJECT/TASK 最新段（ML，约 12:46 CST）未含 LP/MJ 全口径 | RAM-only 零写入仍为目标表述、未证；logfs/uefivarstore diff 观测纪律以 runbook §12 为准。SFN PASS 不替代 P-05M/探针授权。看板滞后留集成批 |

## 4. 数字与哈希复核（一致项）

- 研究包 402 条目、11,523,076 B、`8aef23df…dd73` 与 flake.lock 593 B、`4495f180…965f` 本线复算与登记一致；旧包原件保留于 backups。
- 供给计数 48/2/8/288/10/2/11 与子集 27/2/1/8/11 在 LM §7、DRIVER §19–20、RISK LZ/MJ 节与 ML/MN/MP 回填一致；hashtree 8/8 与 `fec_verified=false` 边界各回填处一致。
- KMI 样本侧数字（925 条 .ko、3905/3905、6344/6344、protected 351/unsigned 4189）各看板一致，候选侧无新数字、未被预称通过；风险至少 72 条、最高残余集合一致。
- 官改口径、Mesa M0 未代选、SiPolicy/pstore 待拍板、FD 哈希与 UNVERIFIED 标注一致；阶段/简报 V22 一页结论与上述口径一致，执行中事项（候选构建、Haptics XML、CRC/MD5、FEC 抽样、qemu 冒烟、重打包）均登记未预称。

## 5. 证据等级提醒

1. A2 身份、busybox applet、mdt 分段完整、hashtree 8/8、供给 6/7 均为样本/主机侧证据，不构成 T5/语法已证/PAS 加载/信任根/U1/运行时加载/真机证据，三道门无一跨越。
2. 99/0/14 与证据哈希 57/0/1 均为时点量；SKIP 不折入 PASS，登记窗口全绿不关闭 R-072。
3. LSM 默认禁用 SELinux 为源码+样本 config 实证的净效果，候选定版前不得以「默认无害」引用；MV 默认 require 为打包层合成证据，真实钥注入仍为用户动作。
4. 研究包同卷快照不满足异地门禁；快照后落盘文件均不在包内。

## 6. 建议的最小同步动作（集成批，不改历史正文）

1. BUILD_MATRIX/PROJECT_STATUS/TASK_BOARD 追加 A2/busybox/LSM/MV/mdt 口径（V20-07、V20-03），DECISION_QUEUE/DECISION_LOG/RISK_REGISTER 登记 LSM 待拍板项。
2. 各看板回归引用更新至 99/0/14 带时点（V20-01）；终局登记同步冻结追加后复跑（V20-02）；manifest/对账表入包口径显式定版（V20-04）。
3. RESEARCH_INDEX 补收 V20-06 所列新文件。

## 7. 未发现冲突的核心结论

R-001 与属性伪装纪律、vendor 路线与 r15 基线、DT 单发布、RAM-only 优先、super/整槽禁区（尾部 3.5 GiB 同禁）、L0 冻结、官方包唯一恢复骨干、第三方 REC 辅助、CN/Global 不混用、UNVERIFIED 产物禁止刷写、探针须 ★备份 + 异地 + 绑哈希单独授权——新旧文档一致，探针 NO-GO 不变。
