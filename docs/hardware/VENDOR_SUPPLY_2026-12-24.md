# ONYX vendor/odm 供给求交清单设计（2026-12-24，并行 BO）

> 主机侧设计 only：只设计「需求侧 token × 供给侧文件清单」的求交方法与清单 schema，
> 本线**未解包** vendor/odm、未碰设备、未改共享看板、不复制/不分发任何专有固件内容。
> 供给侧实际解包与音频清单归并行 W 线（`scripts/inventory-vendor-odm-audio.py` 已就位）；
> 本文是其上层求交契约，避免两线重复解包、重复定义字段。
> 样本为同版本官方 Fastboot 包 `OS3.0.303.0.WOLCNXM`（溯源见 `firmware/PROVENANCE.md`），
> 与本机逐字节等同未证（U1）。求交完成前不得宣称固件闭包已满足。

## 1. 输入（需求侧，已实证）

| 输入 | 来源 | 规模 |
|---|---|---|
| 固件文件名 token 全表 | `FIRMWARE_CLOSURE_2026-12-24.md` §6（632 canonical .ko 字符串扫描） | 369 唯一 token，含 10 个 `%` 模板 |
| onyx 相关子集 | 同文 §3（按 o10u/DT/compatible 筛选） | GPU/WiFi/触摸/音频 PA/远程处理器等约 30 项 |
| 字符串外已知项 | 同文 §4（DT/交接记录） | 蓝牙 `ornbtfw10.mbn`+`ornnv10.bin`、ACDB/mixer/PAL、传感器/指纹/NFC 未知 |
| 用户空间需求 | W 线音频清单类别（acdb/acf-aw/fw-sia/mixer/pal-config/adsp-fw 等） | 待 W 线产出回填 |
| request_firmware 调用方 | 同文 §2 | 28 模块（另 cnss/QMI/TEE 包装层） |

关键约束：`MODULE_FIRMWARE` 声明 0 条，需求侧只能靠字符串+DT+用户空间清单三线拼，
求交结果必须保留每项需求的证据来源，不许把「字符串出现」升级为「运行时必请求」。

## 2. 供给侧来源（包内成员，tar-list/LP 元数据实证，未解包未哈希）

| 来源 | 形态 | 大小（LP 元数据） | 预期内容 |
|---|---|---|---|
| `super.img` → `vendor_a` | LP 逻辑分区，文件系统类型待 magic 实测（预期 EROFS） | 1,760,661,504 B | request_firmware 主供给：`firmware/`、`etc/`、HAL 库 |
| `super.img` → `odm_a` | 同上 | 1,620,733,952 B | 机型定制：ACDB/mixer/触摸 ini/面板相关配置候选 |
| `super.img` → `mi_ext_a` | 同上 | 50,728,960 B | 小米扩展，预期与固件闭包无关，求交时只登记存在性、不默认解包 |
| `images/NON-HLOS.bin` | 独立镜像（预期 FAT） | 待登记 | modem 远程处理器 `.mdt` 分段集 |
| `images/BTFM.bin` | 独立镜像 | 待登记 | 蓝牙固件（orne 预期在此或 vendor/firmware） |
| `images/MODEM-FW.bin`、`images/dspso.bin` | 独立镜像 | 待登记 | modem/ADSP（dspso）分段集，`adsp.*`/`cdsp.*` 预期在此 |
| `images/persist.img` | 独立镜像 | 待登记 | **只登记成员名/大小/整镜像哈希，不解包、不提取**（个体校准类，见 §7） |
| `tz.mbn` 等 TEE 镜像 | 独立镜像 | 待登记 | `%s.b00` TrustZone app 供给候选，首发 OUT 只登记 |

B 槽全 0（LP 元数据实证），只求交 A 槽。`product_a`/`system_a`/`system_ext_a`
预期不含 vendor 固件，不解包；若求交出现大面积 MISSING 再扩围并登记理由，
不预先全解（省 IO、缩小专有内容暴露面）。

## 3. 供给清单产出流水线（W 线执行，本文定契约）

1. **选择性取件**：从已核验 tgz 只取 `super.img` 与 §2 独立镜像成员，
   逐个登记大小+SHA256；不运行包内任何脚本（flash_*/crc/md5 生成脚本一律禁止运行）。
2. **sparse→raw + LP 选择性提取**：复用 `scripts/sparse2raw.py` + `scripts/lp-unpack.py`
   只提取 `vendor_a`/`odm_a`（工具已实证用于 dlkm 两分区）；提取后登记分区镜像
   大小+SHA256，与 LP 元数据 size 字段逐项对账，不符即停。
3. **文件系统识别后只读提取**：先读 magic 定型（EROFS 用 `fsck.erofs --extract=<dir>`
   且带 `--no-preserve`，ext4 用 `debugfs rdump` 只读导出）；禁止 loop mount 写模式、
   禁止 `--preserve` 以 root 身份落盘。提取目录置于 `firmware/` 下（不进打包/公开仓库）。
4. **全量文件清单**：对提取树全量 walk（不只音频类别），每文件登记
   相对路径/大小/SHA256/类型（file/symlink→目标/dir）；符号链接不跟随、只记目标串；
   硬链接/重复哈希保留全部路径（求交时同哈希多路径是供给事实，不去重丢弃）。
5. **独立镜像清单**：NON-HLOS/BTFM/MODEM-FW/dspso 只做成员级清单
   （FAT 目录枚举或等价只读解析），同样登记路径/大小/SHA256，不提取内容到清单外。
6. **清理纪律**：super.raw 与分区镜像在清单定版后可删（可由 tgz 重建，沿用
   PROVENANCE 既有纪律）；清单文件本身只含路径/大小/哈希，可进研究包。

磁盘预算：super sparse 约 10.2 GB、raw 11.81 GB、vendor+odm 镜像约 3.38 GB、
提取树未知（EROFS 压缩，预留 ≥ 镜像大小）；执行前先查可用空间，
分步删除中间件，不与候选内核构建等大 IO 线同时跑满。

## 4. 清单 schema（供给侧 manifest）

建议 `firmware/vendor-odm-manifest.tsv`（+ 同名 `.json` 汇总），列：

```
source        vendor_a | odm_a | NON-HLOS | BTFM | MODEM-FW | dspso
path          供给树内相对路径（/ 分隔，无前导 /）
size          字节数（symlink 为 0）
sha256        文件内容哈希（symlink 为空，目标记在 link_target）
link_target   符号链接目标串（非链接为空）
```

汇总 JSON 至少含：样本包 SHA256、super/vendor_a/odm_a 镜像哈希、工具版本、
各 source 文件数/总字节、生成时间。W 线音频清单是本 manifest 的类别子集视图，
字段须能与上表对齐（其 `vendor/`、`odm/` 前缀与 source 列等价，合并时统一）。

## 5. 求交规则（需求 × 供给）

### 5.1 路径归一化

- 需求 token 多为裸文件名或相对名（如 `wcn7750/athwlan.bin`、
  `wlan/qca_cld/wcn7750/WCNSS_qcom_cfg.ini`）；供给路径带分区内前缀
  （预期 `firmware/...`、`etc/...`、odm 侧可能无前缀或 `firmware/`）。
- 匹配分三级并登记命中级别，禁止只报「找到」：
  1. **EXACT**：供给 path 以需求相对名结尾且目录段完整对齐
     （如 `firmware/wcn7750/athwlan.bin` 对 `wcn7750/athwlan.bin`）；
  2. **BASENAME**：仅文件名相同、目录不同（须人工判读是否同一供给，
     如 ini 配置在 odm/etc 与需求 wlan 路径不一致时，Linux 侧靠 firmware
     search path 或符号链接适配，登记适配动作）；
  3. **TEMPLATE**：`%` 模板 token（10 个）按供给侧实例枚举回填
     （如 `3dlut9_%08x.bin`、`%s.mdt`、`.mdt`→`.b00…` 分段集），
     实例清单单独成表，不与字面 token 混计。
- 大小写敏感匹配；供给侧同名多路径（vendor 与 odm 各一份）全部列出并标
  哈希是否一致——不一致即版本分叉风险，取舍须登记理由（odm 覆盖 vendor
  是 Android 惯例，但 Linux 侧只取一份，禁止默认）。

### 5.2 结果分类（每需求项恰一类）

| 类 | 含义 | 后续 |
|---|---|---|
| `SUPPLIED` | EXACT 命中且唯一（或多份哈希一致） | 入最小闭包候选，登记 source/path/size/sha256 |
| `SUPPLIED-AMBIG` | 多份哈希不一致或仅 BASENAME 命中 | 人工定版取舍+适配动作后才可入闭包 |
| `MISSING` | 供给全表无此名 | 判读：他机型共用表残留（预期多数，如 KGSL 旧代 zap、cnss2 他机 board）/供给在未解来源/真缺失；逐项登记判读，不许整表 MISSING 一笔带过 |
| `TEMPLATE-INST` | 模板已枚举实例 | 实例按 SUPPLIED/MISSING 再分 |
| `PERSIST-ONLY` | 个体数据类（wlan_mac、蓝牙 NV、校准） | 不入样本闭包，Linux 侧读本机 persist；样本中即使存在也不提取值 |
| `OUT-OF-SCOPE` | 首发 OUT（相机/视频/TEE/他型 PA 等） | 只登记供给存在性，不入 L0/L1 闭包 |

### 5.3 onyx 子集优先序

先求交 §1 的 onyx 子集（约 30 项）+ 字符串外项，再跑 369 全表；
子集出现 MISSING 是阻塞信号（供给来源未找全或需求判读错误），
全表 MISSING 多数预期为他机型残留，两者不得同等对待。
三处运行时分叉在求交表中预留选择列、求交阶段不裁决：
AW PID（8 份 monitor 全供给预期，取一待 PID 定版）、面板双供
（tm/csot 两份 fw+ini，依 lcd_id strap）、WiFi board 区域
（`bd_o10u.elf` 国行，gl/in 供给存在也标禁用）。

### 5.4 供给侧多余项（反向求交）

供给 `firmware/` 下未被任何需求 token 命中的文件单独成表：
可能是用户空间加载（ACDB/mixer/PAL/传感器注册表）、DT 引用名、
或需求侧扫描盲区。反向表按目录聚合计数，音频/传感器/指纹/NFC
相关项与 W 线类别交叉核对；不得因「无 token 命中」宣称无需求
（FIRMWARE_CLOSURE §4 已明示传感器/指纹/NFC 为未知）。

## 6. 验收判据（求交定版）

1. 供给 manifest 完整：vendor_a/odm_a 提取文件数与文件系统元数据
   （EROFS superblock inode 数等）对账一致，无静默跳过（权限/特殊文件逐项登记）。
2. onyx 子集每项有分类结论；`SUPPLIED` 项 path/size/sha256 齐全，
   `MISSING` 项有判读理由，`SUPPLIED-AMBIG` 有取舍登记或明确挂起。
3. 369 全表分类计数闭合：六类计数之和 = 369（模板按 token 计，
   实例另表）；与 FIRMWARE_CLOSURE §6 请求方计数可复算对账。
4. `.mdt` 分段集实例枚举完成（adsp/cdsp/modem/wcnss/wpss/slpi/spss1t
   各自分段数与总字节），供给 source 标注到具体独立镜像。
5. 蓝牙 orne 两件供给实证（或 MISSING 判读）；`hmt*20` 若在供给中出现
   标禁用，不入闭包。
6. 反向表产出且音频类别与 W 线清单一致（差异逐项解释）。
7. 全程无专有内容进入清单/文档/研究包：清单只有路径/大小/哈希；
   文本配置（mixer/PAL XML）只记关键词计数（沿用 W 线脚本纪律），不转录原文。

## 7. 红线

- 专有固件只做本地清单与自用提取，**不打包进 NixOS 镜像分发、不进公开仓库**；
  NixOS 侧设计为本机从官方包/原厂分区提取子集到 `/lib/firmware`（impure 注入，
  与 stage1 接线设计的 .ko 注入同纪律）。
- persist 类只清单不提取值；样本 persist.img 不解包。
- 不运行包内脚本；不 mount 写模式；提取不 preserve 所有权。
- 求交结论绑定样本版本 `OS3.0.303.0.WOLCNXM`；换基线（305/第三方 ROM）
  须重跑供给清单与求交，旧表降历史参考。
- 供给存在 ≠ 运行时加载成功：search path、SELinux 语境（Linux 侧无）、
  固件版本校验（如 GMU）仍待探针/L1 实测，求交 PASS 不升级证据等级。

## 8. 未关闭

1. vendor/odm 实际解包与 manifest 产出（W 线执行中，本文未执行）。
2. vendor_a/odm_a 文件系统类型 magic 实测（预期 EROFS，未证）。
3. 独立镜像（NON-HLOS/BTFM/MODEM-FW/dspso）内部结构与清单方法实测。
4. AW PID、面板双供、bd 区域三处分叉定版（运行时/只读采集）。
5. 传感器/指纹/NFC 供给路径（反向表+W 线清单后判读）。
6. Linux 侧 `/lib/firmware` 布局与 search path 适配（BASENAME 命中项的适配动作汇总后定版）。
