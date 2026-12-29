# ONYX-LINUX 一致性审计 V29（轻量：哈希/指针/重复记账）

- 日期：2026-12-25（Asia/Shanghai），审计时点约 14:23 CST。主机侧只读，只报不改；本文件为唯一新增，未碰设备、未改任何原件/看板。
- 范围：[CONSISTENCY_V28_2026-12-25.md](CONSISTENCY_V28_2026-12-25.md) 之后增量（伊蕾娜 remoteproc/SCM、RPMh、cpuidle、AOSS/QMP、SMEM/IPCC/SMP2P、watchdog、hwspinlock、SPMI、RTC、TCSR、ADC、temp-alarm、PON、PMIC GPIO、SDAM、LPG、LED/闪光灯结论、结论汇总再更新至 24 份/878 行及批量记账，研究包 603→621 条目）的哈希、研究包指针、索引覆盖与重复记账。

## 1. 本线实跑

| 项 | 结果 | 与登记 |
|---|---|---|
| 证据哈希 `check-evidence-hashes.py` | **60 PASS / 0 FAIL / 1 SKIP**（total 61） | 一致；SKIP 不折入 PASS |
| 静态回归 `ci-local-cron.py` 全量 | **109 / 0 / 17**（total 126，rc=0，22.3s），相对链接 **2769 / 0 断裂** | 与 621 条目批次登记一致 |
| 研究包实包 | **621 条目** / 13,396,901 B / SHA256 `efefb420…83ae` | 双索引最新指针同为 621，不滞后 |
| 五看板入包 | PROJECT/TASK/CHANGELOG/EVIDENCE/RESEARCH 与包内逐字节一致 | 一致 |
| docs 覆盖 | docs 共 363 份 .md，**363/363 在研究包内、363/363 入 RESEARCH_INDEX** | 见 §2 索引口径观察 |
| UKI v4 | 40,804,352 B / `c4c84aed…83f1b` 复算一致 | 第二段授权绑此哈希，未被 v5 草案替换 |
| FD img（第一段载荷） | 3,645,440 B / `64ae5dd9…31178` 复算一致 | 与授权绑定一致 |

## 2. 观察（非冲突，只报不改）

1. **索引口径**：363 份 docs 中 RESEARCH_INDEX 文件名命中 363/363，EVIDENCE_INDEX 193/363（V28 为 175/345，增量为伊蕾娜结论类入册）。双索引并集覆盖；后续引用勿称「每份 docs 均入 EVIDENCE」。
2. **重复记账存量未增**：长度 >80 字符长行中同时出现在 ≥3 份看板仍 **25 条**，与 V24–V28 同数；增量批次维持分工（PROJECT/TASK 状态节、CHANGELOG 一行、双索引指针行），无新增同文复制。存量只报不删。
3. 本文件（V29）为审计后新增，尚未入索引/研究包，下次批量记账同批补收（预期内一代滞后，R-072 结构仍未关闭）。
4. 三门口径各看板最新节一致：①KMI CRC 闭合+签名 (a) 定版，残余运行时；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 UKI v4）。NO-GO，UNVERIFIED 禁刷。

## 3. 证据等级提醒

本审计全绿均为静态/文件级证据，不构成启动、KMI 运行时、恢复或真机验证；三道门无一跨越，探针 NO-GO 不变。伊蕾娜结论均为转达未本地复核原文，引用须带本地口径修正清单。
