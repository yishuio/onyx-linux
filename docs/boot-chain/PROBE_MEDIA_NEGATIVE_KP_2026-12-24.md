# 探针媒体扫描负例扩展（2026-12-24，并行 KP）

> 主机侧只读审查 + 合成测试：未碰设备、未改共享看板/历史
> 文档、未运行任何 EFI 二进制。本文审查
> [scan-probe-media.py](../../scripts/scan-probe-media.py)
> 对 [PROBE_MEDIA_2026-12-24.md](PROBE_MEDIA_2026-12-24.md)
> （CU）M-X1..M-X6 / M-P3 / M-P4 / M-A1 与 P-05M 子门禁的
> 实现，专攻变体绕过面（bootmgfw/SiPolicy.p7b 别名拼写、
> 大小写、嵌套、符号链接、manifest 篡改）。结论：发现
> 4 类 fail-open 并已在脚本内修复，自测 38 → **98/98 PASS**；
> 修复均为名字/路径层 fail-closed，不改变证据等级——
> EDK2 FatDxe 对别名拼写的实际匹配语义仍`未知`，扫描
> PASS 仍不替代 M-P1/M-P2/M-P5 登记，探针 NO-GO 不变。

## 0. 方法

- 通读脚本（审查时点 524 行，SHA256 `3165de85…aea6`）、
  CU 介质纪律与
  [SIPOLICY_CALLBACK_2026-12-24.md](SIPOLICY_CALLBACK_2026-12-24.md)
  （CA）F-1 触发条件 T1–T5；既有自测先实跑 38/38 PASS。
- 以合成条目表直调 `scan_entries`/`validate_manifest`
  探查变体（不读真实介质），确认绕过后再改脚本，
  每项修复配自测用例；最后 CLI 端到端复核 exit code。
- 判定原则沿用 CU：名字/路径规则、默认拒绝、只读属性
  不是缓解措施；别名语义`未知`时按最宽触发面 fail-closed，
  不以「大概匹配不上」放行。

## 1. 发现与修复（fail-open → fail-closed）

| # | 变体 | 修复前实测 | 修复 |
|---|---|---|---|
| K-1 | 尾随点/空格：`SiPolicy.p7b.`、`SiPolicy.p7b `、`EFI/Microsoft./…`、`Microsoft /…` | 单独 SiPolicy 尾随变体 **零命中 PASS**；组合变体只剩 M-X1-PRESENT/M-X3，M-X1-COMBINATION 与 M-X2 被绕过 | `norm()` 逐组件剥尾随点/空格（Win32/FAT 别名形）后再匹配；manifest 路径含尾随点/空格组件直接拒绝 |
| K-2 | 8.3 短名：`SIPOLI~1.P7B`、`EFI/MICROS~1/BOOT/BOOTMG~1.EFI` 组合 | SiPolicy 短名单独 **零命中**；短名组合仅 M-X3 | `norm()` 把 `micros~N`/`bootmg~N.efi`/`sipoli~N.p7b` 折回长名（编号任意）；M-X5 词干同样折 `~N`（`persist~1.img`） |
| K-3 | 非规范路径拼写：`./EFI/Microsoft/…`、`EFI//Microsoft/…`、`EFI/./Microsoft/…`（手写 manifest） | M-X2/M-X1-COMBINATION 被绕过（靠 M-X1-PRESENT/M-X3 兜底 FAIL，但 `--allow-efi` 精确放行 bootmgfw 后只剩 SiPolicy 一条防线）；`validate_manifest` 接受 `./`、`//`、`/./`、尾随 `/` 路径 | `norm()` 丢弃空/`.` 组件；`validate_manifest` 只接受规范相对路径（拒绝空、`.`、`..`、尾随斜杠/点/空格、反斜杠组件） |
| K-4 | manifest 篡改：改 `entries` 后不更新 `entries_sha256`/`entry_count`/`total_file_bytes` | **被接受**——可把含组合的 manifest 改成空清单再 scan/diff，M-P4/M-A1 证据可伪造 | 三个完整性字段改为必填并在载入时重算比对；`label` 必填；条目字段一致性校验（bool size、非文件带 size/hash、symlink 无 target、文件带 link_target 均拒绝） |
| K-5 | `.efi` 目录条目（如目录名 `BOOTAA64.EFI`） | 零命中（M-X3 只查 file） | M-X3 对一切条目类型生效；探针介质无合法的 `.efi` 命名非文件 |
| K-6 | ESP profile 随机空目录 | 零命中（白名单只查 file） | 目录同查白名单；结构父目录 `efi`/`efi/systemd`/`efi/linux`/`loader` 及前缀内子目录放行 |
| K-7 | 敏感词干位置变体：`backup-userdata.img`、`backup.userdata.img` | 零命中（只查词干前缀） | 敏感名为 `[-_.]` 分隔的完整 token 出现在文件名任意位置即命中；`persistent-notes.txt` 等长词仍不误报（既有用例保留） |
| K-8 | manifest 生成竞态：哈希期间文件被改 | size 取哈希前 lstat、内容哈希取之后，清单可内部不一致 | 哈希后复 lstat 比对 size/mtime_ns/inode，变化即报错拒绝生成 |

K-1/K-2 的证据等级说明：FAT 卷为每个 LFN 存 SFN 是
文件系统事实；但 EDK2 FatDxe 以长名
`\EFI\Microsoft\Boot\SiPolicy.p7b` 打开时是否匹配
SFN-only 条目、是否剥尾随点/空格，**未核源码、零上机
验证，属`未知`**。修复方向是 fail-closed 纵深防御，
不得反向宣称「短名组合一定会触发删除」；CA 选项 B
（`=0` 禁用回调补丁）仍是长期形态，本线不替代。

## 2. 已确认无绕过（修复前即正确，补用例锁定）

- 大小写全变体组合（`EFI/MICROSOFT/BOOT/BOOTMGFW.EFI`
  + `SIPOLICY.P7B`、混合大小写）：M-X1-COMBINATION +
  M-X2 命中（casefold）。
- 反斜杠拼写：`norm()` 统一为正斜杠，组合命中；
  manifest 内反斜杠路径被校验拒绝。
- 嵌套深路径 SiPolicy（`a/b/c/SiPolicy.p7b`）：
  M-X1-PRESENT 命中。注：嵌套 `a/b/EFI/Microsoft/…`
  不是回调的根锚定路径（T3 为卷根 `\EFI\…`），
  仍因 M-X1-PRESENT + M-X3 FAIL，属纵深防御而非
  F-1 触发面宣称。
- 符号链接四形态（SiPolicy 名、Microsoft 目录名、
  无害名指向 Microsoft、bootmgfw 名）：一律
  M-X6-UNRESOLVED-ENTRY 且不跟随，禁止名叠加
  M-X1/M-X2。目录形态 SiPolicy、special 形态
  bootmgfw 同样命中。
- allow 列表不豁免硬规则：`--allow-efi` 精确放行
  Microsoft 路径 bootmgfw 仍 M-X2 FAIL；
  `--allow-archive userdata.zip` 仍 M-X5 FAIL。
- ESP profile：`EFI/BOOT/BOOTAA64.EFI` 回退路径
  ESP-WHITELIST + M-X3 双命中；Microsoft 目录
  在 ESP profile 下仍 M-X2。
- M-X4 大小写/嵌套变体（`rom/FLASH_ALL_LOCK.SH`、
  `a/PAYLOAD.BIN`、`ROM.TAR.GZ`）、
  `SiPolicy.p7b.efi` 双扩展名（M-X3）均命中。
- M-A1 diff 敏感性：仅大小写改名（`A.txt`→`a.txt`）、
  file→symlink 类型变更、SiPolicy 条目消失均为
  非空 diff，不会被判 IDENTICAL。
- 尾随点碰撞：`a.txt` 与 `a.txt.` 并存判
  FAT-CASE-COLLISION（修复后；FAT 卷上二者不可
  可靠区分）。

## 3. 明确判为惰性近似名（保持 PASS，记录理由）

以下变体自测锁定为 PASS，理由是回调在 FAT 卷上以
精确长名打开（CA §1），这些名字不是该精确名；
内容嗅探本就不在扫描范围（脚本 Limits 既有口径），
白名单/零外接原则仍是主防线：

- `SiPolicy.p7b.bak`、`.SiPolicy.p7b`（隐藏点前缀）、
  全角 `ＳｉＰｏｌｉｃｙ.p7b`（FAT LFN 存 UCS-2，
  与 ASCII 名是不同条目，FatDxe 不做全角折叠的
  假设未核源码——若日后核出相反结论，此项须翻案）、
  `persist2.img`（非真实分区名；真实名为
  persist/modemst1/modemst2 等，已覆盖）。
- `loader/` 前缀内任意文件（如 `loader/random.bin`）
  在 ESP profile 下放行：CU §6 白名单以 `loader/`
  类路径为单位，本线不擅自收窄到 `loader/entries/`；
  收窄与否留集成线结合 F-5 预期写集登记决定。

## 4. 实测记录

- 自测：`python3 scripts/scan-probe-media.py self-test`
  **98/98 PASS，exit 0**（原 38 + KP 变体/篡改/diff
  用例 60；含 4 个惰性近似名 PASS 用例与结构目录
  PASS 用例，证明测试不是无条件 FAIL）。
- CLI 端到端（合成临时目录）：SFN 组合介质
  manifest 生成 exit 0，`scan --manifest` 与
  `scan ROOT` 均 exit 2（FAIL）；篡改 manifest
  （entries 清空）`scan` exit 1
  （`manifest entry_count mismatch`）；干净介质
  scan/diff 自比 exit 0；含命中 manifest diff
  自比 exit 2。
- 回归接线兼容：`run-static-checks.py` 的
  media-scan 项动态解析 `self-test: N/N PASS` 与
  PASS 行数，N 变化无需改接线；本线未跑全量回归
  （并行负载），留集成线复跑确认计数。
- 改动文件仅
  [scan-probe-media.py](../../scripts/scan-probe-media.py)
  与本文；未改共享看板、CU/CA 文档与回归脚本。
  脚本新哈希见汇报（登记待集成线）。

## 5. 未关闭

- EDK2 FatDxe 别名匹配语义（SFN-only 条目、尾随
  点/空格、全角折叠、T3 打开属性校验）仍`未知`，
  主机侧核源码可关闭前两项，不阻塞本清单执行。
- 内容层绕过（改名载荷、归档内藏组合）仍在扫描
  范围外：归档默认拒绝已覆盖「藏在 zip 里」，
  改名裸文件靠白名单/零外接与 M-P2 登记兜底，
  不得宣称扫描 PASS = 介质内容安全。
- manifest 完整性重算只防「改 entries 不改哈希」
  的粗篡改；能重算哈希的伪造者仍可造假清单，
  真实性靠 M-P3 生成方式登记与清单哈希入探针
  日志（CU 既有口径），本线不新增签名机制。
- CA 选项 B 补丁未实施；P-05M 仍为设计就绪、
  现场待勾选；探针 NO-GO、UNVERIFIED 禁止刷写、
  L0 冻结不变。
