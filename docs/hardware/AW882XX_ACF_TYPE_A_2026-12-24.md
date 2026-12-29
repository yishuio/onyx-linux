# ONYX aw882xx ACF 条目表元数据解析（2026-12-24，并行 KO）

> 主机侧只读：样本 `OS3.0.303.0.WOLCNXM` 官方包 `odm_a` 内
> `firmware/aw882xx_acf.bin`，只记条目类型/偏移/大小/计数，
> 专有 payload 本体未转录、未复制、未分发。未碰设备、未改
> 共享看板。承接 [AW882XX_PID_MONITOR_SUPPLY_2026-12-24.md](AW882XX_PID_MONITOR_SUPPLY_2026-12-24.md)
> （KE）关闭路径第 1 步。与本机（官改系统）逐字节等同未证（U1）。

## 1. 结论

**ACF 内嵌 type-0xa（monitor）条目实证存在：10 条目中 2 条。**
KE 的首选假设「ACF 内嵌」由「中（首选待证）」升级为
**已验证（样本静态）**。八件独立 `aw882xx_pid_*_monitor.bin`
在 vendor/odm 无供给的事实不变，但供给形态为 ACF 内嵌，
八 token 应由集成线改判 `SUPPLIED-EMBEDDED`（家族超集，
实际取用内嵌条目，不按 PID 文件名取一）。

## 2. 输入溯源与复核

- `firmware/scratch-hashtree/super.img`（EC 线已提取的 sparse
  super，只读复用）经 `scripts/sparse-lp-extract.py` 选择性提取
  `odm_a`：1,620,733,952 B，SHA256 `6de9e5c1…ff1`，与 GI 线
  登记逐字一致。
- `fsck.erofs --extract --no-preserve`（rc=0）提取 odm 树，
  `firmware/aw882xx_acf.bin` 3,392 B，SHA256
  `c05c69e65aee96a04976116c3bd2462b0c0a5dee0023274f1339447a5827b15e`，
  与 `firmware/vendor-odm-manifest.tsv` 登记逐字一致。
- 解析后 scratch 提取物已清理（可由官方包重建）。

## 3. 格式依据（样本 .ko 静态反汇编）

`aw882xx_dlkm.ko` 的 `aw882xx_dev_parse_check_acf` /
`aw882xx_dev_parse_acf` / `aw_dev_parse_data_by_sec_type`：

- 文件头：`+0` magic `0x0a15f908`；`+52` 条目表总字节数；
  `+56` 条目数；`+60` 条目表偏移；`+64` 版本标记
  （`1`→64 B 条目，`0x01000000`→96 B 条目）。
  驱动校验：`field_52 + entries_off + Σentry_len == 文件大小`，
  且每条目 `data_off + data_len <= 文件大小`、payload CRC-8
  （反射多项式 `0x8c`，init 0）与条目 `+40` 低字节相等。
- 条目（两步长共享头部）：`+0` bin_type；`+20/+22/+24/+26`
  u16 字段；`+28` sec_type（`0xa`=monitor，喂
  `aw882xx_monitor_parse_fw`；`0x4`=寄存器 bin）；`+32`
  data_len；`+36` data_off（相对文件首）。
- 选择语义（64 B 路径）：bin_type=2 条目以 `+20` u16 与设备
  序号匹配分组；sec_type=0xa 条目直接解析，不占 profile 槽。

## 4. 实测条目表（仅元数据）

文件头：magic 命中，field_52=640（=10×64），条目数=10，
条目表偏移=80，版本标记=1（64 B 条目），
Σentry_len=2,672，大小方程 `640+80+2672=3392` 闭合；
payload 区 720..3392 连续无间隙；10/10 条目 CRC-8 匹配。

| # | bin_type | sec_type | data_off | data_len | f20 | f22 | f24 | f26 |
|---|---|---|---|---|---|---|---|---|
| 0 | 2 | 4 | 720 | 292 | 0 | 65535 | 65535 | 6 |
| 1 | 2 | **10 (monitor)** | 1012 | 168 | 0 | 65535 | 65535 | 0 |
| 2 | 2 | 4 | 1180 | 292 | 0 | 65535 | 65535 | 0 |
| 3 | 2 | 4 | 1472 | 292 | 0 | 65535 | 65535 | 10 |
| 4 | 2 | 4 | 1764 | 292 | 0 | 65535 | 65535 | 1 |
| 5 | 2 | 4 | 2056 | 292 | 1 | 65535 | 65535 | 6 |
| 6 | 2 | **10 (monitor)** | 2348 | 168 | 1 | 65535 | 65535 | 0 |
| 7 | 2 | 4 | 2516 | 292 | 1 | 65535 | 65535 | 0 |
| 8 | 2 | 4 | 2808 | 292 | 1 | 65535 | 65535 | 10 |
| 9 | 2 | 4 | 3100 | 292 | 1 | 65535 | 65535 | 1 |

判读（样本依据，非运行时实证）：两组 f20=0/1 与 DT 两颗
`aw882xx_smartpa@34/@35` 同构，每组各含 1 条 168 B monitor
条目与 4 条 292 B 寄存器条目（f26=6/0/10/1，profile 槽候选）。
两条 monitor 条目长度与 CRC-8 字段相同（同长同校验值，
不据此宣称 payload 逐字节相同）。

## 5. 工具

- `scripts/parse-aw882xx-acf.py`（SHA256 `ad086a7e…35a6`）：
  只输出头/条目元数据与 CRC 匹配位，不输出 payload；
  `--self-test` 合成 7 例全 PASS（64/96 B 步长 × 有/无
  type-0xa、空表、坏 magic、短文件）。
- 实跑：`python3 scripts/parse-aw882xx-acf.py <aw882xx_acf.bin>`
  → `verdict: EMBEDDED_TYPE_A_PRESENT`，`monitor_entries: [1, 6]`，
  `sec_type_counts: {4: 8, 10: 2}`，exit 0。

## 6. 对 KE 假设表与门禁的影响

| KE 假设 | KO 后等级 |
|---|---|
| ACF 内嵌（type-10） | **已验证（样本静态）**：2 条，见 §4 |
| 真缺失但未被请求 | 不再需要解释供给；HAL 是否另写 `monitor_update` 覆盖更新仍未知（KE §2.1 机制不变） |
| 独立镜像 / persist / 改名 | 供给解释上不再需要；IW 清单求交仍可作排除性复核，非关闭前提 |
| HAL 内嵌下发 | 同上，非必需假设 |

边界：内嵌存在 ≠ 运行时 monitor 保护已生效（`hal_monitor`
模式下 HAL 行为、PID 定版、保护参数适配均未证）；扬声器
保护 L1/L2 的「保护表来源未定版」子项可由集成线据此关闭，
但 L1/L2 整体与 **R-070 供给闭包仍不因本线关闭**（独立镜像
清单、RTP 证明、fork 定版等其余项未完）；L0 静默、探针
NO-GO、UNVERIFIED 禁刷不变。本文不授权任何设备动作；
索引/对账改判/研究包登记待集成线。
