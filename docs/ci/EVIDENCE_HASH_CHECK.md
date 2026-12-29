# ONYX-LINUX 证据哈希检查（主机侧，UNVERIFIED）

2026-12-24 并行 AI 新增。入口：
`python3 scripts/check-evidence-hashes.py`
（[脚本](../../scripts/check-evidence-hashes.py)，266 行，纯标准库，
SHA256 `01adc57137ac904c601fcf72c1b153ae0599ebd8f59463e23e70eee02e438ac4`；
只读、不碰设备、不联网、不写任何文件。）

目的：[EVIDENCE_INDEX.md](../../EVIDENCE_INDEX.md) 登记的 SHA256 在文件
被后续追加/改动后会静默漂移；本检查器逐条把引用哈希绑定到文件并复算，
漂移、缺失、无法绑定一律 FAIL，不静默放行。

## 检查范围与绑定规则

1. **证据索引引用**：解析 `EVIDENCE_INDEX.md` 每行反引号内的 64 位
   十六进制哈希，按序绑定：
   - `FD SHA256` / `img` 标签 + 同行目录 → 目录内唯一的 `.fd` / `.img`
     （多个候选时仅当恰有一个哈希吻合才绑定）；
   - 同单元格内紧邻的前置路径（括号式 `` `path`（SHA256 `h`） `` 或
     内联式 `` `name` SHA256 `h` ``；裸文件名按同行目录/同级文件解析）；
   - 兜底在同行目录内按哈希搜索。
   绑定不到文件、文件缺失、哈希不符均为 FAIL 并打印引用值与实际值前缀。
   截断哈希（如 git commit `96d84def…`）不是 SHA256 引用，忽略。
2. **产物清单**：`artifacts/**/SHA256SUMS.txt` 每条逐项复算；
   不可解析行 FAIL。
3. **大文件纪律**：超过 `--max-bytes`（默认 256 MiB）的文件记
   `SKIP-LARGE`，**不记 PASS**；`--include-large` 才实际哈希，
   `--strict` 时任何 SKIP 使整体 FAIL（退出码 1）。

合成自测随每次运行执行（临时目录构造索引+产物）：正确引用、FD/img
标签绑定应 PASS；缺失文件、无路径引用、清单错哈希应 FAIL；
大文件阈值应 SKIP。预期 4 PASS / 3 FAIL / 1 SKIP，证明检查器能真失败，
不是恒过。

## 2026-12-24 实跑结果

`python3 scripts/check-evidence-hashes.py` 退出码 0：

- 索引引用 22 条：**21 PASS + 1 SKIP-LARGE**。唯一跳过是官方国行
  Fastboot 包 `firmware/onyx_images_OS3.0.303.0.WOLCNXM_20260414.0000.00_16.0_cn_ee24015b18.tgz`
  （10,781,814,919 B，引用 SHA256 `b3a4f529…` 本次未复算）；
  其余含骨架代/SEC HOB 代 FD+img、KMI 报告与机器产物、
  protected/签名、dtbo 面板/触摸、stage1 清单、主线 DTS、
  DRIVER_MATRIX、恢复/双系统文档、CI 文档、阶段报告、
  `firmware/PROVENANCE.md` 与 `firmware/ko-manifest.tsv` 全部吻合，
  即索引入册后这些文件未漂移。
- `artifacts/` 三份 SHA256SUMS 共 22 条全 PASS
  （onyx-fd 6、skeleton 4、systemd-stub 12）。
- 合成自测 PASS；汇总 `{"evidence_hash_check": "PASS", "PASS": 44,
  "FAIL": 0, "SKIP": 1, "total": 45}`。
- `--strict` 复跑退出码 1（因上述 1 条 SKIP-LARGE），符合设计。

## 边界与未关闭

- 哈希吻合只证明「引用值 = 当前文件字节」，不证明构建、启动、KMI、
  恢复或真机有效性；证据等级仍以索引原标注为准。
- 固件包整包哈希本次未复算（SKIP-LARGE）；需要时以
  `--include-large` 单独跑，勿把默认 PASS 读成整包已验。
- 索引之外的文档内哈希引用（如各报告正文中的截断/全长哈希）不在
  本检查范围；新增索引行若采用新引用格式，绑定失败会 FAIL 暴露，
  届时应扩绑定规则而不是放宽为跳过。
- **未接入 `scripts/run-static-checks.py`**（本线按任务要求避免与
  并行线改同一接线文件冲突）；建议集成线后续将其作为一项加入回归，
  接入时回归计数口径需同步更新。接入前以手动运行本脚本为准。

## 2026-12-24 并行 AU 更新：已接入回归

上节「未接入」已被本节取代：`check-evidence-hashes.py` 已接入
`scripts/run-static-checks.py`（record `evidence-hashes:index-and-sums`，
SKIP-LARGE 另记 SKIP record 不折入 PASS），与 battery-guard 合成、
L0 闭包自测/真实离线闭包同批接线。实跑回归
**58 pass / 0 fail / 3 skip**、相对链接 309 条 0 断裂。
细节与计数口径见 [CI_STATIC_CHECKS.md](CI_STATIC_CHECKS.md) AU 节。
