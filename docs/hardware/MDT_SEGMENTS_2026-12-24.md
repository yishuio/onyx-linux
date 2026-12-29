# ONYX .mdt 分段集枚举设计（2026-12-24，并行 BV）

> 主机侧设计 only：本文只设计 `.mdt` 头 + `.bNN` 分段集的离线枚举方法、清单 schema
> 与验收判据，**本线未解包**任何独立镜像、未读任何专有固件内容、未碰设备、
> 未改共享看板。实际供给清单归并行 W 线 / BO 求交契约执行，本文是其
> `.mdt` 专项子契约，落实 [VENDOR_SUPPLY_2026-12-24.md](VENDOR_SUPPLY_2026-12-24.md)
> §6 第 4 条验收（分段集实例枚举）。
> 样本为同版本官方 Fastboot 包 `OS3.0.303.0.WOLCNXM`
> （溯源见 `firmware/PROVENANCE.md`），与本机逐字节等同未证（U1）。
> 枚举完成前不得宣称远程处理器固件闭包已满足，更不得宣称加载成功。

## 1. 为什么 .mdt 需要专项枚举

需求侧证据（[FIRMWARE_CLOSURE_2026-12-24.md](FIRMWARE_CLOSURE_2026-12-24.md) §3/§6）：

- `qcom_q6v5_pas.ko` 字符串含 10 个远程处理器固件名：
  `adsp.mdt`、`cdsp.mdt`、`modem.mdt`、`wcnss.mdt`、`wpss.mdt`、`slpi.mdt`、
  `soccp.mbn`、`adsp_dtb.mdt`、`cdsp_dtb.mdt`、`modem_dtb.mdt`；
  另 `qcom_spss.ko` 含 `spss1t.mdt`，`gunyah_loader.ko`/`ipam.ko` 含模板 `%s.mdt`，
  `smcinvoke_dlkm.ko` 含模板 `%s.b00`（TEE app 分段，首发 OUT）。
- `.mdt` 不是完整固件：它是 ELF 头（program header 表）文件，实际载荷按
  program header 逐段拆在同目录 `.b00`、`.b01`… 分段文件中。
  分段实例名**不在任何 .ko 字符串中**（FIRMWARE_CLOSURE §6 注 2），
  只能供给侧枚举——这是 369 token 求交中唯一「需求名 ≠ 供给文件全集」的类别，
  若只按 token 求交，`.mdt` 命中会被误报为闭包满足，而缺一段 `.bNN`
  运行时即加载失败。故须专项枚举并逐段对账。

加载语义（源码依据，上游 `drivers/soc/qcom/mdt_loader.c` 通用逻辑，
onyx vendor `mdt_loader.ko` 是否逐字相同未核，登记为理论兼容）：

- loader 先 `request_firmware(<name>.mdt)`，解析 ELF32 program header 表；
- 对每个可加载段，把固件名末三字符 `mdt` 替换为 `b%02d`（段序号）
  构造分段文件名，再逐段 `request_firmware`；
- 分段文件大小须与该段 `p_filesz` 严格相等（截断段会被拒绝）；
- 存在 hash 段（签名/哈希校验段），其位置有三种形态：
  随 ELF 头打包在 `.mdt` 内、独立段但在已加载镜像内、独立 `.bNN` 文件；
  枚举时不得预设形态，须按 program header 实测判定并登记；
- 段序号即 program header 下标，`b%02d` 为最小宽度格式：
  段数 >100 时文件名变长（`b100`），枚举正则不得写死两位。

## 2. 枚举对象全集（需求侧定版，供给位置为预期未证）

| # | 固件名 | 请求方 | 预期供给 source | 分级 | 备注 |
|---|---|---|---|---|---|
| 1 | `adsp.mdt` | qcom_q6v5_pas | dspso（预期） | 分支 B 条件项 | ADSP 整链，见 [ADSP_CHAIN_2026-12-24.md](ADSP_CHAIN_2026-12-24.md)；L0 默认不带 |
| 2 | `cdsp.mdt` | qcom_q6v5_pas | dspso（预期） | L2 | 计算 DSP，首发 OUT |
| 3 | `modem.mdt` | qcom_q6v5_pas | NON-HLOS / MODEM-FW（预期） | L2 OUT | 交接枚举记 `modem.b00..b34`（未复核，见 §5） |
| 4 | `wcnss.mdt` | qcom_q6v5_pas | NON-HLOS（预期） | L2 | WiFi 子系统，L0 OUT |
| 5 | `wpss.mdt` | qcom_q6v5_pas | NON-HLOS（预期） | L2 | WPSS，L0 OUT |
| 6 | `slpi.mdt` | qcom_q6v5_pas | dspso（预期） | L2 | 传感器岛，传感器型号未知同源 |
| 7 | `adsp_dtb.mdt` | qcom_q6v5_pas | dspso（预期） | 随 #1 | ADSP DTB 段集，与主集同批枚举 |
| 8 | `cdsp_dtb.mdt` | qcom_q6v5_pas | dspso（预期） | L2 | 随 #2 |
| 9 | `modem_dtb.mdt` | qcom_q6v5_pas | NON-HLOS（预期） | L2 OUT | 交接枚举记 `modem_dtb`（无扩展名形态，须实测） |
| 10 | `spss1t.mdt` | qcom_spss | vendor_a / 独立镜像（未知） | L2 OUT | 安全处理器，供给位置未知，枚举时全 source 搜索 |
| 11 | `soccp.mbn` | qcom_q6v5_pas | 未知 | 登记 | `.mbn` 单文件形态（非分段），只登记存在性/哈希，不入分段枚举 |
| 12 | `%s.mdt` 模板 | gunyah_loader / ipam | 未知 | 登记 | 实例名由 DT/调用方决定，供给侧反向枚举 `.mdt` 全集后回填 |
| 13 | `%s.b00` 模板 | smcinvoke_dlkm | tz 供给候选 | OUT 登记 | TEE app 分段，首发 OUT，只登记反向命中计数 |

预期 source 全部为**未证推定**（包内成员名 tar-list 实证：
`images/NON-HLOS.bin`、`images/MODEM-FW.bin`、`images/dspso.bin`、
`images/BTFM.bin` 存在，均未解出未哈希）。枚举执行时每个固件名须在
全部供给 source（vendor_a / odm_a / NON-HLOS / MODEM-FW / dspso / BTFM）
中搜索，命中 source 以实测为准，预期列仅作搜索优先序，
不得因预期落空就报 MISSING 而不搜其余 source。

反向枚举（供给侧驱动）：对全部供给清单中所有 `*.mdt` 与 `*.b[0-9]+`
文件做全集登记，再与上表求交。供给侧多出的 `.mdt`（如他机型残留、
`%s.mdt` 模板实例、TEE app）单独成表，逐项判读，不许静默忽略；
供给侧孤儿 `.bNN`（无对应 `.mdt` 头）同样登记——可能是头在另一
source、或残留文件，两种判读后果不同。

## 3. 枚举方法（W 线执行，本文定契约）

前置：BO §3 流水线产出的供给 manifest（vendor_a/odm_a 全量 walk +
独立镜像成员级清单）。本文在其上加三步，不重复解包：

1. **候选筛选**：从 manifest 按文件名筛 `*.mdt`、`*.b[0-9]+`（大小写敏感），
   按 (source, 目录, 基名) 分组。同一基名在多个 source/目录出现时
   全部保留（版本分叉风险，沿用 BO §5.1 同名多路径纪律），
   不预先合并、不默认取一。
2. **头解析（只读元数据）**：对每个 `.mdt` 只解析 ELF 头与 program
   header 表的**结构字段**：`e_ident` 类别（ELF32/64）、`e_machine`、
   `e_phnum`，及每段 `p_type`、`p_offset`、`p_filesz`、`p_memsz`、
   `p_flags`。只登记数值元数据，**不转录、不导出任何段内容字节**；
   解析工具须为只读解析（自写纯标准库脚本或等价），禁止运行包内脚本。
   若头不是 ELF 形态（如已合并的单文件镜像冒用 `.mdt` 名），
   登记为 `NON-ELF` 并单独判读，不强行套分段模型。
3. **逐段对账**：按 §1 加载语义推导期望分段集
   （段 i ↔ `<基名>.b%02d`，i 为 program header 下标），
   与同 (source, 目录) 实际供给文件逐项对账，分类见 §4。
   跨 source/跨目录的分段拼接**不默认成立**：运行时
   `request_firmware` 只按固件名在 search path 内查找，
   头与段若分处不同供给目录，Linux 侧须靠提取布局合并，
   枚举表须标 `SPLIT-SOURCE` 并登记合并动作，不得直接报满足。

## 4. 对账分类（每段恰一类，每固件名汇总一结论）

段级：

| 类 | 判据 |
|---|---|
| `SEG-OK` | 期望分段文件存在且 size == `p_filesz` |
| `SEG-MISSING` | 期望分段文件在同组内不存在 |
| `SEG-SIZE-MISMATCH` | 文件存在但 size != `p_filesz`（截断/版本错配，运行时必拒） |
| `SEG-EMPTY-EXPECTED` | `p_filesz == 0` 的段：loader 是否仍请求对应文件未知，供给有无文件都登记，不判缺失 |
| `SEG-EXTRA` | 供给有 `.bNN` 但 program header 无对应段（残留/他版本） |
| `HASH-SEG` | 判定为 hash/签名段者附加标记，并登记其形态（头内/独立段/独立文件，见 §1） |

固件名级汇总结论（与 BO §5.2 六分类对接）：

- 全部段 `SEG-OK`（允许 `SEG-EMPTY-EXPECTED`）且头与段同组
  → `SUPPLIED`，登记段数、总字节（头 + 各段）、source/目录；
- 任一段 `SEG-MISSING` / `SEG-SIZE-MISMATCH` → `MISSING`（阻塞信号，
  逐段登记，不许只报固件名级结论掩盖缺段）；
- 多组供给（同名多 source/目录）且哈希不一致 → `SUPPLIED-AMBIG`，
  取舍登记后才可入闭包；多组哈希一致 → `SUPPLIED` 并注多份；
- 仅头存在、无任何分段且头内含全部段数据（非 split 形态）
  → 登记 `NON-SPLIT` 形态后按单文件判 `SUPPLIED`，
  判据是 program header 段区间全部落在 `.mdt` 文件大小内，
  不得凭文件大小猜测；
- 全 source 无此名 → `MISSING` 并判读（供给在未解来源 /
  运行时由 TZ 预载不经文件系统 / 真缺失），逐项登记。

## 5. 已知线索与待实测项（不得当结论引用）

- 交接枚举（第三方/历史记录，未复核）：`/vendor/modem_firmware/image`
  约 246 MiB，含 `modem.b00..b34`、`modem_dtb`、`modem_pr`、`modemr.jsn`
  （见 [CAMERA_MODEM_EXCLUSION_2026-12-24.md](CAMERA_MODEM_EXCLUSION_2026-12-24.md)）；
  `/vendor/firmware_mnt/image` 含 `adsp.*`、`/vendor/dsp/adsp` 78 行
  （ADSP_CHAIN §4）。这些只作枚举预期校验：实测段数与之不符时
  以实测为准并登记差异，不回改历史文档。
- `modem_pr`、`modemr.jsn` 等非 `.mdt`/`.bNN` 伴随文件：
  枚举时同目录一并登记（路径/大小/哈希），判读其是否为加载必需
  （如 modem 配置/注册表），不得因不在分段模型内就丢弃。
- GPU zap：`msm_kgsl.ko` 含大量他代 `*_zap.mdt` 字符串，但 onyx
  gen8 无 zap 文件名、zap 疑 TZ 预载保留区
  （[GPU_OFFLINE_2026-12-24.md](GPU_OFFLINE_2026-12-24.md) §3）——
  反向枚举若在供给中发现 zap 类 `.mdt`，登记为他代残留候选，
  不入 onyx 闭包；未发现也不构成缺失。
- `adsp_dtb`/`cdsp_dtb`/`modem_dtb` 的 `_dtb` 段集与主集的
  加载先后/依赖关系未知，枚举只登记共存事实，不推断时序。
- 各远程处理器在 UEFI 交接时的运行状态（已启动/未启动）未知
  （ADSP_CHAIN §4），枚举结论不升级为「可由 Linux 拉起」。

## 6. 清单 schema（manifest 扩展）

在 BO §4 供给 manifest 之外，新增分段枚举表
`firmware/mdt-segments.tsv`（+ JSON 汇总），列：

```
firmware      固件名（如 adsp.mdt）
source        vendor_a | odm_a | NON-HLOS | MODEM-FW | dspso | BTFM
dir           供给树内目录（/ 分隔，无前导 /）
role          header | segment | companion | orphan
seg_index     program header 下标（header/companion 为空）
file          文件名（adsp.mdt / adsp.b00 / …）
size          供给文件字节数
sha256        文件内容哈希
p_filesz      对应段 p_filesz（header 行记 e_phnum 于 note）
p_memsz       对应段 p_memsz
class         §4 段级分类（header 行记固件名级汇总结论）
note          hash 段形态 / SPLIT-SOURCE / NON-SPLIT / 判读理由等
```

JSON 汇总至少含：样本包 SHA256、各固件名段数/总字节/汇总结论、
六分类计数、反向多出 `.mdt` 清单计数、工具版本、生成时间。
清单只含路径/大小/哈希/结构数值，可进研究包；
**段内容、hash 段字节、签名材料一律不入清单不入文档**。

## 7. 验收判据（枚举定版）

1. §2 表 #1–#10 每项有固件名级结论；`SUPPLIED` 项段数/总字节/
   source/目录齐全，`MISSING` 项逐段缺失清单 + 判读理由齐全。
2. 每组供给的期望段集与实际文件对账闭合：
   `SEG-OK + SEG-MISSING + SEG-SIZE-MISMATCH + SEG-EMPTY-EXPECTED`
   = `e_phnum`（或登记为何不等，如 NON-SPLIT/NON-ELF），
   `SEG-EXTRA` 单列计数。
3. 反向枚举完成：供给侧全部 `.mdt`/`.bNN` 均已归入某固件名组
   或多出/孤儿表，无未登记文件；`%s.mdt`/`%s.b00` 模板实例
   由反向表回填或明确登记无实例。
4. 同名多组供给全部列出并标哈希一致性；`SPLIT-SOURCE` 项
   有 Linux 侧合并布局登记或明确挂起。
5. 与 BO 求交表对账：369 token 中 `.mdt` 类 token 的分类
   与本文固件名级结论一致，差异逐项解释；
   BO §6 第 4 条以本文验收 1–4 为满足判据。
6. 全程零专有内容外泄：清单/文档只有文件名、大小、哈希与
   ELF 结构数值；提取树留在 `firmware/` 不打包不分发。

## 8. 红线与边界

- 专有固件只做本地清单与自用提取，**不打包进 NixOS 镜像分发、
  不进公开仓库**；Linux 侧布局为本机提取子集到 `/lib/firmware`
  （impure 注入，与 BO §7 同纪律），头与段须同目录保持相对名。
- 不运行包内脚本；独立镜像只读成员级清单，不写 mount；
  头解析只读结构字段，不导出段内容。
- 枚举结论绑定样本版本 `OS3.0.303.0.WOLCNXM`；换基线
  （305/第三方 ROM）须重跑供给清单与枚举，旧表降历史参考。
- 分段齐全 ≠ 加载成功：PAS 认证、reserved-memory、DT 节点、
  交接时子系统状态、pd-mapper/adsprpcd 用户态链仍待探针/L1 实测；
  L0 冻结不变（远程处理器全 OUT，ADSP 仅分支 B 条件项），
  探针 NO-GO 不变。
- modem/modemst/fsg/fsc 等分区属禁止写清单；本文枚举对象是
  官方包内离线镜像成员，与设备分区无接触。

## 9. 未关闭

1. 独立镜像（NON-HLOS/MODEM-FW/dspso/BTFM）内部结构实测与
   成员级清单产出（W 线/BO 流水线，本文未执行）。
2. 各 `.mdt` 实测段数/总字节/hash 段形态（枚举执行后回填）。
3. `spss1t.mdt`、`soccp.mbn` 供给位置；`%s.mdt` 模板实例全集。
4. vendor `mdt_loader.ko` 与上游加载语义的逐字一致性
   （段命名、空段请求行为、hash 段判定）——源码或探针证据待补。
5. `_dtb` 段集与主集加载依赖；伴随文件（`modem_pr` 等）必需性。
6. Linux 侧 `/lib/firmware` 分段集布局与 search path 定版
   （SPLIT-SOURCE 合并动作汇总后定版）。
