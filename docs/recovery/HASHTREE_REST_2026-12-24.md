# super 内 hashtree 剩余 6 分区复算设计（2026-12-24，并行 CJ）

主机侧只读设计，未碰设备、未解包、未改共享看板、未运行包内脚本。本文是
[VBMETA_CHAIN_2026-12-24.md](VBMETA_CHAIN_2026-12-24.md)（并行 BK）§6 第 1 项的
执行设计：hashtree 描述符共 8 个，BK 已复算 super 外可直接取件的
`vendor_dlkm`/`system_dlkm`（2/8，根哈希 + 存储树逐字节吻合），剩余 6 个在
super 逻辑分区内未提取、未复算。在本设计执行并 6/6 通过之前，
[RECOVERY_DRILL_2026-12-24.md](RECOVERY_DRILL_2026-12-24.md) 缺口 G-D5 的
hashtree 部分只能算部分关闭；G-D5 另一半（包内 CRC/MD5 清单）不在本文范围。

样本口径不变：同版本官方 Fastboot 包 `OS3.0.303.0.WOLCNXM`，溯源与包哈希见
`../../firmware/PROVENANCE.md`（专有目录，不进打包/公开仓库）。本文所有数值
来自 BK 描述符表与 `../../firmware/lp-metadata.json` 的算术核对（本线实算），
不是新提取实测；执行时须以运行时重解析值为准（见 §3）。

## 1. 待复算对象（6 分区）

描述符归属：`mi_ext`/`odm`/`vendor` 在顶层 `vbmeta`，`product`/`system`/
`system_ext` 在链式 `vbmeta_system`。全部 dm-verity v1、SHA-256、数据/哈希
块 4,096 B、FEC roots=2、`flags=0`（BK §4）。LP 侧均为 A 槽单 extent
（`num_extents=1`），B 槽同名分区 size=0，无 B 槽复算对象。

| 分区（LP 名） | LP 大小 (B) | image_size (B) | 数据块数 | 树层块数（叶→顶） | tree_size (B) | fec_size (B) | 尾部 (B) |
|---|---:|---:|---:|---|---:|---:|---:|
| mi_ext_a | 50,728,960 | 49,922,048 | 12,188 | 96, 1 | 397,312 | 401,408 | 8,192 |
| system_ext_a | 705,228,800 | 691,937,280 | 168,930 | 1,320, 11, 1 | 5,455,872 | 5,513,216 | 2,322,432 |
| system_a | 911,765,504 | 894,607,360 | 218,410 | 1,707, 14, 1 | 7,053,312 | 7,135,232 | 2,969,600 |
| odm_a | 1,620,733,952 | 1,590,304,768 | 388,258 | 3,034, 24, 1 | 12,529,664 | 12,673,024 | 5,226,496 |
| vendor_a | 1,760,661,504 | 1,727,602,688 | 421,778 | 3,296, 26, 1 | 13,611,008 | 13,770,752 | 5,677,056 |
| product_a | 5,117,489,152 | 5,021,589,504 | 1,225,974 | 9,578, 75, 1 | 39,542,784 | 40,009,728 | 16,347,136 |

算术自洽性（本线实算，六分区全过）：

- `image_size` 均可被 4,096 整除；每哈希块容 128 个 SHA-256 摘要，
  逐层 `ceil(n/128)` 递推至 1 块，层块数之和 × 4,096 与描述符
  `tree_size` 逐一相等。已验的 vendor_dlkm（89,1）/system_dlkm（29,1）
  同公式吻合，公式口径有 BK 实证背书。
- 尾部 = LP 大小 − image − tree − fec，六分区均为正（8 KiB–16.3 MiB）。
  尾部含内嵌无签名 vbmeta 结构（BK 记 768 B）+ AVB footer + 填充；
  尾部远大于 768 B 的分区（product 16.3 MiB）不得假设全零，执行时须
  实测非零区间（§4 第 6 步），只登记区间与哈希、不导出内容。
- 六分区 LP 合计 10,166,607,872 B（约 9.47 GiB），数据块合计
  2,435,518 块。盐分组沿用 BK 记录（odm 与 dlkm 两分区共用一盐、
  system/system_ext 共用一盐、mi_ext 与 hash 描述符共用一盐、vendor
  独立一盐），仅作执行时交叉核对线索，盐与根哈希全值必须运行时从
  描述符重解析，禁止从本文/BK 的前缀转抄（§3）。

## 2. 执行顺序与资源预算

顺序按 image_size 升序，失败尽早暴露、且小分区先当管线冒烟：
`mi_ext → system_ext → system → odm → vendor → product`。
mi_ext 仅约 50 MB，若管线（提取偏移/描述符解析/树重建）有误在此暴露，
不浪费 product 的 5 GB 读取。

- 磁盘：禁止三份全量物化叠加。原 tgz 已保留（10.78 GB）；选择性解出
  `super.img` sparse 为 10,196,658,420 B；若再把六分区全部落盘另加
  10.17 GB。推荐流式路径（§4）：只物化 sparse super，逐分区流式复算、
  不落分区镜像，峰值新增约 10.2 GB。例外 `vendor_a`/`odm_a`：
  [VENDOR_SUPPLY_2026-12-24.md](../hardware/VENDOR_SUPPLY_2026-12-24.md)
  （BO 契约）与 W 线供给解包也要这两份镜像（合计 3,381,395,456 B）——
  两线共用同一份提取物并互引 SHA256，谁先提取谁登记，禁止各提一份、
  禁止一线复算完就删另一线还要用的镜像。其余四分区复算后不保留镜像。
  工作区不在 `/tmp`（tmpfs 512 MiB，装不下 sparse super；历史已填满过）。
- 内存：逐块哈希只需保留当前层摘要。最大 product 叶层摘要
  1,225,974 × 32 B ≈ 39 MB，加 4 MiB 读缓冲，单分区峰值远低于
  256 MB。六分区串行、单线程，不与 ACK 构建等并行线抢内存/IO；
  不做六路并行复算。
- 时间量级（合成基准，本线实测）：本机 Python 逐 4 KiB 块
  `SHA256(salt||block)` 约 47,600 块/s（约 195 MB/s），六分区纯哈希
  约 51 s；实际耗时由 tgz 选择性解包（gzip 顺序流，须读过 super 之前
  的成员）与 sparse 随机读 IO 主导，并行负载下按分钟至数十分钟预留，
  不承诺时限。每分区完成即落 JSON 检查点，中断后按分区续跑、不重算
  已通过分区（前提：输入 sparse 哈希未变，见 §4 第 1 步）。

## 3. 输入纪律（fail-closed）

1. 输入只有三样：原 tgz（哈希已登记于 PROVENANCE，执行前核对文件名与
   大小 10,781,814,919 B，不必重算全包 SHA256——AH 演练实测并行 IO 下
   约 5.7 分钟；若文件名/大小任一不符则停并重算全包哈希）、选择性解出的
   `images/super.img` + `images/vbmeta.img` + `images/vbmeta_system.img`、
   既有 `lp-metadata.json`（仅作预期值对照）。
2. super sparse 解出后立即登记大小（须为 10,196,658,420 B）与 SHA256
   （此前只登记过大小，此为首次哈希登记）；大小不符即停，不进入复算。
   sparse 头须校验：magic、块大小 4,096、总块数 × 4,096 =
   11,811,160,064 B（与 PROVENANCE 的 raw 大小一致）。
3. 描述符运行时重解析：从 vbmeta/vbmeta_system 原始字节解析 hashtree
   描述符，取全值 salt、root_digest、image/tree/fec 大小、块大小、
   FEC 参数；与 §1 表逐项比对，任一不符即停（说明样本或解析口径漂移，
   先查因不复算）。盐/根哈希前缀与 BK 表比对作第二道核对。
4. LP 元数据运行时重解析（经 sparse 感知读取，复用既有
   `scripts/sparse-lp-extract.py` 的 SparseReader/LP 解析路径），与
   `lp-metadata.json` 比对：六分区 A 槽单 extent、大小与 §1 表一致、
   B 槽 size=0。不一致即停——extent 布局变化意味着提取偏移不可信。
5. 专有内容纪律不变：分区镜像与 sparse super 只留本机工作区、不进
   研究包/公开仓库；报告只登记大小/哈希/根摘要，不贴文件系统内容；
   复算不需要也不得挂载/解包这六个文件系统（与 W 线供给解包是两件事，
   vendor/odm 的文件级清单归 W/BO，本文只读原始字节算哈希）。

## 4. 复算算法（逐分区）

建议落点 `scripts/check-hashtree-super.py`（本线只设计、未实现），
纯标准库，输入 sparse super + 两份 vbmeta，输出逐分区 JSON。
复算前先用既有 `firmware/partitions/vendor_dlkm_a.img` /
`system_dlkm_a.img` 作回归向量：同一代码路径必须复现 BK 根哈希
（vendor_dlkm `cd7136e9…c5e`、system_dlkm `47ac4642…370`）且存储树
逐字节吻合，回归不过不许跑六分区——防新代码自证自。

每分区步骤（偏移均相对逻辑分区起始）：

1. 数据区 `[0, image_size)`：按 4,096 B 逐块算
   `SHA256(salt || block)` 得叶层摘要序列。读取经 sparse chunk 映射
   （RAW/FILL/DONT_CARE 均按展开后字节计，DONT_CARE 读作零块；
   不得把 sparse 文件偏移当分区偏移）。
2. 逐层向上：每 128 个子摘要拼成 4,096 B 哈希块（末块不足部分零填充），
   父摘要 = `SHA256(salt || hash_block)`，直至单块；根哈希 =
   `SHA256(salt || 顶层哈希块)`（dm-verity v1 每层带盐，BK 已验两
   分区实证此语义）。与描述符 root_digest 全值比对。
3. 存储树比对：重建树按「顶层在前」存储序（BK 实证）与分区内
   `[image_size, image_size+tree_size)` 逐字节比对；不一致时登记首个
   不符的层号与块偏移，不只报根不符。根对而存储树不对、或反之，
   都是 FAIL 并分别登记（前者疑存储损坏/序错误，后者疑数据区问题）。
4. FEC 区 `[image_size+tree_size, +fec_size)`：本设计不复算 Reed-Solomon
   纠错码（与 BK 口径一致，FEC 未验项保留）；只核对 fec_size 与描述符
   一致并登记 FEC 区 SHA256 备查。不得因根/树通过就宣称 FEC 有效。
5. 尾部：解析分区末尾 AVB footer（magic `AVBf`），取 vbmeta_offset/
   vbmeta_size，核对内嵌无签名 vbmeta 的 hashtree 描述符副本与签名
   描述符的 salt/root/image_size 一致；尾部非零区间扫描只登记
   起止与哈希。footer 缺失/magic 不符/副本不一致记 FAIL（与根复算
   结果分开登记，不互相掩盖）。
6. 判定：根全值相等 + 存储树逐字节相等 + footer/副本一致，三者齐备
   才记该分区 PASS；任一不齐记 FAIL 并保留 sparse super 与该分区
   提取物（若已落盘）待查因，禁止删中间件后重跑掩盖首败。FAIL 的
   候选归因顺序：提取/extent 偏移 → 描述符解析 → 盐/存储序语义 →
   样本本身损坏；FAIL 不构成对本机设备的任何结论。

合成自测（实现时必备，进回归只接自测）：小尺寸假分区（数据块数取
1、127、128、129、128²+1 等层边界）构造已知根的树，验根/存储序/
末块零填充；篡改一数据字节、篡改一存储树字节、错盐、截断数据区
四类负例必须 FAIL；sparse FILL/DONT_CARE 展开路径用合成 chunk 覆盖。

## 5. 验收与关闭口径

执行线交付物：逐分区 JSON（LP 大小、image/tree/fec、数据块数、层块数、
计算根 vs 描述符根、存储树比对结果、FEC 区哈希、footer/副本核对、
尾部非零区间、耗时）+ super sparse 大小/SHA256 + 描述符重解析值与
§1 表的比对记录 + dlkm 回归向量结果。六分区全 PASS 且回归向量通过，
才可把 G-D5 的 hashtree 部分记为关闭（8/8），并在 VBMETA_CHAIN 与
RECOVERY_DRILL 以追加方式回填（不改历史原文）；任一 FAIL 则 G-D5
保持部分关闭并登记归因进展。

成功上限不变（继承 BK §5）：只证明同版本官方样本内部自洽，不证明
签名钥等于本机信任根、不证明本机逐字节等同（U1）、不证明设备侧
ARB/rollback 状态、不证明 FEC 有效、不构成「可刷」结论。探针与
破坏性操作 NO-GO 不变；本设计不授权任何设备操作。

## 6. 未关闭

1. 六分区实际复算未执行（本文为设计）；super sparse 尚未重新选择性
   解出，其 SHA256 未登记。
2. `scripts/check-hashtree-super.py` 未实现；合成自测与 dlkm 回归向量
   接入待实现线。
3. FEC 纠错区复算不在本设计范围（8 分区均未验，含已验两 dlkm）。
4. vendor_a/odm_a 提取物与 W 线的共用/保留/清理时点须执行前对齐，
   避免重复提取或误删。
5. 尾部大填充区（尤其 product 16.3 MiB）的非零内容形态未知，
   待执行时实测登记；若含预期外结构，另开线判读，不在本设计预判。
