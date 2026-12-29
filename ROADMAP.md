# ONYX-LINUX ROADMAP（整合版 2026-12-24）

详细路线与工时：docs/ROADMAP.md（S0–S8、决策点 D1–D14、关键路径 S0→S1→S3→S4→S5→S7→S8）。
主线迁移：MAINLINE_MIGRATION_ROADMAP.md（M0–M7 双轨混合）。

## 阶段状态
- S0 构建放行：DONE（用户确认）
- S1 FD+静态验收：DONE（补丁镜像 14/14）
- S2 KMI 真实比对：BLOCKED（真实样本未落实，工具已就绪）
- S3 RAM-only 探针：WAIT-DEVICE（门禁22项+单独授权）
- S4 DT/FDT 交接：DESIGN 定版（HANDOFF_DESIGN），实现待探针数据
- S5 USB/SSH 最小系统：DESIGN+草案静态检查，待 nix/内核
- S6 NixOS 定版：TODO
- S7 双系统：DESIGN 定版建议（独立 linux+ESP 条件实施）
- S8 桌面：DESIGN 门禁 G1–G6

工时估算（非承诺）：M3 SSH 最小系统 15–41 人日、M4 双系统 21–59、M5 桌面 31–89。

## V4 当前口径追加（并行 FD，2026-12-24 约 12:06 CST，append-only）

> 本段取代上方「阶段状态」旧行（历史保留不改写）；详细口径见 [docs/ROADMAP.md §10](docs/ROADMAP.md)、[阶段报告 V4](docs/STAGE_REPORT_V4_2026-12-24.md)、[决策队列一页版](docs/DECISION_QUEUE_2026-12-24.md)。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变；本段不授权任何设备动作。

- S0 构建放行：DONE；S1 FD+静态验收：DONE（静态级，SEC HOB 版 14/14，运行时零验证）
- S2 KMI：样本侧闭合（925 条 .ko、必需集 3905/3905 CRC 全等，仅样本自洽），候选 symvers/protected 两表未出（约 12:06 CST 实查候选目录仍空），不得预称通过，签名三选一不得默认
- S3 RAM-only 探针：NO-GO（采集包已整合但 ★整镜像/异地仍缺，P-05M 已挂，绑哈希单独授权待）
- S4 hand-off/DT-FDT：设计/静态闭合，运行时待探针；S5 USB/SSH 最小系统：设计+合成级（staging T1–T3 满足、dropbear T5 本机 BLOCKED、供给清单仍缺 R-070）
- S6 NixOS 定版：草案级未求值（Mesa pin 26.3.3 无 825 条目，M0 回移 vs 整 pin 升级待决）；S7 双系统：设计定版未实施（ESP 1 GiB + linux 64 GiB 设计值，super 官改口径更新、3.5 GiB 尾部禁用）；S8 桌面：设计级，G1–G6 门序不变、G6 默认禁用
- 三道未跨之门不变：① 候选 symvers+protected 交集 ② ★备份+异地 ③ 绑哈希探针授权；决策队列五步顺序不变，当前唯一需用户拍板为 ② 授权范围
- 工时估算不因主机侧并行下调；M1 达成（静态级），M2–M5 未达成

## V5 当前口径追加（并行 FR，2026-12-24 约 12:09 CST，append-only）

> 本段取代上方 V4 段的计数与时点（历史保留不改写）；详细口径见 [docs/ROADMAP.md §11](docs/ROADMAP.md)、[阶段报告 V5](docs/STAGE_REPORT_V5_2026-12-24.md)、[简报 V5](docs/BRIEFING_V5_2026-12-24.md)。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变；本段不授权任何设备动作。

- 路线、关键路径、三道未跨之门（① 候选 symvers+protected 交集 ② ★备份+异地 ③ 绑哈希探针授权）与决策队列五步全部不变；V4 后增量为文档集成/判据机检化/决策材料层，无门禁跨越，工时不下调，M1 达成（静态级）、M2–M5 未达成
- 约 12:09 CST 实查：候选目录仍空（无 symvers/两表，不预称 KMI，签名三选一不得默认），`firmware/vendor-odm-manifest.tsv` 仍不存在（R-070）；vendor/odm 音频清单已落盘但不替代全量 manifest，L0 音频 OUT 不变
- S3 NO-GO 不变（★/异地仍缺、P-05M 已挂）；S5 staging T1–T3 合成满足、dropbear T5 仍 BLOCKED；S6 草案未求值、Mesa M0 待决；S7 设计未实施、super 尾部禁用，hashtree 执行中仍 2/8（仅全六 `PASS_STATIC_ONLY` 记 8/8）；S8 设计级、G6 默认禁用
- 计数带时点：回归 DV 约 12:07 CST 实跑 80/0/9（链接 880/0）、证据哈希 55/0/1；研究包 299 条目 / 11,138,127 B / `3658d883…8100`，同卷不满足异地；风险至少 72 条，当前唯一需用户拍板为 ②★备份+异地授权范围

## V6 当前口径追加（并行 GJ，2026-12-24 约 12:12 CST，append-only）

> 本段取代上方 V5 段的计数与时点（历史保留不改写）；详细口径见 [docs/ROADMAP.md §12](docs/ROADMAP.md)、[阶段报告 V6](docs/STAGE_REPORT_V6_2026-12-24.md)、[简报 V6](docs/BRIEFING_V6_2026-12-24.md)。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变；本段不授权任何设备动作。

- 路线、关键路径、三道未跨之门（① 候选 symvers+protected 交集 ② ★备份+异地 ③ 绑哈希探针授权）与决策队列五步全部不变；V5 后增量为看板回填/报告简报 V6/一致性 V6 + dropbear EQ-1 主机侧关闭，无门禁跨越，工时不下调，M1 达成（静态级）、M2–M5 未达成
- 约 12:12 CST 实查：候选目录仍空（无 symvers/两表，不预称 KMI，签名三选一不得默认），`firmware/vendor-odm-manifest.tsv` 仍不存在（R-070）；vendor/odm 音频清单已定版但不替代全量 manifest，L0 音频 OUT 不变
- S3 NO-GO 不变（★/异地仍缺、P-05M 已挂）；S5 staging T1–T3 合成满足、dropbear EQ-1 关闭但 EQ-2/EQ-3/T5 未关闭；S6 草案未求值、Mesa M0 待决；S7 设计未实施、super 尾部禁用，hashtree 执行中仍 2/8（仅全六 `PASS_STATIC_ONLY` 记 8/8）；S8 设计级、G6 默认禁用
- 计数带时点：回归 80/0/9 已多跑实测（约 12:07–12:08 CST）、证据哈希同步窗口 55/0/1（漂移可复发 R-072）；研究包已滚动至 304 条目后又续增，指针以登记处现行口径为准，同卷不满足异地；风险至少 72 条，当前唯一需用户拍板为 ②★备份+异地授权范围

## V7 当前口径追加（并行 GV，2026-12-24 约 12:14 CST，append-only）

> 本段取代上方 V6 段的计数与时点（历史保留不改写）；详细口径见 [docs/ROADMAP.md §13](docs/ROADMAP.md)、[阶段报告 V7](docs/STAGE_REPORT_V7_2026-12-24.md)、[简报 V7](docs/BRIEFING_V7_2026-12-24.md)。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变；本段不授权任何设备动作。

- 路线、关键路径、三道未跨之门（① 候选 symvers+protected 交集 ② ★备份+异地 ③ 绑哈希探针授权）与决策队列五步全部不变；V6 后增量为看板 V7 回填/报告简报 V7/一致性 V7/登记同步，无门禁跨越，工时不下调，M1 达成（静态级）、M2–M5 未达成
- 约 12:14 CST 实查：候选目录仍空（无 symvers/两表，不预称 KMI，签名三选一不得默认），`firmware/vendor-odm-manifest.tsv` 仍不存在（R-070）；vendor/odm 音频清单已定版但不替代全量 manifest，L0 音频 OUT 不变
- S3 NO-GO 不变（★/异地仍缺、P-05M 已挂）；S5 staging T1–T3 合成满足、dropbear EQ-1 关闭但 EQ-2/EQ-3/T5 未关闭；S6 草案未求值、Mesa M0 待决；S7 设计未实施、super 尾部禁用，hashtree 执行中（scratch 约 5.8 GB 仍增长）仍 2/8（仅全六 `PASS_STATIC_ONLY` 记 8/8）；S8 设计级、G6 默认禁用
- 计数带时点：回归 80/0/9 已多跑实测（约 12:07–12:11 CST，9 SKIP 不折入）、证据哈希同步窗口 55/0/1（漂移可复发 R-072）；研究包 GH 版 308 条目 / 11,184,943 B / `9c8e914f…98d3` 登记已同步，指针以登记处现行口径为准，同卷不满足异地；风险至少 72 条，当前唯一需用户拍板为 ②★备份+异地授权范围

## V8 当前口径追加（并行 HJ，2026-12-24 约 12:16 CST，append-only）

> 本段取代上方 V7 段的计数与时点（历史保留不改写）；详细口径见 [docs/ROADMAP.md §14](docs/ROADMAP.md)、[阶段报告 V8](docs/STAGE_REPORT_V8_2026-12-24.md)、[简报 V8](docs/BRIEFING_V8_2026-12-24.md)、[阶段报告 V9](docs/STAGE_REPORT_V9_2026-12-24.md)、[简报 V9](docs/BRIEFING_V9_2026-12-24.md)。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变；本段不授权任何设备动作。

- 路线、关键路径、三道未跨之门（① 候选 symvers+protected 交集 ② ★备份+异地 ③ 绑哈希探针授权）与决策队列五步全部不变；V7 后唯一实质增量为 dropbear EQ-2/EQ-3 逻辑冒烟关闭至 `SMOKE_LOGIC_ONLY`，其余为看板/报告/一致性 V8 与登记同步，无门禁跨越，工时不下调，M1 达成（静态级）、M2–M5 未达成
- 约 12:16 CST 实查：候选目录仍空（0 项，无 symvers/两表，不预称 KMI，签名三选一不得默认），`firmware/vendor-odm-manifest.tsv` 仍不存在（R-070）；vendor/odm 音频清单已定版但不替代全量 manifest，L0 音频 OUT 不变
- S3 NO-GO 不变（★/异地仍缺、P-05M 已挂）；S5 staging T1–T3 合成满足、dropbear EQ-2/EQ-3 关闭至 `SMOKE_LOGIC_ONLY` 但 S-C pin aarch64/T5 未关闭、不得宣称 SSH 就绪；S6 草案未求值、Mesa M0 待决；S7 设计未实施、super 尾部禁用，hashtree 执行中（scratch 约 7.1 GB 仍增长）仍 2/8（仅全六 `PASS_STATIC_ONLY` 记 8/8）；S8 设计级、G6 默认禁用
- 计数带时点：回归 GR 约 12:13–12:14 CST 实跑 80/0/9（链接 1070/0，9 SKIP 不折入）、证据哈希同步窗口 55/0/1（漂移可复发 R-072）；研究包 GS 版 312 条目 / 11,214,391 B / `cb676176…4157` 登记已同步，指针以登记处现行口径为准，同卷不满足异地；风险至少 72 条，当前唯一需用户拍板为 ②★备份+异地授权范围

## V9 当前口径追加（并行 HT，2026-12-24 约 12:18 CST，append-only）

> 本段取代上方 V8 段的计数与时点（历史保留不改写）；详细口径见 [docs/ROADMAP.md §15](docs/ROADMAP.md)、[阶段报告 V10](docs/STAGE_REPORT_V10_2026-12-24.md)、[简报 V10](docs/BRIEFING_V10_2026-12-24.md)。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变；本段不授权任何设备动作。

- 路线、关键路径、三道未跨之门（① 候选 symvers+protected 交集 ② ★备份+异地 ③ 绑哈希探针授权）与决策队列五步全部不变；V8 后无实质增量，增量为看板回填/报告简报 V10/一致性 V9/索引补收/研究包再滚动与登记同步，无门禁跨越，工时不下调，M1 达成（静态级）、M2–M5 未达成
- 约 12:18 CST 实查：候选目录仍空（0 项，无 symvers/两表，不预称 KMI，签名三选一不得默认），`firmware/vendor-odm-manifest.tsv` 仍不存在（R-070）；vendor/odm 音频清单已定版但不替代全量 manifest，L0 音频 OUT 不变
- S3 NO-GO 不变（★/异地仍缺、P-05M 已挂）；S5 staging T1–T3 合成满足、dropbear EQ-2/EQ-3 关闭至 `SMOKE_LOGIC_ONLY` 但 S-C pin aarch64/T5 未关闭、不得宣称 SSH 就绪；S6 草案未求值、Mesa M0 待决；S7 设计未实施、super 尾部禁用，hashtree 执行中（scratch 约 8.3 GB 仍增长）仍 2/8（仅全六 `PASS_STATIC_ONLY` 记 8/8）；S8 设计级、G6 默认禁用
- 计数带时点：回归 GR 约 12:13–12:14 CST 实跑 80/0/9（链接 1070/0，9 SKIP 不折入）、证据哈希漂移后登记同步约 12:17 CST 复跑 55/0/1（漂移可复发 R-072）；研究包 HG 版 316 条目 / 11,176,820 B / `d59e4ca9…cd20` 登记已同步，指针以登记处现行口径为准，同卷不满足异地；风险至少 72 条，当前唯一需用户拍板为 ②★备份+异地授权范围

## V10 当前口径追加（并行 IG，2026-12-24 约 12:20 CST，append-only）

> 本段取代上方 V9 段的计数与时点（历史保留不改写）；详细口径见 [docs/ROADMAP.md §16](docs/ROADMAP.md)、[阶段报告 V11](docs/STAGE_REPORT_V11_2026-12-24.md)、[简报 V11](docs/BRIEFING_V11_2026-12-24.md)。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变；本段不授权任何设备动作。

- 路线、关键路径、三道未跨之门与决策队列五步全部不变；V9 后唯一实质增量为全量 vendor/odm manifest 落盘（6,195 条），但 369 token 求交未做、R-070 不关闭，无门禁跨越，工时不下调，M1 达成（静态级）、M2–M5 未达成
- 约 12:20 CST 实查：候选目录仍空（0 项，无 symvers/两表，不预称 KMI，签名三选一不得默认）；`firmware/vendor-odm-manifest.tsv` 已存在（719,991 B / 6,196 行 / `ee15659f…e3ae`），`gen80600_gmu.bin` 在表、蓝牙/WiFi 板级不在 vendor/odm 不得宣称 MISSING
- S3 NO-GO 不变（★/异地仍缺、P-05M 已挂）；S5 dropbear 仍 `SMOKE_LOGIC_ONLY` 非 T5、不得宣称 SSH 就绪；S6 草案未求值、Mesa M0 待决；S7 设计未实施、super 尾部禁用，hashtree 执行中（scratch 约 9.7 GB 仍增长）仍 2/8（仅全六 `PASS_STATIC_ONLY` 记 8/8）；S8 设计级、G6 默认禁用
- 计数带时点：回归 GR 80/0/9、HN 79/1/9（唯一 FAIL 登记漂移，链接 1229/0），证据哈希漂移 52/3/1，R-072 不关闭；研究包 HX 版 324 条目 / 11,248,506 B / `468ad3e5…e98` 原子落盘、登记待同步，指针以登记处为准，同卷不满足异地；风险至少 72 条，当前唯一需用户拍板为 ②★备份+异地
## V11 当前口径追加（并行 IU，2026-12-24 约 12:23 CST，append-only）

> 本段取代上方 V10 段的计数与时点（历史保留不改写）；详细口径见 [docs/ROADMAP.md §17](docs/ROADMAP.md)、[阶段报告 V13](docs/STAGE_REPORT_V13_2026-12-24.md)、[简报 V13](docs/BRIEFING_V13_2026-12-24.md)、[固件对账](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md)。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变；本段不授权任何设备动作。

- 路线、关键路径、三道未跨之门与决策队列五步全部不变；V10 后实质增量为 369 token × vendor/odm 对账完成（六类闭合 369，判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`），但独立镜像成员清单/重跑求交/`.mdt` 枚举未做、R-070 不关闭，无门禁跨越，工时不下调，M1 达成（静态级）、M2–M5 未达成
- 约 12:23 CST 实查：候选目录仍空（0 项，无 symvers/两表，不预称 KMI，签名三选一不得默认）；manifest 719,991 B / 6,196 行 / `ee15659f…e3ae` 复算一致；对账 onyx 子集 SUPPLIED 11 / PERSIST-ONLY 1 / MISSING 37，WiFi/远程/蓝牙预期他源不得宣称真缺失，aw882xx PID monitor 八件全无为新未决
- S3 NO-GO 不变（★/异地仍缺、P-05M 已挂）；S5 dropbear 仍 `SMOKE_LOGIC_ONLY` 非 T5、不得宣称 SSH 就绪；S6 草案未求值、Mesa M0 待决；S7 设计未实施、super 尾部禁用，hashtree scratch 约 10.20 GB 短时稳定但无全六结果、仍 2/8（仅全六 `PASS_STATIC_ONLY` 记 8/8）；S8 设计级、G6 默认禁用
- 计数带时点：回归 IE 约 12:21–12:22 CST 实跑 80/0/9（链接 1298/0，证据哈希 55/0/1 同步窗口，R-072 不关闭）；研究包 HX 版 324 条目 / 11,248,506 B / `468ad3e5…e98` 登记已同步，指针以登记处为准，同卷不满足异地；风险至少 72 条，当前唯一需用户拍板为 ②★备份+异地

## V12 当前口径追加（并行 JJ，2026-12-24 约 12:25 CST，append-only）

> 本段取代上方 V11 段的计数与时点（历史保留不改写）；详细口径见 [docs/ROADMAP.md §18](docs/ROADMAP.md)、[阶段报告 V15](docs/STAGE_REPORT_V15_2026-12-24.md)、[简报 V15](docs/BRIEFING_V15_2026-12-24.md)、[固件对账](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md)。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变；本段不授权任何设备动作。

- 路线、关键路径、三道未跨之门与决策队列五步全部不变；V11 后无实质增量、无门禁跨越，增量为对账回填/路线驱动 V11/风险决策 V12/构建恢复 SBOM V11/状态 V14/一致性 V13/报告简报 V15/索引补收与登记同步，工时不下调，M1 达成（静态级）、M2–M5 未达成
- 约 12:25 CST 实查：候选目录仍空（0 项，无 symvers/两表，不预称 KMI，签名三选一不得默认）；manifest 719,991 B / 6,196 行 / `ee15659f…e3ae` 复算一致；对账维持 `INTERSECTION_DONE_SUPPLY_UNCLOSED`（onyx 子集 11/1/37，独立镜像清单未做，R-070 不关闭，aw882xx PID monitor 八件全无）
- S3 NO-GO 不变（★/异地仍缺、P-05M 已挂）；S5 dropbear 仍 `SMOKE_LOGIC_ONLY` 非 T5、不得宣称 SSH 就绪；S6 草案未求值、Mesa M0 待决；S7 设计未实施、super 尾部禁用，hashtree scratch 10,196,658,420 B 无全六结果、仍 2/8（仅全六 `PASS_STATIC_ONLY` 记 8/8）；S8 设计级、G6 默认禁用
- 计数带时点：回归 IE 约 12:21–12:22 CST 实跑 80/0/9（链接 1298/0），证据哈希约 12:25 CST 复跑 55/0/1 同步窗口（R-072 不关闭）；研究包 IO 版 329 条目 / 11,280,999 B / `2940ef89…f85` 登记已同步，指针以登记处为准，同卷不满足异地；风险至少 72 条，当前唯一需用户拍板为 ②★备份+异地

## V13 当前口径追加（并行 MP，2026-12-24 约 12:48 CST，append-only）

> 本段取代上方 V12 段的计数与时点（历史保留不改写）；详细口径见 [阶段报告 V21](docs/STAGE_REPORT_V21_2026-12-24.md)、[简报 V21](docs/BRIEFING_V21_2026-12-24.md)、[一致性 V19](docs/audit/CONSISTENCY_V19_2026-12-24.md)。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变；本段不授权任何设备动作。

- 路线、关键路径、三道未跨之门（① 候选 symvers+protected 交集 ② ★备份+异地 ③ 绑哈希探针授权）与决策队列五步全部不变；V12 后实质增量密集（hashtree 8/8、供给合并求交、Nix 求值打通）但无门禁跨越，工时不下调，M1 达成（静态级）、M2–M5 未达成
- 约 12:48 CST 实查：候选目录仍空（0 项，无 symvers/两表，不预称 KMI，签名三选一不得默认）；供给 369×六源合并求交 `SUPPLIED` 48 / `AMBIG` 2 / `EMBEDDED` 8 / `MISSING` 288，onyx 子集 27/2/1/8/11，R-070 推进至 6/7 仍未满足，供给存在 ≠ 运行时加载
- S3 NO-GO 不变（★/异地仍缺、P-05M 已挂，菜单永不选 FFU/Mass Storage、logfs diff 观测已回填）；S5 便携 Nix 2.36.1 落地求值、pin dropbear 2026.95 达标、`flake.lock` 已落仓，但可写 store/A2/S-C 未闭合，仍 `SMOKE_LOGIC_ONLY` 非 T5、不得宣称 SSH 就绪；S6 Mesa 路径 B 当前无可升目标、M0 待决不代选；S7 设计未实施、super 尾部禁用，hashtree 真实六分区 `PASS_STATIC_ONLY` 样本内部 **8/8**、G-D5 hashtree 部分关闭（FEC 未验、包内 CRC/MD5 另一半未关）；S8 设计级、G6 默认禁用
- 计数带时点：回归 KT 约 12:40–12:41 CST 实跑 87/0/10（链接 1632/0，10 SKIP 不折入），证据哈希 MC 约 12:45 CST 57/0/1（漂移可复发 R-072）；研究包 LS 版 402 条目 / 11,523,076 B / `8aef23df…d73` 登记已同步，指针以登记处为准，同卷不满足异地；风险至少 72 条，当前唯一需用户拍板为 ②★备份+异地

## V14 当前口径追加（并行 NI，2026-12-24 约 13:02 CST，append-only）

> 本段取代上方 V13 段的计数与时点（历史保留不改写）；详细口径见 [阶段报告 V23](docs/STAGE_REPORT_V23_2026-12-24.md)、[简报 V23](docs/BRIEFING_V23_2026-12-24.md)、[一致性 V20](docs/audit/CONSISTENCY_V20_2026-12-24.md)。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变；本段不授权任何设备动作。

- 路线、关键路径、三道未跨之门（① 候选 symvers+protected 交集 ② ★备份+异地 ③ 绑哈希探针授权）与决策队列五步全部不变；V13 后登录链闭合（MX/ND）但无门禁跨越，工时不下调，M1 达成（静态级）、M2–M5 未达成
- 约 13:02 CST 实查：候选目录仍空（0 项，无 symvers/两表，不预称 KMI，签名三选一不得默认）；供给维持 48/2/8/288、onyx 子集 27/2/1/8/11，LQ mdt 在表七集完整、三集零供给未决，R-070 仍 6/7 未满足，供给存在 ≠ 运行时加载
- S3 NO-GO 不变（★/异地仍缺、P-05M 已挂，菜单永不选 FFU/Mass Storage、logfs diff 观测维持）；S5 登录链推进：MD tmpfs 会话 store、MO dropbear A2 身份、MU 静态 busybox applet 15/15、MX qemu 目标件冒烟（busybox 全过、aarch64 dropbear+ash 回环登录成功错钥拒绝）、ND 裁定 `SMOKE_PASS_T5`（T5≠stage1 SSH 就绪，真实钥源/T4/A5 未关闭，qemu 不证 ACK/gadget/NSS）；MV 打包器默认 require 关闭无钥残余（79/79）；MR `lsm=` 默认净效果禁用 SELinux 已入决策队列待拍板（A/B/C 未代选，不得保留隐式默认），`root=fstab` 探针 cmdline 分线；S6 Mesa M0 待决不代选；S7 设计未实施、super 尾部禁用，hashtree 样本内部 8/8、G-D5 hashtree 部分关闭（FEC/包内 CRC-MD5 另一半未关）；S8 设计级、G6 默认禁用
- 计数带时点：回归 LV/MS 约 12:52–12:56 CST 实跑 99/0/14（链接 1772/0 起、14 SKIP 不折入），证据哈希 NC 约 13:00 CST 57/0/1（漂移可复发 R-072）；研究包 MZ 版 429 条目 / 11,576,456 B / `272fd0cc…d8` 本节复算一致、登记已同步，指针以登记处为准，同卷不满足异地；风险至少 72 条，当前唯一需用户拍板主项为 ②★备份+异地，子决策待拍板含签名/SiPolicy/pstore/Mesa/LSM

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

FAIL-5 已用官方 clang r510928 清零（3905/3905、kmi-check 6344/6344）；探针 UKI v3（89 件供应商闭包）静态 ACCEPT；★A 集 7/7 整镜像采集+异地 Drive 加密快照完成，残余 B 集内容与 userdata 核心集（中继停滞，等 WiFi/USB）；L1 WiFi 推荐基线 75 件、显示/触控 93 件、音频 63 件、btqca .ko 静态通过；NixOS minimal 断言 2→0、全构建等 aarch64 builder。三门：①KMI CRC 闭合残余签名定版+运行时 ②★残余 B 集+userdata ③探针绑哈希授权未给。探针 NO-GO，UNVERIFIED 禁刷；本节取代此前「候选目录仍空/★为唯一待拍板」口径，历史正文保留不改。阶段口径：仍在探针前门禁期，未跨任一门。
