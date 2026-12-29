# R-070 固件供给清单复核（2026-12-25）

主机侧只读复核，未碰设备、未下载/提取专有本体、未改清单原件与看板。承接 [FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md](../hardware/FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md)（含 §7 append-only 改判）、[L1_WIFI_FIRMWARE_SUPPLY_RECHECK_2026-12-25.md](../kernel/L1_WIFI_FIRMWARE_SUPPLY_RECHECK_2026-12-25.md)、[MDT_COMPLETENESS_LQ_2026-12-24.md](../hardware/MDT_COMPLETENESS_LQ_2026-12-24.md) 与 [RISK_R064_R072_RECHECK_2026-12-25.md](RISK_R064_R072_RECHECK_2026-12-25.md)。样本 `OS3.0.303.0.WOLCNXM`，与本机官改系统逐字节等同未证（U1）；供给存在 ≠ 运行时加载。

## 本线复算（与登记一致）

- 清单原件哈希复算一致：merged TSV 370 行 `fc18f085…342`、反向表 1,564 行 `e5336248…722`、JSON `83ea1621…a3`、脚本 `73b7d577…566`（`--self-test` PASS）；两输入 manifest 哈希与 JSON `inputs` 登记一致（vendor/odm 6,196 行 `ee15659f…`、四独立镜像 2,313 行 `e2103937…`）。六源 file+symlink 7,102 件（vendor_a 3,808、odm_a 2,002、NON-HLOS 603、BTFM 67、MODEM-FW 530、dspso 92）。
- TSV 原始计数闭合 369：`SUPPLIED` 48、`SUPPLIED-AMBIG` 2、`MISSING` 296、`TEMPLATE-INST` 10、`PERSIST-ONLY` 2、`OUT-OF-SCOPE` 11；onyx 子集 49 为 27/2/1/19。**口径漂移（只报不改）**：TSV/JSON/脚本仍为 §7 改判前形态，现行口径以 LM §7 为准——aw882xx PID 八件改判 `SUPPLIED-EMBEDDED` 后 `MISSING` 288、子集 `MISSING` 11；脚本重跑分类支持仍待集成批，引用计数须注明口径。

## 子集 MISSING 11 逐项现状

| 组 | 件 | 现状 |
|---|---|---|
| WiFi 5 | `wcn7750/athwlan.bin`、`wcn7750/athsetup.bin` | 六源无同名、独立路径串在场，潜在阻塞不变 |
| | `wifi_module_param.ini` | 六源无同名，可能可选/运行时生成，未证 |
| | `config.ini` | 2026-12-25 复核降级：qca_cld3 内仅日志文案，非请求证据；形式上仍计 11 之内，实质未决为其余 10 |
| | `qdss_trace_config.cfg` | 裸名无、wcn7750 两变体在场，推断拼名取变体，未证 |
| 远程 4 | `wcnss.mdt`、`slpi.mdt`、`spss1t.mdt`、`Q6-SFR.bin` | 六源无同名无分段，可能未装配/他源，未证 |
| 装配/NV 2 | `lt9611uxc_fw.bin`、`aw8697_haptic_nv.bin` | 装配未知 / NV 来源未知，不变 |

## BO §6 验收现状：6/7（第 4 项部分）

1. manifest 完整性 ✔（限六源；mi_ext/product/system/system_ext/persist/tz 未清单化，缺失不得称真缺失）
2. onyx 子集逐项分类 ✔（AMBIG 两件取舍已登记：取 wcn7750 件、kiwi 禁用，待布局落位）
3. 369 六类计数闭合 ✔（现行口径含 `SUPPLIED-EMBEDDED` 8，见上漂移注）
4. `.mdt` 分段枚举+完整性 ◐：在表七集（adsp 55/cdsp 15/modem 34/wpss 12/adsp_dtb·cdsp_dtb·modem_dtb 各 3）静态完整已判；wcnss/slpi/spss1t 三集零供给未决
5. 蓝牙 orn 供给实证 ✔（`ornbtfw10.mbn`/`ornnv10.bin` 在 BTFM；hmt*20 禁用不入闭包）
6. 反向表+音频一致性 ✔（IC 视图 302 件与 IC 一致、RTP 编号映射仍未证；IW 严格视图 1,261 件只登记）
7. 无专有内容入清单 ✔（仅路径/大小/哈希/链接目标）

## 判定

**R-070 仍未满足、不预关**（中，6/7 未满足口径不变）：子集 MISSING 11（实质 10）归宿未明、RTP 编号映射未证（53 候选+115 波形）、AMBIG 与 bd 区域/面板双供分叉未落位定版、mdt 三集零供给、Linux `/lib/firmware` 布局与 search path（FAT `image/` 前缀、wcn7750 子目录、kiwi/hmt/gl/in 排除）未定版、未清单化来源仍可能藏供给。关闭须清单全闭+运行时加载实证；探针 NO-GO、UNVERIFIED 禁刷、L0 冻结不变。本文待下批批量记账入包。
