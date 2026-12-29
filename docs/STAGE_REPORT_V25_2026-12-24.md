# ONYX-LINUX 阶段报告 V25（2026-12-24 约 13:52 Asia/Shanghai，并行 NW）

> 承接 [阶段报告 V24](STAGE_REPORT_V24_2026-12-24.md)（约 13:06 CST，
> 212 行，SHA256 `af629daf…c211`，本线复算一致）与
> [简报 V24](BRIEFING_V24_2026-12-24.md)（79 行，`66982859…c50c`）。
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
  **V24 后增量集中在恢复证据收尾与登记层全绿窗口，
  均未跨门**。
- **关键路径出现失败件、仍无合格结果（本线实查）**：
  约 13:52 CST `artifacts/kmi-candidate-2026-12-24/`
  不再为空，而是 **5 项**，其中 4 项文件名明示
  `stock-btfoff-INVALID`（Module.symvers、config、
  compare3905 与 kmi-check 两份 JSON），另 1 项为
  `vendor-only-exports.symvers`（4189 行）；**无
  protected/unprotected 两表**。INVALID 件对 3905
  必需集仅 matched 934、mismatch 2971、missing 0；
  kmi-check 判定 `FAIL`（3191 CRC mismatch + 3 missing）。
  该批只能作失败归因材料，**不得预称 KMI 通过**，
  签名三选一不得默认，门①未跨（见 §1）。
- **包内 CRC/MD5 一半判定可关闭（LU）**：同版官方包
  `crclist` **42/42 PASS**、`sparsecrclist` **5/5 PASS**，
  包内**无 MD5 清单**（MD5 一半以「清单不存在」定版，
  不得宣称 MD5 已验）。与 EC hashtree 8/8 合并，
  **G-D5 另一半可关闭、G-D5 可记关闭**（回填由集成线
  append-only 执行，本报告不改看板）；FEC 仍抽样级、
  `fec_verified=false` 不变，恢复骨干仍未成立。
- **一致性 V22（NR）**：核心路线无新冲突，V21 最大
  口径差（T5/FEC 回填不对称）已由 NM 九文件回填关闭；
  新最大口径差为蓝牙八轨/Haptics XML 增量未入
  DRIVER/TASK/PROJECT 最新段（看板低估进展、
  非放大宣称），回归口径看板滞后留集成批。
- **登记层全绿窗口（NS/NT）**：登记同步后静态回归
  **103 pass / 0 fail / 16 skip**（total 119），
  相对链接 1979/0，证据哈希 **60/0/1**；研究包
  NQ **441 条目** / 11,687,061 B / SHA256
  `201e4896…1276`（本线复算条目、大小与哈希一致），
  同卷不满足异地，R-072 结构未关闭。

## 1. V24 后实质增量（主机侧，均未跨门）

- **包内 CRC/MD5 清单核查（LU）**：主机侧只读，
  未运行包内任何脚本（生成/线刷脚本仅纯文本读语义）。
  单遍流式读同版官方国行 Fastboot 包
  `OS3.0.303.0.WOLCNXM`：109 成员/107 文件、解压合计
  12,815,288,197 B，逐文件大小+CRC32+MD5+SHA256。
  `crclist` 42 条整文件标准 CRC32 逐项全等；
  分区→文件映射转录自生成器字典并与 rawprogram0..5
  label 交叉核对零冲突。`sparsecrclist` 按生成器
  py2 语义 py3 等价复刻（展开数据 CRC、768 MiB
  下载记账切分）：super 14/14、userdata 3/3、
  rescue/metadata/vm-bootsys 各 1/1 分段 CRC 全等。
  109 成员无 `md5sum.xml`，只有生成器
  `flash_gen_md5_list.py`，故 MD5 一半以清单不存在
  定版；全 107 文件自算 MD5/SHA256 仅作自有对照，
  不是包内清单验证。覆盖边界：`images/` 98 文件
  清单覆盖 47 件，未覆盖 51 件，CRC 清单是线刷
  校验子集非全包清单。**判定**：EC hashtree 8/8
  （样本内部）+ LU CRC 42/42、sparse 5/5 + MD5
  清单不存在，**G-D5 可记关闭**；CRC 全等只证
  包内部自洽，不证来源/U1/ARB/信任根/FEC/可刷，
  设备侧 CRC 校验行为未实证。见
  [PACKAGE_CRC_MD5_LU](recovery/PACKAGE_CRC_MD5_LU_2026-12-24.md)
  （SHA256 `4bcb6321…3938`，本线复算一致）与
  `scripts/check-package-crc-md5.py`（374 行，
  `200d68ac…f309`，合成自测 9/9）。
- **候选目录失败件（本线实查，归因以构建线报告为准）**：
  5 项落盘于约 13:22–13:24 CST。INVALID symvers
  4180 行；compare3905：candidate 4180、required
  3905、matched **934**、mismatch **2971**、missing 0；
  kmi-check：925 模块、required 6344、matched 3150、
  crc_mismatch **3191**、missing **3**，判定 `FAIL`。
  文件名 `btfoff-INVALID` 与 config 中无 BTF 配置项
  相符，但本报告不代替构建线作根因定版；无论根因，
  该批不满足关闭标准（stock/fragment 两版 symvers
  分别对 3905 必需集 CRC 全等 + protected/
  unprotected 两表及交集入档），**门①未跨**，
  R-064 残余高不变。失败/OOM/mismatch 如实报阻塞，
  不静默换基线；TMPFS 两项处置仍待合格 symvers
  冻结后判定。
- **一致性 V22（NR）**：约 13:10 CST 只读审计
  （65 行，SHA256 `a8468426…5ae`，本线复算一致），
  核心路线无新冲突，三门无一跨越；V21-05/06
  （T5/FEC 回填）已关闭，NO 索引补收 V22 至
  355 文件 0 未提及。审计中包指针由 MZ 429 更新为
  NQ 441；证据哈希本线复跑 59/1/1（唯一 FAIL 为
  DRIVER_MATRIX 登记漂移，其后 NS/NT 已同步）。
  新清单 V22-01..07，最大口径差 V22-05 为
  **蓝牙/振动增量回填不对称**：LR/NL 八轨填表与
  LB Haptics XML 阴性结论已入 V24/索引/研究包，
  但 DRIVER_MATRIX 最新实质段仍述「电压轨 TODO
  未填」、PROJECT/TASK 对八轨/LB 0 命中；现行口径
  以 LR/NL/LB 原文为准（load 暂记 0、TODO 阻塞
  构建启用、草案未应用未构建；KD 维持
  `RENAMED-CANDIDATE`、R-070 6/7 未满足）。
  V22-06 回归口径看板滞后（仍引 99/0/14）。
  见 [CONSISTENCY_V22](audit/CONSISTENCY_V22_2026-12-24.md)。
- **回归登记同步复跑（NS）**：开工证据哈希 59/1/1，
  唯一 FAIL 为 NI+NM 追加 DRIVER_MATRIX 致登记漂移；
  同步登记后证据哈希 **60 PASS / 0 FAIL / 1 SKIP**
  （唯一 SKIP 为 SKIP-LARGE 专有固件包未复算，
  不折入 PASS）。全套静态回归约 13:08–13:10 CST
  rc=0：**103/0/16**（total 119），相对链接
  **1979/0**，batch8 三自测（package-crc-md5 9/9、
  bt-vreg-dt 10/10、avb-fec-sampled 6/6）与
  `dropbear-pin:real-manifest` 全 PASS。取代 NG
  102/1/16 为现行时点口径；静态/合成 PASS 非
  构建/启动/KMI/恢复/真机验证，R-072 不关闭。
- **研究包 NQ 与登记同步（NT）**：快照 13:08:36 CST，
  **441 条目**（MZ 429，+12/-0：简报/阶段 V23+V24、
  一致性 V21、LB、ND、MX、LX 文档+JSON 等），
  11,687,061 B，SHA256 `201e4896…1276`，解包
  441/441 OK，根包与备份副本逐字节相同，MZ 原件
  保留。NT 同步 EVIDENCE/RESEARCH/CHANGELOG 登记
  （旧前缀保留），收尾证据哈希 60/0/1。排除口径
  不变：专有 `firmware/` 仅五件元数据，`tools/`、
  pin 产物树不入包，manifest/对账表入包口径仍待
  显式定版；同卷快照不满足异地门禁，快照后文件
  （含 LU 文档与本报告）不在包内。

## 2. 执行中事项（未出结果，不得预称）

- **ACK 候选构建（合格版）**：INVALID 失败件已落盘，
  合格 stock/fragment symvers 与 protected 两表
  仍缺。关闭标准不变：两版 symvers 分别对 3905
  必需集 CRC 全等 + protected/unprotected 两表
  条数及与 4189 unsigned + 351 降级 signed 导出
  交集入档（R-064 残余高）；TMPFS 两项 mismatch
  时去项二分；不静默换基线/config。
- **集成回填**：G-D5 关闭口径、蓝牙/振动段
  （V22-05）、回归 103/0/16 口径（V22-06）、
  索引补收 V22 审计与 LU 后新文件，均留集成线
  append-only；本报告落盘后登记将再漂移（R-072）。
- **待拍板未代选**：签名三选一、SiPolicy A/B、
  pstore 三选一（选项 1 仅推荐）、Mesa M0 A/B、
  LSM 定版 A/B/C（MR 建议 A，已入决策队列 V7）；
  另 FEC 全量验证是否投入向量化/C 实现、
  manifest/对账表入包口径，均待显式定版。

## 3. 未跨之门与红线（不变）

- **官改/super**：7.5 GiB 声明域成因收窄为官改重建
  LP metadata，官方同版本样本基线维持；不证明
  逐字节等同 U1，3.5 GiB 尾部与声明域余量仍禁用
  （R-066），R-004 不整体关闭，OTA 单独评估
  （L-006 未关闭），「不必在意」不构成授权。
- **★备份/探针**：整镜像、GPT 快照、NV 加密异地、
  userdata 文件级、异地快照仍缺，采集包哈希、
  合成演练与同卷研究包均不替代；探针 P-01..P-22
  且 P-05M、SiPolicy/pstore/LSM 定版、当天复测时变项、
  风险接受、绑哈希单独授权仍缺，**NO-GO 不变**，
  R-001 属性伪装纪律不变。
- **恢复骨干仍未成立**：官方 Fastboot 包文件级就绪
  + hashtree 8/8 + FEC 抽样级 + CRC 清单全等
  （G-D5 可记关闭）≠ 恢复成立；`fec_verified=false`
  不变、未抽 99.92% 码字未验证，设备 ARB/U1 未验，
  第三方 Recovery 仅辅助。风险仍至少 **72 条**，
  ②★备份+异地为当前唯一需用户拍板项；
  R-070 仍 6/7 未满足，R-071 版本门子项关闭、
  运行时残余保留。

## 4. 不得宣称清单（增补）

- 不得宣称：候选 KMI 已过（现只有 INVALID 失败件，
  934/3905、kmi-check FAIL）、UEFI 已在真机执行、
  任一 Linux 驱动可用、恢复骨干已成立、
  G-D5 关闭等于全量 FEC 有效或可刷
  （`fec_verified=false` 不变）、CRC 清单全等等于
  来源可信/U1/ARB 已证、MD5 已验（清单不存在）、
  供给 48/8/288 等于供给闭包（R-070 未满）、
  mdt 分段完整等于远程处理器可拉起、
  蓝牙八轨填表等于 btqca 可构建启用
  （load/关断/clock 语义仍阻塞，草案未应用）、
  Haptics XML 阴性等于 RTP 映射闭合、
  ACF 内嵌等于扬声器保护生效、
  flake 求值等于构建/UKI/登录可用、
  **`SMOKE_PASS_T5` 等于 stage1 SSH 就绪**
  （真实唯一钥源、T4 derivation、闭包裁剪/
  32 MiB 对照、设备通道均未关闭）、
  qemu 登录等于 ACK 内核/gadget/NSS 已证、
  `lsm=` 默认无害或 SELinux 形态已定版、
  打包器默认 require 等于真实钥已注入、
  闭源 DXE 分级等于整机零写入已证、
  SFN 扫描 PASS 等于任一真实卷干净、
  回归 103/0/16 或证据 60/0/1 等于门禁跨越、
  generation 回滚恢复 Android。
- 等单独授权：★备份采集+异地、RAM-only 探针、
  第三方 ROM/REC 刷写、一切 GPT/分区/槽位/刷写实施。

## 5. 决策队列与下一步（顺序不变）

1. 候选构建合格版结果 → symvers/protected 交集 → 签名三选一定版；
2. ★备份采集 + 异地快照授权（当前唯一需用户拍板项）；
3. RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore/LSM
   先行定版，当天复测时变项）；
4. 第三方 ROM/REC 刷写与 Linux 划区先后；
5. 存储布局/GPT 实施（最后，单独授权）。

主机侧可继续并行：候选失败归因与合格版集成、
G-D5/蓝牙/振动/回归口径回填与索引补收、
R-070 剩余项、staging 接线批（LD_LIBRARY_PATH
透传处置、闭包裁剪）、终局登记同步与研究包再滚动。
每步互不替代，本报告不授权任何设备动作。
