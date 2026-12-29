# ONYX .mdt 分段完整性核查（adsp/cdsp/modem/wpss，2026-12-24，并行 LQ）

> 主机侧离线核查：按 [MDT_SEGMENTS_2026-12-24.md](MDT_SEGMENTS_2026-12-24.md)
> （BV）契约，用 IW 独立镜像清单
> （[INDEPENDENT_IMAGES_MANIFEST_2026-12-24.md](INDEPENDENT_IMAGES_MANIFEST_2026-12-24.md)）
> 与 LM 合并求交枚举
> （[FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md](FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md)）
> 交叉核对，对 adsp/cdsp/modem/wpss 及三件 `_dtb` 做 ELF program
> header 逐段对账。样本同版官方包 `OS3.0.303.0.WOLCNXM`，与本机
> （官改系统）逐字节等同未证（U1）。未碰设备、未运行包内脚本、
> 未改共享看板；专有内容只在 scratch 内短暂提取、核查后已删除，
> 未打包未分发，只登记路径/大小/哈希/ELF 结构数值。
>
> **判定 `PRESENT_SETS_COMPLETE_STATIC_ONLY`**：在表七集分段完整且
> 逐段 size == `p_filesz`；`wcnss/slpi/spss1t` 三集六源零供给仍
> `MISSING-unresolved`，BO §6.4 由 LM 的「部分」推进为
> 「在表集完整性已判、三集零供给未决」，**R-070 仍未满足**。
> 分段完整 ≠ 可加载/可拉起（PAS 认证、reserved-memory、DT 节点、
> UEFI 交接时子系统状态、pd-mapper/adsprpcd 链均未证）；
> L0 冻结（远程处理器全 OUT）与探针 NO-GO 不变。

## 1. 产出与方法

- `scripts/check-mdt-completeness-lq.py`（SHA256 `b1e1aba4…41e`；
  `--self-test` 合成 8/8 PASS，含 LM 不一致、split-source、
  提取哈希不一致等负例证明谓词能失败）。
- `firmware/mdt-segments-lq.tsv`（498 行含表头，`55a231f1…826`）：
  BV §6 十二列分段枚举表（两镜像内全部 41 组）。
- `firmware/mdt-completeness-lq-checker.json`（`17abe313…418`）：
  BV 契约检查器 `scripts/check-mdt-segments.py` 原始报告。
- `firmware/mdt-completeness-lq-summary.json`（`c5058632…79d`）：
  本线汇总（含输入四文件 SHA256）。
- 三件在 `firmware/` 下，是否入研究包待集成线定版（同 GI/IC/IW/LM 口径）。

方法四步，任一不一致即 FAIL（fail-closed）：

1. 从已核验 tgz 选择性提取 `NON-HLOS.bin`/`MODEM-FW.bin`，
   镜像 size/SHA256 与 IW summary 逐项相等才继续；
2. FAT16 提取全文件到 `firmware/scratch-lq/`（截断/路径穿越
   fail-closed），与 IW manifest 逐文件对账：
   NON-HLOS 603/603、MODEM-FW 530/530，路径集/size/SHA256 全等，
   IW 清单在本两源上复现无误；
3. 委托 BV 检查器做 program header 对账（段 i ↔ `<stem>.b%02d`，
   size 须等于 `p_filesz`；本线不复制分类逻辑）；
4. LM `mdt_segment_sets` 十集（分段 id 集/计数/含头总字节）与
   六源 manifest 复算逐项一致；其余四源（vendor_a/odm_a/BTFM/dspso）
   对十个需求 stem 全搜，头与分段均零命中——无 split-source、
   无同名多组供给（`SUPPLIED-AMBIG` 不触发）。

## 2. 在表七集结论（全部 `SUPPLIED`，SPLIT 形态）

| 集 | source:dir | e_phnum | SEG-OK | SEG-EMPTY-EXPECTED | 含头总字节 | 头 SHA256 前缀 |
|---|---|---|---|---|---|---|
| adsp | NON-HLOS `image` | 57 | 55 | 2（b27/b55） | 30,225,490 | `08168eaa…` |
| cdsp | NON-HLOS `image` | 16 | 15 | 1（b14） | 3,559,405 | `4ae1ee32…` |
| modem | MODEM-FW `image` | 35 | 34 | 1（b33） | 76,591,235 | `8c0d4788…` |
| wpss | NON-HLOS `image/wcn7750` | 13 | 12 | 1（b11） | 8,348,246 | `adafc12f…` |
| adsp_dtb | NON-HLOS `image` | 3 | 3 | 0 | 164,836 | `8cbcf7bd…` |
| cdsp_dtb | NON-HLOS `image` | 3 | 3 | 0 | 46,140 | `1987524f…` |
| modem_dtb | MODEM-FW `image` | 3 | 3 | 0 | 137,204 | `2f368b31…` |

- **编号跳号已定版解释**：IW/LM 登记的跳号（adsp 缺 b27/b55、
  cdsp 缺 b14、modem 缺 b33、wpss 缺 b11）逐一对应
  `p_filesz == 0` 的空段，供给无文件属正常形态，
  不是缺段。七集 `SEG-MISSING`/`SEG-SIZE-MISMATCH`/`SEG-EXTRA`
  均为 0，段闭合 `SEG-OK + SEG-EMPTY-EXPECTED == e_phnum` 逐集成立。
- 七集头均为 ELF32 小端；主集 `e_machine=164`（Qualcomm DSP6）、
  `_dtb` 集 `e_machine=1`（EM_NONE 形态），与 DTB 载荷性质相容
  （仅结构登记，不推断加载语义）。
- 每集恰一段 `p_offset == 0`，登记为 `HASH-SEG-CANDIDATE`
  （BV 纪律：hash 段判定方法未定版，不升级为 `HASH-SEG` 断言；
  其形态为随头打包的独立分段文件 b00，size 与 `p_filesz` 相等）。
- 伴随文件登记（必需性未证）：`adspr/adsps/adspua.jsn`、
  `cdspr.jsn`、`modemr.jsn`、`wpss.qdb`；`modem_pr` 配置树
  在 MODEM-FW `image/modem_pr/`（LM 已登记 489 件），
  本线不判其加载必需性。

## 3. 反向枚举（两镜像全集）

- 两镜像共 41 组 `.mdt`（NON-HLOS 39 + MODEM-FW 2），
  **41/41 全部 `SUPPLIED`**：全局段级计数 `SEG-OK` 419 +
  `SEG-EMPTY-EXPECTED` 5 = 424，无缺段/尺寸错配/多余段。
  需求外 34 组为 TA/VM 类（支付、OEM VM、IPA、featenabler、
  UUID 命名五件等，清单在 checker JSON `extra_mdt`），
  只登记存在性与完整性，不入 onyx 远程处理器闭包；
  无 zap 类 `.mdt`（与 BV §5 GPU zap 疑 TZ 预载的预期相容，
  不构成证明）。
- 孤儿 `.bNN` 25 件：`image/wcn7750/bdwlan.b01`–`b25`。
  判读：这是 KU 已实证的编号 board-data 件（board_id 编号形态），
  不是 mdt 分段孤儿，`bdwlan.mdt` 本不存在属正常；
  检查器按 BV 规则登记为 orphan，本文判读后不计缺陷，
  区域/编号取舍仍依 KU 机制与本机参数定版。

## 4. 零供给三集与未关闭

- `wcnss.mdt`、`slpi.mdt`、`spss1t.mdt`：六源（vendor_a/odm_a/
  NON-HLOS/BTFM/MODEM-FW/dspso）无头、无分段，显式确认零供给。
  判读维持 LM：可能未装配/供给在未清单化来源
  （mi_ext/product/system/persist/tz）/TZ 预载不经文件系统，
  未证，不得宣称真缺失；`Q6-SFR.bin` 同理不在本线范围。
- BO §6.4 现状：在表集枚举+完整性已判（本文），零供给三集
  归宿未决，故该项仍为部分满足；R-070 其余未决项
  （子集 MISSING 19、RTP 映射、AMBIG/三分叉落位、
  `/lib/firmware` 布局与 search path、未清单化来源）不变，
  **R-070 不因本文关闭**。
- Linux 侧布局注意（登记不定版）：头与段须同目录保持相对名；
  wpss 在 `image/wcn7750/` 子目录、其余在 `image/`，
  FAT `image/` 前缀剥离与 wcn7750 子目录保留方式待布局定版；
  空段文件不存在，loader 是否仍请求空段文件未知
  （BV §4 登记项，vendor `mdt_loader.ko` 语义未逐字核对）。
- 换基线（305/第三方 ROM）须重跑供给清单与本核查；
  索引/研究包登记待集成线。
