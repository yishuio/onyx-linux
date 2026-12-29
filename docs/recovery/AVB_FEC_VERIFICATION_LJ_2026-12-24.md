# AVB FEC 验证设计与合成实现（LJ，2026-12-24）

主机侧独立线。未接触设备，未读/改 EC 的 hashtree scratch，未改共享看板。
结论先行：**合成自测 17/17 PASS（`PASS_SYNTHETIC_ONLY`）；真实分区 FEC 仍未验证，
`fec_verified=false` 不变。** 本线交付的是可复算的参考实现 + 抽样设计，
不是对样本 FEC 有效性的证明。

脚本：`scripts/check-avb-fec-synthetic.py`（纯标准库 Python，只读）。

## 1. 公开格式依据

- 内核 dm-verity 文档（FEC 布局、交织、RS 参数）：
  `https://docs.kernel.org/_sources/admin-guide/device-mapper/verity.rst.txt`
- cryptsetup `verity_fec.c`（用户空间生成端：`init_rs_char(8, 0x11d, 0, 1, roots, 0)`、
  交织读、parity 顺序写）：
  `https://raw.githubusercontent.com/mbroz/cryptsetup/v2.4.3/lib/verity/verity_fec.c`
- libfec `encode_rs.h`（LFSR 编码器本体，用于 parity 字节序交叉验证）：
  `https://cs.android.com/android/platform/superproject/+/main:/external/fec/encode_rs.h`
- 内核侧同参数：`init_rs(8, 0x11d, 0, 1, roots)`。

参数（onyx 样本描述符 `fec_num_roots=2`）：

| 项 | 值 |
|---|---|
| 码 | RS(255, 253)，每码字 253 数据符号 + 2 parity 字节 |
| 域 | GF(256)，生成多项式 `x^8+x^4+x^3+x^2+1`（`0x11d`） |
| 本原元 | alpha = `x`（字节 `0x02`）；字节 bit0..7 自然映射到 `x^0..x^7` 系数 |
| 生成多项式 | `(x+alpha^0)(x+alpha^1) = x^2+3x+2`（首连续根 `alpha^0`） |
| 形式 | systematic BCH-view；`data[0]` 为最高次系数，`parity[0]` 为 `x^(roots-1)` 系数 |
| 覆盖区 | data 块 + hash-tree 块（+ 其后可选 metadata）；onyx 样本 `fec_offset=image_size+tree_size`，即无额外 metadata |
| 填充 | 覆盖区零填充到 `rounds*253` 块 |

## 2. 布局与交织（复算公式）

```
rsn            = 255 - roots                       (=253)
covered_blocks = ceil((image_size+tree_size)/4096)
rounds         = ceil(covered_blocks/rsn)
codewords      = rounds * 4096
fec_size       = codewords * roots
```

码字编号 `c = n*4096 + b`（轮次 `n ∈ [0,rounds)`，块内字节 `b ∈ [0,4096)`）：

- 第 `j` 个数据符号（`j ∈ [0,253)`）取自覆盖区偏移 `4096*(n + j*rounds) + b`；
  超出覆盖区者为零填充。这与内核文档的 `msg[i + j*msglen/k]` 及 cryptsetup 的
  `FEC_interleave` 等价（最大交织：同一码字的符号横跨整个覆盖区）。
- 2 字节 parity 位于 FEC 区偏移 `c*2 .. c*2+1`，顺序即编码器输出顺序。

算术核对：上式对 8 个样本描述符（6 个 super 分区 + `vendor_dlkm`/`system_dlkm`）
的 `fec_size` 全部精确复现（脚本自测 `onyx-sample-fec-size-8of8`）。例：
`product` covered_blocks=1,235,628，rounds=4,884，codewords=20,004,864，
fec_size=40,009,728 B，padding 24 块。**这只证明几何自洽，不证明 parity 内容正确。**

## 3. 合成实现与自测结果

`python3 scripts/check-avb-fec-synthetic.py` → `PASS_SYNTHETIC_ONLY`，17/17，
退出码 0。覆盖：

1. 生成多项式：roots=2 → `[2,3,1]`（低→高）；roots=4 → `[64,120,54,15,1]`。
2. **字节序双实现交叉**：多项式除法编码器 vs libfec `encode_rs.h` LFSR 转写，
   roots ∈ {2,3,4,8,24} × 20 组随机数据，parity 逐字节一致。这是把
   “自洽”提升为“与公开生成端同序”的关键一步；仍不等同于已对真实样本验证。
3. 已知向量：`parity(bytes(range(253))) = 3ec2`，
   码字 SHA256 `5b1bc38e293113461c1339003309d1b1eb656afbedcc102eeb41c7780d5e7f06`；
   全零数据 parity 为 `0000`。
4. 合成交织镜像（block=64，covered 300 块，rounds=2，padding 206 块，128 码字）：
   全量重 gather + 复算 parity + syndrome 全零；交织公式逐点核对；填充符号全零。
5. 纠错包络（内存内演练，不写任何文件）：
   - 擦除（已知位置）1 个与 2 个均可恢复，含 parity 位置 253/254；
     3 个擦除被拒绝（超限 fail-closed）。
   - 单个未知错误可定位并纠正（数据位与 parity 位均测）。
   - 篡改 parity/数据字节均被 syndrome 与复算检出。
   - **两个未知错误：32/32 全部误纠**（落到另一个合法码字），无一恢复原文。
     RS(255,253) 最小距离 3，这在预期内：纠错声明只能是
     “≤2 擦除或 ≤1 未知错误”，2 个未知错误不得宣称可纠。
   - roots=4 的 4 擦除恢复亦通过（格式通用性，非 onyx 配置）。
6. `--sample-file` 模式在合成文件上验证：完好文件 `PASS_SAMPLED_ONLY`（退出 0），
   翻转末字节 parity 后 `FAIL` 并定位码字 127（退出 1）。该模式只读打开、
   几何不一致 fail-closed（`fec_offset < covered`、`fec_size` 不符、越界均拒绝），
   且 verdict 上限就是 `PASS_SAMPLED_ONLY`，`fec_verified` 恒为 `false`。

## 4. 真实样本抽样设计（待 EC 完成后由集成线执行，本线未执行）

对每个分区，用描述符的 `image_size/tree_size/fec_offset/fec_size` 调
`--sample-file`（种子固定 `20261224`，可复现）。抽样构成：

- 确定性层：首/末码字、块边界码字（`4095/4096`、末块首）；
- 种子随机层：其余码字均匀抽取；
- 建议另行人工核对含 data/tree 边界符号与填充符号的码字
  （`j` 使 `n+j*rounds` 跨 `image_size/4096` 或 ≥ covered_blocks 的码字），
  这两类最能暴露覆盖区定义错误（如误含 footer、漏 tree）。

检出率（坏码字比例为 p、抽 n 个、独立近似 `1-(1-p)^n`）：

| n | p=1% | p=0.1% | p=0.01% |
|---|---|---|---|
| 256 | 92.4% | 22.6% | 2.5% |
| 1,024 | ~100% | 64.1% | 9.7% |
| 4,096 | ~100% | 98.3% | 33.6% |
| 16,384 | ~100% | ~100% | 80.6% |

建议每分区 n=4,096 起步（纯 Python 每码字 253 次 GF 运算 + 253 次散列 seek，
8 分区约 3.3 万码字，分钟级）；小分区（`system_dlkm` 61,440 码字）可全量。
抽样全过只能记为“抽样复算一致”，**不得**把注册表 `fec_verified` 置真。

全量验证成本：8 分区合计 40,001,536 码字、约 1.01×10^10 次符号运算，
纯 Python 不可行；需向量化（numpy GF 查表按轮转置）或 C 实现，
且读模式为大步长散列（`product` 步长 `4884*4096 ≈ 20 MB`），
应按轮次分块转置后顺序读。是否值得做全量，取决于 FEC 在恢复路径中的定位，
属集成/决策线事项。

## 5. 边界与未决

- 未读任何真实分区字节；EC 的 hashtree 全量执行与 scratch 未被触碰。
- 覆盖区 = image+tree 的假设来自样本 `fec_offset=image_size+tree_size`
  与 AVB/dm-verity 公开格式；若生成端另含 metadata，抽样会系统性失败，
  那时应先复核覆盖定义而非判定样本损坏。
- parity 顺序已与 libfec 公开编码器对齐，但 Android 生成端
  （`avbtool`/libfec 同源）与样本的最终一致性只能由真实抽样复算证明。
- FEC 纠错能力仅为每码字 2 擦除/1 错误；它不能替代备份，
  也不改变 probe NO-GO 与任何门禁状态。
