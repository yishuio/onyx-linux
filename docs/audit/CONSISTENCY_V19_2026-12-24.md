# ONYX-LINUX 一致性审计 V19（V18 后实质增量密集期）

- 日期：2026-12-24（Asia/Shanghai），审计时点约 12:44–12:46 CST。
- 性质：主机侧只读审计；未碰设备、未 ADB/Fastboot、未刷写、未改共享看板与历史正文。本文件为唯一新增审计，判定以最新专门报告与最新追加段为准。
- 范围：[CONSISTENCY_V18_2026-12-24.md](CONSISTENCY_V18_2026-12-24.md)（约 12:28–12:29 CST）之后落盘的实质增量——EC/LT hashtree、IW/LM/LZ 供给、KV 便携 Nix、KT 回归、LS/MC 研究包、阶段报告 V21（MB，审计期间落盘）——与根目录看板互核。
- 审计时点实查（并行线仍在落盘，引用须带时点）：候选目录 `artifacts/kmi-candidate-2026-12-24/` 仍空（0 项）；研究包实算 11,523,076 B、SHA256 `8aef23df…dd73` 与 MC 登记一致；`nixos/flake.lock` 已于约 12:44:37 CST 落仓（593 B，rev `b0447f79…515c`）；证据哈希本线两次复跑计数互异（见 V19-02），为漂移活证据。本线未复跑全套静态回归以免与并行竞写。

## 1. 总体结论

核心路线仍一致，未发现推翻路线的新冲突：R-001、vendor ACK r15/GKI + 原厂模块、DT 单发布禁 ACPI 双发布、RAM-only 优先（零写入为目标表述）、L0 冻结、super/整槽禁区、官方包唯一恢复骨干、第三方 REC 仅辅助、CN/Global 不混用、产物 UNVERIFIED 禁止刷写、探针 NO-GO。

与 V18「无实质增量」不同，V18 后**实质增量密集但三道门仍无一跨越**：

1. **hashtree 8/8 关闭**（EC 执行 + LT 回填），G-D5 hashtree 部分关闭；FEC 与包内 CRC/MD5 另一半未关（V19-05）；
2. **供给推进**：IW 独立镜像清单 + LM 合并求交 + LZ 内嵌改判，R-070 由 4/7 推进至 6/7、onyx 子集 MISSING 37→11，仍未满足（V19-03）；
3. **Nix 求值打通**：KV 便携 Nix 落地、pin 内 dropbear 2026.95 达标、flake.lock 已落仓；但各看板仍停留在「无 nix/未求值」口径，为本轮最大登记滞后（V19-08）；
4. **关键路径仍无结果**：ACK 候选目录本线实查仍空，无 symvers/两表（V19-03）。

## 2. V18 清单处置

| 编号 | 处置 | 依据 |
|---|---|---|
| V18-01 回归口径 | **已取代（V19-01）** | KT 约 12:40–12:42 CST 全套 **87/0/10**、链接 1632/0 取代 IE 80/0/9；但各看板最新段仍引 80/0/9 |
| V18-02 登记漂移（R-072） | **复发实证，结构未关闭（V19-02）** | LT 收尾 55/2/1 → MC 同步 → 本线复跑 56/1/1（total 58）后数十秒再跑 57/1/1（total 59） |
| V18-03 供给未闭包、候选仍空 | **供给推进、候选不变（V19-03）** | IW/LM/LZ 后 R-070 6/7、子集 MISSING 11；候选目录仍空 |
| V18-04 研究包与入包口径 | **指针已同步，入包口径仍待定版（V19-04）** | LS 402 条目 + MC 登记同步；manifest/对账表本体仍未入包 |
| V18-05 hashtree 结果未登记 | **已关闭（V19-05）** | EC 全六 PASS_STATIC_ONLY + LT 八文件回填，8/8；FEC/CRC-MD5 另一半转新未决 |
| V18-06 版本号错位 | **错位扩大（V19-06）** | 阶段 V21、决策 V15、风险 LZ 节、构建仍 V11、一致性 V19 |
| V18-07 索引补收 | **部分补收、再滞后（V19-07）** | LI 补收至 V20/LM；EC/KV/KJ/LN/V21 等 0 命中 |

## 3. V19 新清单

| 编号 | 主题 | 实查/冲突 | 判定与建议 |
|---|---|---|---|
| V19-01 | 回归口径 | KT 全套 87 pass / 0 fail / 10 skip、链接 1632/0（CI 文档登记）；PROJECT_STATUS/TASK_BOARD/BUILD_MATRIX/DECISION_LOG/RISK_REGISTER/RECOVERY_STATUS/DRIVER_MATRIX 最新段均未引 87/0/10，仍引 IE 80/0/9（本线 grep 实查） | 现行口径以 KT 时点为准；10 SKIP（env:nix 等）须连同 PASS 引用——注意 env:nix SKIP 与 KV 便携 Nix 已落地并存，系回归未接 KV 路径，非 nix 不存在。看板引用滞后留集成批，不折算门禁 |
| V19-02 | 登记漂移（R-072） | 本线约 12:44:59 CST 复跑 **56 PASS / 1 FAIL / 1 SKIP**（total 58），约 12:45:07 CST 再跑 **57/1/1**（total 59）；FAIL 为 `scripts/run-static-checks.py` 登记 `192962bc…` vs 实算 `580800a0…`（并行接线改脚本）。LT 收尾 55/2/1、MC 同步后窗口随即被新追加打破 | 漂移往返即 R-072 结构证据，窗口性全绿不关闭。建议集成批终局冻结追加后同步并复跑；引用须带时点，total 本身亦为时点量 |
| V19-03 | 供给推进、候选仍空 | LM 合并求交 SUPPLIED 48/AMBIG 2/MISSING 296，LZ 改判后 EMBEDDED 8/MISSING 288、onyx 子集 27/2/1/8/11，DRIVER_MATRIX §19 与 RISK_REGISTER LZ 节已回填；但 PROJECT_STATUS/TASK_BOARD/BUILD_MATRIX/DECISION_LOG 最新段无 EMBEDDED 口径（grep 0 命中），仍述旧对账。候选目录本线实查仍空，签名三选一未默认 | R-070 6/7 仍未满足：子集 MISSING 11 归宿、RTP 映射、AMBIG/bd 分叉、mdt 完整性、`/lib/firmware` 布局、未清单化来源未决。供给存在 ≠ 运行时加载。三道门不变，②★备份+异地仍唯一需用户拍板项 |
| V19-04 | 研究包与入包口径 | LS 包 402 条目/11,523,076 B/`8aef23df…dd73` 本线复算与 MC 登记一致，`tools/`（KV nix 树）与专有 `firmware/` 排除口径一致；manifest/独立镜像清单/对账表本体仍未入包，入包与否仍未显式定版 | 指针与原子落盘维持关闭；同卷≠异地、快照（12:42:59 CST）后文件（含 V21、本审计）不在包内不变。入包口径须显式定版并登记，不得默认 |
| V19-05 | hashtree 关闭与残余 | EC 六分区+回归两分区 PASS、LT 回填 PROJECT/TASK/RECOVERY/EVIDENCE/CHANGELOG/CI；DECISION_LOG 与 BUILD_MATRIX 最新段仍述「未见全六结果、仍 2/8」（时点口径，历史段未被新段取代）。FEC 合成（LJ 17/17）与真实抽样、G-D5 包内 CRC/MD5 另一半均未关闭 | 8/8 只证同版官方样本内部自洽，`fec_verified=false` 边界各回填处一致保留，未见放大宣称。建议集成批为 DECISION/BUILD 追加取代段，避免读者以最新段误判 |
| V19-06 | 版本号错位 | 阶段 V21、简报 V20、一致性 V19、决策 V15、风险 LZ 节、驱动 §19、构建 V11（约 12:24 CST 后未更新）、恢复 LT 段 | 登记层滞后不对称（BUILD_MATRIX 最滞后），无实质冲突；引用须带文件+版本号+时点，不得以版本号跨序列推断新旧 |
| V19-07 | 索引补收 | RESEARCH_INDEX 对 HASHTREE_EXEC_RESULT、NIX_ACQUISITION_KV、MESA_825_BUILD_COST_KJ、WRITE_SURFACES_F3_F7、STAGE_REPORT_V21 均 0 命中（本线实查）；V18/V20/LM/ACF 已补收 | 登记层滞后（时点口径）；并行续落盘将再滞后，留下一轮补收，不折算门禁进度 |
| V19-08 | Nix/dropbear 口径滞后（新） | KV：便携 Nix 2.36.1 求值成功、pin dropbear **2026.95 达标**（KF 未证项关闭）、attr 路径修正为 `legacyPackages.aarch64-linux.dropbear`、flake.lock 已落仓；但 BUILD_MATRIX 最新段仍述「未求值、T4 derivation 待 nix」，各看板无 KV/便携 Nix 命中（本线 grep 实查）。可写 store xattr 阻塞、A2 产物获取、S-C/T5 仍未关闭 | 实质增量未回填看板为本轮最大口径差：不得再以「无 nix」述阻塞，应改述为可写 store 方案 + A2/S-C 未闭合。`SMOKE_LOGIC_ONLY` 上限与 T5 未关闭不变，空钥 fail-closed 不变。建议集成批优先回填 BUILD/PROJECT/TASK |

## 4. 数字与哈希复核（一致项）

- 研究包 402 条目、11,523,076 B、`8aef23df…dd73` 在 LS/MC/RESEARCH_INDEX 指针与本线复算多方一致；旧包原件保留于 backups，无内容丢失迹象。
- hashtree 8/8、checkpoint `fa2d0e8c…467f8`、FEC 未验边界在 EC/LT 各回填处一致；供给计数 48/2/8/288/10/2/11 与子集 27/2/1/8/11 在 LM §7、DRIVER §19、RISK LZ 节一致。
- KMI 样本侧数字（925 条 .ko、3905/3905、6344/6344、protected 351/unsigned 4189）各看板一致，候选侧无新数字、未被预称通过；风险至少 72 条、最高残余集合一致。
- 官改口径、Mesa M0 未代选（LY 登记）、SiPolicy/pstore 待拍板、FD 哈希与 UNVERIFIED 标注一致；阶段 V21 一页结论与上述口径一致。

## 5. 证据等级提醒

1. hashtree 8/8、供给 6/7、Nix 求值均为样本/主机侧证据，不构成信任根/U1/运行时加载/T5/真机证据，三道门无一跨越。
2. 87/0/10 与证据哈希计数均为时点量；本线两次复跑 total 58→59 即漂移活证据，SKIP-LARGE 未复算不折入 PASS。
3. 登记层回填不对称（BUILD/DECISION 滞后）不构成结论冲突，但引用旧段须核对是否已被专题取代。
4. 研究包同卷快照不满足异地门禁；快照后落盘文件均不在包内。

## 6. 建议的最小同步动作（集成批，不改历史正文）

1. BUILD_MATRIX/PROJECT_STATUS/TASK_BOARD 追加 KV Nix + dropbear 2026.95 + flake.lock 口径（V19-08），DECISION_LOG/BUILD_MATRIX 追加 hashtree 8/8 与供给 EMBEDDED 取代段（V19-03、V19-05）。
2. 各看板回归引用更新至 KT 87/0/10 带时点（V19-01）；终局登记同步冻结追加后复跑（V19-02）；manifest/对账表入包口径显式定版（V19-04）。
3. RESEARCH_INDEX 补收 EC/KV/KJ/LN/V21 等新文件（V19-07）。

## 7. 未发现冲突的核心结论

R-001 与属性伪装纪律、vendor 路线与 r15 基线、DT 单发布、RAM-only 优先、super/整槽禁区（尾部 3.5 GiB 同禁）、L0 冻结、官方包唯一恢复骨干、第三方 REC 辅助、CN/Global 不混用、UNVERIFIED 产物禁止刷写、探针须 ★备份 + 异地 + 绑哈希单独授权——新旧文档一致，探针 NO-GO 不变。
