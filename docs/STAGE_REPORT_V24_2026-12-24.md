# ONYX-LINUX 阶段报告 V24（2026-12-24 约 13:06 Asia/Shanghai，并行 NN）

> 承接 [阶段报告 V23](STAGE_REPORT_V23_2026-12-24.md)（约 13:00 CST，
> 204 行，SHA256 `8f489d14…5a0`，本线复算一致）与
> [简报 V23](BRIEFING_V23_2026-12-24.md)（84 行，`b3ff43fa…f30`）。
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
  **V23 后增量集中在恢复证据与蓝牙草案两处，均未跨门**。
- **关键路径仍无结果（本线实查）**：约 13:06 CST
  `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项，
  无 symvers、无 protected/unprotected 两表），
  不得预称 KMI 通过，签名三选一不得默认。
- **FEC 由未验推进为抽样级实证（LX/NJ）**：8 分区全部
  `PASS_SAMPLED_ONLY`，32,836 / 40,001,536 码字 parity
  逐字节一致、零 mismatch；`fec_verified=false` 不变，
  G-D5 不整体关闭（见 §1）。
- **蓝牙电压轨实测填表（LR/NL）**：dtbo `bt_tuna` 八轨
  实证，btqca 草案由空表填为八轨；load_uA 暂记下游值 0、
  TODO 保留阻塞构建启用，草案仍未应用、未构建。
- **一致性 V21（NK）**：核心路线无新冲突；最大口径差为
  T5 正结论回填不对称（部分看板仍述「非 T5」），
  方向为低估进展、非放大宣称，集成回填执行中。
- **登记层滚动**：SBOM/RECOVERY V13（NH）、路线三件
  V14（NI）；回归第八批接线首跑 **102/1/16**
  （NG，唯一 FAIL 为登记漂移）；研究包仍 MZ
  **429 条目** / 11,576,456 B / SHA256 `272fd0cc…d8`
  （本线复算条目、大小与哈希一致），同卷不满足异地。

## 1. V23 后实质增量（主机侧，均未跨门）

- **FEC 真实抽样（LX）+ 七文件回填（NJ）**：种子
  `20261224`，每分区 4,096 种子随机 + 确定性边界层
  （实际 4,101–4,105/分区），6 super 分区经 sparse
  extent 读、2 dlkm 读独立 img；每分区 FEC 区全量
  重哈希与 EC checkpoint `fec_sha256` 8/8 相等
  （输入绑定），exit 0、520.9 s。8 分区全部
  `PASS_SAMPLED_ONLY`，合计 **32,836 / 40,001,536**
  码字 parity 一致、零 mismatch，证明 LJ 公开格式
  模型（交织/parity 字节序/覆盖区=image+tree）与
  同版本官方样本生成端一致，样本 FEC 内容真实可
  复算、非随机填充。NJ append-only 回填
  VBMETA_CHAIN §9、RECOVERY_DRILL §8、RECOVERY/
  PROJECT/TASK/EVIDENCE/CHANGELOG，登记 LX 三件
  全哈希。**边界**：未抽 99.92% 码字未验证
  （每分区 n≈4,096 对 0.1% 坏码字检出率约 98.3%），
  `fec_verified=false` 不置真；纠错恢复未对真实
  字节演练，全量验证需向量化/C 实现属决策事项；
  G-D5 hashtree 部分已关闭、FEC 仅抽样级、
  CRC/MD5 半以 LU 判定为准，**G-D5 不整体关闭**，
  恢复骨干仍未成立。见
  [AVB_FEC_SAMPLED_LX](recovery/AVB_FEC_SAMPLED_LX_2026-12-24.md)。
- **蓝牙电压轨审计（LR）**：同版本官方样本实证
  （U1 未证）——蓝牙节点在 dtbo `fragment@64` 的
  `bt_tuna`，`compatible="qcom,wcn7750-bt"` 与 LL
  拟新增一致；DT 只供**八轨**（`bt-vdd-io` L3G
  固定 1.8V、`aon/rfacmn/dig` 共用 S3B、`rfa-0p8`
  L6K、`rfa1` S1B、`rfa2` S2B、`ipa-2p2` S1G），
  第九轨 `bt-vdd-asd` 无 supply 且 btpower 缺失
  容忍；轨集与上游 6750/7850 实测不同，禁止整表
  照抄由未知升级为实测不同。GPIO：BT_EN/FMD clk
  在 pm8550vs、SW_CTRL/WL reset 在 tlmm；时钟
  `bt_rf_clk1` 非 susclk 形态；UART `qup_uart@898000`
  无 bluetooth 子节点，oper speed 与 BD 地址来源
  仍未知。见
  [BT_VREG_DT_LR](hardware/BT_VREG_DT_LR_2026-12-24.md)
  （136 行，SHA256 `b1e50a79…8fdc`，本线复算一致）。
- **btqca 草案填轨（NL）**：草案 301→353 行
  （SHA256 `0c4f702d…586`，本线复算一致），
  `qca_soc_data_wcn7750` 填为实测八轨
  `vddio/vddaon/vddrfacmn/vdddig/vddrfa0p8/
  vddrfa1/vddrfa2/vddipa2p2`、`num_vregs=8`，
  binding 同步新增三 supply 属性、allOf required
  扩展为 enable/swctrl + 八轨；diff 由 ACK 基线
  副本重新生成，`git apply --check` 与 roundtrip
  通过，checker 自测 **9/9**（含 rail-dropped/
  asd-copied/load-invented 变异负例）。
  **load_uA 八轨暂记下游值 0** 并注释非上游 RPMh
  投票，`TODO(onyx/NL)` 保留阻塞构建启用；
  `regulator_set_load(0)` 行为、retention/fmd
  关断对应、bt_rf_clk1≠susclk、UART/BD 地址
  仍未定。草案未应用、未构建，L2 蓝牙、
  hmt20 禁用不变。见
  [btqca-wcn7750-orn](../patches-draft/btqca-wcn7750-orn.md)。
- **一致性 V21（NK）**：约 13:04 CST 只读审计
  （65 行，SHA256 `708c7402…ced`），核心路线无
  新冲突，三门无一跨越；V20 最大口径差大部关闭；
  新清单 V21-01..07，最大口径差为 **T5 回填
  不对称**——`SMOKE_PASS_T5` 已入 SBOM/路线三件/
  RECOVERY/V23，但 PROJECT/TASK/BUILD/DECISION/
  RISK 最新段仍述「非 T5、runtime 未跑」；FEC
  口径在 BUILD/SBOM/路线三件滞后于 LX/NJ；
  索引对 V23 两件与 LX 文档 0 命中。证据哈希
  复跑 **58 PASS / 2 FAIL / 1 SKIP**（total 61），
  两 FAIL 为 NI/NG 追加的预期登记漂移，R-072
  不关闭。见
  [CONSISTENCY_V21](audit/CONSISTENCY_V21_2026-12-24.md)。
- **看板滚动（NH/NI）**：SBOM §20 V13、RECOVERY
  V13（NH）与 ROADMAP/MAINLINE §19/DRIVER §21
  V14（NI）append-only 回填登录链 T5、busybox、
  MV、LSM、mdt 与 MZ 包指针；路线/关键路径/
  双轨 M0–M7/L0 冻结/三门/决策五步全部不变，
  工时不下调，M1 静态级、M2–M5 未达成。
  两线落盘于 LX 报告前后，FEC 口径滞后已由
  NK V21-06 登记，留集成批。
- **回归接线第八批（NG）**：新增 6 条 record
  （LU 包内 CRC/MD5 自测 6/6、LR bt-vreg 自测
  10/10、LX FEC 抽样自测 6/6，各真实样本项记
  SKIP 不自动进回归），`dropbear-pin:real-manifest`
  升级为 manifest 存在时实跑（要求判定恰为
  `SC_IDENTITY_READY_RUNTIME_ASSERTED`，校验器
  本身不宣称 T5）。首跑约 13:02–13:05 CST
  **102 pass / 1 fail / 16 skip**（total 119），
  相对链接 1918/0，唯一 FAIL 为证据登记漂移
  （NI 追加 + NG 本线接线，后者已同批同步）。
  取代 LV/MS 99/0/14 为现行时点口径，SKIP
  不折入 PASS，R-072 不关闭。见
  [CI_STATIC_CHECKS](ci/CI_STATIC_CHECKS.md) NG 节。

## 2. 执行中事项（未出结果，不得预称）

- **ACK 候选构建**：候选目录仍空。关闭标准不变：
  stock/fragment 两版 symvers 分别对 3905 必需集
  CRC 全等 + protected/unprotected 两表条数及与
  4189 unsigned + 351 降级 signed 导出交集入档
  （R-064 残余高）；TMPFS 两项 mismatch 时去项二分；
  失败/OOM/mismatch 如实报阻塞，不静默换基线。
- **Haptics XML 解析（LB）、包内 CRC/MD5 清单
  （LU 真实包判定）、T5/FEC 看板回填（NM）**：
  均在并行线执行中，未出最终结果，相关风险
  不关闭；LU 自测已由 NG 接入回归，真实约
  10.8 GB 专有 tgz 复算判定以 LU 报告为准，
  包内脚本永不执行。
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
  + hashtree 8/8 + FEC 抽样级 ≠ 恢复成立，
  CRC/MD5 半未关，设备 ARB/U1 未验，第三方
  Recovery 仅辅助。风险仍至少 **72 条**，
  ②★备份+异地为当前唯一需用户拍板项；
  R-070 仍 6/7 未满足，R-071 版本门子项关闭、
  运行时残余保留。

## 4. 不得宣称清单（增补）

- 不得宣称：候选 KMI 已过、UEFI 已在真机执行、
  任一 Linux 驱动可用、恢复骨干已成立、
  hashtree 8/8 或 FEC 抽样等于全量 FEC 有效
  或可刷（`fec_verified=false` 不变）、
  供给 48/8/288 等于供给闭包（R-070 未满）、
  mdt 分段完整等于远程处理器可拉起、
  蓝牙八轨填表等于 btqca 可构建启用
  （load/关断/clock 语义仍阻塞，草案未应用）、
  ACF 内嵌等于扬声器保护生效、
  flake 求值等于构建/UKI/登录可用、
  **`SMOKE_PASS_T5` 等于 stage1 SSH 就绪**
  （真实唯一钥源、T4 derivation、闭包裁剪/
  32 MiB 对照、设备通道均未关闭）、
  qemu 登录等于 ACK 内核/gadget/NSS 已证、
  busybox applet 存在/语法冒烟等于真机可用、
  `lsm=` 默认无害或 SELinux 形态已定版、
  打包器默认 require 等于真实钥已注入、
  闭源 DXE 分级等于整机零写入已证、
  SFN 扫描 PASS 等于任一真实卷干净、
  回归 102/1/16 等于门禁跨越、
  generation 回滚恢复 Android。
- 等单独授权：★备份采集+异地、RAM-only 探针、
  第三方 ROM/REC 刷写、一切 GPT/分区/槽位/刷写实施。

## 5. 决策队列与下一步（顺序不变）

1. 候选构建结果 → symvers/protected 交集 → 签名三选一定版；
2. ★备份采集 + 异地快照授权（当前唯一需用户拍板项）；
3. RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore/LSM
   先行定版，当天复测时变项）；
4. 第三方 ROM/REC 刷写与 Linux 划区先后；
5. 存储布局/GPT 实施（最后，单独授权）。

主机侧可继续并行：候选结果集成、LU/LB 收尾、
T5/FEC 回填与索引补收、R-070 剩余项、staging
接线批（LD_LIBRARY_PATH 透传处置、闭包裁剪）、
终局登记同步与研究包再滚动。
每步互不替代，本报告不授权任何设备动作。
