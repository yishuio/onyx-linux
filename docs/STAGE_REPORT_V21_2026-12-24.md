# ONYX-LINUX 阶段报告 V21（2026-12-24 约 12:44 Asia/Shanghai，并行 MB）

> 承接 [阶段报告 V20](STAGE_REPORT_V20_2026-12-24.md)（约 12:36 CST）。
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
  **V20 后实质增量密集，但三门仍无一跨越**（见 §1）。
- **关键路径仍无结果（本线实查）**：约 12:44 CST
  `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项，
  无 symvers、无 protected/unprotected 两表），
  不得预称 KMI 通过，签名三选一不得默认。
- **hashtree 8/8 关闭（EC）**：V20 的执行中 checkpoint
  已收尾——真实六分区（mi_ext/system_ext/system/odm/
  vendor/product）+ 回归两分区全部 PASS，
  `PASS_STATIC_ONLY`、exit 0，样本内部 **8/8**，
  G-D5 hashtree 部分可关闭；FEC 仍未验
  （`fec_verified=false`），包内 CRC/MD5 清单另一半
  未关闭，只证明同版官方样本内部自洽。见
  [HASHTREE_EXEC_RESULT](recovery/HASHTREE_EXEC_RESULT_2026-12-24.md)。
- **供给对账推进（IW/LM/KO）**：四独立镜像成员清单
  落盘（2,312 条目），369 合并供给重跑求交完成，
  SUPPLIED 23→48、onyx 子集 27/49，R-070 由 4/7
  推进到 **6/7 但仍未满足**；aw882xx ACF 内嵌
  monitor 条目实证存在，八 token 待改判
  `SUPPLIED-EMBEDDED`。见 §1。

## 1. V20 后实质增量（主机侧，均未跨门）

- **hashtree 全六（EC/LF/LJ）**：六分区 root 与
  stored-tree 逐字节相等、footer/内嵌副本一致，
  全量 13m49s；LF 审计确认执行中 `verdict=FAIL`
  为 fail-closed 中间态而非分区失败。LJ FEC 合成
  实现 17/17（RS(255,253)，几何对 8 描述符精确
  复现），真实 FEC 抽样/全量仍未验。见
  [HASHTREE_CHECKPOINT_AUDIT_LF](recovery/HASHTREE_CHECKPOINT_AUDIT_LF_2026-12-24.md)、
  [AVB_FEC_VERIFICATION_LJ](recovery/AVB_FEC_VERIFICATION_LJ_2026-12-24.md)。
- **独立镜像清单 + 合并求交（IW/LM）**：NON-HLOS
  608 / BTFM 68 / MODEM-FW 1,541 / dspso 95 条目；
  蓝牙 orn 2/2、WiFi 8/13、远程 8/12 在表。
  合并六源求交：SUPPLIED 48 / AMBIG 2 / MISSING 296，
  onyx 子集 MISSING 37→19；剩余 WiFi 五件与远程
  四件六源无同名、归宿未明（非真缺失），RTP 映射
  未证、`/lib/firmware` 布局未定版，**R-070 不关闭**。
  见 [INDEPENDENT_IMAGES_MANIFEST](hardware/INDEPENDENT_IMAGES_MANIFEST_2026-12-24.md)、
  [FIRMWARE_INTERSECTION_MERGED_LM](hardware/FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md)。
- **aw882xx ACF 内嵌（KO）**：样本 acf 10 条目中
  2 条 type-0xa monitor（各 168 B、CRC-8 全对），
  KE 首选假设升级为样本静态已验证；内嵌存在 ≠
  运行时保护生效，HAL/PID 定版未证。见
  [AW882XX_ACF_TYPE_A](hardware/AW882XX_ACF_TYPE_A_2026-12-24.md)。
- **bd 选择与 btqca 草案（KU/LL）**：board_id 优先
  编号件、否则 hwid 参数分支（platform7×country
  其他→`bd_o10u.elf`，本机预期仅推断）；btqca
  WCN7750 orn 四文件补丁草案静态检查通过，电压轨
  空表 TODO 防静默出货，未应用未构建，hmt20 禁用
  不变。见 [BD_BT_SELECTION_KU](hardware/BD_BT_SELECTION_KU_2026-12-24.md)、
  [btqca-wcn7750-orn](../patches-draft/btqca-wcn7750-orn.md)。
- **主线 cpufreq（LA/LH/LO）**：纠正前提——DT 内
  **没有 CPU OPP/电压表**，下游 EPSS 硬件 cpufreq，
  「从 DT 提取 OPP」无表可提；四域闭合（SPI
  30/31/19/738），频率锚点 silver 2.016 / gold
  3.0144 / prime 3.2064 GHz。主线 EPSS 框架已存在、
  与 SM8650 节点逐项同构、LUT 读取为既有机制，
  补丁档 A 约 40–60 行；草案缺口修复后合并审计
  0 ERROR/0 WARN/2 INFO，未编译，同构不证寄存器
  兼容。见 [OPP_CPUFREQ_AUDIT_LA](kernel/mainline/OPP_CPUFREQ_AUDIT_LA_2026-12-24.md)、
  [CPUFREQ_EPSS_MAINLINE_LH](kernel/mainline/CPUFREQ_EPSS_MAINLINE_LH_2026-12-24.md)、
  [CPUFREQ_DRAFT_FIX_LO](kernel/mainline/CPUFREQ_DRAFT_FIX_LO_2026-12-24.md)。
- **写面与文件名语义（LN/LC/LW）**：F-3 回退自动
  执行 `\EFI\BOOT\BOOTAA64.EFI` 升级源码实证，
  F-4 默认不自动跑、风险转菜单误选，F-7 打开/读
  不写关闭；FatDxe 大小写不敏感、SFN-only 规范名
  命中、~N/尾随点/全角不命中，新残余为 SFN 别名
  面（LFN 视角扫描不可见）。runbook 已回填菜单
  纪律（永不选 FFU/Mass Storage、截图入证据）。
  见 [WRITE_SURFACES_F3_F7_LN](boot-chain/WRITE_SURFACES_F3_F7_LN_2026-12-24.md)、
  [FAT_NAME_MATCHING_LC](boot-chain/FAT_NAME_MATCHING_LC_2026-12-24.md)、
  [PROBE_DAY_RUNBOOK](boot-chain/PROBE_DAY_RUNBOOK.md)。
- **EFI 变量护栏 + SiPolicy 复核（KY/KG）**：KH 四
  断言机器化，真实输入 `PASS_STATIC_ONLY` 17/17、
  合成 17/17，闭源 DXE 旁路仍不在覆盖内；SiPolicy
  补丁草案复核合成 39/39、时序收窄为 BDS 期间
  派发，A/B 仍待用户定版、补丁未应用未构建。见
  [EFI_VAR_BACKEND_CHECK_KY](boot-chain/EFI_VAR_BACKEND_CHECK_KY_2026-12-24.md)。
- **stage1 PATH 修复（LG/LK）**：applet 审计发现
  三处 PATH 缺口（不设 PATH、dropbear `/usr/sbin`
  裸名、`ip` 不在 staging 表），LK 已修复：显式
  PATH、od 三分降级、dropbear/ip 缺失标记与 S2 前
  地址回读校验；检查器 47/47、stage1 合成 50/50，
  pin busybox/ip 语法仍未求值。见
  [STAGE1_APPLETS_LG](nixos/STAGE1_APPLETS_LG_2026-12-24.md)、
  [STAGE1_PATH_DEGRADE_LK](nixos/STAGE1_PATH_DEGRADE_LK_2026-12-24.md)。
- **nix 落地 + dropbear A0（KV）**：便携 Nix 2.36.1
  实际落地求值成功，pin 内 dropbear 版本求值为
  **2026.95**（满足 ≥2026.95 地板），A1 derivation
  身份部分完成、A2 产物获取未执行，T5 不关闭、
  上限仍 `SMOKE_LOGIC_ONLY`。见
  [NIX_ACQUISITION_KV](nixos/NIX_ACQUISITION_KV_2026-12-24.md)。
- **Mesa 825 成本（KJ）**：路径 B 当前无可升目标
  （tag 最高 26.3.3、825 只在主线），2027-02 前
  推进选路径 A backport；codegen + C 执行实证
  补丁后裸 id 命中 825，未构建完整 Mesa，M0 仍待
  DECISION_LOG 定版。见
  [MESA_825_BUILD_COST_KJ](nixos/MESA_825_BUILD_COST_KJ_2026-12-24.md)。
- **登记层**：回归接线 batch6 后 **87/0/10**
  （12:40–12:41 CST，链接 1632/0，证据哈希
  55/0/1 同步窗口，R-072 不关闭）；研究包滚动至
  LS **402 条目** / 11,523,076 B / SHA256
  `8aef23df…d73`（本线实查大小与哈希前缀一致，
  快照 12:42:59 CST，解包 402/402），专有
  firmware 与 `tools/` nix 树排除，同卷不满足
  异地门禁，快照后新文件不在包内。见
  [CI_STATIC_CHECKS](ci/CI_STATIC_CHECKS.md)。

## 2. 执行中事项（未出结果，不得预称）

- **ACK 候选构建**：候选目录仍空。关闭标准不变：
  stock/fragment 两版 symvers 分别对 3905 必需集
  CRC 全等 + protected/unprotected 两表条数及与
  4189 unsigned + 351 降级 signed 导出交集入档
  （R-064 残余高）；TMPFS 两项 mismatch 时去项二分；
  失败/OOM/mismatch 如实报阻塞，不静默换基线。
- **FEC 真实验证、包内 CRC/MD5 清单**（G-D5 另一
  半）、**mdt 完整性判定、闭源 DXE 分级、蓝牙
  电压轨**、dropbear A2 产物获取、SiPolicy A/B 与
  pstore 定版、Mesa M0：均未出最终结果或待拍板，
  相关风险不关闭。

## 3. 未跨之门与红线（不变）

- **官改/super**：7.5 GiB 声明域成因收窄为官改重建
  LP metadata，官方同版本样本基线维持；不证明
  逐字节等同 U1，3.5 GiB 尾部与声明域余量仍禁用
  （R-066），R-004 不整体关闭，OTA 单独评估
  （L-006 未关闭），「不必在意」不构成授权。
- **★备份/探针**：整镜像、GPT 快照、NV 加密异地、
  userdata 文件级、异地快照仍缺，采集包哈希、
  合成演练与同卷研究包均不替代；探针 P-01..P-22
  且 P-05M、SiPolicy/pstore 定版、当天复测时变项、
  风险接受、绑哈希单独授权仍缺，**NO-GO 不变**，
  R-001 属性伪装纪律不变。
- **恢复骨干仍未成立**：官方 Fastboot 包文件级就绪
  + hashtree 8/8 ≠ 恢复成立，设备 ARB/U1 未验，
  第三方 Recovery 仅辅助。风险仍至少 **72 条**，
  最高残余集合不变，②★备份+异地为当前唯一需
  用户拍板项。

## 4. 不得宣称清单（增补）

- 不得宣称：候选 KMI 已过、UEFI 已在真机执行、
  任一 Linux 驱动可用、恢复骨干已成立、
  hashtree 8/8 等于 FEC 有效或可刷、
  SUPPLIED 48 / 子集 27 等于供给闭包（R-070 未满）、
  ACF 内嵌等于扬声器保护生效、
  bd 本机选择已定版、btqca 草案等于蓝牙可用、
  EPSS 同构等于寄存器/LUT 兼容、
  F-3 实证等于内部卷已核、SFN 别名面已覆盖、
  KY 17/17 等于整机零写入已证、
  stage1 合成 50/50 等于 SSH 可达、
  dropbear 2026.95 求值等于 T5、
  Mesa codegen 命中等于渲染可用、
  登记同步等于门禁跨越、generation 回滚恢复 Android。
- 等单独授权：★备份采集+异地、RAM-only 探针、
  第三方 ROM/REC 刷写、一切 GPT/分区/槽位/刷写实施。

## 5. 决策队列与下一步（顺序不变）

1. 候选构建结果 → symvers/protected 交集 → 签名三选一定版；
2. ★备份采集 + 异地快照授权（当前唯一需用户拍板项）；
3. RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore
   先行定版，当天复测时变项）；
4. 第三方 ROM/REC 刷写与 Linux 划区先后；
5. 存储布局/GPT 实施（最后，单独授权）。

主机侧可继续并行：候选结果集成、FEC 抽样与包内
清单收尾、ACF 改判与 R-070 剩余项、dropbear A2、
索引/证据同步与研究包再滚动。
每步互不替代，本报告不授权任何设备动作。
