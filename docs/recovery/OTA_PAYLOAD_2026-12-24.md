# ONYX OTA payload 写入集离线解析设计（2026-12-24，并行 DC）

- 性质：主机侧**设计 only**。未下载 OTA 包（大包或增量包均未下）、
  未接触设备、未触发 OTA、未改共享看板（PROJECT_STATUS/
  TASK_BOARD/RISK_REGISTER/EVIDENCE_INDEX 等），不含刷写/切槽/
  分区命令。本文是 [OTA_RISK_2026-12-24.md](OTA_RISK_2026-12-24.md)
  §5 L-006 关闭路径的细化设计；**L-006 仍未关闭、PL-04 仍未满足**，
  本文不改变探针 NO-GO 与划区门禁状态。
- 依据：[OTA_RISK_2026-12-24.md](OTA_RISK_2026-12-24.md) §2/§5、
  [DUAL_BOOT_PARTITION_LAYOUT.md](DUAL_BOOT_PARTITION_LAYOUT.md)
  §5/§7/§8（PL-03/PL-04）、
  [VBMETA_CHAIN_2026-12-24.md](VBMETA_CHAIN_2026-12-24.md)
  （AVB 链 15 分区）、
  [RECOVERY_DRILL_2026-12-24.md](RECOVERY_DRILL_2026-12-24.md)
  （Fastboot 包 109 成员）、[RECOVERY_STATUS.md](../../RECOVERY_STATUS.md)。
- 格式依据（源码依据，非 onyx 实证）：AOSP `update_engine`
  的 `update_metadata.proto`（`DeltaArchiveManifest` 定义）与
  payload 头结构（`CrAU` magic、major version、manifest 大小、
  metadata 签名大小）。通用格式不得升级为「onyx OTA 已实测」；
  onyx 写入集在真实样本解析前一律为未知。

## 0. 结论先行

1. **要回答的问题只有一个**：官方 HyperOS OTA 到底写哪些分区、
   以什么形态写（整分区替换 / 动态分区快照 / postinstall 执行），
   以及未来独立 `linux`+ESP 是否在写入集或校验集内。解析对象是
   官方 Recovery **全量包**（`ota_full`）的 `payload.bin` 清单，
   不是增量包（增量依赖源版本哈希、且本机启动链已被 KSU 改动，
   不作样本，既有规则不变）。
2. **不必先下全包才能拿到写入集**：写入集全部信息在 payload 头 +
   manifest protobuf 内，位于文件头部。设计分两档——A 档只取
   zip 中央目录与 payload 头部区段（Range 请求或本地已有文件
   头部读取）即可产出写入清单；B 档全包下载做哈希绑定与
   签名/成员完整性核对。A 档结论的证据等级低于 B 档，须在
   产出中明示档位，不得混报。
3. **payload 清单 ≠ OTA 全部写入面**。槽位切换、`misc`/
   `metadata` 状态、COW 设备在 userdata 内的建立、bootloader
   侧固件更新，都可能不在 payload 分区清单内。解析产出必须
   分「清单内写入 / 清单外已知机制 / 未知」三栏，禁止以
   「清单里没有 linux」直接宣称「OTA 已证不碰 Linux 分区」——
   那需要 §6 的关闭判据全部满足，且只对该样本版本成立。
4. 解析器只读 manifest，**不解压数据 blob、不重建分区镜像、
   不执行 postinstall、不运行包内任何脚本**。专有内容不进
   研究包分发；可登记的只有分区名/大小/哈希等清单元数据。

## 1. 样本选择与溯源（执行批前置，本文未执行）

| 项 | 规则 |
|---|---|
| 包型 | 官方 Recovery 全量包（`ota_full`）；增量包拒绝作 L-006 样本 |
| 区域/版本 | 国行 `WOLCNXM`，与 POCO 全球 `WOLMIXM` 永不混（R-023）；优先与当前基线 `OS3.0.303.0.WOLCNXM` 同版本，无同版本全量包时取最近版本并明示世代差，结论降级为「邻近版本写入集」 |
| 来源 | 官方域名直链或官方索引双路核对，沿用 Fastboot 包六步核验纪律（来源/版本/大小/哈希登记） |
| 绑定 | 记录包文件名、大小、SHA256（B 档）或区段哈希（A 档）、`META-INF/com/android/metadata` 中的版本/指纹字段、下载日期；样本与设备基线的版本关系写明，不默认等同（U1 纪律） |
| 落盘 | 原包只存主机本地、不进研究包、不分发；解析产出（清单 TSV/JSON/差异表）可进研究包 |

A 档区段取件的额外约束：须先由 zip 中央目录确认
`payload.bin` 的成员偏移与压缩方式（store 才可直接 Range
映射 payload 内偏移；deflate 则区段取件失效，回退 B 档）。
Range 取件得到的是「某服务器当前响应字节」，与完整包的
哈希绑定弱于 B 档；A 档产出标注 `RANGE_ONLY`，L-006 关闭
评审时由评审决定是否接受 A 档，或要求 B 档复核。

## 2. 解析对象结构

### 2.1 zip 层成员（预期清单，逐项登记有无）

| 成员 | 用途 | 本设计处理 |
|---|---|---|
| `payload.bin` | 更新载荷本体 | 只读头 + manifest（§2.2） |
| `payload_properties.txt` | payload 偏移/大小/哈希等属性 | 与实测头字段交叉核对，不一致即停 |
| `care_map.pb` / `care_map.txt` | 各分区 care range（verity/快照相关） | 登记分区名集合，与 manifest 分区集对照；不展开 range |
| `compatibility.zip` | VINTF 兼容性清单 | 只登记存在性与成员名，不作写入集证据 |
| `META-INF/com/android/metadata`（及 `.pb`） | 版本/指纹/降级标记等 | 登记版本绑定字段；`ota-type` 须为全量形态才继续 |
| `apex_info.pb` | APEX 更新信息 | 登记条目数；APEX 属 system 内更新，不单列分区写入 |

成员缺失/多出未知成员不自动判失败，但必须逐项登记并在
结论中说明；`payload.bin` 缺失或 metadata 显示增量包则
样本不合格，停止并换样本，不降级凑数。

### 2.2 payload 头与 manifest

payload 头（v2 形态，源码依据）：`CrAU` magic（4 B）+
major version（u64 大端）+ manifest 大小（u64 大端）+
metadata 签名大小（u32 大端），共 24 B；其后为
`DeltaArchiveManifest` protobuf（未压缩）、metadata 签名、
数据 blob 区、payload 签名。本设计只读前两段。

manifest 关键字段（字段名以 proto 定义为准，解析时按
wire format 解码、未知字段计数保留不丢弃）：

| 字段类 | 关键字段 | 写入集意义 |
|---|---|---|
| 全局 | `block_size`、`minor_version`（0=全量，>0=增量）、`max_timestamp`、`partial_update`、`security_patch_level` | 样本资格判定（minor 必须为 0）；时间戳/补丁与基线世代对照 |
| 分区表 | `partitions[]`：`partition_name`、`new_partition_info{size,hash}`、`old_partition_info`（全量包应缺席或为空）、`operations[]` 类型计数、`version` | **写入集主体**：分区名 + 目标大小 + 目标 SHA-256 |
| postinstall | `run_postinstall`、`postinstall_path`、`filesystem_type`、`postinstall_optional` | 执行面：哪个分区会在更新后被挂载并运行程序；可选/必选影响失败语义 |
| COW 估算 | 每分区 `estimate_cow_size`、`merge_operations[]` 计数 | L-009 离线量级输入（§5），非峰值实测 |
| 动态分区 | `dynamic_partition_metadata`：`snapshot_enabled`、groups（组名/大小/`partition_names`）、`vabc_enabled`、`vabc_compression_param`、`cow_compression_algorithm` | super 逻辑分区写入形态：哪些分区走快照、组大小是否变化（super 元数据重写面） |
| 签名定位 | `signatures_offset`、`signatures_size` | 只登记存在性；验签需官方钥材料，不在本设计范围，禁止以「有签名段」冒充已验签 |
| APEX | `apex_info[]` | 登记计数，与 zip 层 `apex_info.pb` 对照 |

operations 只做**类型计数与 blob 长度汇总**（REPLACE/ZERO/
REPLACE_BZ/XZ 等），不读取 blob 内容、不重建镜像；出现
SOURCE_COPY/BSDIFF 等增量型操作即提示样本可能非全量，
与 `minor_version` 交叉判定，不一致即停。

## 3. 写入集分类口径（产出核心表）

每分区一行，按下表归类；归类是分析标注，不是 payload
原文，须与原文分列保存：

| 类 | 判据 | 预期成员（理论兼容，待样本证伪） |
|---|---|---|
| W1 非活动槽整分区写入 | 在 `partitions[]` 且不在动态组内 | boot/init_boot/vendor_boot/dtbo/vbmeta/vbmeta_system/recovery 及固件类分区（xbl/abl/tz/hyp/NON-HLOS 等是否在内是本解析的关键未知项） |
| W2 动态分区快照写入 | 在动态组 `partition_names` 内 | system/vendor/odm/product/system_ext/mi_ext/*_dlkm 等（以样本为准） |
| W3 postinstall 执行面 | `run_postinstall=true` | 预期为 system 类分区；路径与 optional 逐项登记 |
| W4 显式缺席（负对照） | 不在清单内且逐项核对过 | `userdata`、`metadata`、`misc`、`persist`、未来 `linux`/`linux-boot`(ESP)——缺席只证明「不在 payload 清单」，不证明运行时不被触碰（见 §0.3） |
| W5 清单外机制（非 payload 证据） | 通用 VAB 机制推导 | 槽位切换标记、快照状态写 `metadata`、COW 设备建于 userdata 空闲空间、合并后落盘 super；等级恒为理论兼容 |

固件分区的归属是本设计最想关闭的未知：若 xbl/abl 等在
W1 内，则「OTA 可能更新 bootloader 链、ABL 语义须按新版
复核」（OTA 风险文 §2）从未知升为样本实证；若不在内，
仍不能排除 bootloader 侧独立更新机制，结论只能写
「该样本 payload 不含固件分区」。

## 4. 交叉对照（差异表设计）

解析产出必须含三张对照表，差异逐项解释、不许静默忽略：

1. **vs Fastboot 包成员**（109 成员、images 99 项）：线刷
   写入集与 OTA 写入集的交集/差集。预期差集含线刷独有
   （如 super 整镜像、misc 类）与 OTA 独有（快照元数据
   形态）；差集解释不了的分区名（如改名/区域专属）登记
   为未解，不猜。
2. **vs vbmeta 链 15 分区**：OTA 写入的每个 AVB 链内分区
   是否同时更新对应 vbmeta 描述符（vbmeta/vbmeta_system
   本身是否在 W1）；链外分区（固件类）单列，提醒其信任链
   未核状态不变。
3. **vs super 逻辑分区清单**（lpdump metadata 口径）：动态组
   分区名与组大小对照；组大小与 metadata 覆盖 7.5 GiB /
   块设备 11.0 GiB 的矛盾（R-004）只登记相关性，
   **不以 OTA 样本推断 super 尾部成因**，R-004 不因此关闭。

另设负对照行：`linux`、`linux-boot`、`esp`、`userdata`、
`persist`、`metadata`、`misc` 七个名字在 manifest 全文
（分区名+组名+postinstall 路径）中的命中数必须为 0 并
显式报告；任一命中即触发停审（样本异常或命名冲突），
不自动解释。

## 5. COW 量级估算（L-009 的离线输入，非关闭）

- 输入：Σ `estimate_cow_size`（逐分区列明）、
  `vabc_compression_param`、动态组总大小、payload 总大小。
- 产出：三档敏感性（压缩率/合并时序假设明示）下的 COW
  占用量级，与划区文 §5 预留公式对照，标注「离线估算、
  非峰值实测」；`estimate_cow_size` 是生成端估算值，
  与运行时实际 COW 设备峰值的关系在 onyx 上未证。
- 纪律：估算只进敏感性分析，不写入实施依据；PL-03 关闭
  仍需真实 OTA 只读观测（用户单独授权类别）或维持公式
  门禁不落值（OTA 风险文 §5.2 不变）。

## 6. L-006 关闭判据（执行批验收标准，预登记）

全部满足才可提请关闭评审，缺一即维持未关闭：

- [ ] 样本合格：国行全量包、版本绑定登记、A/B 档位明示；
      B 档须有整包 SHA256，A 档须有区段哈希+中央目录证据
- [ ] `minor_version=0` 且 operations 无增量型操作（或
      异常已解释并停审通过）
- [ ] W1/W2/W3/W4 分类表完整，固件分区归属有明确答案
      （在内/不在内，均为样本级结论）
- [ ] §4 三张对照表 + 七名负对照齐备，差异逐项有解释
      或登记未解
- [ ] postinstall 执行面清单完整（分区/路径/optional）
- [ ] 结论措辞限定于「该版本样本 payload 写入集」，
      不外推未来 OTA、不宣称运行时隔离已证；PL-04 是否
      满足由划区评审结合 W5 清单外机制另行判定，
      解析完成 ≠ PL-04 自动满足

## 7. 解析器设计（拟 `scripts/parse-ota-payload.py`，未实现）

- 纯标准库：zip 中央目录读取（不解压大成员）、protobuf
  wire format 自写解码（varint/length-delimited 按字段号
  路由，未知字段计数）、大端头解析。零第三方依赖，
  与既有脚本纪律一致；不调用 protoc/payload 提取工具
  （外部工具版本与行为不可控，且提取镜像超出本设计）。
- 输入形态：`--zip 包.zip`（B 档，流式定位 payload 头部，
  不整包读入内存）或 `--payload-head 文件`（A 档区段）；
  两者产出同 schema，档位字段必填。
- Fail-closed 上限（占位值，执行批按样本修订）：manifest
  大小上限、分区数上限、单分区 operations 上限、字段
  嵌套深度上限；超限/截断/坏 magic/major version 非 2/
  manifest 声明大小与实际可读字节不符 → 拒绝产出结论，
  只报原因码。
- 一致性检查：分区名重复拒绝；动态组分区名须为
  `partitions[]` 子集（多出即登记异常）；`new_partition_info`
  缺 size/hash 的分区单列警告；`payload_properties.txt`
  声明值与实测头不一致即停。
- 输出：`ota-write-set.tsv`（列：partition/class/new_size/
  new_sha256/ops 计数摘要/postinstall/estimate_cow_size/
  dynamic_group）+ JSON 摘要（全局字段/档位/负对照结果/
  对照差异计数）+ 人读差异表 MD。哈希只登记 manifest
  声明值，不复算 blob（未读 blob，不得冒充已验内容）。
- 合成自测（实现批必备）：自写最小 protobuf 编码器构造
  合成 payload 头+manifest，覆盖全量正常、minor>0 拒绝、
  坏 magic、manifest 截断、分区名重复、动态组多出成员、
  postinstall 标记、estimate_cow 求和、七名负对照命中、
  未知字段保留计数；变异检查证明自测能失败。只把自测
  接入静态回归，真实样本解析不进回归（样本不进研究包）。

## 8. 安全与边界

- 不运行包内脚本、不执行 postinstall、不解压/重建分区
  镜像、不把专有包或 blob 分发进研究包；解析机只读。
- 下载执行批须单独记录来源/版本/哈希（既有纪律）；
  本文设计不构成下载授权的扩大解释——主机侧下载公开
  官方包在既有授权内，但执行时仍按 §1 登记溯源。
- 解析结论不授权接受/拒绝 OTA、不授权划区；OTA 时序与
  划区门禁维持 OTA 风险文与划区文口径。
- 红线不变：不重锁、不绕 ARB、不降级试刷、不把 Linux
  载荷放 B 槽/super、增量包不作恢复/样本用途。

## 9. 未关闭与下一步

- 未关闭：L-006（待执行批按 §6 验收）、L-009（§5 仅
  离线输入）、固件分区 OTA 行为（待样本）、清单外机制
  的 onyx 实证、未来版本 OTA 写入集漂移（每世代重解析，
  本设计可复用）。
- 下一步（主机侧，任一线可领）：① 实现 §7 解析器+合成
  自测（无样本亦可先行）；② 按 §1 取 A 档区段样本试解析；
  ③ B 档全包下载核验后正式解析并出 §4 对照表，提请
  L-006 关闭评审。三步顺序可并行①②，③的结论等级最高。
