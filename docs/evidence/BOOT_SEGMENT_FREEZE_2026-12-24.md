# ONYX 启动链样本区段冻结表（2026-12-24，并行 DX，主机侧）

> 落实 [BOOT_HASH_COLLECT_2026-12-24.md](BOOT_HASH_COLLECT_2026-12-24.md)（DQ）
> §5 主机预备：从同版本官方 Fastboot 包样本算齐区段哈希与 1 MiB 块图并冻结。
> 未接触设备、未改共享看板、未运行包内脚本、未解出/分发专有镜像内容
> （只登记哈希与结构元数据）。**本表不产生采集授权**；本机区段采集仍须
> 用户单独批准，U1 逐字节等同与探针 NO-GO 均不变，哈希不替代 ★整镜像备份。

## 1. 产出与冻结哈希

| 文件 | 内容 | SHA256 |
|---|---|---|
| [boot-segment-freeze-2026-12-24.tsv](boot-segment-freeze-2026-12-24.tsv) | 41 行区段哈希（Tier 1 七分区 + Tier 2 两分区） | `aca964d475f85339f8cb470bd3bf8729b7fefdb084fe156bef6cf8dc243a2dff` |
| [boot-chunk-map-freeze-2026-12-24.tsv](boot-chunk-map-freeze-2026-12-24.tsv) | 347 行 1 MiB 块哈希（文件/零填充口径分列） | `37aa991578791adfeac3c198afe6f0cce7a8eeeb99cca2507d4181712a7efa58` |
| [boot-segment-params-2026-12-24.json](boot-segment-params-2026-12-24.json) | 切分参数、footer/vbmeta 元数据、盐与 salted 复算、尾部非零概况、44 项交叉核对、预期差异预登记 | `e205aa85df7be49e4f8fd0e9ccd6a8c1ee1b20d1e524cacde97b882829a4bfa8` |
| `../../scripts/boot-segment-freeze.py` | 可复现生成脚本（纯标准库，fail-closed） | `5afd5bd3a2d96d3e664986417783a909881edc4bd11fdec6c05272256d2f28dc` |

样本包 `onyx_images_OS3.0.303.0.WOLCNXM_20260414.0000.00_16.0_cn_ee24015b18.tgz`，
登记 SHA256 `b3a4f529c5e14b4c8ef6dc4f7ca2a55ff4fbee57969a2bbe3f134542a95c7618`
（引 `firmware/PROVENANCE.md`；本线未复算 10.78 GB 包，SKIP-LARGE 口径，
不折入核对通过数）。

取件方式：`boot`/`vendor_boot`/`vbmeta`/`vbmeta_system` 用既有选择性提取件；
`init_boot`/`dtbo`/`recovery`/`pvmfw`/`countrycode`/`vbmeta` 自 tgz 流式读取，
读到 `vbmeta.img` 即停（未触及 `super.img`/`boot.img` 成员，未落盘新镜像）。
流式 `vbmeta` 与提取件逐字节相等，锚定提取件无误。

## 2. 主区段冻结值（全哈希见 TSV，此处前 16 位）

| 分区 | Tier | image_size / 文件 / 分区 (B) | `image`（vbmeta 为 `file_span`）SHA256 前16 | `file_span` 前16 | `partition_zero_padded` 前16 |
|---|---:|---|---|---|---|
| boot | 1 | 36,409,344 / 100,663,296 / 100,663,296 | `421280598732eb1f` | `2c7228ca8cf4e766` | 同 file_span |
| init_boot | 1 | 2,461,696 / 8,388,608 / 8,388,608 | `1f7d7f7775675af3` | `e5d7dd7fd77a6482` | 同 file_span |
| vendor_boot | 1 | 28,520,448 / 100,663,296 / 100,663,296 | `4dcd4941ededbb69` | `4a050d92d149551b` | 同 file_span |
| dtbo | 1 | 440,140 / 18,874,368 / 25,165,824 | `0987f82e51ae5b10` | `d46764e47e28fc0a` | `ebf5ca7d97f510d0` |
| vbmeta | 1 | — / 12,288 / 131,072 | `84dd444843a3275d` | 同左 | `df85ad90df9c2bb7` |
| recovery | 1 | 29,216,768 / 104,857,600 / 104,857,600 | `519b9fc95b1c890e` | `dc3c8b79e8e04097` | 同 file_span |
| vbmeta_system | 1 | — / 4,096 / 未实测 | `5a12fb95c8a7f19c` | 同左 | 未冻结 |
| pvmfw | 2 | 778,240 / 1,048,576 / 未实测 | `51a0733ef35c4534` | `79383e4a8ac70a0e` | 未冻结 |
| countrycode | 2 | 32 / 1,048,576 / 未实测 | `391df8a22955d40b` | `5830b4af156e412a` | 未冻结 |

区段口径（DQ §3.1/§3.3）：hash 分区含 `image`、`tail_after_image`
（分区口径，文件不足处零填充并标 `sample_zero_padded_to_partition`）、
`file_span`、`beyond_file`、`partition_zero_padded`；dtbo 另含
`tail_after_image_file` 区分文件尾与零填充尾。空区段记 `EMPTY` + 空串
SHA256 `e3b0c442…b855`，全表一致。块图：文件等大分区记
`file_equals_partition`（boot/vendor_boot 各 96 块、init_boot 8、recovery 100）；
dtbo 文件 18 块 + 分区零填充 24 块、vbmeta 各 1 块双口径并列；
分区大小未实测者只有文件口径块图。

## 3. 交叉核对（44/44 通过，脚本 fail-closed）

- 文件大小 9/9 与 DQ §2.1/§2.2 一致；已知文件哈希前缀 6/6 一致
  （init_boot/vendor_boot/dtbo/vbmeta/recovery 引
  [BOOT_CHAIN_HASH_COMPARE_2026-12-24.md](BOOT_CHAIN_HASH_COMPARE_2026-12-24.md)，
  vbmeta_system 引 [VBMETA_CHAIN_2026-12-24.md](../recovery/VBMETA_CHAIN_2026-12-24.md)）。
- CK 线未及的 `boot.img` 本线补齐：文件 SHA256 前16 `2c7228ca8cf4e766`、
  `image` 区段前16 `421280598732eb1f`。
- 零填充口径与 CK 互证：dtbo `partition_zero_padded` 前16 `ebf5ca7d97f510d0`、
  vbmeta `df85ad90df9c2bb7`，与 CK 零填充哈希逐字一致。
- AVB footer 7/7：`original_image_size` 与 BK/DQ `image_size` 逐项相等
  （含 dtbo 非对齐值 440,140，footer `vbmeta_offset=442,368` 有对齐间隙；
  countrycode `vbmeta_offset=4,096` 同理，均按字节精确切分）。
- salted 复算 7/7：`SHA256(salt || image[:image_size])` 与描述符 digest
  逐字相等，且与 BK 登记前缀一致。盐来源分列登记于 params JSON：
  顶层 vbmeta 描述符覆盖的五分区（countrycode/dtbo/init_boot/pvmfw/
  vendor_boot）与 recovery 内嵌描述符同盐 `a907cc3d…34bc1`；
  **boot 内嵌描述符盐为 `b99ee1d9…c988`，与 BK §3「盐全部相同」表述不符**
  ——BK 该句只对顶层描述符成立，本线以实测登记为准，BK 历史正文不回改，
  集成线同步时请明示此更正。盐只登记在主机侧 params，不下发采集端
  （DQ §3.1 纪律不变）。
- vbmeta 头：顶层与 vbmeta_system 均 algo=2（SHA256_RSA4096）、flags=0、
  release `avbtool 1.3.0`；顶层描述符 property 18 / hashtree 5 / hash 5 /
  chain 3，vbmeta_system property 9 / hashtree 3，与 BK 链结构一致。
  boot/recovery 内嵌 vbmeta flags=0、rollback 分别 1,769,904,000 / 1，
  与 BK §2 一致。

## 4. 尾部形态（样本侧，params JSON 全量）

各 hash 分区 `tail_after_image_file` 均非全零：内嵌 vbmeta 结构（640–2,368 B）
+ footer 位于尾部，非零字节数 117（countrycode）–1,897（boot），
末个非零偏移均在文件末尾 64 B footer 内。此为样本形态登记；本机尾部
不等仍只说明尾部有别（OTA 残留/修补均可能），不判 `image` 区段，
判定口径按 DQ §6。

## 5. 未冻结与未关闭

- `vbmeta_system_a`、`pvmfw_a`、`countrycode_a` 分区大小本机未实测：
  其 `tail_after_image`/`beyond_file`（分区口径）记 `NOT_FROZEN`，
  不以文件大小假设分区大小；采集时实测登记后由主机侧补算零填充口径，
  或直接以本机 `file_span`/`image` 对照（主判定区段已冻结，不阻塞）。
- DQ §5 四项：样本区段/块图已算、与 BK 交叉核对后冻结、切分参数表
  （params JSON）已成文、预期差异已预登记（init_boot KSU 相容、
  vbmeta flags 相容、其余 Tier 1 `image` 不等按 DQ §6 升级）。
  参数表哈希随采集回传登记的要求不变。
- 本机采集未授权未执行；U1、★备份、恢复骨干、探针 NO-GO 均不变。
  样本内部自洽 ≠ 设备信任根（BK §5 上限不变）。
