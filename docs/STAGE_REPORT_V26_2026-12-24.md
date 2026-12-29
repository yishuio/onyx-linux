# ONYX-LINUX 阶段报告 V26（2026-12-24 约 20:16 Asia/Shanghai，并行 OA）

> 承接 [阶段报告 V25](STAGE_REPORT_V25_2026-12-24.md)（NW，
> 约 13:52 CST，216 行，SHA256 `b16b8a9a…6e97`，
> 本线复算一致）。主机侧汇总 only：未连接/操作真实
> 手机，未 ADB/Fastboot，未刷写/写分区/改 GPT·槽位，
> 未重锁，未改 AVB/verity，未上传敏感数据，未改共享
> 看板（本线唯一新增文件为本报告）。所有 FD/img/内核
> 产物 UNVERIFIED、禁止刷写；探针 NO-GO 不变。
> 计数/哈希引用均带时点，并行落盘可使登记再次漂移
> （R-072）；研究包现行指针以 EVIDENCE_INDEX 最新
> 登记为准。

## 0. 一页结论

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI
  （RAM-only 优先）→ ACK r15 精确基线自建 GKI +
  布局中性 fragment + 原厂 vendor modules → NixOS
  最小系统（L0 冻结）→ 独立 ESP+linux 双系统 →
  桌面门序 G1..G6。未跨：① 候选 symvers CRC +
  protected 交集；② ★备份整镜像 + 异地快照；
  ③ 绑镜像哈希的探针单独授权。**V25 后关键路径
  取得实质进展但仍未跨门①**。
- **ACK 候选构建完成，判定 FAIL-5（工具链口径）**：
  stock 与 stock+fragment 两版（BTF 开）对 3905
  必需集均 **matched 3900 / mismatch 5 / missing 0**，
  kmi-check（925 .ko、6344 符号）均 matched 6339 /
  mismatch 5 / missing 0。残余 5 个全为 icc 导出
  （`devm_of_icc_get`、`icc_put`、`icc_set_bw`、
  `icc_set_tag`、`of_icc_get`），根因为 counted_by
  工具链差异（见 §1）。**不得称 KMI PASS**，
  protected 交集与签名三选一仍未关闭，门①未跨。
- **fragment layout-neutral 实证**：fragment 版
  symvers 相对 stock 版 0 个符号删除/CRC 变化，
  仅新增 46 个导出符号（4229 vs 4183），8 项
  fragment 全部存活；TMPFS 两项在此样本上实为
  开启而非 pin no-op，即便如此 CRC 零变化，
  预登记的去 TMPFS 二分处置不再触发。
- **BTF 关口径定版 INVALID**：V25 时点的
  `stock-btfoff-INVALID` 失败件（934/3905）根因
  已定版——关 BTF 使 `__user/__percpu/__rcu` 不再
  展开为 `btf_type_tag` 属性，全树类型声明改变、
  genksyms CRC 大面积变化。BTF 必须与原厂一致
  开启，该批仅作 INVALID 证据保留。
- **V22 口径差回填与 G-D5 关闭已入看板（NU/NV）**，
  索引补收 V23（NX）；研究包指针维持 NQ
  **441 条目** / 11,687,061 B / SHA256
  `201e4896…1276`（本线复算一致），同卷不满足异地。

## 1. V25 后实质增量（主机侧，均未跨门）

- **候选 ACK 构建与 KMI 对比（用户 11:07 CST
  批准）**：基线 ACK `kernel/common`
  `4a507830d8909940399dbc711cc4d0bf54f4069b`
  （tag `android15-6.6-2025-03_r15`），host
  clang/lld 23.1.8，`-j2`，BTF 开，`make modules`
  取 symvers（未链接 BTF 开 Image）。stock 版
  `.config` 与样本差异仅工具链版本串、
  `CONFIG_CC_HAS_COUNTED_BY=y`（新增）与白名单
  路径；TRIM/MODVERSIONS/CFI/BTF/DWARF5 与原厂
  一致。白名单须扩为全部 6344 required imports
  （3905 初版漏 rfkill 3 个 vendor 导入符号），
  扩后 missing=0。两版结果同为 **3900/3905**、
  kmi-check 6339/6344、missing 0，判定
  **FAIL-5**。`module_layout` CRC 两版均与原厂
  一致 `0x4e276f37`。本线实查
  `artifacts/kmi-candidate-2026-12-24/` 现 16 项
  （stock/fragment 两版 symvers/config/JSON、
  INVALID 首试件、vendor-only 导出表等），
  compare3905 两份 JSON 复算与上表一致；
  **仍无 protected/unprotected 两表**。见
  [KMI_CANDIDATE_BUILD](kernel/KMI_CANDIDATE_BUILD_2026-12-24.md)
  （89 行，SHA256 `00291fa3…1fd`，本线复算一致）。
- **残余 5 个 icc mismatch 根因（counted_by）**：
  `struct icc_provider.nodes[] __counted_by(num_nodes)`
  的声明差异。`CONFIG_CC_HAS_COUNTED_BY` 探针要求
  clang ≥19.1.3，原厂 Android clang 18.0.0
  （r510928）为关、host clang23 为开，只影响这
  5 个 icc 导出 CRC，与 fragment 无关（stock 版
  同样存在）。清零路径二选一、均未执行：
  ① 下载并执行原厂工具链 r510928 重建（新 fetched
  代码执行，须用户另行明确批准，预期可清零但
  未实测、不得预设 PASS）；② 强制 counted_by 关
  复刻原厂声明环境重建（def_bool 探针需构建系统
  层处理并全量复核）。在此之前 KMI 门为 FAIL-5，
  R-064 残余高不变。
- **BTF 关首试 INVALID 定版**：`compiler_types.h`
  中 `__user/__percpu/__rcu` 仅在
  `CONFIG_DEBUG_INFO_BTF && CONFIG_PAHOLE_HAS_BTF_TAG`
  时展开为 `btf_type_tag` 属性；关 BTF 改变全树
  类型声明，2971/3905 mismatch、`module_layout`
  亦变。「关 BTF 防 OOM、不影响 CRC」原计划被
  实测推翻；BTF 须与原厂一致开启，pahole 须 1.25。
  INVALID 件保留为证据，不得用作任何通过宣称。
- **看板回填（NU，约 13:51 CST）**：DRIVER_MATRIX/
  TASK_BOARD/PROJECT_STATUS append-only 追加蓝牙
  八轨/振动阴性/回归口径节，关闭一致性 V22
  最大口径差 V22-05/V22-06。口径：LR/NL 八轨
  填表（`num_vregs=8`，binding 新增三属性，
  checker PASS_STATIC_ONLY 自测 9/9），但
  `load_uA` 暂记 0、TODO 阻塞构建启用、草案
  未应用未构建，蓝牙仍 L2/OUT；LB Haptics XML
  阴性，KD 维持 `RENAMED-CANDIDATE`、R-070 6/7
  未满足；回归口径更新为 NS 实跑
  **103/0/16**、链接 1979/0（带时点，R-072
  不关闭）。依据
  [BT_VREG_DT_LR](hardware/BT_VREG_DT_LR_2026-12-24.md)、
  [btqca 草案](../patches-draft/btqca-wcn7750-orn.md)、
  [HAPTICS_XML_LB](hardware/HAPTICS_XML_LB_2026-12-24.md)、
  [CONSISTENCY_V22](audit/CONSISTENCY_V22_2026-12-24.md)。
- **G-D5 关闭回填（NV，约 13:52 CST）**：
  RECOVERY_STATUS append-only 追加 G-D5 关闭节：
  EC hashtree 8/8（样本内部）+ LU `crclist`
  42/42、`sparsecrclist` 5/5 + 包内无 MD5 清单
  定版，**G-D5 记关闭**（样本/包内部自洽级）。
  边界不变：FEC 仅抽样级、`fec_verified=false`
  不变、未抽 99.92% 未验证；不得宣称 MD5 已验；
  CRC 全等不证来源/U1/ARB/信任根/可刷，恢复
  骨干仍未成立。依据
  [PACKAGE_CRC_MD5_LU](recovery/PACKAGE_CRC_MD5_LU_2026-12-24.md)。
- **阶段报告 V25（NW）与索引补收 V23（NX）**：
  V25 汇总 LU/NR/NS/NT 口径（当时候选仅 INVALID
  失败件，现已被 FAIL-5 两版结果取代，V25 该段
  只作时点记录）；NX 盘点 357 文件、补收
  CONSISTENCY_V22 与 PACKAGE_CRC_MD5_LU 并同批
  补收 V25，研究包指针维持 NQ 441 条目口径，
  快照后新文件（含候选构建报告与本报告）不在
  包内，待下一轮滚动与登记同步。

## 2. 执行中事项（未出结果，不得预称）

- **KMI FAIL-5 清零**：r510928 工具链批准或
  counted_by 强制关复核，二选一未定版；清零后
  仍须 protected/unprotected 两表及与 4189
  unsigned + 351 降级 signed 导出交集入档
  （R-064），签名三选一不得默认。CRC 近全等
  仍不等于可加载：protected 导出面、模块签名
  策略、CFI type-id、DT 绑定、运行时 probe
  均未关闭；fragment 干净全量构建复核可选，
  候选 Image（BTF 开）未链接。
- **待拍板未代选**：签名三选一、SiPolicy A/B、
  pstore 三选一（选项 1 仅推荐）、Mesa M0 A/B、
  LSM 定版 A/B/C（MR 建议 A）；另 FEC 全量
  验证投入、manifest/对账表入包口径、r510928
  工具链下载执行批准，均待显式定版。
- **登记层**：本报告与候选构建报告落盘后索引/
  证据登记将再漂移（R-072），研究包待再滚动；
  引用计数须带时点。

## 3. 未跨之门与红线（不变）

- **官改/super**：7.5 GiB 声明域成因收窄为官改
  重建 LP metadata，官方同版本样本基线维持；
  不证明逐字节等同 U1，3.5 GiB 尾部与声明域
  余量仍禁用（R-066），R-004 不整体关闭，OTA
  单独评估（L-006 未关闭），「不必在意」不构成
  授权。
- **★备份/探针**：整镜像、GPT 快照、NV 加密
  异地、userdata 文件级、异地快照仍缺，采集包
  哈希、合成演练与同卷研究包均不替代；探针
  P-01..P-22 且 P-05M、SiPolicy/pstore/LSM
  定版、当天复测时变项、风险接受、绑哈希单独
  授权仍缺，**NO-GO 不变**，R-001 属性伪装
  纪律不变。
- **恢复骨干仍未成立**：官方 Fastboot 包文件级
  就绪 + hashtree 8/8 + FEC 抽样级 + CRC 清单
  全等（G-D5 已记关闭）≠ 恢复成立；
  `fec_verified=false` 不变，设备 ARB/U1 未验，
  第三方 Recovery 仅辅助。风险仍至少 **72 条**，
  ②★备份+异地为当前唯一需用户拍板主项；
  R-070 仍 6/7 未满足，R-071 版本门子项关闭、
  运行时残余保留。

## 4. 不得宣称清单（增补）

- 不得宣称：候选 KMI 已过（现为 FAIL-5，
  3900/3905、kmi-check 6339/6344，残余 5 个
  icc counted_by 差异）、r510928 重建必然清零
  （未实测）、fragment layout-neutral 等于
  vendor 模块可加载（protected/签名/CFI/运行时
  未关闭）、关 BTF 不影响 CRC（已实测推翻，
  INVALID 件不得用作通过证据）、UEFI 已在真机
  执行、任一 Linux 驱动可用、恢复骨干已成立、
  G-D5 关闭等于全量 FEC 有效或可刷
  （`fec_verified=false` 不变）、CRC 清单全等
  等于来源可信/U1/ARB 已证、MD5 已验（清单
  不存在）、供给 48/8/288 等于供给闭包
  （R-070 未满）、mdt 分段完整等于远程处理器
  可拉起、蓝牙八轨填表等于 btqca 可构建启用
  （load/关断/clock 语义仍阻塞，草案未应用）、
  Haptics XML 阴性等于 RTP 映射闭合、ACF 内嵌
  等于扬声器保护生效、flake 求值等于构建/UKI/
  登录可用、**`SMOKE_PASS_T5` 等于 stage1 SSH
  就绪**（真实唯一钥源、T4 derivation、闭包
  裁剪/32 MiB 对照、设备通道均未关闭）、qemu
  登录等于 ACK 内核/gadget/NSS 已证、`lsm=`
  默认无害或 SELinux 形态已定版、打包器默认
  require 等于真实钥已注入、闭源 DXE 分级等于
  整机零写入已证、SFN 扫描 PASS 等于任一真实
  卷干净、回归 103/0/16 或证据 60/0/1 等于
  门禁跨越、generation 回滚恢复 Android。
- 等单独授权：r510928 工具链下载执行、★备份
  采集+异地、RAM-only 探针、第三方 ROM/REC
  刷写、一切 GPT/分区/槽位/刷写实施。

## 5. 决策队列与下一步（顺序不变）

1. KMI FAIL-5 清零路径定版（r510928 批准或
   counted_by 强制关）→ protected 交集 →
   签名三选一定版；
2. ★备份采集 + 异地快照授权（当前唯一需用户
   拍板主项）；
3. RAM-only 探针单独授权（绑镜像哈希，
   SiPolicy/pstore/LSM 先行定版，当天复测
   时变项）；
4. 第三方 ROM/REC 刷写与 Linux 划区先后；
5. 存储布局/GPT 实施（最后，单独授权）。

主机侧可继续并行：FAIL-5 清零准备与 protected
交集工具、R-070 剩余项、staging 接线批
（LD_LIBRARY_PATH 透传处置、闭包裁剪）、索引
补收与研究包再滚动、终局登记同步。每步互不
替代，本报告不授权任何设备动作。
