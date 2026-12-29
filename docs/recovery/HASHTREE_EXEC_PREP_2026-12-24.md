# hashtree 真实六分区执行准备（2026-12-24，并行 DZ）

主机侧执行准备，未碰设备、未改共享看板、**未解大镜像、未跑真实六分区**。
本文承接 [HASHTREE_REST_2026-12-24.md](HASHTREE_REST_2026-12-24.md)（CJ 设计）
与 `scripts/check-hashtree-super.py`（CQ 实现、DF 已接回归自测），把「执行线
开工前要核对什么、按什么顺序跑、跑完如何判定与回填」定版为可直接照做的
清单。当前 hashtree 仍 **2/8**（vendor_dlkm/system_dlkm，BK 实证），
G-D5 hashtree 部分未关闭，FEC 未验，探针 NO-GO 不变。

## 1. 输入盘点（本线实测，2026-12-24）

| 输入 | 状态 | 实测值 |
|---|---|---|
| 官方 tgz | ✅ 在位 | `firmware/onyx_images_OS3.0.303.0.WOLCNXM_20260414.0000.00_16.0_cn_ee24015b18.tgz`，10,781,814,919 B，与 CJ §3 登记一致（本线未重算全包 SHA256，口径同 CJ） |
| `images/vbmeta.img` | ✅ 已解出 | `firmware/extracted/…/images/vbmeta.img`，12,288 B，SHA256 `84dd4448…0fc33`，与 BK §2 登记逐字一致 |
| `images/vbmeta_system.img` | ✅ 已解出 | 同目录，4,096 B，SHA256 `5a12fb95…b8701`，与 BK §2 一致 |
| `images/super.img`（sparse） | ⏳ **未解出** | 仅在 `firmware/tar-list.txt` 有成员登记；extracted 树内无此文件。这是执行线唯一需要新解的大文件（预期 10,196,658,420 B，CJ §2） |
| dlkm 回归向量 | ✅ 在位 | `firmware/partitions/vendor_dlkm_a.img` SHA256 `4a171d37…2ea`、`system_dlkm_a.img` `aba93462…e44` |
| `firmware/lp-metadata.json` | ✅ 在位 | SHA256 `5dab794f…bbe`；六分区 A 槽单 extent、大小与 CJ §1 表一致（本线抽查全表） |
| 检查器 | ✅ 就绪 | `scripts/check-hashtree-super.py` SHA256 `2156faca…cad`；本线复跑 `--self-test` **24/24 PASS_STATIC_ONLY**，exit 0 |
| W 线供给 manifest | ⏳ 未产出 | `firmware/vendor-odm-manifest.tsv` 不存在（见 §4 协调） |
| 主机资源 | ⚠️ 紧 | 工作区卷可用约 129 GB（够）；内存可用约 1.3 GiB（并行线多）；`/tmp` tmpfs 512 MiB（禁用，CJ §2） |

结论：执行前置只差两件——选择性解出 sparse super、与 W 线对齐共用时点。
其余输入无需重取、重下或重算全包哈希。

## 2. 执行门（开工前逐项打勾，任一不满足即停）

- E-1 样本同一性：tgz 文件名/大小与 §1 一致；vbmeta 两文件哈希与 BK
  登记一致。不符即停并重算全包 SHA256 比对 PROVENANCE，不带病执行。
- E-2 资源窗口：六分区串行单线程（CJ §2），不与 ACK 构建等重 IO/内存
  线同时跑；可用内存回升或并行线收敛后再开工。纯哈希量级约 51 s
  （CJ 合成基准），实际由 gzip 选择性解包 + sparse 随机读主导，
  按分钟至数十分钟预留，不承诺时限。
- E-3 落盘位置：sparse super 与检查点 JSON 落工作区卷
  （建议 `firmware/scratch-hashtree/`，专有目录、不进研究包/公开仓库），
  禁止 `/tmp`；禁止把六分区逐个物化落盘（流式复算，CJ §2）。
- E-4 W 线协调已确认（§4）：sparse super 保留至 W 线 vendor/odm
  解包完成或明确放弃共用，执行线不得复算完即删。
- E-5 纪律确认：不挂载/不解包六个文件系统（只读原始字节算哈希）；
  不运行包内脚本；报告只登记大小/哈希/根摘要，不贴文件系统内容；
  盐与根哈希全值运行时从描述符重解析，禁止从文档前缀转抄（CJ §3）。

## 3. 执行顺序（定版命令形态）

顺序按 CJ §2：`mi_ext → system_ext → system → odm → vendor → product`
（脚本默认即此序）。分四步，每步失败即停、不跳步：

1. **选择性解包**：只从 tgz 解 `…/images/super.img` 一个成员到
   E-3 目录（gzip 顺序流，须读过其前成员，属预期耗时；不要整包解压）。
   解后立即登记大小（须为 10,196,658,420 B，不符即停）；
   SHA256 由脚本默认登记（见第 3 步，禁止 `--no-hash-super`——
   脚本明示该开关使检查点续跑前提未证、判定降级）。
2. **冒烟子集**：先单跑最小分区验证管线（提取偏移/描述符解析/
   树重建），子集判定上限为 `PASS_STATIC_ONLY_SUBSET`，不关闭任何项：

   ```
   python3 scripts/check-hashtree-super.py \
     --super-sparse firmware/scratch-hashtree/super.img \
     --vbmeta firmware/extracted/onyx_images_OS3.0.303.0.WOLCNXM_16.0/images/vbmeta.img \
     --vbmeta-system firmware/extracted/onyx_images_OS3.0.303.0.WOLCNXM_16.0/images/vbmeta_system.img \
     --regression-dir firmware/partitions \
     --lp-metadata-json firmware/lp-metadata.json \
     --partition mi_ext \
     --json-out firmware/scratch-hashtree/checkpoint-smoke.json
   ```

   回归向量（vendor_dlkm/system_dlkm 同代码路径复现 BK 根哈希 +
   存储树逐字节吻合）是脚本硬前置：回归不过脚本中止、不跑六分区，
   禁止 `--allow-no-regression` 绕过（判定恒 INCOMPLETE 级）。
   冒烟 FAIL 按 CJ §4 归因序查因（extent 偏移 → 描述符解析 →
   盐/存储序 → 样本损坏），保留 sparse 与检查点，禁止删中间件重跑掩盖首败。
3. **全量六分区**：去掉 `--partition`，`--json-out` 改
   `checkpoint-full.json`，其余同上。脚本逐分区重写检查点 JSON；
   中断后以 `--partition` 逐个补跑未完成分区，前提是 sparse
   SHA256 与检查点登记一致（不一致则全量重跑）。
   禁止 `--no-expect-table`（合成夹具专用，跳过 CJ 表与 onyx
   大小预期，真实执行用即判定无效）。
4. **结果登记**：保存全量 JSON + 命令行 + exit code + 耗时；
   exit 0 = `PASS_STATIC_ONLY`（六分区 + 回归全过），1 = FAIL/
   INCOMPLETE，2 = 输入/用法错误（非判定）。

## 4. 与 W 线（vendor/odm 供给解包）的协调

- 共用物是 **sparse super 本身**，不是分区镜像：本线流式复算不产出
  vendor_a/odm_a 镜像；W 线需从同一 sparse 做 LP 解包
  （vendor_a+odm_a 合计 3,381,395,456 B，CJ §2/BO 契约）。
  谁先解出 sparse 谁登记大小+SHA256，另一线互引，禁止各解一份。
- 当前 W 线 manifest 未产出（§1），两线先后均可：hashtree 先行不阻塞
  W 线（sparse 保留即可）；W 线先行则本线直接复用其 sparse，
  但仍须自核大小并由脚本登记哈希，不盲信对方登记。
- 清理时点：sparse super 在「六分区判定落盘 + W 线 manifest 产出」
  两者齐备后才可删；任一 FAIL 时保留至归因关闭。删除动作与
  哈希登记同批记录，不静默清理。

## 5. 判定与回填口径

- **关闭条件**：六分区逐分区三齐备（根全值相等 + 存储树逐字节相等 +
  footer/内嵌副本一致，CJ §4）且回归向量通过、exit 0
  `PASS_STATIC_ONLY`，才可记 hashtree **8/8**、G-D5 hashtree 部分关闭。
  子集 PASS、INCOMPLETE、FAIL 均不关闭；FAIL 分开登记根/存储树/
  footer 哪项不齐与首个不符层号/块偏移（脚本 JSON 已含）。
- **回填方式**（执行线或集成线，append-only，不改历史原文）：
  VBMETA_CHAIN §6 第 1 项与 RECOVERY_DRILL G-D5 各追加执行结果节；
  CI 文档把 `hashtree-super:real-six-partitions` 的 SKIP 口径更新为
  实跑结论（回归本身仍只接 `--self-test`，不自动跑多 GB 复算）；
  证据索引登记全量 JSON 与 sparse 哈希。回填后证据哈希漂移按
  既有惯例同批同步。
- **成功上限不变**（CJ §5/BK §5）：只证明同版本官方样本内部自洽；
  不证明签名钥等于本机信任根、不证明本机逐字节等同（U1）、
  不证明设备 ARB 状态、不证明 FEC 有效（FEC 区只登记哈希、
  `fec_verified=false`）、不构成「可刷」结论。尾部非零区间
  （尤其 product 16.3 MiB）只登记起止与哈希，形态判读另开线。

## 6. 未关闭（本文之后）

1. sparse super 未解出、其 SHA256 未登记；六分区实际复算未执行，
   hashtree 仍 2/8，G-D5 未关闭。
2. W 线 vendor/odm 解包与 manifest 未产出，共用/清理时点待执行前对齐。
3. FEC 纠错区复算不在范围（8 分区均未验）；包内 CRC/MD5 清单
   （G-D5 另一半）不在本文范围。
4. 执行窗口受并行负载制约（§1 内存紧），开工时点由集成线调度，
   不与 ACK 候选构建抢资源。
