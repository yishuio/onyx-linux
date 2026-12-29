# ONYX-LINUX 一致性审计 V21（V20 回填与登录链/FEC 增量期）

- 日期：2026-12-24（Asia/Shanghai），审计时点约 13:04 CST。
- 性质：主机侧只读审计；未碰设备、未 ADB/Fastboot、未刷写、未改共享看板与历史正文。本文件为唯一新增审计，判定以最新专门报告与最新追加段为准。
- 范围：[CONSISTENCY_V20_2026-12-24.md](CONSISTENCY_V20_2026-12-24.md)（约 12:57 CST）之后落盘的增量——NB/NC/NH/NI/NJ 看板与索引回填、MZ 研究包重打包、MX qemu 冒烟、ND T5 裁定、NE/NF 阶段/简报 V23、LX FEC 真实抽样——与根目录看板互核。执行中事项（ACK 候选、LB Haptics XML、LU CRC/MD5、NG 回归接线第八批）不预称。
- 审计时点实查（并行线仍在落盘，引用须带时点）：候选目录 `artifacts/kmi-candidate-2026-12-24/` 仍空（0 项）；研究包实算 429 条目、11,576,456 B、SHA256 `272fd0cc…d8` 与 MZ/NC 登记一致；`nixos/flake.lock` 593 B、SHA256 `4495f180…965f` 复算一致；证据哈希本线复跑 **58 PASS / 2 FAIL / 1 SKIP**（total 61，SKIP-LARGE 未复算），与 NJ 收尾同数。本线未复跑全套静态回归。

## 1. 总体结论

核心路线仍一致，未发现推翻路线的新冲突：R-001、vendor ACK r15/GKI + 原厂模块、DT 单发布禁 ACPI 双发布、RAM-only 优先（零写入为目标表述）、L0 冻结、super/整槽禁区、官方包唯一恢复骨干、第三方 REC 仅辅助、CN/Global 不混用、产物 UNVERIFIED 禁止刷写、探针 NO-GO。

V20 的最大口径差（看板低估 Nix 链进展、LSM 未入决策队列）已被 NB/NC/NH/NI 回填关闭大部；V20 后两项实质增量——**登录链 T5 裁定通过**与 **FEC 抽样级实证**——但**三道门仍无一跨越**：

1. **T5 通过**：MX qemu 目标件冒烟（busybox 全过、aarch64 dropbear+ash 回环登录成功错钥拒绝）+ ND 裁定 `SMOKE_PASS_T5`，身份 `SC_IDENTITY_READY_RUNTIME_ASSERTED`；T5 ≠ stage1 SSH 就绪，真实钥源/T4/A5 未关闭；
2. **FEC 抽样级**：LX 8 分区 `PASS_SAMPLED_ONLY`、32,836/40,001,536 码字 parity 零 mismatch，NJ 已回填七文件；`fec_verified=false` 不变，G-D5 不整体关闭；
3. **关键路径仍无结果**：ACK 候选目录本线实查仍空，无 symvers/两表，签名三选一不默认。

## 2. V20 清单处置

| 编号 | 处置 | 依据 |
|---|---|---|
| V20-01 回归口径 | **已回填** | NB/NH/NI 更新至 LV/MS 99/0/14 带时点；NG 接线第八批执行中，新口径待其报告 |
| V20-02 登记漂移（R-072） | **再漂移、结构未关闭（V21-01）** | NC 同步后 57/0/1；NI/NG 追加后 NJ 与本线复跑均为 58/2/1 |
| V20-03 供给与候选 | **回填完成、候选仍空** | LQ mdt 口径已入 NB/NI；R-070 仍 6/7 未满足；候选仍空 |
| V20-04 研究包与入包口径 | **指针更新、入包口径仍待定版（V21-02）** | MZ 429 条目、NC 登记同步；manifest/对账表本体仍未入包 |
| V20-05 版本号错位 | **错位形态变化（V21-03）** | 阶段/简报 V23、一致性 V21、构建 V13、SBOM/恢复 V13、路线三件 V14、决策 V17、决策队列 V7 |
| V20-06 索引补收 | **大部补收、再滞后（V21-04）** | NC 补收 18 件；V23 两件与 LX 文档索引 0 命中，LX 脚本行数登记滞后 |
| V20-07 Nix 链增量未入看板 | **大部关闭、T5 增量再滞后（V21-05）** | NB/NH/NI 回填 A2/busybox/LSM/MV/mdt，LSM 入决策队列 V7/决策 V17/风险；MX/ND 的 T5 正结论未入 PROJECT/TASK/BUILD/DECISION/RISK 最新段 |
| V20-08 写面口径 | **已回填** | NB 写面段 + NH/NI logfs 口径；RAM-only 零写入仍为目标表述、未证 |

## 3. V21 新清单

| 编号 | 主题 | 实查/冲突 | 判定与建议 |
|---|---|---|---|
| V21-01 | 登记漂移（R-072） | 本线复跑 58/2/1（total 61）：两 FAIL 为 NI 追加 DRIVER_MATRIX §21（登记 `23f80344…` vs 实算 `f60ae0c7…`）与 NG `run-static-checks.py` 接线（登记 `5c3d10cf…` vs 实算 `1fbe0016…`）；NJ 新增三项登记均 PASS | 并行追加的预期漂移，非内容冲突；R-072 不关闭。终局冻结追加后同步复跑；引用须带时点，SKIP-LARGE 不折入 PASS |
| V21-02 | 研究包与入包口径 | MZ 包 429 条目/11,576,456 B/`272fd0cc…d8` 本线复算与 NC 登记一致，`tools/`（含 nix-kv/qemu-mx）与专有 `firmware/`（仅五件元数据）排除一致；manifest/独立镜像清单/对账表本体仍未入包、入包与否未显式定版；V23/LX 文档在快照后落盘、不在包内 | 指针以 EVIDENCE_INDEX 最新登记为准，简报/阶段内嵌数字仅快照。同卷≠异地。入包口径须显式定版并登记，不得默认 |
| V21-03 | 版本号错位 | 阶段 V23、简报 V23、一致性 V21、决策 V17、决策队列 V7、构建/SBOM/恢复 V13、路线三件 V14、驱动 §21 | 登记层滞后不对称，无实质冲突；引用须带文件+版本号+时点，不得以版本号跨序列推断新旧 |
| V21-04 | 索引补收 | NC 补收至 ND 共 18 件；RESEARCH_INDEX 对 STAGE_REPORT_V23、BRIEFING_V23、AVB_FEC_SAMPLED_LX 文档本线 grep 均 0 命中；`check-avb-fec-sampled-lx.py` 索引登记 128 行、LX 定版 184 行，行数登记滞后（哈希登记以 EVIDENCE_INDEX NJ 节为准） | 登记层滞后（时点口径）；并行续落盘将再滞后，留下一轮补收，不折算门禁进度 |
| V21-05 | T5 正结论回填不对称（新） | MX/ND 的 `SMOKE_PASS_T5` 已入 SBOM §20、ROADMAP/MAINLINE/DRIVER §21、RECOVERY V13 与阶段/简报 V23；但 PROJECT/TASK 最新段（NB，约 12:58 CST）与 BUILD V13/DECISION V17/RISK 最新段仍述「非 `SMOKE_PASS_T5`、runtime 未跑、busybox 语法未实跑」，NJ 段仅回填 FEC 未顺带更新登录链 | 方向为「部分看板低估进展」而非放大宣称，与 V20-07 同型。现行口径以 ND 裁定为准：T5 通过、A4 已回填、A5 未跑、目标件未跑 SMK 全矩阵、qemu 不证 ACK/gadget/NSS、T5≠stage1 SSH 就绪、R-071 版本门子项关闭而运行时残余保留。建议集成批优先回填 PROJECT/TASK/BUILD 与 R-071 |
| V21-06 | FEC 口径（新） | LX 抽样与 NJ 七文件回填一致：8 分区 `PASS_SAMPLED_ONLY`、32,836/40,001,536 零 mismatch、FEC 哈希与 EC checkpoint 8/8 输入绑定；BUILD/SBOM/路线三件最新段仍述「FEC 未验/另一半未关」（NI/NH 落盘于 LX 报告前） | 现行口径以 LX/NJ 为准：FEC 由未验推进为抽样级实证，`fec_verified=false` 不变、未抽 99.92% 未验证、纠错恢复未演练、全量需向量化/C 决策；G-D5 hashtree 部分关闭、FEC 抽样级、CRC/MD5 半以 LU 判定为准，G-D5 不整体关闭。看板滞后留集成批 |
| V21-07 | 供给与候选 | 369 分布 48/2/8/288/10/2/11、onyx 子集 MISSING 11、LQ mdt 在表七集完整三集零供给未决，口径在 NB/NI/NH 一致；LR 蓝牙电压轨文档已落盘并入索引，结论未回填 DRIVER/LL 草案（电压轨空表 TODO 仍在）；候选目录仍空 | R-070 仍 6/7 未满足：子集 MISSING 11、RTP 映射、AMBIG/bd 落位、`/lib/firmware` 布局、未清单化来源未决。分段完整 ≠ PAS/加载证明；供给存在 ≠ 运行时加载；LR 结论以其原文为准、填表前不得抄 Hamilton 电压轨。三道门不变，②★备份+异地仍唯一需用户拍板项 |

## 4. 数字与哈希复核（一致项）

- 研究包 429 条目、11,576,456 B、`272fd0cc…d8` 与 flake.lock 593 B、`4495f180…965f` 本线复算与登记一致；旧包原件保留于 backups。
- 供给计数 48/2/8/288/10/2/11 与子集 27/2/1/8/11、hashtree 8/8、FEC 抽样 32,836/40,001,536 与 `fec_verified=false` 边界各回填处一致；阶段/简报 V23 一页结论与上述口径一致。
- KMI 样本侧数字（925 条 .ko、3905/3905、6344/6344、protected 351/unsigned 4189）各看板一致，候选侧无新数字、未被预称通过；风险至少 72 条、最高残余集合一致。
- 官改口径、Mesa M0 未代选、SiPolicy/pstore/LSM 待拍板、FD 哈希与 UNVERIFIED 标注一致；执行中事项（候选构建、Haptics XML、CRC/MD5、回归接线第八批）均登记未预称。

## 5. 证据等级提醒

1. T5、FEC 抽样、mdt 分段完整、hashtree 8/8、供给 6/7 均为样本/主机侧证据，不构成 stage1 SSH 就绪/全量 FEC/PAS 加载/信任根/U1/运行时加载/真机证据，三道门无一跨越。
2. 99/0/14 与证据哈希 58/2/1 均为时点量；SKIP 不折入 PASS，登记漂移不关闭 R-072。
3. LSM 默认禁用 SELinux 为源码+样本 config 实证的净效果，候选 A/B/C 定版前不得以「默认无害」引用；MV 默认 require 为打包层合成证据，真实钥注入仍为用户动作。
4. 研究包同卷快照不满足异地门禁；快照后落盘文件均不在包内。

## 6. 建议的最小同步动作（集成批，不改历史正文）

1. PROJECT/TASK/BUILD 追加 MX/ND T5 与 LX FEC 口径（V21-05、V21-06），RISK_REGISTER 更新 R-071 残余。
2. 终局登记同步冻结追加后复跑（V21-01）；manifest/对账表入包口径显式定版（V21-02）。
3. RESEARCH_INDEX 补收 V21-04 所列新文件并修正 LX 脚本行数登记。

## 7. 未发现冲突的核心结论

R-001 与属性伪装纪律、vendor 路线与 r15 基线、DT 单发布、RAM-only 优先、super/整槽禁区（尾部 3.5 GiB 同禁）、L0 冻结、官方包唯一恢复骨干、第三方 REC 辅助、CN/Global 不混用、UNVERIFIED 产物禁止刷写、探针须 ★备份 + 异地 + 绑哈希单独授权——新旧文档一致，探针 NO-GO 不变。
