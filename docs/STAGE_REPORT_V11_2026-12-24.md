# ONYX-LINUX 阶段报告 V11（2026-12-24 约 12:19 Asia/Shanghai，并行 HY）

> 承接 [阶段报告 V10](STAGE_REPORT_V10_2026-12-24.md)（汇总时点
> 约 12:17 CST）与 [简报 V10](BRIEFING_V10_2026-12-24.md)，
> 本版汇总其后并行线增量并重申未跨之门。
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
- **V10 后无实质增量**：增量全部为看板回填、登记同步与
  汇报件（HP/HK/HQ/HR/HT/HU/HV 等），即文档集成/登记层
  工作。**无门禁跨越**，登记层完成度不得折算为
  KMI/供给/恢复/探针进度；dropbear 逻辑冒烟
  （`SMOKE_LOGIC_ONLY`）口径不变，仍不等于 T5/SSH 就绪。
- **关键路径仍无结果**：约 12:19 CST 本线实查
  `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项，
  无 symvers、无 protected/unprotected 两表），
  `firmware/vendor-odm-manifest.tsv` 仍不存在（供给未闭包
  R-070）。不得预称 KMI 通过。

## 1. V10 后增量

- **登记同步收尾（HP/HK）**：HG 研究包 V10
  （316 条目、11,176,820 B、SHA256 `d59e4ca9…cd20`，
  本线复算条目/大小/哈希一致）与 DRIVER_MATRIX
  全文哈希已同步至 EVIDENCE_INDEX，约 12:17 CST
  同步窗口证据哈希 **55 PASS / 0 FAIL / 1 SKIP**
  （SKIP-LARGE 专有固件包未复算、不折入 PASS）。
  此为时点窗口口径：并行追加可使登记再次漂移，
  R-072 结构性问题不关闭，须集成批终局同步。
  同卷快照不满足异地门禁，firmware 专有内容排除
  口径不变（仅 5 个元数据文件），快照后新文件不在
  包内；重打包短暂 0 B 竞写窗口已登记，后续应
  临时文件 + 原子改名。
- **状态/风险/路线/构建回填**：HR 状态 V10、
  HV 风险/决策 V10、HT 路线/主线/驱动 V9、
  HU 构建/恢复/SBOM V9 均 append-only 追加，
  历史前缀不变。路线、关键路径、双轨/M0–M7、
  L0 冻结、决策队列五步全部不变；风险仍至少
  72 条、最高残余集合不变，恢复骨干仍未成立，
  ②★备份+异地为当前唯一需用户拍板项，队列/回复
  模板不产生设备授权。
- **一致性 V9 与简报 V10**：[一致性审计 V9](audit/CONSISTENCY_V9_2026-12-24.md)
  结论核心路线无新冲突、探针 NO-GO 不变，并登记
  登记漂移复发与重打包竞写窗口；简报 V10 详版
  指针已指向阶段报告 V10。索引补收与一致性 V10
  等并行线在本版汇总时未见结果登记，不预称；
  其后新落盘文件（含本报告）留下一轮补收。
- **回归口径不变**：GR 约 12:13–12:14 CST 实跑
  80/0/9、相对链接 1070/0（9 SKIP 不折入 PASS，
  本版未复跑全套）；静态/合成 PASS 不是
  构建/启动/KMI/恢复/真机验证。

## 2. 执行中事项（未出结果，不得预称）

- **ACK 候选构建**：stock + fragment 两版进行中，
  候选目录仍空。关闭标准不变：两版 symvers 分别对
  3905 必需集 CRC 全等 + protected/unprotected 两表
  条数及与 4189 unsigned + 351 降级 signed 导出的
  交集入档（R-064 残余高）；fragment 7 新增 + 1 pin，
  TMPFS 两项 mismatch 时去项二分；签名三选一等两表
  后定版、不得默认；失败/OOM/mismatch 如实报阻塞，
  不静默换基线。
- **hashtree 真实六分区**（EC 执行中）：约 12:19 CST
  本线实查 `firmware/scratch-hashtree/super.img`
  8,879,523,328 B 仍在增长，未出结果，hashtree 仍记
  **2/8**，FEC 未验；部分文件不得作对账输入，仅全六
  分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，子集/
  INCOMPLETE/FAIL 不关闭 G-D5，禁用降级开关口径不变。
- **供给清单**：全量 vendor-odm manifest 与 WiFi/蓝牙
  清单未落盘，mdt 真实对账仍 SKIP；音频子清单
  370 行不替代全量 manifest，L0/L1 静默不变，
  scratch 中间物不分发、不进研究包。
- **dropbear 终版**：EQ-1/EQ-2/EQ-3 已关闭至逻辑面
  （上限 `SMOKE_LOGIC_ONLY`，SMK-10 BLOCKED），
  pin aarch64（S-C 身份/运行）+ busybox 真件 +
  真实唯一钥源未关闭，T5 不得提前记 PASS，
  R-071 推进未关闭。

## 3. 未跨之门与红线（不变）

- **官改/super**：7.5 GiB 声明域成因收窄为官改重建
  LP metadata（具体环节未证），官方同版本样本基线
  维持；不证明逐字节等同 U1，3.5 GiB 尾部与声明域
  余量仍禁用（R-066），R-004 不整体关闭，OTA 单独
  评估（L-006 未关闭），★备份/异地门禁不豁免，
  「不必在意」不构成授权。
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
  dropbear 逻辑冒烟等于 T5/SSH 就绪、staging 合成
  等于登录可用、Mesa checker 等于渲染验证、OTA 工具
  就绪等于 L-006 关闭、静态回归等于启动验证、
  登记同步等于门禁跨越、generation 回滚恢复 Android。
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
与登记、全量供给清单、dropbear pin aarch64 身份核查、
证据登记终局同步与研究包再滚动（集成批同批同步，
避免共享看板并发）。每步互不替代，
本报告不授权任何设备动作。
