# L1 WiFi 固件五件供给清单复核（2026-12-25，主机侧只清单）

UNVERIFIED，未下载/未提取专有本体、未碰设备、未组镜像。
复核对象：[L1_WIFI_CLOSURE_2026-12-25.md](L1_WIFI_CLOSURE_2026-12-25.md)
「未决五件」与已供给清单，对照既有清单原件重跑同名检索 +
请求方模块字符串上下文（只读既有样本，只记文件名与邻接符号名）。
承接 [L1_WIFI_DT_WPSS_2026-12-25.md](L1_WIFI_DT_WPSS_2026-12-25.md) §4
字符串归属，本件补供给侧全清单复扫与 `config.ini` 上下文定性。

## 复扫范围（原件哈希前缀）

- `firmware/firmware-intersection-merged.tsv`（370 行，`fc18f085…`）：
  五件仍各一行 `MISSING / ONYX-UNRESOLVED-AFTER-MERGED`，无变化。
- `firmware/vendor-odm-manifest.tsv`（6,196 行，`ee15659f…`）+
  `firmware/independent-images-manifest.tsv`（2,313 行，`e2103937…`，
  NON-HLOS/BTFM/MODEM-FW/dspso）+ `artifacts/wifi-bt-2026-12-24/`
  `wcn7750-manifest.tsv`（107 行，`682f94eb…`）：六源口径不变。
  未清单化来源（mi_ext/product/system/system_ext/persist/tz）
  仍不在覆盖内，缺失判读不升级为真缺失。

## 五件逐项复核

| 件 | 六源同名 | 字符串上下文（本线实查） | 判读 |
|---|---|---|---|
| `wcn7750/athwlan.bin` | 无 | qca_cld3_wcn7750.ko 内恰 1 处独立路径串，邻接 `pld_*` 平台符号名 | 潜在真请求，L1 潜在阻塞不变 |
| `wcn7750/athsetup.bin` | 无 | 同上恰 1 处独立路径串，邻接 `pld_*` 符号名 | 同上 |
| `wifi_module_param.ini` | 无 | qca_cld3 内恰 1 处独立文件名串，邻接 INI 解析失败日志串 | 可能可选/运行时生成，未证 |
| `config.ini` | 无（vendor 仅 camera/thp 的 `*_config.ini`，无关） | qca_cld3 内恰 1 处，且只在日志文案「conflicts with config.ini (sub 20 MHz)」中，非独立路径/文件名串 | **新定性：该模块内为日志文案残留，非固件请求证据**；五件中可降级，余四件不变 |
| `qdss_trace_config.cfg` | 裸名无；NON-HLOS wcn7750 有 `_debug_v1`（5,383 B）/`_perf_v1`（4,688 B）两变体 | icnss2 内裸名 1 处 + 模板 `qdss_trace_config_%s%s.cfg` 1 处（cnss2 亦有模板）；QMI `wlfw_qdss_trace_config_download_*` 消息族在场 | 推断按模式拼名取变体，裸名可能不请求，未证 |

补充：qca_cld3/icnss2/cnss2 三件均无 `firmware=` MODULE_FIRMWARE
声明串，五件请求真实性不能由模块元数据定性，仍须运行时
（request_firmware 日志）或反汇编引用分析，L0 通过前不进 L1。

## 已供给清单复核（与闭包文档一致）

NON-HLOS `image/wcn7750/` 清单内逐件在场：`bd_o10u.elf`
（125,364 B，本机预期仍为推断）、`bdwlan.elf`/`bdwlan.bin`、
`phy_ucode.elf`、`aux_ucode.elf`、`regdb_xiaomi.bin`、
`wpss.mdt` + 12 分段（b00–b10、b12，缺 b11 为清单原样）、
qdss 两变体。vendor：`etc/wifi/wcn7750/WCNSS_qcom_cfg.ini`
（7,911 B）+ `firmware/wlan/qca_cld/wcn7750/` 下 cfg 与
`wlan_mac.bin` 两 symlink（persist-only，不打包分发不变）。
清单内另有闭包未登记三件，只登记存在性、不入闭包：
`Data.msc`（1,681,178 B）、`wpss.qdb`（515 B）、`regdb.bin`
（与 `regdb_xiaomi.bin` 同大小 24,278 B、哈希不同，取舍未定）。
gl/in board 件、kiwi 件、他机型 bd 件禁用不变。

## 结论

五件供给状态无变化（六源无同名），仅 `config.ini` 凭字符串
上下文从「未决」降为「日志文案残留（qca_cld3 内）」；athwlan/
athsetup 仍按潜在阻塞登记，不预设无害。R-070 供给闭包仍未
满足，探针 NO-GO、UNVERIFIED 禁刷不变。本件待下批批量记账。
