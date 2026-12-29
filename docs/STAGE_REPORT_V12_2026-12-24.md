# ONYX-LINUX 阶段报告 V12（2026-12-24 约 12:20 Asia/Shanghai，并行 IH）

> 承接 [阶段报告 V11](STAGE_REPORT_V11_2026-12-24.md)（约 12:19 CST）
> 与 [简报 V11](BRIEFING_V11_2026-12-24.md)、
> [一致性审计 V10](audit/CONSISTENCY_V10_2026-12-24.md)。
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
- **V11 后唯一实质增量：全量 vendor/odm manifest 落盘**
  （GI，见 §1）；其余为看板回填、索引补收、研究包再滚动
  与回归实跑等登记层工作。**无门禁跨越**，登记层完成度
  不得折算为 KMI/供给闭包/恢复/探针进度。
- **关键路径仍无结果**：约 12:20 CST 本线实查
  `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项，
  无 symvers、无 protected/unprotected 两表），
  不得预称 KMI 通过，签名三选一不得默认。

## 1. V11 后增量

- **全量供给清单落盘（GI）**：`firmware/vendor-odm-manifest.tsv`
  本线复算 719,991 B、6,196 行（表头+6,195 条）、
  SHA256 `ee15659f…e3ae`，与 GI 登记一致
  （vendor_a 4,033 / odm_a 2,162；file 5,495 / dir 385 /
  symlink 315）。音频子清单 370/370 命中被全量覆盖；
  跨源同路径 18 个、14 个哈希不一致，禁止默认 odm 覆盖。
  抽查在表：`gen80600_gmu.bin`、`aw882xx_acf.bin`、
  `sipa.bin`、wcn7750 ini；不在 vendor/odm 表内：
  `bd_o10u.elf`、`ornbtfw10.mbn`/`ornnv10.bin`、`hmt*`
  ——供给应在独立镜像/persist，**不得宣称 MISSING**。
  **manifest 存在 ≠ 供给闭包，R-070 残余中不变**：
  369 token 求交、NON-HLOS/BTFM/MODEM-FW/dspso 成员清单、
  `.mdt` 枚举、反向表、三处分叉定版未做（对账线进行中）；
  供给存在 ≠ 运行时加载；manifest 在 `firmware/` 下，
  是否入研究包待集成线定版（本轮研究包按既定排除口径未收）。
  此口径取代 V11 及更早「manifest 仍不存在」表述。
- **看板/索引回填**：IA 状态 V11、IB 索引补收 V11
  （约 12:19 CST 范围内 243 文件、补收 4 项）、
  ID manifest 回填驱动矩阵/构建/SBOM/风险（R-070 重估，
  未新增编号，风险仍至少 72 条），均 append-only、
  历史前缀不变。路线、双轨/M0–M7、L0 冻结、决策队列
  五步全部不变，②★备份+异地为当前唯一需用户拍板项，
  队列/回复模板不产生设备授权。
- **研究包再滚动（HX）**：`onyx-linux-research-2026-12-24.tar.gz`
  本线复算 11,248,506 B、**324 条目**、
  SHA256 `468ad3e5…22e98`，解包校验 324/324 OK，
  较 HG/V10 版（316 条目）新增 8、删除 0；
  **原子落盘**（临时文件校验后 `os.replace` 改名），
  消除此前重打包短暂 0 B 竞写窗口。同卷快照不满足
  异地门禁，firmware 专有内容排除口径不变（仅 5 个
  元数据文件，无 `.ko`/`.tgz`），快照后新文件不在包内；
  登记哈希同步留集成线，指针以 EVIDENCE_INDEX 为准。
- **回归实跑（HN）**：约 12:18–12:19 CST 全套
  **79 pass / 1 fail / 9 skip**、相对链接 1229/0；
  唯一 FAIL 为证据哈希登记漂移（跑内 54/1/1，其后
  滚动至 53/2/1、52/3/1），非功能检查失败。
  80/0/9（GR 约 12:13–12:14 CST）仅在登记同步窗口
  成立，引用须带时点；R-072 不关闭，须集成批终局同步。
  静态/合成 PASS 不是构建/启动/KMI/恢复/真机验证。
- **一致性 V10**：核心路线无新冲突、探针 NO-GO 不变，
  登记漂移复发与看板版本号错位已登记（引用须带
  文件+版本+时点）。

## 2. 执行中事项（未出结果，不得预称）

- **ACK 候选构建**：stock + fragment 两版进行中，
  候选目录仍空。关闭标准不变：两版 symvers 分别对
  3905 必需集 CRC 全等 + protected/unprotected 两表
  条数及与 4189 unsigned + 351 降级 signed 导出的
  交集入档（R-064 残余高）；fragment 7 新增 + 1 pin，
  TMPFS 两项 mismatch 时去项二分；失败/OOM/mismatch
  如实报阻塞，不静默换基线。
- **hashtree 真实六分区**（EC 执行中）：约 12:20 CST
  本线实查 `firmware/scratch-hashtree/super.img`
  9,696,040,448 B 仍在增长，未出结果，hashtree 仍记
  **2/8**，FEC 未验；部分文件不得作对账输入，
  仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，
  子集/INCOMPLETE/FAIL 不关闭 G-D5，禁用降级开关不变。
- **供给对账**：369 token 求交与独立镜像成员清单
  进行中，未出结果前 R-070 不关闭；L0/L1 静默不变，
  scratch 中间物不分发、不进研究包。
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
  官方、manifest 落盘等于供给闭包、表内不存在等于
  MISSING、hashtree 已 8/8、dropbear 逻辑冒烟等于
  T5/SSH 就绪、staging 合成等于登录可用、Mesa checker
  等于渲染验证、OTA 工具就绪等于 L-006 关闭、静态
  回归等于启动验证、登记同步等于门禁跨越、
  generation 回滚恢复 Android。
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
与登记、369 token 供给对账、dropbear pin aarch64
身份核查、证据登记终局同步与研究包再滚动（集成批
同批同步，避免共享看板并发）。每步互不替代，
本报告不授权任何设备动作。
