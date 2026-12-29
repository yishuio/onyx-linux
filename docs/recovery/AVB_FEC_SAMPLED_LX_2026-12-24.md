# AVB FEC 真实样本抽样复算（LX，2026-12-24）

主机侧只读，未碰设备、未改共享看板、未改 scratch。
承 LJ 设计（`AVB_FEC_VERIFICATION_LJ_2026-12-24.md` §4）与 EC
hashtree 全量结果（`HASHTREE_EXEC_RESULT_2026-12-24.md`，8/8
`PASS_STATIC_ONLY`）。结论先行：**8 分区抽样复算全部
`PASS_SAMPLED_ONLY`，32,836 / 40,001,536 码字 parity 与存储值逐字节
一致，零 mismatch；`fec_verified=false` 不变**——抽样一致不是全量
验证，不得置真。

## 方法

- 脚本 `scripts/check-avb-fec-sampled-lx.py`：复用 LJ 编码器/布局/
  分层抽样（`check-avb-fec-synthetic.py`）与 EC `SparseReader`
  （`check-hashtree-super.py`），不改两原件。
- 输入绑定：分区几何与 extents 取 EC
  `firmware/scratch-hashtree/checkpoint-full.json`；6 个 super 逻辑
  分区经 sparse 随机读（extent 单段、与 `lp_size` 断言一致），
  `vendor_dlkm`/`system_dlkm` 读 `firmware/partitions/*.img`。
  每分区 FEC 区全量重哈希与 checkpoint `fec_sha256` 比对，8/8 相等，
  证明抽样对象即 EC 登记的同一字节。
- 抽样：种子固定 `20261224`，每分区 4,096 种子随机码字
  （LJ `stratified_sample`，含首/末）+ 确定性层（块边界
  `4095/4096`、末轮首、data/tree 边界符号所在码字、覆盖区末块与
  填充符号所在码字，b=0/4095），实际每分区 4,101–4,105 个。
  符号请求按偏移升序批量读（散列顺序在多 GB sparse 上页缓存抖动，
  首跑 system_ext 超 4 分钟未完，排序后全程 520.9 s）。
- 覆盖区 = image+tree、`fec_offset=image_size+tree_size`、
  RS(255,253) 几何与 LJ 一致；`fec_size` 与布局复算 8/8 相等。

## 结果

| 分区 | 码字总数 | 抽样 | mismatch | FEC 哈希=checkpoint |
|---|---:|---:|---:|---|
| vendor_dlkm | 188,416 | 4,105 | 0 | 是 |
| system_dlkm | 61,440 | 4,101 | 0 | 是 |
| mi_ext | 200,704 | 4,105 | 0 | 是 |
| system_ext | 2,756,608 | 4,105 | 0 | 是 |
| system | 3,567,616 | 4,105 | 0 | 是 |
| odm | 6,336,512 | 4,105 | 0 | 是 |
| vendor | 6,885,376 | 4,105 | 0 | 是 |
| product | 20,004,864 | 4,105 | 0 | 是 |
| 合计 | 40,001,536 | 32,836 | 0 | 8/8 |

机器结果：`docs/recovery/AVB_FEC_SAMPLED_LX_RESULT.json`
（逐分区 layout/seed/verdict，`fec_verified=false`）。
退出码 0，耗时 520.9 s（并行负载下）。

## 判读与边界

- 这证明：LJ 的公开格式模型（交织、parity 字节序、覆盖区定义）
  与同版本官方样本生成端一致——若覆盖区误含 footer/漏 tree 或
  字节序反了，抽样会系统性 mismatch；含边界/填充符号的确定性层
  亦全过。样本 FEC 不是随机填充，parity 内容真实可复算。
- 检出率口径（LJ §4）：每分区 n≈4,096，坏码字比例 0.1% 时检出率
  约 98.3%、0.01% 时约 33.6%。未抽的 99.92% 码字未验证。
- 不证明：全量 FEC 有效（`fec_verified` 保持 false）、纠错恢复
  演练（LJ 合成包络 ≤2 擦除/≤1 未知错误，未对真实字节演练）、
  签名信任根/U1 本机等同/ARB/可刷。探针 NO-GO、UNVERIFIED 禁刷不变。
- 全量验证（40,001,536 码字）仍需向量化/C 实现，是否投入属决策
  事项；本结果已把「FEC 格式/内容是否真实」从未知降为抽样实证，
  恢复路径引用 FEC 时可按抽样级证据登记，不得升级表述。
- 索引/证据登记与回归接线待集成线（本脚本读多 GB scratch，
  不应进无输入静态回归；可登记为真实样本项 SKIP 口径）。
