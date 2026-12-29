# ONYX-LINUX 阶段报告 V15（2026-12-24 约 12:24 Asia/Shanghai，并行 JF）

> 承接 [阶段报告 V14](STAGE_REPORT_V14_2026-12-24.md)（约 12:23 CST）
> 与 [简报 V14](BRIEFING_V14_2026-12-24.md)、
> [一致性审计 V13](audit/CONSISTENCY_V13_2026-12-24.md)、
> [固件需求×供给对账](hardware/FIRMWARE_INTERSECTION_2026-12-24.md)。
> 主机侧汇总 only：未连接/操作真实手机，未 ADB/Fastboot，
> 未刷写/写分区/改 GPT·槽位，未重锁，未改 AVB/verity，
> 未上传敏感数据，未改共享看板（本线唯一新增文件为本报告）。
> 所有 FD/img/内核产物 UNVERIFIED、禁止刷写；探针 NO-GO 不变。
> 计数/哈希引用均带时点，并行落盘可使登记再次漂移（R-072）；
> 研究包现行指针以 EVIDENCE_INDEX 最新登记为准。

## 0. 一页结论

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI
  （RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性
  fragment + 原厂 vendor modules → NixOS 最小系统（L0 冻结）
  → 独立 ESP+linux 双系统 → 桌面门序 G1..G6。未跨：
  ① 候选 symvers CRC + protected 交集；
  ② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。
- **V14 后无实质增量、无门禁跨越**：增量为对账回填看板
  （IV）、路线/驱动 V11（IU）、风险/决策 V12（IZ）、
  一致性 V13（JB，核心路线无新冲突）、简报 V14（JA）、
  索引补收 V13（IT）、研究包 329 条目登记同步（IY），
  均为登记层；登记层完成度不得折算为 KMI/恢复/探针进度。
- **关键路径仍无结果**：约 12:24 CST 本线实查
  `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项，
  无 symvers、无 protected/unprotected 两表），
  不得预称 KMI 通过，签名三选一不得默认。

## 1. V14 后增量（登记层）

- **对账口径回填完成**：369 token 对账结论已回填
  PROJECT_STATUS/TASK_BOARD/DRIVER_MATRIX/RISK_REGISTER
  （IV）与路线/主线/驱动 V11（IU）、风险/决策 V12（IZ），
  取代「369 token 求交未做」旧表述。判定维持
  `INTERSECTION_DONE_SUPPLY_UNCLOSED`：SUPPLIED 23 /
  AMBIG 0 / MISSING 323 / TEMPLATE-INST 10 /
  PERSIST-ONLY 2 / OUT-OF-SCOPE 11，onyx 子集 11/1/37，
  27 件预期独立镜像不得宣称真缺失，aw882xx PID
  monitor 八件全无为新未决（L0 静默不受影响）；
  独立镜像成员清单+重跑求交、`.mdt` 枚举、PID 供给源、
  RTP 映射、三处分叉未做，**R-070 不关闭**，
  供给存在 ≠ 运行时加载。
- **一致性 V13（JB）**：核心路线无新冲突，探针 NO-GO
  不变；回归口径以 IE 约 12:21–12:22 CST 全套实跑
  **80/0/9**、链接 1298/0 为准（9 SKIP 不折入 PASS），
  取代 HN 79/1/9；证据哈希 54/1/1→55/0/1 往返
  即 R-072 结构证据，55/0/1 仅 IY 同步后窗口口径，
  引用须带时点。
- **登记同步与索引**：IY 将研究包登记同步至 IO 包
  329 条目 / 11,280,999 B / SHA256 `2940ef89…f85`
  （本线约 12:24 CST 复算大小与哈希前缀一致），
  收尾证据哈希 55/0/1；IT 索引补收 V13 收对账专文、
  阶段 V13/V14、简报 V13、一致性 V12 与对账脚本，
  终局仍有并行新文件待下一轮补收。manifest/对账本体
  未入研究包，入包口径待集成线定版；同卷快照
  不满足异地门禁，firmware 专有内容排除。
- **供给清单口径维持**：本线复算
  `firmware/vendor-odm-manifest.tsv` 719,991 B，
  与 GI 登记一致（6,196 行、SHA256 `ee15659f…e3ae`）；
  风险仍至少 72 条，最高残余集合不变，
  ②★备份+异地为当前唯一需用户拍板项。

## 2. 执行中事项（未出结果，不得预称）

- **ACK 候选构建**：stock + fragment 两版进行中，
  候选目录仍空。关闭标准不变：两版 symvers 分别对
  3905 必需集 CRC 全等 + protected/unprotected 两表
  条数及与 4189 unsigned + 351 降级 signed 导出的
  交集入档（R-064 残余高）；fragment 7 新增 + 1 pin，
  TMPFS 两项 mismatch 时去项二分；失败/OOM/mismatch
  如实报阻塞，不静默换基线。
- **hashtree 真实六分区**（EC 执行中）：约 12:24 CST
  本线实查 `firmware/scratch-hashtree/super.img`
  10,196,658,420 B 且大小稳定，但未见全六分区
  结果登记；大小稳定不构成证据，hashtree 仍记
  **2/8**，FEC 未验；部分文件不得作对账输入，
  仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，
  子集/INCOMPLETE/FAIL 不关闭 G-D5，禁用降级开关不变。
- **独立镜像供给清单**：NON-HLOS/BTFM/MODEM-FW/dspso
  成员清单与重跑求交进行中，未出结果前 R-070
  不关闭；L0/L1 静默不变，scratch 中间物不分发、
  不进研究包。
- **dropbear 终版**：逻辑面关闭至上限
  `SMOKE_LOGIC_ONLY`（SMK-10 BLOCKED），pin aarch64
  （S-C 身份/运行）+ busybox 真件 + 真实唯一钥源
  未关闭，T5 不得提前记 PASS，R-071 推进未关闭。

## 3. 未跨之门与红线（不变）

- **官改/super**：7.5 GiB 声明域成因收窄为官改重建
  LP metadata（具体环节未证），官方同版本样本基线维持；
  不证明逐字节等同 U1，3.5 GiB 尾部与声明域余量仍禁用
  （R-066），R-004 不整体关闭，OTA 单独评估
  （L-006 未关闭），★备份/异地门禁不豁免，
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
  禁用补丁、区段哈希本机采集、dropbear pin aarch64 终版。
- 不得宣称：候选 KMI 已过、UEFI 已在真机执行、任一
  Linux 驱动可用、恢复骨干已成立、采集包/哈希/同卷
  快照等于备份、super 尾部可用、官改等于逐字节等同
  官方、manifest 落盘或对账完成等于供给闭包、
  vendor/odm 表内不存在等于真缺失（MISSING 仅限
  vendor/odm 范围）、hashtree scratch 大小稳定等于
  8/8、dropbear 逻辑冒烟等于 T5/SSH 就绪、staging
  合成等于登录可用、Mesa checker 等于渲染验证、
  OTA 工具就绪等于 L-006 关闭、静态回归/证据哈希
  等于启动验证、登记同步等于门禁跨越、generation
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
与登记、独立镜像成员清单与重跑求交、dropbear pin
aarch64 身份核查、索引补收、证据登记终局同步与
研究包再滚动（集成批同批同步，避免共享看板并发）。
每步互不替代，本报告不授权任何设备动作。
