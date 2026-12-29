# hashtree checkpoint 中间态只读审计（2026-12-24，并行 LF）

主机侧只读审计，未碰设备、未改 `firmware/scratch-hashtree/`、未改共享看板，
未运行 hashtree 复算，也未干扰 EC 执行。本文只解释 checkpoint 的判定语义、
为何登记口径仍为 **2/8**、剩余工作与 FEC 边界。设计与执行口径承接
[HASHTREE_REST_2026-12-24.md](HASHTREE_REST_2026-12-24.md)（CJ）与
[HASHTREE_EXEC_PREP_2026-12-24.md](HASHTREE_EXEC_PREP_2026-12-24.md)（DZ）。

## 1. 审计快照

checkpoint 是执行中会被逐分区重写的文件，因此必须带时点与文件哈希引用，
不能把某一瞬间的条目数当成最终结果。

| 快照 | checkpoint 状态 | 已列 super 分区 | 顶层判定 |
|---|---|---|---|
| LD 实查，2026-12-24 12:35:13 CST | 执行中 | `mi_ext`、`system_ext`、`system`、`odm`，4/6 | `FAIL` |
| LF 复查，2026-12-24 12:37:17.112 CST | 执行中；文件 26,270 B，SHA256 `9c2b111fc3e1cce1bcba6590cbc2ed49cb4e314d07fe3729fe3ec26da6cf1a66` | 上述 4 个加 `vendor`，5/6；`product` 尚未入表 | `FAIL` |

LF 快照中，顶层 `errors=[]`、`warnings=[]`；两个回归分区
`vendor_dlkm`、`system_dlkm` 与已列 5 个 super 分区逐项均为 `PASS`，
且每项同时满足：

- 重算 root 与描述符 root 全值相等（`root_match=true`）；
- 重建 stored tree 与分区内存储树逐字节相等（`stored_tree.match=true`）；
- footer 指向的内嵌无签名 vbmeta 描述符副本与签名描述符一致
  （`embedded.descriptor_copy_match=true`）；
- 逐项 `errors=[]`。

已列 5 个 super 分区为：

| 分区 | 描述符来源 | image_size (B) | 数据块 | tree_size (B) | fec_size (B) | 记录耗时 (s) |
|---|---|---:|---:|---:|---:|---:|
| `mi_ext` | `vbmeta` | 49,922,048 | 12,188 | 397,312 | 401,408 | 0.532 |
| `system_ext` | `vbmeta_system` | 691,937,280 | 168,930 | 5,455,872 | 5,513,216 | 30.462 |
| `system` | `vbmeta_system` | 894,607,360 | 218,410 | 7,053,312 | 7,135,232 | 35.337 |
| `odm` | `vbmeta` | 1,590,304,768 | 388,258 | 12,529,664 | 12,673,024 | 71.810 |
| `vendor` | `vbmeta` | 1,727,602,688 | 421,778 | 13,611,008 | 13,770,752 | 123.899 |

这证明截至 LF 快照，执行已推进到 `vendor` 完成；它不证明 `product`
已经开始或完成，也不证明最终进程 exit code。冒烟 checkpoint
`checkpoint-smoke.json` 为 `PASS_STATIC_ONLY_SUBSET`，只含 `mi_ext`
与两个回归分区，按其自身 `g_d5_hashtree` 字段亦明确不关闭 G-D5。

输入登记在两个 checkpoint 中一致：sparse `super.img` 大小
10,196,658,420 B、raw 大小 11,811,160,064 B、SHA256
`ccd0040d2beb907f07bb07a4c6dbe535a73cfe481a1962b84b604f432a9f7c39`。
LF 未重算该 10.2 GB 文件，只核对 checkpoint 内登记值与既有预期。

## 2. 为什么顶层是 `FAIL`，却没有失败分区

这是检查器的 fail-closed 初始值与 checkpoint 写入时序共同造成的中间态，
不是已列分区发生 mismatch：

1. `scripts/check-hashtree-super.py` 的 `run_real()` 先把报告
   `verdict` 初始化为 `FAIL`。
2. 每完成一个 super 分区，脚本先把该分区记录追加到
   `report["partitions"]`，随即调用 `write_checkpoint()` 原子重写 JSON。
3. 只有六分区循环全部结束之后，脚本才根据“已列数量是否等于请求数量、
   六分区是否全 PASS、两个回归分区是否全 PASS、请求是否恰为完整六分区”
   把顶层判定改成 `PASS_STATIC_ONLY`；否则保持或改回 `FAIL` 等非关闭判定。

因此，执行中 checkpoint 的 `verdict=FAIL` 应读作“尚未取得完整成功判定”，
不能脱离 `partitions[]`、`errors[]` 与文件时点，误读为“某个已列分区失败”。
LF 快照中没有根、存储树、footer/内嵌副本或输入错误记录。

这一表示也有可改进之处：若进程在中途被杀，遗留 checkpoint 与真实 FAIL
在顶层字段上同形，必须靠已列分区数和逐项记录区分。后续若改检查器，
可考虑增加显式 `IN_PROGRESS`/`completed_partitions`/`requested_partitions`
字段；本线只审计，不改脚本或 EC 正在使用的输入。

## 3. 为什么登记口径仍记 2/8

这里的 **2/8 是已完成登记并可用于关闭判定的计数**，不是说 checkpoint
中只有两个 PASS 记录：

- BK 已完成并登记的是 super 外的 `vendor_dlkm`、`system_dlkm`，故基线为 2/8。
- CJ/DZ 预先定版：只有完整六个 super 分区与两个回归分区全部通过，
  脚本 exit 0 且顶层为 `PASS_STATIC_ONLY`，才记 **8/8** 并关闭
  G-D5 的 hashtree 部分。
- 子集 PASS、执行中 checkpoint、INCOMPLETE、FAIL 均不推进关闭计数；
  禁止用 `--no-hash-super`、`--allow-no-regression`、
  `--no-expect-table` 等降级开关换取表面完成。
- checkpoint 尚未包含最大分区 `product`，最终 JSON、命令行、exit code
  与总耗时也尚未形成可登记的完整证据包。

所以 LF 快照即使已有“2 个回归 + 5 个 super”共 7 条逐项 PASS 记录，
项目口径仍应保持 **2/8、G-D5 未关闭**，直到完整六分区结果落盘并由
执行线/集成线按 DZ §5 回填。提前改成 6/8、7/8 或 8/8 都会把
执行进度误报为门禁进度。

## 4. 剩余工作

按 CJ 顺序，LF 快照后只剩 `product`：

| 分区 | 描述符来源 | LP 大小 (B) | image_size (B) | 数据块 | tree_size (B) | fec_size (B) | 尾部 (B) |
|---|---|---:|---:|---:|---:|---:|---:|
| `product` | `vbmeta_system` | 5,117,489,152 | 5,021,589,504 | 1,225,974 | 39,542,784 | 40,009,728 | 16,347,136 |

`product` 完成后仍须完成以下收尾，缺一不可：

1. 核对最终 checkpoint 已列完整六分区，逐项 root、stored tree、
   footer/内嵌副本三齐备，顶层 `errors=[]`。
2. 保存最终命令行、exit code 与耗时；只有 exit 0 +
   `PASS_STATIC_ONLY` 才可记 8/8。任一分区 FAIL 时保留 sparse、
   checkpoint 与首个 mismatch 层号/块偏移，按 extent 偏移 →
   描述符解析 → 盐/存储序 → 样本损坏的顺序归因，不删中间件掩盖首败。
3. 由集成线 append-only 回填 VBMETA_CHAIN、RECOVERY_DRILL/G-D5、
   CI 口径与证据索引，并同步随之产生的登记哈希漂移。
4. sparse super 的保留/清理按 DZ §4 与共用方时点决定；LF 不删除、
   不移动、不改写 scratch 内容。
5. `product` 16.3 MiB 尾部只登记非零区间与哈希；若形态异常，
   另开线判读，不把尾部内容导出到报告。

## 5. FEC 与其他成功上限

FEC 是本结果最容易被误读的边界：

- 每个已列分区都登记了 `fec_size` 与 `fec_sha256`，但逐项和顶层
  `fec_verified` 均为 `false`。
- 检查器只对 FEC 区做 SHA256 登记，**没有复算 Reed-Solomon 纠错码**，
  没有验证 `fec_num_roots=2` 对应的校验数据是否正确，也没有做
  数据损坏后靠 FEC 恢复的测试。
- 因而逐项 `PASS` 只覆盖数据区 root、stored tree 与 footer/内嵌副本；
  FEC 区被篡改在当前算法下只会改变登记哈希，不会改变分区 PASS。
  不得把 hashtree PASS 写成“FEC 有效”或“dm-verity 纠错链完整验证”。
- checkpoint 的 `signature_verified=false` 表示本脚本未验 AVB 签名；
  BK 对签名链的离线核验是另一份证据，不能由本 checkpoint 单独替代。
- 即使最终 8/8，也只证明同版本官方样本内部自洽；不证明签名钥等于
  本机信任根、不证明与用户设备逐字节等同（U1）、不证明设备 ARB 状态、
  不构成可刷结论。探针与破坏性操作 NO-GO 不变。

## 6. 审计结论

LF 快照是健康的执行中 checkpoint：已列分区无 mismatch，顶层 `FAIL`
来自 fail-closed 初始判定尚未被完整六分区成功结果替换。正确口径是
**执行已推进至 5/6 个 super 分区逐项 PASS（LF 时点），但登记仍 2/8，
G-D5 未关闭，FEC 未验**。最终结论只能由完整六分区落盘后的
`PASS_STATIC_ONLY`、exit 0 与集成回填共同给出。
