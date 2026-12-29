# ONYX vendor/odm 全量供给 manifest（2026-12-24，并行 GI）

> 主机侧只读清单：只记路径/大小/SHA256/链接目标，专有内容未转录、未打包分发，
> 提取树已清理。未碰设备、未运行包内脚本、未改共享看板。
> 样本为同版本官方 Fastboot 包 `OS3.0.303.0.WOLCNXM`（溯源 `firmware/PROVENANCE.md`），
> 与本机（官改系统）逐字节等同未证（U1）。schema 依
> [VENDOR_SUPPLY_2026-12-24.md](VENDOR_SUPPLY_2026-12-24.md) §4（BO 契约）+ `type` 列。

## 1. 产出

- `firmware/vendor-odm-manifest.tsv`：6,196 行（含表头），SHA256
  `ee15659fce080285d6e5772231dcba29b0cd1641f8138d7b8f165c73c132e3ae`
- `firmware/vendor-odm-manifest.json`：汇总，SHA256
  `425bd94091adf1779b1ef6fd4fb72719eada001aa169d2c855531c5a3bd6b7bf`
- `scripts/inventory-vendor-odm-full.py`：生成脚本，SHA256
  `803a1514fc4f5d2fba163c78a0ce3836842bfcf11de7fd5545a37f60ce710920`
- 列：`source path size sha256 link_target type`；symlink 不跟随只记目标，
  dir/symlink size=0、sha256 空；特殊文件逐项登记 type（本批无 fifo/socket/device）。

注：manifest 位于 `firmware/` 下，研究包现行排除规则只保留 5 个元数据文件，
本清单是否入包由集成线定版（内容仅路径/哈希，BO §3.6 允许入研究包）。

## 2. 输入与提取（实测）

- 复用 J/W 线已提取分区镜像（`firmware/scratch-wifi/{vendor,odm}_a.img`），
  本线复算 SHA256 与 W 线登记逐字一致：
  `vendor_a` 1,760,661,504 B `8308f0bb…f777`；
  `odm_a` 1,620,733,952 B `6de9e5c1…ff1`。与 LP 元数据 size 对账一致。
- 均为 EROFS；`fsck.erofs --extract --no-preserve`（本地 apt 缓存 deb 解包工具，
  同 W 线）两分区 rc=0，提取至 `firmware/scratch-gi/`，清单生成后已删除提取树。
  分区镜像本身属 scratch-wifi，未动。

## 3. 全量计数

| source | 条目 | file | dir | symlink | file 总字节 | 唯一哈希 |
|---|---|---|---|---|---|---|
| vendor_a | 4,033 | 3,505 | 225 | 303 | 2,494,758,802 | 3,400 |
| odm_a | 2,162 | 1,990 | 160 | 12 | 2,118,107,343 | 1,587 |
| 合计 | 6,195 | 5,495 | 385 | 315 | 4,612,866,145 | — |

- 与 W 线扫描口径对账：W 记 vendor 3,808 / odm 2,002 条目 = 本表 file+symlink
  （3,505+303 / 1,990+12），逐字闭合。
- W 音频子清单 370 行逐项核对：370/370 在本表命中且 size+SHA256 一致，
  0 缺失、0 不一致（BO 验收判据 6 的音频一致性子项满足）。
- vendor 顶层 18 目录（含 `bt_firmware/`、`dsp/`、`firmware/`、`modem_firmware/`、
  `odm_dlkm/`、`rfs/`）；odm 顶层 9 目录（含 `mitee/`、`vendor/`）。
- `firmware/` 路径条目合计 394。

## 4. 跨源同路径分叉（BO §5.1）

同相对路径 file 共 18：哈希一致 4、**不一致 14**，含
`etc/audio/audio_module_config_primary.xml`、
`etc/audio/sku_tuna/resourcemanager_tuna_mtp.xml`（与 W 线「odm 定制版」结论一致）、
`etc/passwd`、`etc/group`、`etc/ueventd.rc`、`etc/fs_config_files`、
dolby/camera/sensors 配置等。Linux 侧取舍须逐项登记，禁止默认 odm 覆盖
（完整名单可由 manifest 两 source 同 path 求交复算）。

## 5. 关键项存在性抽查（路径级，非求交定版）

- 在表：`vendor/firmware/gen80600_gmu.bin`（GPU GMU）、
  `odm/firmware/aw882xx_acf.bin`、`odm/firmware/sipa.bin`（同 W 线定版）、
  `vendor/etc/wifi/wcn7750/WCNSS_qcom_cfg.ini`；
  `vendor/firmware/wlan/qca_cld/wcn7750/wlan_mac.bin` 为 symlink
  （目标见 manifest，PERSIST-ONLY 类不提取值）。
- **不在 vendor/odm 表内**：`bd_o10u.elf`（WiFi board）、
  `ornbtfw10.mbn`/`ornnv10.bin`（蓝牙 orne）、任何 `hmt*` 文件；
  `vendor/bt_firmware/` 为空目录。判读：供给应在独立镜像
  （NON-HLOS/BTFM/MODEM-FW）或 persist，**不得据此宣称 MISSING**，
  待独立镜像成员清单后求交（BO §2/§6.5 未关闭）。
- odm 含双供面板显示配置目录（`etc/disp0/mdss_dsi_o10u_36_02_0b_dsc_vid/` 等，
  路径级存在性；本机 42 供身份不变、双供纪律不变）。

## 6. 边界与未关闭

- 本线关闭 BO §8.1（vendor/odm 解包+manifest）与 §8.2（EROFS magic 实测）；
  **R-070 供给闭包仍未满足**：369 token 求交分类（BO §5/§6.2-6.3）、
  独立镜像（NON-HLOS/BTFM/MODEM-FW/dspso）成员清单与 `.mdt` 分段枚举、
  反向表、AW PID/面板双供/bd 区域三处分叉定版均未做。
- 供给存在 ≠ 运行时加载成功；search path/版本校验待探针/L1。
- 探针 NO-GO、UNVERIFIED 禁刷、L0 冻结不变；本文件不授权任何设备动作。
