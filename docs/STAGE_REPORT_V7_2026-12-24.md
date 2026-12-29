# ONYX-LINUX 阶段报告 V7（2026-12-24 12:12 Asia/Shanghai，并行 GF）

> 承接 [阶段报告 V6](STAGE_REPORT_V6_2026-12-24.md)（汇总时点
> 约 12:10 CST），本版汇总其后并行线增量并重申未跨之门。
> 主机侧汇总 only：未连接/操作真实手机，未 ADB/Fastboot，
> 未 `fastboot boot`，未刷写/写分区/改 GPT·槽位，未重锁，
> 未改 AVB/verity，未上传敏感数据，未改共享看板
> （本线唯一新增文件为本报告）。所有 FD/img/内核产物
> UNVERIFIED、禁止刷写；探针 NO-GO 不变。计数/哈希
> 引用均带时点，并行落盘可使登记再次漂移（R-072）；
> 研究包现行指针以 EVIDENCE_INDEX 最新登记为准，
> 本报告内嵌数字仅为下述时点快照。

## 0. 一页结论

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI
  （RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性
  fragment + 原厂 vendor modules → NixOS 最小系统
  （L0 冻结）→ 独立 ESP+linux 双系统 → 桌面门序 G1..G6。
  未跨：① 候选 symvers CRC + protected 交集；
  ② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。
  任一未齐，不得上机、不得刷写、不得划区。
- **V6 后增量性质**：状态 V6 回填、索引补收、一致性 V6
  审计、研究包再滚动与登记同步为文档集成/登记层；
  dropbear EQ-1（取源双验 + x86_64 首建）为仓外主机侧
  执行批首段。**无门禁跨越**，工具/登记层完成度
  不得折算为 KMI/供给/恢复/探针进度。
- **关键路径仍无结果**：12:11–12:12 CST 本线实查
  `artifacts/kmi-candidate-2026-12-24/` 仍为空（无 symvers、
  无 protected/unprotected 两表），
  `firmware/vendor-odm-manifest.tsv` 仍不存在（供给未闭包
  R-070）。不得预称 KMI 通过。

## 1. V6 后增量（主机侧实证/合成级）

- **状态 V6 与索引补收**：PROJECT_STATUS/TASK_BOARD
  append-only 追加 V6 口径（FZ，历史前缀不变）；
  RESEARCH_INDEX V5 补收终局复核范围内文件未提及 0
  （FM，约 12:10 CST 时点口径，复核后新文件留下一轮
  补收），CHANGELOG 同步更正 dropbear 旧时点口径。
  决策队列五步顺序不变，②★备份+异地为当前唯一需
  用户拍板项，队列/回复模板不产生设备授权。
- **一致性 V6**（[CONSISTENCY_V6](audit/CONSISTENCY_V6_2026-12-24.md)，
  约 12:10–12:11 CST）：核心路线无新冲突，探针 NO-GO
  不变；V5 计数/索引/汇报滞后主体关闭，登记漂移
  结构性复发且量级一度放大（审计时点证据哈希
  52 PASS / 3 FAIL / 1 SKIP，三处均为并行追加/重打包
  机械后果，R-072 不关闭）；并建议汇报件包指针指向
  登记处而非内嵌哈希，本版已按此标注。
- **回归与登记同步**：DT 三跑于 12:08:37 CST 实跑
  **80 pass / 0 fail / 9 skip**（rc=0，相对链接 963 条
  0 断裂），9 项 SKIP 不折入 PASS；其后 GA/GC 同步
  驱动矩阵与研究包登记，约 12:11 CST 证据哈希复跑
  **55 PASS / 0 FAIL / 1 SKIP**（SKIP-LARGE 专有固件包
  未复算）。两组数字均为时点口径，后续追加/重打包
  仍可再漂移。静态/合成 PASS 不是构建/启动/KMI/
  恢复/真机验证。
- **研究包再滚动**：FT 快照（12:10:04 CST）304 条目、
  11,166,359 B、SHA256 `be2f9a7f…2965`，解包
  304/304 OK，本线复算条目/哈希一致，登记已同步
  （GA/GC）；firmware 专有内容排除（仅 5 个元数据
  文件，无 `.ko`/`.tgz`），同卷快照不满足异地门禁，
  快照后并行新文件不在包内，现行指针以登记处为准。
- **dropbear EQ-1 关闭**（[DROPBEAR_EQ1](nixos/DROPBEAR_EQ1_2026-12-24.md)）：
  上游 dropbear 2026.95 tarball 取源，签名钥指纹与
  独立登记一致、双 gpg Good signature、清单/实算/
  FreeBSD distinfo 三方哈希一致；仓外 x86_64 首建
  （`--enable-bundled-libtom --disable-zlib`，未 install，
  源码/产物不入仓不进 initrd），`-V` 为 v2026.95、
  `-h` 含 `-D`。此为逻辑冒烟前置，**不等于 T5 通过**：
  EQ-2/EQ-3 逻辑冒烟待跑、上限 `SMOKE_LOGIC_ONLY`，
  pin aarch64 路线与真实钥用户注入、空钥 fail-closed
  不变。

## 2. 执行中事项（未出结果，不得预称）

- **ACK 候选构建**：stock + fragment 两版进行中，
  候选目录仍空。关闭标准不变：两版 symvers 分别对
  3905 必需集 CRC 全等 + protected/unprotected 两表
  条数及与 4189 unsigned + 351 降级 signed 导出的
  交集入档（R-064 残余高）；fragment 7 新增 + 1 pin，
  TMPFS 两项 mismatch 时去项二分；签名三选一等两表
  后定版、不得默认；失败/OOM/mismatch 如实报阻塞，
  不静默换基线。
- **hashtree 真实六分区**（EC 执行中）：12:12 CST
  本线实查 `firmware/scratch-hashtree/super.img`
  4,517,713,408 B 仍在增长，未出结果，hashtree 仍记
  **2/8**，FEC 未验；部分文件不得作对账输入，仅全六
  分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，子集/
  INCOMPLETE/FAIL 不关闭 G-D5，禁用降级开关口径不变。
- **供给清单**：`firmware/scratch-wifi/` 提取中间物
  约 4.1 GiB（本线实查），全量 vendor-odm manifest 与
  WiFi/蓝牙清单未落盘，mdt 真实对账仍 SKIP；音频子
  清单 370 行不替代全量 manifest，scratch 不分发、
  不进研究包，去留待集成批登记。
- **dropbear 后续**：EQ-2/EQ-3 逻辑冒烟（冒烟根须
  仓外新建、不得沿用构建目录）与 pin aarch64 终版
  未关闭，T5 不得提前记 PASS。

## 3. 未跨之门与红线（不变）

- **官改/super**：7.5 GiB 声明域成因收窄为官改重建
  LP metadata（具体环节未证），官方同版本样本基线
  维持；不证明逐字节等同 U1，3.5 GiB 尾部与声明域
  余量（62/67 MiB 双口径部分关闭）仍禁用（R-066），
  R-004 不整体关闭，OTA 单独评估（L-006 未关闭），
  ★备份/异地门禁不豁免，「不必在意」不构成授权。
- **★备份/探针**：整镜像、GPT 快照、NV 加密异地、
  userdata 文件级、异地快照仍缺，采集包哈希、区段
  冻结表与同卷研究包均不替代；探针 P-01..P-22 且
  P-05M、SiPolicy/pstore 定版、当天复测时变项、
  风险接受、绑哈希单独授权仍缺，**NO-GO 不变**，
  「RAM-only = 零写入」维持目标表述降级，R-001
  属性伪装纪律不变。
- **恢复骨干仍未成立**：官方 Fastboot 包文件级就绪
  ≠ 恢复成立，设备 ARB/U1 未验，第三方 Recovery
  仅辅助；Mesa pin 26.3.3 无 Adreno 825 条目、
  回移草案待 M0 定版，GL 只能 Zink→Turnip。
  风险仍至少 **72 条**，最高残余集合不变。

## 4. 仅设计 / 不得宣称清单

- 仅设计：ESP 1 GiB + linux 64 GiB 分区（PL-01..09）、
  桌面 D0–D3/G1..G6、主线 DTS 骨架（未编译）、Mesa
  825 回移/overlay（M0 待决）、中文输入、SiPolicy
  禁用补丁、区段哈希本机采集、dropbear pin aarch64
  终版。
- 不得宣称：候选 KMI 已过、UEFI 已在真机执行、任一
  Linux 驱动可用、恢复骨干已成立、采集包/哈希/同卷
  快照等于备份、super 尾部可用、官改等于逐字节等同
  官方、音频子清单等于供给闭包、hashtree 已 8/8、
  dropbear EQ-1 等于 T5/SSH 就绪、staging 合成等于
  登录可用、Mesa checker 等于渲染验证、OTA 工具就绪
  等于 L-006 关闭、静态回归等于启动验证、generation
  回滚恢复 Android。
- 等单独授权：★备份采集+异地、区段哈希/GPT 等只读
  补采、RAM-only 探针、第三方 ROM/REC 刷写、一切
  GPT/分区/槽位/刷写实施。

## 5. 决策队列与下一步（顺序不变）

1. 候选构建结果 → symvers/protected 交集 → 签名三选一定版；
2. ★备份采集 + 异地快照授权（当前唯一需用户拍板项）；
3. RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore
   先行定版，当天复测时变项）；
4. 第三方 ROM/REC 刷写与 Linux 划区先后；
5. 存储布局/GPT 实施（最后，单独授权）。

主机侧可继续并行：候选结果集成、hashtree 执行收尾
与登记、W/J 全量供给清单、dropbear EQ-2/EQ-3 逻辑
冒烟、研究包再滚动与登记同步（集成批终局同步，
避免共享看板并发）。每步互不替代，本报告不授权
任何设备动作。
