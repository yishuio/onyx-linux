# vbmeta 哈希链离线核对（2026-12-24，并行 BK）

主机侧只读解析同版本官方 Fastboot 包样本（`OS3.0.303.0.WOLCNXM`，溯源见
`../../firmware/PROVENANCE.md`，该目录不进打包/公开仓库）。未碰设备、未刷写、
未运行包内脚本、未改共享看板。本文关闭 [RECOVERY_DRILL_2026-12-24.md](RECOVERY_DRILL_2026-12-24.md)
缺口 G-D5 的「vbmeta 逐分区哈希链 verify 未做」部分（剩余未验项见 §6）。

方法：自写标准库解析器（AVB vbmeta 头/描述符/footer 结构），RSA-4096 签名以
公钥模数手工验算（`pow(sig, 65537, n)` + PKCS#1 v1.5 SHA-256 DigestInfo 比对），
hash 描述符以 `SHA256(salt || image[:image_size])` 复算，hashtree 按 dm-verity
规则重建整棵树比对根哈希与存储树字节。未装 avbtool；结论为离线样本内部
一致性证据，不是设备信任根证据（见 §5）。

## 1. 链结构总览

```
vbmeta (顶层, 签名) ──chain──> boot (内嵌 vbmeta, 签名) ──hash──> boot
                    ──chain──> recovery (内嵌 vbmeta, 签名) ──hash──> recovery
                    ──chain──> vbmeta_system (签名) ──hashtree──> product/system/system_ext
                    ──hash──> countrycode / dtbo / init_boot / pvmfw / vendor_boot
                    ──hashtree──> mi_ext / odm / system_dlkm / vendor / vendor_dlkm
```

覆盖分区共 15 个。**不在 AVB 链内**：`super` 本体（逻辑分区在内）、`userdata`、
`metadata`、`persist`、`misc` 及 xbl/abl/tz/hyp/NON-HLOS 等固件分区（属其它
安全启动链，本文未核）。Linux 独立分区/ESP 若落地，默认不在此链内——与
[DUAL_BOOT_PARTITION_LAYOUT.md](DUAL_BOOT_PARTITION_LAYOUT.md) 的设计前提一致，
不得假设 AVB 会保护或校验 Linux 分区。

## 2. 签名与密钥

四份签名 vbmeta 结构全部验签通过，且**共用同一把 RSA-4096 钥**：

| 结构 | 文件/位置 | 大小 | SHA256（结构或文件） | rollback_index | 位置* |
|---|---|---|---|---|---|
| vbmeta | `vbmeta.img` | 12,288 B | `84dd4448…0fc33` | 0 | 0 |
| vbmeta_system | `vbmeta_system.img` | 4,096 B | `5a12fb95…b8701` | 1,769,904,000 | 2 |
| boot 内嵌 | boot.img footer 指向 | 2,368 B | `d8523297…e89c` | 1,769,904,000 | 3 |
| recovery 内嵌 | recovery.img footer 指向 | 2,240 B | `262a6c48…3553f` | 1 | 1 |

\* 位置 = 顶层 chain 描述符声明的 `rollback_index_location`（内嵌头自身该字段为 0）。

- 算法均为 `SHA256_RSA4096`（algo=2），`flags=0`（hashtree/verification 均未
  在描述符层禁用），release 字符串 `avbtool 1.3.0`，required libavb 1.0。
- 公钥（AVB 格式 1,032 B）SHA256
  `1dee2e76f1a49c8d40c0c98b4f55ca4b5ca1e92e1c5739b187795a7c3860bd35`，
  模数 SHA256 `702cd544…6823`。顶层签名钥、三条 chain 描述符声明的钥、
  三份被链结构内嵌的钥**逐字节相同**——单钥全链，无分区级钥隔离。
- 每份结构 `SHA256(header || auxiliary)` 与认证块 hash 字段相等，签名
  PKCS#1 v1.5 填充与 DigestInfo 逐字节吻合。
- rollback 口径不一：boot/vbmeta_system 为时间戳形态（1,769,904,000 =
  2026-02-01 UTC，与 boot/init_boot/vendor 安全补丁属性 `2026-02-01` 吻合；
  system 侧属性为 `2026-03-01` 但 vbmeta_system rollback 仍为 02-01 值）；
  recovery 为小整数 `1`，与包内 `anti_version.txt=1` 数值相同（是否同义
  未证，不推断）。设备侧 ARB 存储值仍未核（G-D1 不变），本文不构成
  「同版包可刷/不可刷」结论。

## 3. hash 描述符逐分区复算（7/7 通过）

盐全部相同：`a907cc3d…34bc1`（32 B）。`image_size` 为 footer
`original_image_size`，文件其余为内嵌无签名 vbmeta 结构（algo=0，描述符副本）
+ 填充至分区大小。

| 分区 | image_size | 文件大小 | salted SHA256 复算 |
|---|---|---|---|
| boot | 36,409,344 | 100,663,296 | ✅ `d975cf62…49e` |
| recovery | 29,216,768 | 104,857,600 | ✅ `a0ea729c…a7` |
| vendor_boot | 28,520,448 | 100,663,296 | ✅ `49efa406…714` |
| init_boot | 2,461,696 | 8,388,608 | ✅ `01307479…777` |
| dtbo | 440,140 | 18,874,368 | ✅ `e751bf7c…562` |
| pvmfw | 778,240 | 1,048,576 | ✅ `fe608b44…e92f` |
| countrycode | 32 | 1,048,576 | ✅ `8bbb99c1…f079` |

dtbo 文件 SHA256 `d46764e4…952b` 与面板/触摸离线解析批登记一致，互证样本
同一性。countrycode 实际内容仅 32 B，其余全为填充——恢复时整分区镜像与
`image_size` 两种口径不可混。

## 4. hashtree 描述符（已验 2/8）

全部 dm-verity v1、SHA-256、块 4,096、FEC roots=2、`flags=0`。

| 分区 | image_size | tree_size | fec_size | 盐前缀 | 本线复算 |
|---|---|---|---|---|---|
| vendor_dlkm | 46,309,376 | 368,640 | 376,832 | `a57c695e…` | ✅ 根 `cd7136e9…c5e` + 存储树逐字节吻合 |
| system_dlkm | 14,843,904 | 122,880 | 122,880 | `a57c695e…` | ✅ 根 `47ac4642…370` + 存储树逐字节吻合 |
| mi_ext | 49,922,048 | 397,312 | 401,408 | `a907cc3d…` | ⏳ super 内，未提取 |
| odm | 1,590,304,768 | 12,529,664 | 12,673,024 | `a57c695e…` | ⏳ 同上 |
| vendor | 1,727,602,688 | 13,611,008 | 13,770,752 | `f49051eb…` | ⏳ 同上 |
| product | 5,021,589,504 | 39,542,784 | 40,009,728 | `87defebc…` | ⏳ 同上 |
| system | 894,607,360 | 7,053,312 | 7,135,232 | `9a9ea086…` | ⏳ 同上 |
| system_ext | 691,937,280 | 5,455,872 | 5,513,216 | `9a9ea086…` | ⏳ 同上 |

- 已验两分区数据取自先前提取的 `vendor_dlkm_a.img` / `system_dlkm_a.img`
  （A 槽逻辑分区原样），重建树（顶层在前存储序）与镜像内存储树逐字节
  相同，不只是根哈希相等。FEC 区未验（纠错码复算不在本线范围）。
- 盐分组：odm/system_dlkm/vendor_dlkm 共用一盐、system/system_ext 共用
  一盐、mi_ext 与 hash 描述符共用一盐——疑似构建批次分组，记录不推断。
- 描述符 `image_size + tree + fec` 均小于逻辑分区大小，尾部为内嵌
  vbmeta 结构（768 B）+ 填充；LP 布局引用分区大小时不可用 image_size 代替。

## 5. 信任根上限（不可宣称项）

- 验签只证明**样本内部自洽**：签名钥就嵌在结构里，离线无从证明该钥等于
  设备 ABL/熔丝期望的信任根。样本真实性仍靠六步核验链（官方域名+包哈希），
  不靠 AVB 签名本身。
- `flags=0` 是样本描述符状态，不证明本机当前 AVB 强制状态（Bootloader
  已解锁为用户确认，KSU/SUSFS 伪装属性，见 R-001）；第三方系统/REC 刷写后
  vbmeta 形态会被改写，刷前须离线登记原厂 vbmeta（既有纪律不变）。
- 属性指纹异构与交接记录一致（vendor 侧 `Redmi/onyx/onyx:15/…OS3.0.303…`、
  system 侧 `Xiaomi/missi/missi:16/…16OS3.1…`），为样本世代自证的又一
  旁证；U1 本机逐字节等同仍未证。

## 6. 未关闭

1. super 内 6 个 hashtree 分区（mi_ext/odm/vendor/product/system/system_ext）
   未复算——super.raw 已清理，须重新选择性提取后补验；在此之前 G-D5
   只能算部分关闭。
2. FEC 纠错区未验；包内 CRC/MD5 清单（crclist.txt 等）未核（G-D5 另一半）。
3. 设备侧 ARB/rollback 存储值、信任根钥与本机期望钥是否一致，均须只读
   采集授权后核对；禁止以试刷验证。
4. 本线临时选择性解出的 dtbo/init_boot/recovery/countrycode/pvmfw 已在
   核对后删除（/tmp），不进仓库/打包；复现路径为对原 tgz 选择性解包。

## 7. EN 更正回填（2026-12-24，append-only）

> 本节取代 §3 首句「盐全部相同」及 §4 盐分组中「mi_ext 与 hash 描述符
> 共用一盐」的未限定表述；上文历史正文不回改。依据为并行 DX
> [BOOT_SEGMENT_FREEZE_2026-12-24.md](../evidence/BOOT_SEGMENT_FREEZE_2026-12-24.md)
> §3 与其 params JSON（SHA256
> `e205aa85df7be49e4f8fd0e9ccd6a8c1ee1b20d1e524cacde97b882829a4bfa8`）
> 的逐分区盐来源登记。主机侧回填，未碰设备。

- **更正后口径**：7 个 hash 分区并非同盐。顶层 `vbmeta.img` hash 描述符
  覆盖的五分区（countrycode / dtbo / init_boot / pvmfw / vendor_boot）
  与 recovery 内嵌描述符同盐 `a907cc3d…34bc1`（32 B）；**boot 内嵌
  描述符盐为 `b99ee1d9…c988`（32 B），与前者不同**。即 §3 原句只对
  顶层描述符五分区（及 recovery）成立，对 boot 不成立。
- **数值结论不变**：boot 的 salted 复算 `d975cf62…49e` 是以其自身盐
  `b99ee1d9…c988` 计算并与描述符 digest 逐字相等（DX 交叉核对
  salted 7/7、与 BK 登记前缀一致）；§3 表格的 `image_size`、文件大小、
  salted 前缀与「7/7 通过」均不因本更正改变。错误仅在盐的 prose
  归纳，不在复算。
- **§4 分组收窄**：mi_ext 的盐 `a907cc3d…` 与顶层 hash 描述符五分区
  及 recovery 内嵌描述符共用，**不与 boot 内嵌描述符共用**；其余
  hashtree 盐分组（odm/system_dlkm/vendor_dlkm、system/system_ext、
  vendor 独立）不受影响。下游引用「hash 描述符盐」时须指明是顶层
  描述符盐，不得默认含 boot；执行类工具仍须运行时从描述符重解析
  全值盐，禁止从本文前缀转抄。
- **边界不变**：本更正只修正样本描述符元数据登记，不改变 §5 信任根
  上限与 §6 未关闭项；hashtree 仍以实际复算进度为准，U1 本机逐字节
  等同、设备 ARB、★备份与探针 NO-GO 均不变，产物 UNVERIFIED 禁刷。

## 8. LT 回填：hashtree 8/8（2026-12-24，append-only）

> 本节取代 §6 第 1 项「super 内 6 分区未复算、G-D5 只能部分
> 关闭」中 hashtree 部分；§6 第 2 项（FEC/CRC-MD5 清单）与
> 第 3 项（设备 ARB/信任根）不变。依据 EC
> [HASHTREE_EXEC_RESULT_2026-12-24.md](HASHTREE_EXEC_RESULT_2026-12-24.md)，
> 主机侧回填，未碰设备。

- **8/8 关闭（样本内部）**：mi_ext/system_ext/system/odm/vendor/
  product 六分区 + 回归 vendor_dlkm/system_dlkm 全部 PASS
  （root 全值相等、存储树逐字节相等、footer/内嵌描述符副本
  一致），全量 `PASS_STATIC_ONLY`、exit 0（13m49s），三个
  降级开关均未使用。检查点
  `firmware/scratch-hashtree/checkpoint-full.json`（30,051 B，
  SHA256 `fa2d0e8c…467f8`）顶层 `g_d5_hashtree=8/8
  (sample-internal only)`、`errors=[]`、`warnings=[]`；
  sparse `super.img` 10,196,658,420 B、SHA256 前缀
  `ccd0040d…7c39`（专有 scratch，不进研究包，保留未删）。
  按 DZ §5 关闭条件，**G-D5 hashtree 部分关闭**。
- **FEC 边界不变**：`fec_verified=false`，FEC 区只登记
  大小/哈希，未复算 Reed-Solomon、未验证纠错恢复；
  hashtree 8/8 不得写成 FEC 有效。G-D5 另一半（包内
  CRC/MD5 清单 crclist.txt 等）仍未关闭，G-D5 不整体关闭。
- **上限不变**：只证明同版本官方样本内部自洽；不证明签名钥
  等于本机信任根、不证明 U1 本机逐字节等同、不证明设备
  ARB、不构成「可刷」结论。本脚本不验签名（签名链证据见
  BK 本体）。探针 NO-GO、UNVERIFIED 禁止刷写不变。

## 9. NJ 回填：FEC 抽样级实证（2026-12-24，append-only）

> 本节更新 §8「FEC 边界不变」中「未复算 Reed-Solomon」口径；
> §6 第 2 项 CRC/MD5 半与第 3 项设备 ARB/信任根不变，上文
> 历史正文不回改。依据 LX
> [AVB_FEC_SAMPLED_LX_2026-12-24.md](AVB_FEC_SAMPLED_LX_2026-12-24.md)
> （64 行，SHA256 前缀 `6719957f…610`）与机器结果
> [AVB_FEC_SAMPLED_LX_RESULT.json](AVB_FEC_SAMPLED_LX_RESULT.json)；
> 主机侧回填，未碰设备/scratch 原件。

- **抽样结果**：LX 真实样本抽样复算（种子 `20261224`，每分区 4,096 种子随机+ 确定性边界层，实际 4,101–4,105/分区；6 super 分区经 sparse extent 读、2 dlkm 读独立 img；每分区 FEC 区全量重哈希与 EC checkpoint `fec_sha256` 8/8 相等为输入绑定）：8 分区全部 `PASS_SAMPLED_ONLY`，合计 **32,836 / 40,001,536 码字 parity 逐字节一致、零 mismatch**（product 4,105/20,004,864，余类推），exit 0、520.9 s。证明 LJ 公开格式模型（交织/parity 字节序/覆盖区=image+tree）与同版本官方样本生成端一致，样本 FEC 内容真实可复算、非随机填充。
- **边界不变**：verdict 上限抽样级，`fec_verified=false` 不变（每分区 n≈4,096 对 0.1% 坏码字检出率约 98.3%、0.01% 约 33.6%；未抽 99.92% 码字未验证），不得置真、不得写成全量 FEC 有效；纠错恢复未对真实字节演练，全量 40,001,536 码字验证仍需向量化/C 实现、是否投入属决策事项。不证明信任根/U1 本机等同/ARB/可刷；G-D5 hashtree 部分已关闭（EC/LT）、FEC 仅抽样级，另一半包内 CRC/MD5 清单以 LU 判定为准，**G-D5 不整体关闭**；恢复骨干仍未成立，探针 NO-GO、UNVERIFIED 禁止刷写不变。

## 10. NV 回填：G-D5 关闭（2026-12-24，append-only）

> 本节取代 §6 第 2 项、§8「G-D5 另一半仍未关闭」与 §9
> 「另一半包内 CRC/MD5 清单以 LU 判定为准，G-D5 不整体
> 关闭」口径；§6 第 3 项设备 ARB/信任根不变，上文历史
> 正文不回改。依据 LU
> [PACKAGE_CRC_MD5_LU_2026-12-24.md](PACKAGE_CRC_MD5_LU_2026-12-24.md)
> （SHA256 前缀 `4bcb6321…3938`）与 EC hashtree 结果；
> 主机侧回填，未碰设备，未运行包内任何脚本。

- **CRC 清单核查（LU 实测）**：同版官方包单遍流式逐文件
  复算，`crclist` **42/42 PASS**（整文件标准 CRC32 逐项
  全等，分区→文件映射与 rawprogram label 交叉核对零
  冲突）；`sparsecrclist` **5/5 PASS**（按生成器语义复刻
  展开数据 CRC 与下载记账切分：super 14/14、userdata
  3/3、rescue/metadata/vm-bootsys 各 1/1 分段 CRC 全等）。
  清单覆盖 `images/` 98 文件中的 47 件，是线刷校验子集
  而非全包清单，未覆盖件不得默认已核。
- **MD5 一半定版**：包内 109 成员**无 MD5 清单**
  （无 `md5sum.xml`，只有生成器脚本）；MD5 一半以
  「清单不存在」定版，**不得宣称 MD5 已验**，LU 自算
  MD5 仅作自有对照、不得冒充包内清单。
- **G-D5 关闭**：EC hashtree **8/8**（样本内部，§8）+
  LU CRC 42/42、sparse 5/5 + MD5 清单不存在定版，
  **G-D5 记关闭**。此关闭口径为样本/包内部自洽级，
  不含 FEC 全量验证（见下）。
- **边界不变**：FEC 仅 LX 抽样级实证（32,836 /
  40,001,536 码字零 mismatch，§9），`fec_verified=false`
  不变，未抽 99.92% 未验证、纠错恢复未演练，G-D5 关闭
  不得写成 FEC 全量有效。CRC 清单与镜像同包且无清单
  签名，全等只证明包内部自洽；不证明来源真实性、
  U1 本机逐字节等同、设备 ARB、信任根或 ABL 实际
  CRC 校验行为，不构成「可刷」结论。恢复骨干仍未
  成立，探针 NO-GO、UNVERIFIED 禁止刷写不变。
