# ONYX-LINUX CI / 静态回归（主机侧，UNVERIFIED）

入口：`python3 scripts/run-static-checks.py`（非破坏、不碰设备/firmware/、
不联网；nix/QEMU 缺失记 SKIP 不记 PASS）。静态 PASS 不是构建/启动/KMI/
恢复验证。

## 2026-12-24 追加：补丁格式 / HOB 一致性 / 文档链接增强
新增 `scripts/check-patches-hob-docs.py`（27 项，实际运行 PASS 27/27），
已接入 `run-static-checks.py`（回归 53 pass / 0 fail / 2 skip）：
- 补丁：0001–0007 编号连续、Subject/文件头齐全、真实 hunk 行数与头
  声明一致、README 或 SEC_ARG0_PATCH_NOTES 逐个登记。0004/0005 为锚点
  草案（`@@ <锚点描述> @@`），须自带 DRAFT + DO NOT APPLY 标记才放行；
  合成负例证明 hunk 计数不符/畸形头/垃圾文本会被拒。
- HOB：SEC 生产端 `edk2/SecOnyxHandoff/OnyxHandoff.h` 与 DXE 消费端
  `edk2/OnyxDtPublishDxe/OnyxDtPublishDxe.h` 的 GUID、共享 define
  （VERSION/STATUS_*/FDT_MAX_SIZE）、8 字段结构序列逐项一致，计算
  48 B 且双侧有 size assert；作废草案 GUID 在代码/补丁/脚本中零出现。
- 文档链接：157 条相对链接 0 断裂（排除 backups/research/firmware，
  剥离代码块），另查 sandbox:// 链接与 #锚点，0 坏锚点。

## 2026-12-24 并行 AU 追加：新检查器接线 + 遍历超时修复

三项此前因并行冲突未接线的检查器已接入 `run-static-checks.py`
（`check_new_checkers()`，每项独立 record，超时记 FAIL 不崩全套）：

- `evidence-hashes:index-and-sums`：实跑 `check-evidence-hashes.py`
  全量（索引引用 + SHA256SUMS + 合成自测），汇总 PASS 44 / FAIL 0 /
  SKIP 1；SKIP-LARGE（10.78 GB 固件包未复算）另记一条
  `evidence-hashes:large-file-not-rehashed` SKIP，不折入 PASS。
- `battery-guard:synthetic`：合成状态机 47/47（阈值为策略占位，
  待 G-C2/G-C3 标定；非硬件证据）。
- `l0-closure:self-test` 13/13 + `l0-closure:real-offline-inputs`：
  输入（depends-edges + ko-manifest）在场时实跑真实离线闭包
  （63 模块 / 7,098,864 B / DRAFT_UNVERIFIED，watch 3 件单列）；
  输入缺失（研究包排除 firmware/）记 SKIP 不记 FAIL。

计数口径变化：新增 4 PASS + 1 SKIP，回归由 54/0/2 变为
**58 pass / 0 fail / 3 skip**（2026-12-24 11:40 Asia/Shanghai 实跑，
相对链接 309 条 0 断裂，整套约 11 s；probe-packaging 同期已由
25 增至 36 项，不影响 record 数）。

超时根源修复：`check-patches-hob-docs.py` 与主回归的文档链接检查
原用 `ROOT.rglob("*.md")`，先遍历 firmware/research/backups
（合计约 26 GB）再过滤，并行负载下超过 120 s 子进程超时并使
整套回归崩溃无汇总（线 AF/AU 两次实测）。改为 `os.walk` 顶层
剪枝（文件集不变）；该检查器单跑由 >120 s 降至约 0.7 s。
`run()` 超时改为返回 rc=None 由调用方记 FAIL，单项慢不再丢
全部结果。静态/合成 PASS 仍不是构建/启动/KMI/恢复/真机验证。

## 2026-12-24 并行 BT 追加：新脚本回归接线二批

八项此前未接线的自测已接入 `run-static-checks.py`
（`check_new_checkers_batch2()`，每项独立 record，超时记 FAIL
不崩全套；JSON 型要求 `self_test=PASS` 且 passed=total，文本型
要求 `N/N PASS` 汇总且无 FAIL 行，负例实测能真失败）：

- `touch-events:synthetic` 43/43（合成 MT 事件模型，slot 数/停滞
  超时为占位，待 G3；非触摸/真机证据）。
- `authorized-keys:self-test` 43/43（公钥源结构解析；不证明私钥
  存在或登录成功，真实注钥仍为用户动作）。
- `turnip-id:self-test` 10/10（合成表/匹配逻辑；真实 Mesa pin
  复跑需网络或 pin 源码，明确不进回归）。
- `thp-decoder:synthetic` 34/34（合成帧；帧格式/阈值为占位，
  待真帧标定）。
- `probe-evidence-pack:self-test` 13/13（合成打包/验证；哈希吻合
  只证归档字节未漂移，探针 NO-GO 不变）。
- `stage1:synthetic`（草案脚本 sh -n 与顺序/标记文本检查；
  UNVERIFIED，未上机）。
- `handoff-model:synthetic` 36/36（与回归内联 handoff 模型分开
  的决策逻辑模型；合成描述符，非固件/硬件证据）。
- `vendor-deps:self-test` 12/12（合成 ELF .ko；真实样本导出计数
  缺陷另行登记，真实 KMI 结论不使用该脚本）。

未接线说明：`scan-image-prohibited.py` 本批接线时仍在并行改写，
待其定版后下一批接入；parse-dtbo-*/inventory-*/extract-* 等
需固件样本输入的工具不进无输入回归。

计数口径变化：新增 8 PASS，回归由 58/0/3 变为
**66 pass / 0 fail / 3 skip**（2026-12-24 11:42 Asia/Shanghai
实跑，相对链接 315 条 0 断裂，整套约 13 s；l0-closure 自测
同期已由 13 增至 20 项、stage1 检查计数 21，不影响 record 数）。
静态/合成 PASS 仍不是构建/启动/KMI/恢复/真机验证。

## 2026-12-24 并行 BY 追加：禁止项扫描回归接线

BT 批待定版的 `scan-image-prohibited.py` 已接入
`run-static-checks.py`（`check_new_checkers_batch3()`，两条独立
record，超时记 FAIL 不崩全套）：

- `prohibited-scan:self-test` 11/11（合成标记/UKI/boot-img；
  自测输出为 `{"self_test": "N/N", "cases": [...]}` 形态，接线
  谓词要求 rc=0、N==N 且逐 case ok，部分通过记 FAIL，负例
  实测能真失败；扫描器 default-reject，永不调 fastboot/adb）。
- `prohibited-scan:sec-hob-artifacts`：sec-hob UNVERIFIED
  img+fd 在场时实扫，须 `PASS_STATIC_ONLY` 且 fail=0，WARN 数
  在 detail 单列不折入 PASS；产物缺失记 SKIP 不记 FAIL。
  压缩 FD 内标记缺席不证明模块缺席（模块判定须扫未压缩
  .efi/FV，BN 线 stock DtPlatformDxe.efi 负对照不进回归，
  构建树不在研究包内）。

计数口径变化：新增 2 PASS，回归由 66/0/3 变为
**68 pass / 0 fail / 3 skip**（2026-12-24 11:44 Asia/Shanghai
实跑，相对链接 321 条 0 断裂，整套约 16 s；probe-packaging
同期已增至 51 项，不影响 record 数）。接线首跑证据哈希检查
抓到本脚本登记哈希漂移（FAIL 1），更新 EVIDENCE_INDEX 登记
后复跑恢复全过。静态/合成 PASS 仍不是构建/启动/KMI/恢复/
真机验证，探针 NO-GO 不变。

## 2026-12-24 并行 CB 追加：mdt/thp 新脚本回归接线四批

BX `check-mdt-segments.py` 与 BW `thp-frame-replay.py` 已接入
`run-static-checks.py`（`check_new_checkers_batch4()`，三条独立
record，超时记 FAIL 不崩全套）：

- `mdt-segments:self-test` 22/22（合成 ELF 分段夹具；自测
  JSON 为 `{passed,total,verdict}` 形态，接线谓词要求 rc=0、
  passed==total>0、verdict=PASS 且无 `[FAIL]` 行，部分通过
  记 FAIL，负例实测能真失败。只证分段齐全/尺寸一致逻辑，
  不证 PAS 认证/加载/真机）。
- `mdt-segments:real-supply` 记 SKIP：真实供给对账需 W 线
  `firmware/vendor-odm-manifest.tsv` 与定版的
  `--manifest-root` 映射，无 root 时检查器按 BV 契约
  INCOMPLETE fail-closed，回归不自动运行、更不宣称分段
  闭包满足；清单与映射定版后下一批接入实跑。
- `thp-frame-replay:self-test` 24/24（合成 `.othp` 容器；
  自测 JSON 为 `{"self_test": "N/N"}` 形态，谓词要求
  rc=0、N==N>0 且无 FAIL 行，负例实测能真失败。真实帧
  格式 64 B 头+列主序仍为第三方线索，不证真帧兼容/触摸
  可用，L0 触摸 OUT 与 G3 门禁不变）。

计数口径变化：新增 2 PASS + 1 SKIP，回归由 68/0/3 变为
**70 pass / 0 fail / 4 skip**（2026-12-24 11:47 Asia/Shanghai
实跑，相对链接 336 条 0 断裂，整套首跑并行负载下约 36 s、
复跑约 12 s）。
接线首跑证据哈希检查抓到本脚本登记哈希漂移（FAIL 1），
更新 EVIDENCE_INDEX 登记后复跑恢复全过。静态/合成 PASS
仍不是构建/启动/KMI/恢复/真机验证，探针 NO-GO 不变。

## 2026-12-24 并行 DF 追加：hashtree 检查器回归接线五批

CQ `check-hashtree-super.py` 已接入 `run-static-checks.py`
（`check_new_checkers_batch5()`，两条独立 record，超时记 FAIL
不崩全套；按 CJ §4 口径只接 `--self-test`）：

- `hashtree-super:self-test` 24/24（合成 sparse super/LP/vbmeta
  夹具：CJ 表 8 分区算术、层边界、篡改数据/存储树/错盐/截断/
  坏 footer/内嵌副本不一致等负例归因分离、完整 8 分区合成
  端到端子集 PASS、回归向量篡改中止、无回归 INCOMPLETE。
  自测 JSON 为 `{"self_test": "N/N", "cases": [...]}` 形态，
  谓词要求 rc=0、N==N>0、逐 case ok 且
  verdict=PASS_STATIC_ONLY，部分通过记 FAIL。只证 hashtree
  算术/重建逻辑，不证真实六分区、FEC（按设计只登记哈希）、
  签名/ARB/U1，不关闭 G-D5）。
- `hashtree-super:real-six-partitions` 记 SKIP：真实六分区
  （mi_ext/odm/vendor/product/system/system_ext）复算需按
  CJ §2 选择性解出 super sparse 并与 W 线 vendor/odm 提取物
  对齐，执行线未跑；回归不自动运行多 GB 流式复算、更不
  宣称 hashtree 8/8，当前仍 2/8 已验（vendor_dlkm/
  system_dlkm）、G-D5 未关闭。执行线调用形态：
  `check-hashtree-super.py --super-sparse <super.img>
  --vbmeta <vbmeta.img> --vbmeta-system <vbmeta_system.img>
  --regression-dir firmware/partitions
  --lp-metadata-json firmware/lp-metadata.json
  --json-out <checkpoint.json>`，六分区+回归全过才记
  PASS_STATIC_ONLY 并关闭 G-D5 hashtree 项（样本内部自洽
  上限，FEC/签名仍分别登记）。

计数口径变化：新增 1 PASS + 1 SKIP，回归预期由 70/0/4 变为
**71 pass / 0 fail / 5 skip**（接线首跑 70 pass / 1 fail /
5 skip，唯一 FAIL 为证据哈希检查抓到本脚本登记哈希漂移，
更新 EVIDENCE_INDEX 登记后复跑确认；相对链接数随并行文档
增长以复跑实测为准）。静态/合成 PASS 仍不是构建/启动/KMI/
恢复/真机验证，探针 NO-GO 不变。

## 2026-12-24 并行 DN 追加：证据哈希漂移同步

DA 批实跑 `check-evidence-hashes.py` 为 47 PASS / 1 FAIL /
1 SKIP，唯一 FAIL 为本文件 DF 追加后登记哈希漂移
（登记 `b6324c63…` vs 实算 `4da8fec7…`）；DF 线已按既有
登记同步惯例更新 EVIDENCE_INDEX 登记（旧前缀行内保留），
该项复跑已 PASS。DN 开工复跑（2026-12-24 11:55
Asia/Shanghai）仍为 47 PASS / 1 FAIL / 1 SKIP，FAIL 已
转移为 `scripts/run-static-checks.py`：登记 `296e3f3e…`
（DA 同步时点）vs 实算 `e16fb646…`，成因为 DF
hashtree 五批 + DK media-scan 接线在 DA 同步后继续
改写该脚本，属并行接线正常漂移、非内容篡改证据。

DN 同步动作（append-only + 登记同步，不改写历史正文）：
本节追加后重算本文件哈希，与 `run-static-checks.py`
实算哈希一并更新 EVIDENCE_INDEX 两处登记（旧前缀
`4da8fec7…` / `296e3f3e…` 行内保留标注时点），并在
EVIDENCE_INDEX 末尾追加 DN 节登记本次漂移链。同步后
复跑结果以 DN 汇报实测为准；SKIP 仍为 10.78 GB 专有
固件包 SKIP-LARGE 未复算，不折入 PASS。

漂移纪律重申：并行接线线（DJ calibration-fit 等）后续
再改 `run-static-checks.py` 或本文件，登记哈希必然再
漂移，须由该线收尾时同批同步登记并复跑
`check-evidence-hashes.py`，不得以「已同步过」为由
跳过；检查器逐条绑定 EVIDENCE_INDEX 全文哈希引用，
仅在末尾追加新登记不能消除旧登记 FAIL，旧登记必须
按惯例更新并保留旧前缀。哈希吻合只证登记与当前
字节一致，不是构建/启动/KMI/恢复/真机验证，探针
NO-GO、UNVERIFIED 禁止刷写不变。

## 2026-12-24 并行 DJ 追加：calibration-fit 回归接线

CC `calibration-fit.py` 已接入 `run-static-checks.py`
（`check_calibration_fit()`，两条独立 record，超时记 FAIL
不崩全套）：

- `calibration-fit:self-test` 11/11（合成帧/目标：M1 参数
  恢复、边缘内偏选 M3a 且 `NOT_LANDABLE_YET`、轴向翻转/
  离群/剪切/超域拒绝、矩阵 2% 纪律、帧级端到端与
  synthetic/session/哈希/黑名单门禁。自测 JSON 为
  `{"self_test": "PASS", "passed": N, "total": N,
  "evidence_grade": "synthetic_only", "cases": [...]}`
  形态，谓词要求 rc=0、passed==total>0、逐 case ok 且
  等级仍为 `synthetic_only`，部分通过/等级升级记 FAIL，
  负例（10/11、等级改写、rc=1、无汇总）实测均真 FAIL。
  只证拟合/门禁逻辑，不证真实 THP 帧格式、面板/触摸
  身份、真机标定精度或 G3，L0 触摸 OUT 与探针 NO-GO
  不变）。自举拟合较重：单跑约 14 s CPU、并行负载下
  墙钟约 69 s，故该项超时放宽至 300 s（其余项仍
  120 s），超时仍记 FAIL 不记 SKIP。
- `calibration-fit:real-frames` 记 SKIP：真实拟合需绑定
  面板/身份的录制 `.othp` 帧 + 目标标注（synthetic/
  截断录制被工具自身拒绝），此类录制尚不存在；回归
  不自动运行拟合、不宣称任何标定参数已产出/落地。

计数口径变化：新增 1 PASS + 1 SKIP。接线首跑
**72 pass / 1 fail / 6 skip**（2026-12-24 11:58
Asia/Shanghai，相对链接 620 条 0 断裂，整套约 81 s），
唯一 FAIL 为证据哈希检查抓到本脚本登记哈希漂移；
按 DN 节纪律同批更新 EVIDENCE_INDEX 登记（旧前缀
行内保留）后复跑确认，预期 **73 pass / 0 fail /
6 skip**，以复跑实测为准。静态/合成 PASS 仍不是
构建/启动/KMI/恢复/真机验证，探针 NO-GO 不变。

## 2026-12-24 并行 DR 追加：OTA payload 解析器回归接线 + 参考名单

DI `parse-ota-payload.py` 已接入 `run-static-checks.py`
（`check_ota_payload()`，三条独立 record，超时记 FAIL
不崩全套；按 DC §7 口径只接 `--self-test`，真实样本
解析不进回归）：

- `ota-payload:self-test` 22/22（合成 payload/zip 夹具：
  全量 W1/W2/W3 分类与 COW 求和、minor>0/坏 magic/
  major≠2/截断/超限/分区重复拒绝、动态组多出成员/
  增量型 op/未知 op/负对照命中停审、未知字段计数、
  reference diff、zip B 档 properties/care_map 对照、
  head A 档标注、TSV/MD/JSON 输出。自测为文本形态
  `PASS <name>` 行 + `self-test: N/N PASS` 汇总，谓词
  要求 rc=0、N==N>0、PASS 行数恰为 N 且零 FAIL 行，
  部分通过/行数不符记 FAIL。只证 manifest 解码/样本
  资格/分类/差异逻辑，不证 onyx OTA 写入集、固件分区
  OTA 行为、签名（按设计恒不验签）或运行时隔离；
  L-006/PL-04 未关闭）。
- `ota-payload:reference-lists`：DC §4 三张对照参考名单
  已备齐于 `docs/recovery/ota-reference/`（派生口径/
  哈希/读法见该目录 README）：Fastboot `images/` 文件
  stem 98 项（109 成员中 images 下 98 文件 + 目录项，
  stem 非分区名、含 GPT/rawprogram/patch 工件，差异
  逐项归类）、vbmeta 链覆盖 15 分区（不含 vbmeta/
  vbmeta_system 容器本身）、super 逻辑分区去槽 8 名。
  名单随研究包分发，缺失/漂移记 FAIL 不记 SKIP；
  检查条数、排序唯一裸名、super⊆vbmeta、super 与
  Fastboot stem 不交、vbmeta∩stem 恰 7 名、负对照
  七名不入 vbmeta/super 且 linux 三名全名单零命中。
  名单源自同版本官方样本，U1 逐字节等同未证。
- `ota-payload:real-sample` 记 SKIP：真实解析需官方
  国行 Recovery 全量包样本（A 档区段或 B 档全包，
  DC §1），尚未下载；样本不进研究包/回归，执行调用
  形态（含三份 `--reference`）登记于 ota-reference
  README。onyx 写入集与固件分区归属仍未知。

计数口径变化：新增 2 PASS + 1 SKIP。接线首跑
**74 pass / 1 fail / 7 skip**（2026-12-24 11:59
Asia/Shanghai，相对链接 640 条 0 断裂），唯一 FAIL
为证据哈希检查（当时 45 PASS / 3 FAIL / 1 SKIP，
研究包重打包与并行接线登记漂移）；同期并行线同步
后证据哈希复跑 48 PASS / 0 FAIL / 1 SKIP。本节追加
后按 DN 纪律同批更新 EVIDENCE_INDEX 登记并复跑，
预期 **75 pass / 0 fail / 7 skip**，以复跑实测为准。
静态/合成 PASS 仍不是构建/启动/KMI/恢复/真机验证，
探针 NO-GO、UNVERIFIED 禁止刷写不变。

## 2026-12-24 并行 ED 追加：materializer 回归接线

DW `materialize-staging-login.py` 已接入
`run-static-checks.py`（`check_materializer()`，两条独立
record，超时记 FAIL 不崩全套），按 DL §3.3 只跑
`--self-test` 与 `--check-only`，真实 staging 组装
（需目标树）不进无输入回归：

- `materializer:self-test` 26/26（合成模板：umask 无关
  模式精确、幂等、红线/meta 不入 staging、清单/源/
  目标冲突 fail-closed、中途回滚只删新建。输出为
  `PASS <name>` 行 + `self-test: N/N PASS` 摘要，谓词
  要求 rc=0、摘要 N==N>0、恰 N 条 PASS 行、零 FAIL
  行；负例（1/2+FAIL 行、摘要造假、rc≠0、无摘要）
  实测均真 FAIL。只证物化逻辑，不证 dropbear 登录
  可用、真实钥注入（用户动作）或探针就绪）。
- `materializer:check-only`：对仓内 T1 模板
  `nixos/stage1/staging-login/` 零写入复验，JSON
  `verdict=CHECK_PASS`；谓词要求 rc=0、恰六条契约
  条目（`etc`/`etc/onyx` 0755、三文件 0644、`root`
  0700）且 action 全 `checked`、文件哈希与
  MANIFEST 哈希齐备，模板/MANIFEST 漂移或红线条目
  （authorized_keys/shadow）记 FAIL 不静默。负例
  （verdict 降级、模式 0775、多出 authorized_keys
  条目）实测均真 FAIL。只证模板自洽，不证登录段
  已组装进 staging/initrd。

计数口径变化：新增 2 PASS。接线首跑 **76 pass /
1 fail / 7 skip**（2026-12-24 12:01 Asia/Shanghai，
相对链接 647 条 0 断裂，整套约 116 s），唯一 FAIL
为证据哈希登记漂移（本线改写回归脚本所致）；按 DN
纪律同批更新 EVIDENCE_INDEX 登记（旧前缀行内保留）
后复跑确认，预期 **77 pass / 0 fail / 7 skip**，
以复跑实测为准（并行接线继续增减 record 时以最终
实跑为准）。静态/合成 PASS 仍不是构建/启动/KMI/
恢复/真机验证，空钥 fail-closed、探针 NO-GO、
UNVERIFIED 禁止刷写不变。

## 2026-12-24 并行 EB 追加：全套回归复跑（71 口径确认与取代）

EB 主机侧全套复跑 `scripts/run-static-checks.py`
（2026-12-24 11:59 Asia/Shanghai 启动，脚本 SHA256
前缀 `3e7b9a30…`，整套约 112 s，rc=0）：

- 结果 **75 pass / 0 fail / 7 skip**（total 82），相对
  链接 647 条 0 断裂；其中
  `evidence-hashes:index-and-sums` PASS（48 PASS /
  0 FAIL / 1 SKIP，SKIP-LARGE 专有固件包未复算、
  不折入 PASS）。
- 7 项 SKIP 明细：`env:nix`、`env:qemu-system-aarch64`、
  `evidence-hashes:large-file-not-rehashed`、
  `mdt-segments:real-supply`、
  `hashtree-super:real-six-partitions`、
  `calibration-fit:real-frames`、`ota-payload:real-sample`；
  均为环境缺失或真实样本/供给未备，不记 PASS。
- 71 口径核对：DF 节预期 71/0/5（CB 70/0/4 +
  hashtree 自测 PASS + 真实六分区 SKIP）本身成立，
  但其后 DK media-scan（+1 PASS）、DJ calibration-fit
  （+1 PASS +1 SKIP）、DR ota-payload（+2 PASS +1 SKIP）
  已合法推进口径，EB 实跑 75/0/7 与 DR 节预期逐项
  吻合。故现行引用口径为 75/0/7（EB 时点），71/0/5
  仅作 DF 时点历史口径，不得再作现行总数引用；
  EB 后并行接线（ED materializer 等）继续增减
  record，以其收尾复跑实测为准。
- 本节 append-only 追加后按 DN 纪律同批更新
  EVIDENCE_INDEX 本文件登记哈希（旧前缀行内保留）。

静态/合成 PASS 仍不是构建/启动/KMI/恢复/真机验证；
hashtree 仍 2/8、供给 manifest 与真实 OTA 样本未备、
候选 symvers/protected 交集与 ★备份/异地未关闭，
探针 NO-GO、UNVERIFIED 禁止刷写不变。

## 2026-12-24 并行 DV 追加：回归漂移收尾同步（DK media-scan 补记）

DV 主机侧收尾核对（2026-12-24 12:03 Asia/Shanghai
时点，append-only，不改写历史正文）：DK media-scan
接线此前只有 EB 节计数对账提及、无专节，本节补记；
其余接线（DJ/DR/ED/EB）专节已齐，reserved-dtbo /
thermal-dtbo / battery-guard threshold-registry 等
同期新接线由各自线收尾登记，本节不代记其结论。

- `media-scan:self-test` 38/38：DD
  `scripts/scan-probe-media.py`（SHA256 前缀
  `3165de85…`）已接入 `run-static-checks.py`
  （`check_media_scan()`，一条 record，超时记 FAIL
  不崩全套）。只接合成介质 `self-test`，真实探针日
  manifest 属 host-log 证据不进回归。谓词要求
  rc=0、摘要 `self-test: N/N PASS` 且 N>0、恰 N 条
  `PASS ` 行、零 `FAIL ` 行；负例（部分通过、摘要
  造假、rc≠0、无摘要）实测均真 FAIL。名称/路径
  规则边界：不做内容嗅探（改名载荷查不出）、压缩包
  拒绝未打开、不替代 M-X6/M-P1/M-P2/M-P5 操作者
  门禁、不产生探针授权，P-05M 与探针 NO-GO 不变。
- 漂移链收尾：DV 开工实跑证据哈希 46 PASS / 2 FAIL /
  1 SKIP，两 FAIL 为 DJ calibration-fit 接线后
  `run-static-checks.py` 登记漂移与 DO 研究包重打包
  V4 后 tar 登记漂移；同期 DJ/DY/DR/ED/EB 线已按
  DN 纪律逐项同步（旧前缀行内保留）。DV 复核时点
  证据哈希 50 PASS / 1 FAIL / 1 SKIP，唯一 FAIL 为
  同期 reserved/thermal/battery 接线续改
  `run-static-checks.py`（登记 `9807139a…` vs 实算
  `309ab39b…`），属并行接线正常漂移。本节追加后
  按 DN 纪律同批更新 EVIDENCE_INDEX 两处登记
  （本文件新哈希 + 脚本实算哈希，旧前缀行内保留）
  并复跑确认；SKIP-LARGE 专有固件包未复算、
  不折入 PASS。
- 计数口径：EB 时点 75 pass / 0 fail / 7 skip 为
  已实跑确认口径；其后 ED materializer（+2 PASS）
  与同期新接线继续增减 record，DV 收尾复跑实测
  以 DV 汇报为准，引用总数须带时点。静态/合成
  PASS 仍不是构建/启动/KMI/恢复/真机验证，探针
  NO-GO、UNVERIFIED 禁止刷写不变。

## 2026-12-24 并行 EG 追加：reserved dtbo 判据回归接线

CY `parse-dtbo-reserved.py` 已扩展机检判据并接入
`run-static-checks.py`（`check_reserved_dtbo()`，两条
独立 record，超时记 FAIL 不崩全套；判据登记见
[RESERVED_DTBO_2026-12-24.md](../hardware/RESERVED_DTBO_2026-12-24.md)
§6）：

- `reserved-dtbo:self-test` 9/9（合成 142-fragment dtbo
  夹具：12 项核心判据全过——142/142 target 解析、
  `reserved_memory` 恰 {@34,@111}、`qseecom_ta_mem`
  恰 {@31} 且 size 200 MiB、oem_vm 56 MiB、shm 4 MiB
  `no-map`/`gunyah-label <3>`、splash 43 MiB 无
  `no-map`/`reusable`/`compatible`、rdump 挂 `soc`
  非保留区、无 ramoops、reserve map 空、
  gh-secure-vm `memory-region` 引用、oem→shm→splash
  地址链无重叠；变异负例 qseecom 20 MiB、shm 移位、
  多余 reserved fragment、splash 加 `no-map`、注入
  ramoops 均真 FAIL，合成样本同一性判据真拒绝，
  坏 magic 拒绝。自测为文本形态 `PASS <name>` 行 +
  `self-test: N/N PASS` 汇总，谓词要求 rc=0、N==N>0、
  PASS 行数恰为 N 且零 FAIL 行，部分通过/行数不符
  记 FAIL，谓词负例 5/5 实测真 FAIL。默认扫描模式
  输出与扩展前脚本在合成夹具上逐字节一致。只证
  fragment 目标解析/保留区抽取/判据逻辑，不证真实
  样本仍吻合、运行时 FDT/overlay 合并保留属性、
  qseecom 落位或真机行为，探针 NO-GO 不变）。
- `reserved-dtbo:real-sample-criteria` 记 SKIP：真实
  判据执行需专有 `dtbo.img`（同一性绑定
  18,874,368 B、SHA256 `d46764e4…`，14 项判据含
  样本同一性 2 项），不进研究包/回归；执行调用
  `python3 scripts/parse-dtbo-reserved.py
  --check-criteria <dtbo.img>`，rc=0 且
  `PASS_CRITERIA_STATIC_ONLY` 才记全过。stage-1
  运行时判据（RESERVED_DTBO §4 末项）仍为探针日
  实测，不由本机检替代。

计数口径变化：新增 1 PASS + 1 SKIP。接线首跑
**77 pass / 1 fail / 8 skip**（2026-12-24 12:02
Asia/Shanghai 前后，相对链接 686 条 0 断裂），唯一
FAIL 为证据哈希登记漂移（并行接线续改所致）；本节
追加后按 DN 纪律同批更新 EVIDENCE_INDEX 登记（旧
前缀行内保留）并复跑，预期证据哈希转 PASS、全套
FAIL 归零，总数以复跑实测为准（并行 thermal 等
接线继续增减 record 时以最终实跑为准）。静态/合成
PASS 仍不是构建/启动/KMI/恢复/真机验证，探针
NO-GO、UNVERIFIED 禁止刷写不变。

## 2026-12-24 并行 EH 追加：thermal dtbo 接回归 + battery-guard 阈值登记

CV `parse-dtbo-thermal.py` 此前无自测、未接回归；EH 给它
新增 `--self-test`（合成 FDT/dtbo/vendor_boot 夹具，真实
解析口径不变：`analyze()` 抽出供自测与 CLI 共用，专有
样本不进研究包/回归）并接入 `run-static-checks.py`
（`check_thermal_dtbo()`，三条独立 record，超时记 FAIL
不崩全套）：

- `thermal-dtbo:self-test` 11/11（dtbo 头/overlay 哈希、
  `batt_therm` 通道 1860 与 `charger_therm` 1865 分离、
  125000 占位 trip + 无 cooling-maps、fragment target 与
  VADC fixup 还原基底路径、本地 phandle 的 sensor/trip/
  cooling 解析、provider cells、skin/ntc 负搜索为零、
  基底区枚举、无基底时路径不臆造、坏 magic 拒绝、
  fmt/cells/text 单元。输出为 `PASS <name>` 行 +
  `self-test: N/N PASS` 摘要，谓词要求 rc=0、摘要
  N==N>0、恰 N 条 PASS 行、零 FAIL 行；谓词负例
  （部分通过、摘要造假、rc≠0、无摘要）实测均真 FAIL，
  变异副本（batt 通道改 1861）10/11 rc=1。只证解析
  逻辑，不证任一区在 onyx Linux 下可读、`batt_therm`
  标定或 cooling 有效；12 区 125 °C 占位 trip 纯
  Linux 无自动保护口径不变）。
- `thermal-dtbo:real-sample` 记 SKIP：真实解析需专有
  `dtbo.img`/`vendor_boot.img`，`firmware/` 不进研究包、
  回归不依赖它；CV 离线结果（新增 23 区、合并 87 区）
  为登记口径，U1 逐字节等同未证，复跑为手动主机侧步。
- `battery-guard:threshold-registry`：新增
  `docs/hardware/BATTERY_GUARD_THRESHOLDS_2026-12-24.md`
  把阈值收成一张表（原厂锚点 3350 mV、JEITA 48/55 °C；
  策略占位 45/50 °C、3450/3600 mV、capacity 15% 仅
  辅助；125 °C `charger_therm` 禁止混用为电池阈值；
  `charge_full` 6479 mAh 禁止标定；温度输入
  `batt_therm` 1860 为主）。回归校验登记表与合成模型
  常量/默认值逐项一致，只改一处记 FAIL。登记一致
  只证口径不漂移，不证标定：G-C2/G-C3 未关闭，
  battery-guard 合成仍 47/47、阈值仍占位。

计数口径变化：新增 2 PASS + 1 SKIP。接线首跑
**79 pass / 1 fail / 9 skip**（2026-12-24 12:02
Asia/Shanghai 前后，相对链接 701 条 0 断裂；同期
EG reserved-dtbo 亦接线，计数含其 1 PASS + 1 SKIP），
唯一 FAIL 为证据哈希登记漂移（研究包重打包与并行
登记续改）；本节追加后按 DN 纪律同批更新
EVIDENCE_INDEX 两处登记（旧前缀行内保留）并复跑，
预期 FAIL 归零或仅剩他线漂移，以复跑实测为准。
静态/合成 PASS 仍不是构建/启动/KMI/恢复/真机验证，
探针 NO-GO、UNVERIFIED 禁止刷写不变。

## 2026-12-24 并行 EU 追加：全套回归复跑（77 口径确认与取代）

EU 主机侧全套复跑 `scripts/run-static-checks.py`
（2026-12-24 12:04:12 Asia/Shanghai 启动，脚本
SHA256 前缀 `309ab39b…`，整套约 112 s，rc=1）：
**79 pass / 1 fail / 9 skip**（total 89），相对链接
843 条 0 断裂。唯一 FAIL 为
`evidence-hashes:index-and-sums`（当时 51 PASS /
2 FAIL / 1 SKIP，SKIP-LARGE 专有固件包未复算、
不折入 PASS），系并行 EH 追加本文件、EL 研究包
重打包 V5 后登记未及同步的正常漂移，非接线逻辑
失败；其后 EH/ES/EV 已按 DN 纪律逐项同步（含
FB 追加 `DRIVER_MATRIX.md` §8 后 EV 同步登记），
EU 复核证据哈希单跑 **55 PASS / 0 FAIL / 1 SKIP**
（2026-12-24 12:06 Asia/Shanghai 前后）。

77 口径核对：ED 节预期 77/0/7（EB 实跑 75/0/7 +
materializer 2 PASS）本身成立，但其后 EG
reserved-dtbo（+1 PASS +1 SKIP）与 EH thermal-dtbo
+ battery-guard threshold-registry（+2 PASS +1 SKIP）
已合法推进口径。故 77/0/7 仅作 ED 时点预期口径，
不得再作现行总数引用；证据哈希转 PASS 后现行
预期为 **80 pass / 0 fail / 9 skip**（total 89），
以本节与 EVIDENCE_INDEX EU 节追加、登记同步后
的复跑实测为准（并行接线/文档续改仍可再次漂移，
引用总数须带时点，R-072 不关闭）。

9 项 SKIP 明细：`env:nix`、
`env:qemu-system-aarch64`、
`evidence-hashes:large-file-not-rehashed`、
`mdt-segments:real-supply`、
`hashtree-super:real-six-partitions`、
`calibration-fit:real-frames`、
`ota-payload:real-sample`、`thermal-dtbo:real-sample`、
`reserved-dtbo:real-sample-criteria`；均为环境缺失
或真实样本/供给未备，不记 PASS。

静态/合成 PASS 仍不是构建/启动/KMI/恢复/真机
验证；hashtree 仍 2/8、供给 manifest 与真实 OTA
样本未备、候选 symvers/protected 交集与
★备份/异地未关闭，探针 NO-GO、UNVERIFIED
禁止刷写不变。

## 2026-12-24 并行 DT 追加：全套静态回归复跑（80 口径复核）

DT 主机侧全套复跑 `scripts/run-static-checks.py`
（脚本 SHA256 前缀 `309ab39b…`，与 EG/EH/EU 时点
同一脚本字节，主机侧、不碰设备）：

- 首跑 2026-12-24 12:03:52 Asia/Shanghai 启动，
  整套约 105 s，rc=1：**79 pass / 1 fail / 9 skip**
  （total 89），相对链接 815 条 0 断裂。唯一 FAIL
  为 `evidence-hashes:index-and-sums`（当时
  50 PASS / 3 FAIL / 1 SKIP，SKIP-LARGE 专有固件包
  未复算、不折入 PASS），系并行 EH/EU 追加本文件、
  研究包重打包后登记未及同步的正常漂移，非接线
  逻辑失败；其后同期线已按 DN 纪律逐项同步，DT
  复核证据哈希单跑 **55 PASS / 0 FAIL / 1 SKIP**。
- 二跑 2026-12-24 12:05:51 Asia/Shanghai 启动，
  整套约 110 s，rc=1：同为 **79 pass / 1 fail /
  9 skip**（total 89），相对链接 882 条 0 断裂；
  唯一 FAIL 仍为证据哈希（54 PASS / 1 FAIL /
  1 SKIP），FAIL 项为研究包 tar 登记
  `e29ec4df…` vs 实算 `3658d883…`（同期重打包
  续改）；二跑后复核证据哈希单跑再次
  **55 PASS / 0 FAIL / 1 SKIP**。两跑除证据哈希
  登记漂移外其余 79 项 PASS、9 项 SKIP 逐项一致。
- 80 口径核对：EU 节预期证据哈希转 PASS 后
  **80 pass / 0 fail / 9 skip**（total 89）与 DT
  两跑的 record 构成逐项吻合（79 PASS + 证据哈希
  1 项转 PASS），但 DT 两跑时点证据哈希均因并行
  续改未在全套内转 PASS，故 80/0/9 仍为预期口径、
  不得引作 DT 实跑结果；本节与 EVIDENCE_INDEX DT
  节追加、登记同步后的复跑实测为准（并行接线/
  文档/重打包续改仍可再次漂移，引用总数须带时点，
  R-072 不关闭）。
- 9 项 SKIP 明细：`env:nix`、
  `env:qemu-system-aarch64`、
  `evidence-hashes:large-file-not-rehashed`、
  `mdt-segments:real-supply`、
  `hashtree-super:real-six-partitions`、
  `calibration-fit:real-frames`、`ota-payload:real-sample`、
  `thermal-dtbo:real-sample`、
  `reserved-dtbo:real-sample-criteria`；均为环境缺失
  或真实样本/供给未备，不记 PASS。

静态/合成 PASS 仍不是构建/启动/KMI/恢复/真机
验证；hashtree 仍 2/8、供给 manifest 与真实 OTA
样本未备、候选 symvers/protected 交集与
★备份/异地未关闭，探针 NO-GO、UNVERIFIED
禁止刷写不变。

- DT 补记（登记同步后三跑）：本节与 EVIDENCE_INDEX
  DT 节追加、CI 登记同步后，2026-12-24 12:08:37
  Asia/Shanghai 启动全套复跑，整套约 133 s，
  rc=0：**80 pass / 0 fail / 9 skip**（total 89），
  相对链接 963 条 0 断裂，`evidence-hashes` 在该跑
  内 PASS（55 PASS / 0 FAIL / 1 SKIP）。故 EU 预期
  80/0/9 已由 DT 三跑实跑达成（时点口径）；其后
  并行文档追加/重打包续改仍可使登记再次漂移
  （R-072 不关闭），引用须带时点。静态/合成 PASS
  边界与探针 NO-GO 不变。

## 2026-12-24 并行 FH 追加：全套回归复跑（80 口径独立确认）

FH 主机侧全套复跑 `scripts/run-static-checks.py`
（2026-12-24 12:08:30 Asia/Shanghai 启动，脚本
SHA256 `309ab39b0969355e693a156217e180f167c515c636aba3b634cbd33e1e0265be`，
整套约 127 s，rc=0，未碰设备）：
**80 pass / 0 fail / 9 skip**（total 89），相对链接
962 条 0 断裂；`evidence-hashes:index-and-sums`
在该跑内 PASS（55 PASS / 0 FAIL / 1 SKIP，
SKIP-LARGE 专有固件包未复算、不折入 PASS）。

80 口径核对：EU 预期 80/0/9（EB 实跑 75/0/7 +
materializer 2 PASS + EG reserved-dtbo 1 PASS +
EH thermal-dtbo/threshold-registry 2 PASS，SKIP
7→9）已由 FH 本跑在全套内实跑达成，并与同期
DT 三跑（12:08:37 启动、80/0/9、链接 963 条）
互相印证；链接条数差为并行文档追加时点差。
FH 开工时证据哈希曾为 54 PASS / 1 FAIL / 1 SKIP
（FG 重打包 V6 后研究包登记漂移），同期 FF 同步
后转 55/0/1，FH 未竞写该登记行。

9 项 SKIP 明细：`env:nix`、
`env:qemu-system-aarch64`、
`evidence-hashes:large-file-not-rehashed`、
`mdt-segments:real-supply`、
`hashtree-super:real-six-partitions`、
`calibration-fit:real-frames`、`ota-payload:real-sample`、
`thermal-dtbo:real-sample`、
`reserved-dtbo:real-sample-criteria`；均为环境缺失
或真实样本/供给未备，不记 PASS。本节与
EVIDENCE_INDEX FH 节追加、CI 登记同步后，证据
哈希复跑结果以 FH 汇报实测为准；并行接线/文档/
重打包续改仍可再次漂移，引用总数须带时点，
R-072 不关闭。

静态/合成 PASS 仍不是构建/启动/KMI/恢复/真机
验证；hashtree 仍 2/8、供给 manifest 与真实 OTA
样本未备、候选 symvers/protected 交集与
★备份/异地未关闭，探针 NO-GO、UNVERIFIED
禁止刷写不变。

## 2026-12-24 并行 FU 追加：全套回归复跑 V5（80 口径再确认）

FU 主机侧全套复跑 `scripts/run-static-checks.py`
（2026-12-24 12:09:41 Asia/Shanghai 启动，
12:11:30 结束，整套约 109 s，rc=0，未碰设备；
脚本 SHA256
`309ab39b0969355e693a156217e180f167c515c636aba3b634cbd33e1e0265be`，
与 EG/EH/EU/DT/FH 时点同一脚本字节）：
**80 pass / 0 fail / 9 skip**（total 89），相对链接
970 条 0 断裂；`evidence-hashes:index-and-sums`
在该跑内 PASS（55 PASS / 0 FAIL / 1 SKIP，
SKIP-LARGE 专有固件包未复算、不折入 PASS）。

V5 口径核对：80/0/9 已由 DT 三跑、FH 独立跑与
FU 本跑在全套内多次实跑达成（链接 963 / 962 /
970 条差为并行文档追加时点差）；引用总数须带
时点。本节与 EVIDENCE_INDEX FU 节追加后按 DN
纪律同批同步 CI 登记哈希（旧前缀行内保留）并
复跑证据哈希，结果以 FU 汇报实测为准；并行
接线/文档/重打包续改仍可再次漂移，R-072 不关闭。

9 项 SKIP 明细：`env:nix`、
`env:qemu-system-aarch64`、
`evidence-hashes:large-file-not-rehashed`、
`mdt-segments:real-supply`、
`hashtree-super:real-six-partitions`、
`calibration-fit:real-frames`、`ota-payload:real-sample`、
`thermal-dtbo:real-sample`、
`reserved-dtbo:real-sample-criteria`；均为环境缺失
或真实样本/供给未备，不记 PASS。FU 实查
`artifacts/kmi-candidate-2026-12-24/` 仍为空、
`firmware/vendor-odm-manifest.tsv` 仍不存在，
不预称 KMI/供给闭包。

静态/合成 PASS 仍不是构建/启动/KMI/恢复/真机
验证；hashtree 仍 2/8、供给 manifest 与真实 OTA
样本未备、候选 symvers/protected 交集与
★备份/异地未关闭，探针 NO-GO、UNVERIFIED
禁止刷写不变。

- EU 补记（登记同步后复跑）：EU 节与 EVIDENCE_INDEX
  EU 节追加后二跑（2026-12-24 12:07:16
  Asia/Shanghai 启动，rc=1）为 79 pass / 1 fail /
  9 skip，唯一 FAIL 仍为并行续改的证据哈希登记
  漂移（54 PASS / 1 FAIL / 1 SKIP，链接 925 条
  0 断裂）；同期 DT/FF/FL/FH 同步后三跑
  （2026-12-24 12:09:36 Asia/Shanghai 启动，
  整套约 128 s，rc=0）：**80 pass / 0 fail /
  9 skip**（total 89），相对链接 970 条 0 断裂，
  `evidence-hashes` 在该跑内 PASS（55 PASS /
  0 FAIL / 1 SKIP）。故 77 口径已确认被 EG/EH
  合法推进取代，现行时点口径 80/0/9 已实跑达成
  并与 DT 三跑、FH 独立确认互相印证；并行续改
  仍可再次漂移（R-072 不关闭），引用须带时点。
  静态/合成 PASS 边界与探针 NO-GO 不变。本补记
  与 EVIDENCE_INDEX EU 补记追加、CI 登记同步后
  证据哈希复跑以 EU 汇报实测为准。

## 2026-12-24 并行 GR 追加：全套回归复跑 V6（80 口径再确认）

GR 主机侧全套复跑 `scripts/run-static-checks.py`
（2026-12-24 12:13:32 Asia/Shanghai 启动，
12:14:57 结束，整套约 85 s，rc=0，未碰设备；
脚本 SHA256
`309ab39b0969355e693a156217e180f167c515c636aba3b634cbd33e1e0265be`，
与 EG/EH/EU/DT/FH/FU 时点同一脚本字节）：
**80 pass / 0 fail / 9 skip**（total 89），相对链接
1070 条 0 断裂；`evidence-hashes:index-and-sums`
在该跑内 PASS（55 PASS / 0 FAIL / 1 SKIP，
SKIP-LARGE 专有固件包未复算、不折入 PASS）。

V6 口径核对：80/0/9 已由 DT 三跑、FH/FU 独立跑
与 GR 本跑在全套内多次实跑达成（链接条数差为
并行文档追加时点差，本跑 1070 条）；引用总数须
带时点。本节与 EVIDENCE_INDEX GR 节追加后按 DN
纪律同批同步 CI 登记哈希（旧前缀行内保留）并
复跑证据哈希，结果以 GR 汇报实测为准；并行
接线/文档/重打包续改仍可再次漂移，R-072 不关闭。

9 项 SKIP 明细：`env:nix`、
`env:qemu-system-aarch64`、
`evidence-hashes:large-file-not-rehashed`、
`mdt-segments:real-supply`、
`hashtree-super:real-six-partitions`、
`calibration-fit:real-frames`、`ota-payload:real-sample`、
`thermal-dtbo:real-sample`、
`reserved-dtbo:real-sample-criteria`；均为环境缺失
或真实样本/供给未备，不记 PASS。GR 实查
`artifacts/kmi-candidate-2026-12-24/` 仍为空、
`firmware/vendor-odm-manifest.tsv` 仍不存在，
不预称 KMI/供给闭包。

静态/合成 PASS 仍不是构建/启动/KMI/恢复/真机
验证；hashtree 仍 2/8、供给 manifest 与真实 OTA
样本未备、候选 symvers/protected 交集与
★备份/异地未关闭，探针 NO-GO、UNVERIFIED
禁止刷写不变。

## 2026-12-24 并行 HN 追加：全套回归复跑 V7（漂移窗口实测）

HN 主机侧全套复跑 `scripts/run-static-checks.py`
（脚本 SHA256 前缀 `309ab39b…65be`，
2026-12-24 12:18:37 Asia/Shanghai 启动，
12:19:50 结束，整套约 73 s，rc=1，未碰设备）：
**79 pass / 1 fail / 9 skip**（total 89），相对链接
1229 条 0 断裂。唯一 FAIL 为
`evidence-hashes:index-and-sums`，跑内
54 PASS / 1 FAIL / 1 SKIP（total 56，
SKIP-LARGE 专有固件包未复算、不折入 PASS），
属并行追加/重打包造成的登记漂移（R-072），
非功能检查失败；其余 79 项全 PASS。
12:19:58 Asia/Shanghai 单独复跑证据哈希为
53 PASS / 2 FAIL / 1 SKIP，FAIL 为
`DRIVER_MATRIX.md` 与研究包登记漂移，
证明漂移在并行窗口内继续滚动；
80/0/9 仅在登记同步窗口成立（GR 约
12:13–12:14 Asia/Shanghai 实跑），引用须带时点，
本跑不宣称 80/0/9。

9 项 SKIP 明细与 GR 相同：`env:nix`、
`env:qemu-system-aarch64`、
`evidence-hashes:large-file-not-rehashed`、
`mdt-segments:real-supply`、
`hashtree-super:real-six-partitions`、
`calibration-fit:real-frames`、`ota-payload:real-sample`、
`thermal-dtbo:real-sample`、
`reserved-dtbo:real-sample-criteria`；均为环境缺失
或真实样本/供给未备，不记 PASS。HN 实查
`artifacts/kmi-candidate-2026-12-24/` 仍为空，
不预称 KMI；`firmware/vendor-odm-manifest.tsv`
在本跑期间落盘（12:19 Asia/Shanghai 实查
6196 行），但回归跑内 mdt 真实供给仍记 SKIP，
供给闭包须待对账线判定，不因文件存在宣称闭包；
hashtree scratch `super.img` 实查
9,407,692,288 B 仍增长，仍记 2/8，
仅全六 `PASS_STATIC_ONLY` 记 8/8。

静态/合成 PASS 仍不是构建/启动/KMI/恢复/真机
验证；候选 symvers/protected 交集与
★备份/异地未关闭，探针 NO-GO、UNVERIFIED
禁止刷写不变。本节追加将致 CI 登记再次漂移，
同步留集成批（R-072 不关闭）。

## 2026-12-24 并行 KT 追加：接线六批（备份/DTS/RTP/SiPolicy/dropbear）

KT 主机侧将五项新自测接入 `run-static-checks.py`
（`check_new_checkers_batch6()`，新增 8 条 record，
脚本 1080→1283 行，SHA256 前缀 `192962bc…f7eb`，
未碰设备）：

- `backup-collection:synthetic`（KM）：`--json` 21/21，
  谓词逐 case `pass` 且等级上限写死
  `drill=PASS_SYNTHETIC_ONLY`、`real_probe_gate=NO_GO`
  （合成判定升级即 FAIL）；只证清单/哈希/异地副本/
  放置红线逻辑，★备份与异地快照仍未备。
- `mainline-dts-draft:self-test` +
  `mainline-dts-draft:drafts-audit`（KK/KR）：自测合成
  好/坏草案；仓内三草案 `--json` 实审 errors=0、
  warnings=9、info=24，WARN 代码限于已知占位集
  （undefined-reference/duplicate-unit-address/
  unit-vs-reg/stdout-alias），新 WARN 代码即 FAIL，
  计数漂移在 detail 明示不静默折入 PASS。本机无
  dtc、未编译，不证 binding/驱动/可启动。
- `rtp-mapping:self-test` + `rtp-mapping:real-metadata`
  （KD）：自测合成 tiers；真实映射只读 `firmware/`
  两份元数据 TSV（研究包排除，缺失记 SKIP），脚本
  内断言 168 token 锚点，tiers A50/B3/C103/D12、
  RENAMED-CANDIDATE 53。候选非已证供给，运行时
  编号前缀机制未证，R-070 不关闭。
- `sipolicy-callback:self-test`（KG）：基线文本 +
  主机 mock 合成编译 + 变异负例 39/39；需
  `research/` Mu-Silicium 树（研究包排除）与主机
  编译器，缺失记 SKIP。草案仍未应用/未构建，
  P-05M 与探针 NO-GO 不变。
- `dropbear-pin:self-test`（KF）：合成 manifest
  18/18；`dropbear-pin:real-manifest` 记 SKIP
  （route-A pin manifest 尚未产出，T5/R-071
  未关闭；manifest 通过本身亦非 SMOKE_PASS_T5）。

谓词负例：纯函数 `_backup_drill_ok` /
`_dts_audit_ok` / `_text_nn_ok` 以变异输入实测
21 例全真 FAIL（部分通过、等级升级、新 WARN
代码、WARN 计数漂移、FAIL 行、PASS 行数不符、
INCOMPLETE rc=3 等）。

首跑（2026-12-24 12:35:26–12:39:00
Asia/Shanghai，rc=1）：84 pass / 3 fail /
10 skip（total 97），batch6 七 PASS 一 SKIP
全对；3 FAIL 为并行线新解压的
`tools/nix-kv/`（nix 二进制包解压树）内部上游
链接污染项目链接检查（24 断链全在 TBB
README，`docs:relative-links` 与
`patches-hob-docs:enhanced` 同因）及证据登记
漂移 53/2/1（KR sm8735.dtsi 修正与 KT 接线
两处）。处置：`run-static-checks.py` 与
`check-patches-hob-docs.py` 链接扫描窄排除
`tools/nix-kv`（第三方解压树非项目文档，
`tools/` 本身仍扫描；研究包重打包亦须排除
该树，留集成线）；EVIDENCE_INDEX 同批同步
sm8735.dtsi 与 run-static-checks 登记哈希
（历史全哈希引用降为前缀保留）。

第二跑（2026-12-24 12:40:24–12:41:57
Asia/Shanghai，rc=0）：**87 pass / 0 fail /
10 skip**（total 97），相对链接 1632 条
0 断裂，跑内证据哈希 55 PASS / 0 FAIL /
1 SKIP（SKIP-LARGE 专有固件包未复算、不折入
PASS）。10 项 SKIP：env:nix、
env:qemu-system-aarch64、
evidence-hashes:large-file-not-rehashed、
mdt-segments:real-supply、
hashtree-super:real-six-partitions、
calibration-fit:real-frames、
ota-payload:real-sample、thermal-dtbo:real-sample、
reserved-dtbo:real-sample-criteria、
dropbear-pin:real-manifest；均为环境缺失或
真实样本/供给未备，不记 PASS。引用 87/0/10
须带时点，并行追加仍会致登记漂移（R-072
不关闭）。

静态/合成 PASS 仍不是构建/启动/KMI/恢复/真机
验证；候选 symvers/protected 交集、★备份/异地、
dropbear T5、hashtree 全六与探针授权未关闭，
探针 NO-GO、UNVERIFIED 禁止刷写不变。本节
追加后 CI 文档登记哈希同批同步。

## LT 补记：hashtree real-six-partitions SKIP 口径（2026-12-24，append-only）

- EC 真实六分区执行已完成：六分区 + 回归两分区全部 PASS，
  全量 `PASS_STATIC_ONLY`、exit 0，hashtree 样本内部 8/8，
  G-D5 hashtree 部分关闭（见
  `docs/recovery/HASHTREE_EXEC_RESULT_2026-12-24.md`）。
  上方各节「真实六分区未跑 / hashtree 仍 2/8」为当时
  历史口径，不回改。
- 回归记录 `hashtree-super:real-six-partitions` **维持
  SKIP**：回归本身仍只接 `--self-test`，不自动跑多 GB
  复算；SKIP 理由由「执行线未跑」更新为「真实执行已由
  EC 一次性完成并登记、回归不复跑」。脚本内 SKIP 说明
  文字（「execution line pending…hashtree stays 2/8」）
  已滞后，待接线集成批同批更新，本节不改脚本。
- FEC 边界不变：`fec_verified=false`，8/8 不宣称 FEC
  有效；静态/合成 PASS 非构建/启动/KMI/恢复/真机验证，
  探针 NO-GO、UNVERIFIED 禁刷不变。

## LV 回归接线七批（2026-12-24，append-only）

`scripts/run-static-checks.py` 新增
`check_new_checkers_batch7()`（14 条 record），并按 LT
补记更新 `hashtree-super:real-six-partitions` SKIP
说明文字（EC 一次性执行已 PASS_STATIC_ONLY、样本
内部 8/8，回归不复跑多 GB 复算；SKIP 非「从未
执行」）：

- `efi-var-backend:self-test` 17/17 +
  `efi-var-backend:real-build-report`（KY）：真实跑只读
  `research/` 构建报告/FV 清单/FD 哈希（研究包排除，
  缺失记 SKIP），本机实跑 PASS_STATIC_ONLY、17 项
  检查 0 SKIP。标准后端 RAM 仿真口径；闭源 DXE 旁路
  与真机行为未证，整机零写入不宣称。
- `stage1-applets:audit`（LG/LK）：仓内草案审计 +
  合成降级桩 47 项；pin busybox applet 集/`ip` 语法/
  dropbear aarch64 未求值，T5 未关闭。
- `btqca-draft:self-test` 6/6 +
  `btqca-draft:static`（LL）：需 `research/` ACK 基线
  （研究包排除，缺失双 SKIP）；草案未应用/未构建，
  vreg TODO 断言防静默出货，电压轨未测，hmt*20
  禁用与 L2 判定不变。
- `firmware-intersect:self-test`（IC）+
  `firmware-intersect-merged:self-test` +
  `firmware-intersect-merged:real-no-write`（LM）：
  真实跑 `--no-write` 只读元数据 TSV（`firmware/`
  研究包排除，缺失记 SKIP），锚点 verdict
  MERGED_INTERSECTION_DONE_SUPPLY_UNCLOSED、369 类计数
  SUPPLIED 48/AMBIG 2/MISSING 296、onyx 子集
  27/2/1/19、transitions 27。供给存在非运行时加载，
  R-070 不关闭。
- `avb-fec:self-test` 17/17（LJ）：谓词写死等级上限
  PASS_SYNTHETIC_ONLY + `fec_verified=false`，升级即
  FAIL；`avb-fec:real-sample` 记 SKIP，真实分区 FEC
  字节未读、FEC 有效性不宣称。
- `mdt-completeness:self-test` 8/8（LQ）：合成夹具；
  `mdt-completeness:real` 记 SKIP（专有 tgz 选择性
  解包不自动跑），分段存在非 PAS 认证/加载证明。
- `aw882xx-acf:self-test` 7 项（KO）：合成 ACF 夹具；
  `aw882xx-acf:real` 记 SKIP（专有样本不进回归），
  PID/HAL 触发未证，扬声器保护 L1/L2 仍阻塞。

谓词负例：纯函数 `_efi_selftest_ok` /
`_efi_real_ok` / `_stage1_applets_ok` /
`_btqca_selftest_ok` / `_merged_intersect_ok` /
`_fec_selftest_ok` / `_mdt_lq_selftest_ok` /
`_acf_selftest_ok` 以变异输入实测 26 例全按预期
（部分通过、FAIL 行、INCOMPLETE、等级升级
SUPPLY_CLOSED/`fec_verified=true`、计数漂移等真
FAIL）。

首跑（2026-12-24 12:45:08–12:47:55
Asia/Shanghai，rc=0）：**98 pass / 0 fail /
13 skip**（total 111），相对链接 1738 条 0 断裂，
跑内证据哈希 57 PASS / 0 FAIL / 1 SKIP
（SKIP-LARGE 专有固件包未复算）。13 项 SKIP 为
KT 时点 10 项（hashtree 项理由已按 EC 更新）+
avb-fec/mdt-completeness/aw882xx-acf 真实项 3 项。
注：首跑期间并行 MK 线同期接入
`fat-sfn-scan` 两条 record（脚本已含、首跑进程未
加载），其计数不在 98/0/13 内，待复跑确认。
引用须带时点，R-072 不关闭。

静态/合成 PASS 仍不是构建/启动/KMI/恢复/真机
验证；候选 symvers/protected 交集、★备份/异地、
dropbear T5、R-070 与探针授权未关闭，探针
NO-GO、UNVERIFIED 禁止刷写不变。本节追加后
CI 文档与脚本登记哈希同批同步。

## MK fat-sfn-scan 回归接线（2026-12-24，append-only）

`scripts/run-static-checks.py` 新增
`check_fat_sfn_scan()`（2 条 record，紧随
`check_media_scan()`），接入 MA 原始 FAT SFN 硬规则
扫描器 `scripts/scan-fat-sfn.py`（788 行，SHA256
`d24f3aac…ebd1ad`；LC 语义、SFN-1..4）：

- `fat-sfn-scan:self-test`：只接合成 `--self-test`
  （内存 FAT16/FAT32 夹具，独立约 2.5 s）。谓词
  `_fat_sfn_selftest_ok` 要求 rc=0、摘要 N/N 且
  N≥20、PASS 行数恰 N、零 FAIL 行，并锚定关键
  用例名（干净 ESP、标准 Windows 组合、隐藏 SFN
  叶 SFN-1+SFN-3、SFN-only、LFN checksum 损坏回退、
  `MICROS~1`-only 不触发、路径外隐藏 SFN、重复条目
  SFN-4、exFAT/簇环 INCOMPLETE），自测被掏空或
  改名即 FAIL。实测 20/20 PASS。
- `fat-sfn-scan:real-image`：记 SKIP。无登记的真实
  FAT/ESP 镜像可扫；真实扫描为探针日主机日志
  证据，不自动进回归，内部 UFS FAT 卷内容不在
  主机可核范围（LN/LC 残余不变）。

谓词负例：纯函数以变异输入实测 8 例全按预期
（真实输出 PASS；rc≠0、19/20 部分通过、摘要造假
删行、掏空 10/10、锚点改名、注入 FAIL 行、空输出
均真 FAIL）。

复跑（2026-12-24 12:46:58–12:49:24
Asia/Shanghai，rc=1）：**98 pass / 1 fail /
14 skip**（total 113），相对链接 1763 条 0 断裂；
`fat-sfn-scan:self-test` 20/20 PASS、
`fat-sfn-scan:real-image` SKIP 均在跑内（LV 首跑
98/0/13 total 111 未含本两条，构成差 +1 PASS
+1 SKIP 吻合）。唯一 FAIL 为
`evidence-hashes:index-and-sums` 56/1/1，单跑定位
为并行线追加 `DRIVER_MATRIX.md` 致登记漂移
（登记 `b9495a1b…` vs 实算 `23f80344…`，MC 同步
后又漂移），非 MK 接线引入；脚本登记哈希已由 LV
同批同步至 `84908fea…6899`（含本接线）。漂移同步
后预期 99/0/14，未实跑不引作实跑结果。引用须带
时点，R-072 不关闭。

边界：PASS 只证合成镜像上目录项解析 + SFN-1..4
逻辑（EnhancedFatDxe 语义），不证闭源厂商 SFS
行为、不证任一真实内部/ESP 卷干净、不替代
`scan-probe-media.py` M-X 规则与 P-05M 现场登记、
不产生探针授权。静态/合成 PASS 非构建/启动/KMI/
恢复/真机验证，探针 NO-GO、UNVERIFIED 禁止刷写
不变。本节追加后 CI 文档登记哈希同批同步。

## LV 复跑补记（2026-12-24，append-only）

LV 复跑（2026-12-24 12:48:55–12:51:33
Asia/Shanghai，rc=1）：97 pass / 2 fail / 14 skip
（total 113，含 MK `fat-sfn-scan` 两条 20/20 PASS +
SKIP）。2 FAIL 均非 batch7 引入：
`evidence-hashes` 56/1/1 为并行追加登记漂移（收尾
单跑已回 57/0/1）；`docs:relative-links` 2 断链全在
并行 KV 新落盘的
`artifacts/dropbear-pin-2026-12-24-UNVERIFIED/src-tree/`
上游源码树（DEVELOPING.md -> ./localoptions.h）。
处置同 KT 对 `tools/nix-kv`：`run-static-checks.py`
与 `check-patches-hob-docs.py` 链接扫描窄排除该
src-tree（上游解压树非项目文档，`artifacts/` 本身
仍扫描；研究包重打包亦须排除该树，留集成线）。
漂移同步 + 窄排除后预期 99/0/14，未实跑不引作
实跑结果；R-072 不关闭，探针 NO-GO 不变。

## NG 回归接线八批（2026-12-24，append-only）

`scripts/run-static-checks.py` 新增
`check_new_checkers_batch8()`（6 条 record），并把
batch6 的 `dropbear-pin:real-manifest` 由恒 SKIP 升级为
manifest 存在时实跑校验（缺失仍 SKIP）：

- `package-crc-md5:self-test` 6/6（LU）：合成 tar.gz +
  crclist/sparsecrclist 解析 + 篡改负例，锚点
  `negative-mismatch`/`sparse-parse`；真实约 10.8 GB
  专有 tgz 流式复算不自动进回归，记
  `package-crc-md5:real-package` SKIP，LU 判定以其
  报告为准，包内脚本永不执行。
- `bt-vreg-dt:self-test` 10/10（LR，NG 新增合成自测）：
  合成 FDT 的 bt_tuna 节点/compatible/supply/config/
  gpio cells、奇长 cells、坏 magic 拒绝、offset base；
  真实 vendor_boot/dtbo 为专有样本不进回归，记
  `bt-vreg-dt:real-sample` SKIP，LR 八轨结论以
  `docs/hardware/BT_VREG_DT_LR_2026-12-24.md` 为准，
  LL btqca TODO 填表仍为独立决策/编辑。
- `avb-fec-sampled:self-test` 6/6（LX，NG 新增合成
  自测）：合成内存分区抽样 parity 通过、翻转 parity
  字节真 FAIL、`fec_verified=false` 上限锚定、seed/
  样本数锚点；真实抽样复算读多 GB scratch 不自动进
  回归，记 `avb-fec-sampled:real` SKIP。LX/NJ 抽样级
  实证（32,836/40,001,536、8 分区
  `PASS_SAMPLED_ONLY`）不改 `fec_verified=false`，
  未抽码字未验证，不得写成全量 FEC 有效。
- `dropbear-pin:real-manifest`（MO/ND）：manifest
  存在时实跑，要求判定恰为
  `SC_IDENTITY_READY_RUNTIME_ASSERTED` 且含
  `not SMOKE_PASS_T5` 说明；校验器本身不宣称 T5
  （裁定归 ND 按 EK 判据），非真机验证。

谓词负例：`_text_nn_ok` 以变异输入实测 6 例全按预期
（真实输出 PASS；部分通过、rc≠0、0/0 掏空、摘要造假、
注入 FAIL 行均真 FAIL），batch8 另锚定关键用例名。

首跑（2026-12-24 13:02:56–13:05:09 Asia/Shanghai，
rc=1）：**102 pass / 1 fail / 16 skip**（total 119），
相对链接 1918 条 0 断裂；batch8 三自测与
`dropbear-pin:real-manifest` 均 PASS。唯一 FAIL 为
`evidence-hashes:index-and-sums` 55/2/1，两处登记
漂移为并行 NI 追加 `DRIVER_MATRIX.md` 与 NG 本线
`run-static-checks.py` 接线；NG 同批同步后者与本
文档登记，NI 漂移留其线/集成批。引用须带时点，
R-072 不关闭。

静态/合成 PASS 仍不是构建/启动/KMI/恢复/真机
验证；候选 symvers/protected 交集、★备份/异地、
R-070 与探针授权未关闭，探针 NO-GO、UNVERIFIED
禁止刷写不变。本节追加后 CI 文档与脚本登记哈希
同批同步。

NG 复跑（2026-12-24 13:05:38–13:08:01 Asia/Shanghai，
rc=1）：**102 pass / 1 fail / 16 skip**（total 119），
相对链接 1968 条 0 断裂；唯一 FAIL 为并行 NI
`DRIVER_MATRIX.md` 登记漂移（证据哈希 59/1/1），
NG 两处登记已同步、batch8 与 dropbear 真实 manifest
记录全 PASS（`package-crc-md5:self-test` 并行 LU
扩至 9/9）。漂移同步后预期 103/0/16，未实跑不引作
实跑结果；R-072 不关闭，探针 NO-GO 不变。
