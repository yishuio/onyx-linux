# ONYX 独立镜像成员清单（NON-HLOS/BTFM/MODEM-FW/dspso，2026-12-24，并行 IW）

> 主机侧只读清单：从已核验同版官方 Fastboot 包
> `OS3.0.303.0.WOLCNXM`（见 `firmware/PROVENANCE.md`）选择性提取
> 四件独立镜像，识别文件系统后只记路径/大小/SHA256/类型，
> 专有内容未转录、未打包分发，提取树已清理。未碰设备、未运行
> 包内脚本、未改共享看板。样本与本机（官改系统）逐字节等同未证
> （U1）。承接 [FIRMWARE_INTERSECTION_2026-12-24.md](FIRMWARE_INTERSECTION_2026-12-24.md)
> （IC）§6 未关闭项「独立镜像成员清单」；供给存在 ≠ 运行时加载，
> **R-070 供给闭包仍未满足**（重跑 369 求交归集成线）。

## 1. 产出

- `scripts/inventory-independent-images.py`（SHA256 `ffbb898e…846`）：
  FAT16 纯 Python 解析（BPB/LFN/簇链，截断 fail-closed）+ ext4 经
  `debugfs rdump` 到临时目录后走查；未知 magic 拒绝。
- `firmware/independent-images-manifest.tsv`（2,313 行含表头，
  SHA256 `e2103937…e94`）：schema 与 vendor/odm 清单一致
  `source/path/size/sha256/link_target/type`。
- `firmware/independent-images-manifest.json`（`b0eb9952…e0b`）：汇总。
- 三件中两件在 `firmware/` 下，是否入研究包待集成线定版
  （同 GI/IC manifest 口径）。

## 2. 四镜像实测

| 镜像 | 大小 B | SHA256 前缀 | 文件系统 | 条目 | file/dir | file 字节 |
|---|---|---|---|---|---|---|
| `NON-HLOS.bin` | 127,922,176 | `ff72a09a…2f4` | FAT16 | 608 | 603/5 | 121,024,475 |
| `BTFM.bin` | 1,667,072 | `cd1a99f1…656` | FAT16 | 68 | 67/1 | 1,130,321 |
| `MODEM-FW.bin` | 133,451,776 | `033972a3…dc4` | FAT16 | 1,541 | 530/1,011 | 112,090,096 |
| `dspso.bin` | 67,108,864 | `599f52c1…aac` | ext4（卷名 `dsp`） | 95 | 92/3 | 42,496,208 |
| 合计 | — | — | — | **2,312** | 1,292/1,020 | — |

FAT16 三件均为 4096 B/扇区、4 扇区/簇、根目录下单一 `image/`
目录（LFN）；dspso 为 `adsp/`（74 file）+ `cdsp/`（18 file）+
`lost+found/`，内容为 ADSP/CDSP 用户空间 `.so`/shell，
**不含** `adsp.mdt`/`cdsp.mdt` 本体（在 NON-HLOS）。

## 3. IC 预期他源 27 件归宿核对

IC §3 预期他源 WiFi 13 + 远程处理器 12 + 蓝牙 2，逐项对本清单
basename 求交（路径后缀口径归集成线重跑）：

- **蓝牙 2/2 在 BTFM**：`image/ornbtfw10.mbn`（133,803 B）+
  `image/ornnv10.bin`（9,928 B），另有 `ornbtfw10.tlv/.ver`。
  BO §6.5「蓝牙 orne 供给实证」至此有供给侧实证。
  注意 BTFM 同时含 `hmtbtfw20.tlv/.ver` + `hmtnv20.*` 共 63 件
  他型固件——**禁用纪律不变**，存在 ≠ 可用，禁止误选。
- **WiFi 8/13 在 NON-HLOS `image/wcn7750/`**（该目录 106 file；
  另有他芯片 `image/kiwi/` 76 file，禁用勿混）：
  `bd_o10u.elf`（125,364 B，中国板级件实证）、
  `bd_o10ugl.elf`/`bd_o10uin.elf`（在表但 gl/in 禁用不变）、
  `bdwlan.bin`/`bdwlan.elf`、`phy_ucode.elf`、`aux_ucode.elf`、
  `regdb_xiaomi.bin`。仍无同名 5 件：`wcn7750/athwlan.bin`、
  `wcn7750/athsetup.bin`、`config.ini`、`wifi_module_param.ini`、
  `qdss_trace_config.cfg`（只有 `qdss_trace_config_{debug,perf}_v1.cfg`
  变体名，不升级供给）——归宿仍未明，不得宣称真缺失。
- **远程处理器 8/12 在表**：`adsp.mdt`+分段 55 件、
  `cdsp.mdt`+15、`wpss.mdt`+12（均 NON-HLOS，wpss 在
  `image/wcn7750/`）、`modem.mdt`+34（MODEM-FW）、
  `adsp_dtb/cdsp_dtb/modem_dtb.mdt` 各 +3 分段、`soccp.mbn`。
  分段编号有跳号（如 adsp 缺 b27/b55）属 MDT 正常形态，
  完整性归 mdt 契约判定，本文不判。仍无同名 4 件：
  `wcnss.mdt`、`slpi.mdt`、`spss1t.mdt`、`Q6-SFR.bin`。
- MODEM-FW 主体为 `image/modem_pr/mcfg/` 配置树（489 file，
  含 rf/mcfg_hw 大量变体）+ modem 分段集；NON-HLOS 另含
  40 个 `.mdt` basename（adsp/cdsp/wpss/ipa_fws/featenabler/
  支付与 OEM VM 等 TA 集），只登记存在性。

## 4. 边界与未关闭

- 本清单只关闭「独立镜像成员清单」一项；369 token 对四源重跑
  求交、WiFi 5 件与远程 4 件归宿、aw882xx PID monitor 供给源、
  RTP 编号映射、mdt 分段完整性、Linux `/lib/firmware` 布局与
  search path 适配（FAT `image/` 前缀、wcn7750 子目录）均未关闭，
  **R-070 不因本清单关闭**。
- 供给存在 ≠ 运行时加载成功；L0 冻结（WiFi/蓝牙/音频 OUT）
  不变；探针 NO-GO、UNVERIFIED 禁刷、R-001 纪律不变；
  本文件不授权任何设备动作。
