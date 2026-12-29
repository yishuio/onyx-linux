# ONYX-LINUX 双系统 / 恢复状态（RECOVERY_STATUS）

- 日期：2026-12-24（Asia/Shanghai）；工作流 4 定版建议稿，**UNVERIFIED**。
- 性质：主机侧非破坏性整合。未接触设备、未 adb/fastboot、未下载固件、
  未刷写/分区/切槽/重锁；不含可照抄的刷写或分区命令序列。
- 依据：[NIXOS_MINIMAL_DESIGN.md](docs/nixos/NIXOS_MINIMAL_DESIGN.md) §4.2/§5/§6、
  [RECOVERY_BACKUP_CHECKLIST.md](docs/risk/RECOVERY_BACKUP_CHECKLIST.md)、
  [INITRAMFS_USB_DESIGN.md](docs/nixos/INITRAMFS_USB_DESIGN.md) §5、
  [RESEARCH_INDEX.md](RESEARCH_INDEX.md) 红线与决策顺序。
- 证据等级沿用既有分级；第三方索引线索标 T1，不升级为官方事实。

## 0. 定版建议（一句话）

**长期双系统 = 独立 `linux` 分区 + ESP（选项 A），但现在不实施**；
在恢复骨干成立、备份门禁齐备、GPT 单独授权之前，唯一允许形态是
RAM-only 探针（什么都不写，重启即回 HyperOS）。恢复骨干当前
**尚未成立**：官方包只有 T1 线索、ARB 未知、备份门禁多项未满足，
不得承诺「刷官方包即可恢复」。

## 1. 双系统存储方案比较与定版

共同前提（已验证（本项目），交接只读采集）：A/B 两槽、当前 `_a`；
Virtual A/B + userspace snapshots + compression 开；`super` A 槽
7612.91/7680 MiB（余约 67 MiB）、B 槽 extents 空、物理尺寸三套值
矛盾未解（R-004）；`userdata` 约 479 GiB f2fs + FBE（细节未知）；
6 GiB dm-swapfile。

| 选项 | 定版 | 理由（摘要） | 实施前置 |
|---|---|---|---|
| A. userdata 缩容划独立 `linux`(ext4)+ESP(FAT32) | **长期定版，条件实施** | 与动态分区隔离；UEFI/systemd-boot 与 Android boot 两路可承载；generation 语义干净；sheng 同形态已验证（第三方） | GPT 单独授权、全量备份（§4 ☆）、COW 空间阈值实测、super/GPT 实测、恢复演练、OTA 写入集离线确认 |
| B. userdata 内文件镜像 loop 挂载 | **否决（rootfs 用途）** | FBE 结构性阻断：密钥在 TEE/keymaster，Linux 侧无合法取钥路径且不应绕过；仅可作 Android 预置的非敏感只读数据辅助 | 除非证明未加密可用区/官方导出路径，否则不重估 |
| C. `super` 内逻辑分区 | **否决** | A 槽余约 67 MiB；OTA 重建 super 即覆盖；物理尺寸矛盾未解 | 无 |
| D. 占用非活动槽（B 槽 boot 等） | **否决独立使用；仅作启动镜像载体时有条件** | HyperOS OTA 写非活动槽，载荷被覆盖或使 OTA 校验失败；切槽/retry 行为 onyx 未验证（R-033） | OTA 写入清单、槽位行为实证、单独授权 |

补充约束：

- rootfs 定位用 UUID 而非分区号；`persist` 只读；Linux 不得放
  `super`、不得占一整槽（红线）。
- 选项 A 缩小 userdata 直接挤压 VAB COW 快照空间，叠加 swapfile
  与数据增长，OTA 失败模式是更新中途空间不足；预留量须实测，
  不得用经验值。f2fs 缩容本身为离线破坏性操作。
- ESP/独立分区定版后，默认启动项仍保持 HyperOS、Linux 每次显式
  选择，直到连续成功记录足够才评审改默认。

## 2. OTA 隔离规则（定版）

1. NixOS 更新与 HyperOS OTA **完全解耦、互不触发**；禁止把
   NixOS 更新做成「顺手刷 boot 镜像」的自动化。
2. 任何放在 B 槽 Android 分区（boot/init_boot/vendor_boot/dtbo/
   vbmeta/recovery）的 Linux 载荷，默认下一次 OTA 被覆盖或使
   OTA 校验失败；独立分区不在 OTA 写入集内只是理论兼容，
   须以官方 OTA 包离线解析写入清单确认（L-006 未解）。
3. HyperOS OTA 前：确认备份集仍有效（OTA 使备份集失效/降级，
   见恢复清单 §3.4）、记录槽位/指纹/ARB 相关状态；OTA 后先验证
   Android 正常，再验证 Linux 启动路径未被覆盖，才允许下一次
   NixOS 更新或探针。
4. generation 回滚只回滚 stage-2 用户空间（及随 generation 打包
   的模块/固件拷贝），**不恢复**内核/DTB/stage-1/Android 分区/
   Bootloader/AVB/GPT；不得写入恢复预案的成功分支冒充系统恢复。
5. 禁止跨区混刷（CN 与 Global/EEA/India）、零散镜像拼版本、
   第三方 recovery 降级刷旧固件、绕 ARB；同代号 onyx 不构成
   互换依据（R-023）。

## 3. 当前恢复骨干状态

骨干定义（唯一主干）：**官方国行 onyx Fastboot ROM + 可进入的
fastboot 通道 + 完整备份**。官方 Recovery 全量包为辅助；第三方
recovery 仅辅助（文件级抢救）；EDL/9008 仅最后手段（官方售后/
授权路径，无家用恢复路径）；generation/RAM 探针镜像不是恢复手段。

| 要素 | 当前状态 | 证据/等级 |
|---|---|---|
| 本机版本基线 | vendor 等指纹 `OS3.0.303.0.WOLCNXM`，system 指纹异构，安全补丁 2026-03-01 | 已验证（本项目，交接资料） |
| 同版本官方包 | 303 Fastboot/Recovery 包仅第三方索引文件名与大小线索（约 11.6/9.0 GB） | **T1 线索**；未核到小米官方页 onyx 国行条目，未下载、未校验 |
| 较新国行包 | 305/306、OS4 世代包量级线索 | T1 + 交接转述，需复核 |
| ARB | 设备索引与各包 `anti_version.txt` 均未核 | 未知（R-018）；降级恢复可能被拒/变砖，禁止绕过 |
| fastboot 通道 | 本机未建立/未验证；第三方 `fastboot boot` 记录不等于本机国行通道可用 | 未知（G2/R-007）；只读识别演练未做 |
| 恢复实刷验证 | 无 | R-018 高（残余中）；纸面预案≠实机恢复成功 |
| Bootloader | 已解锁（用户确认 R-001）；KSU/SUSFS 伪装属性，不得以属性判锁、不得重锁验证 | 已验证（用户确认）；独立验证待定 |

结论：骨干三要素（官方包、通道、备份）无一齐备，**恢复骨干
尚未成立**。下一步只在用户逐项确认后推进：官方包来源确认与
下载门禁、ARB 核对、备份采集授权、只读通道识别演练；四者互不
替代，均不由本文授权。

## 4. 备份门禁未满足项

分级沿用恢复清单：★ = RAM-only 探针最低门禁（任一缺失默认
NO-GO，豁免须用户明示残余风险）；☆ = 破坏性操作全量门禁。
下表为 2026-12-24 主机侧已知状态；「未满足」包括未采集、未校验、
未异地、未演练，不以交接证据冒充备份。

| 门禁项 | 级别 | 状态 |
|---|---|---|
| 全 LUN 分区表/GPT 快照 + super 元数据 + 槽位状态记录 | ★☆ | 未满足：有交接基线对照材料，无新采集快照与双采一致性校验；super 尺寸矛盾未解 |
| 当前槽启动链小分区镜像（boot/init_boot/vendor_boot/dtbo/vbmeta/recovery，含哈希与结构自洽） | ★ | 未满足：未采集；官方样本与本机逐字节等同性未知（U1） |
| 双槽全量启动链镜像 | ☆ | 未满足 |
| 动态分区参照（vendor_dlkm/system_dlkm 清单哈希、指纹行） | ☆ | 未满足：计数已知（394/96），清单哈希未落 |
| 校准/基带 NV（persist、modemst1/2、fsg、fsc 等，最高敏感、加密异地） | ★☆ | 未满足：未采集；官方 ROM 不含本机校准，丢失可能不可逆；禁止他机镜像套用 |
| userdata 不可替代数据文件级备份 + 账号恢复确认 | ★ | 未满足/未知：属用户自有渠道，项目侧无完成记录；裸 userdata 镜像不作备份（FBE） |
| userdata 全量 + 应用清单 | ☆ | 未满足/未知 |
| KSU 模块/配置与版本记录包（脱敏） | ★☆ | 部分：交接记录在案，模块清单/哈希登记未齐 |
| 研究成果异地快照（工作区 + SHA256，异卷/异地） | ★ | 部分：同卷 backups 快照存在且校验过，**异地未满足**（同卷不防整卷丢失） |
| 官方包完整校验链（来源/哈希/vbmeta 链）+ ARB 核对 | ☆（探针须至少来源筛查+纸面预案） | 未满足：T1 线索未升级、未下载 |
| 恢复纸面演练 + 文件级演练 + 版本匹配矩阵 | ★ | 未满足：清单已设计，演练记录未产出 |
| 恢复主机只读识别演练（线缆/驱动/工具版本） | ☆ | 未满足：未接触设备 |

## 5. 失败分级与回退（纸面预案）

| 失败 | 回退 | 边界 |
|---|---|---|
| NixOS stage-2 损坏 | generation 回滚 | 不触碰 Android |
| 内核/stage-1/启动镜像损坏、Android 正常 | 停在 RAM-only 验证；重打/重刷须单独授权 | 不自动切槽/刷写 |
| RAM-only 探针失败 | 等待观察 → 正常重启回 HyperOS → fastboot 只读核对 → 停手上报 | 失败即停，不重试扩围；前提是零写入 |
| Android 分区被覆盖/GPT 损坏、能进 fastboot | 官方国行 Fastboot ROM 骨干（清数据）+ userdata 备份还原 | 破坏性，另行授权；骨干未成立前不可承诺 |
| 进不了 fastboot（疑似 9008） | 保电、记录、官方售后/授权 EDL | 不尝试未验证工具链/授权绕过 |
| 校准/基带 NV 损坏 | 仅同机备份可能挽回 | 官方 ROM 通常不含设备唯一校准 |

## 6. 未解与下一步（主机侧优先）

1. 官方包 T1→T0：核到官方页条目/直达链接、版本与 ARB 关系；
   下载与存放位置为独立确认项，未确认不下载。
2. 备份采集授权与异地介质决定（用户项）；采集只走只读类别，
   敏感分区加密异地、永不外传。
3. OTA 写入清单离线解析（L-006）、VAB COW 阈值（L-009）、
   super/GPT 实测核实（R-004）、FBE 形态确认——选项 A 实施前置。
4. 恢复纸面/文件级演练记录产出；版本匹配矩阵含 ARB 待核列。
5. RAM-only 探针仍为单独决策：★ 门禁齐备或明示豁免、电量≥50%、
   槽位 retry（R-033）与 ramdisk 交接（R-034）残余风险明示后，
   另行授权；本文不授权探针。

## 7. 红线复述

- 不重锁、不关 AVB/verity 验证锁状态、不切槽试错、不擦 persist、
  不运行带 lock 的线刷脚本、不跨区/降级混刷、不把唯一备份放
  设备同盘、不把 generation/第三方 recovery 当恢复骨干。
- 一切刷写、分区、GPT、格式化、切槽操作逐项单独授权；备份
  门禁未满足时默认 NO-GO。

## 2026-12-24 恢复骨干文件级就绪
- 官方国行同版本 Fastboot 包 OS3.0.303.0.WOLCNXM 已下载核验在手（SHA256 b3a4f529…，firmware/PROVENANCE.md），anti_version=1 已记录（设备侧 ARB 未核）。
- 实际恢复演练/刷写仍需单独授权；永不 flash_all_lock、不重锁；第三方 REC 仅辅助。

## 2026-12-24 分区布局细化（并行线G，设计only）
- 选项A尺寸细化见 docs/recovery/DUAL_BOOT_PARTITION_LAYOUT.md：推荐 ESP 1 GiB + linux 64 GiB，userdata 余约414 GiB（估算）；COW预留公式与PL-01..09门禁在该文，实施仍须☆全量备份+GPT单独授权，本文定版建议不变。

## 2026-12-24 并行 DG：恢复状态 V3（append-only，约 11:54 CST）

> 本节为追加当前口径，不改写上方历史正文。依据：[一致性审计 V3](docs/audit/CONSISTENCY_V3_2026-12-24.md) V3-06/V3-10、[阶段报告 V3](docs/STAGE_REPORT_V3_2026-12-24.md)、[风险登记 V3](RISK_REGISTER.md) 与下表专题。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/切槽/重锁；不含可照抄的刷写或分区命令序列。
>
> **取代关系**：§0/§3/§4/§6 中「官方包仅 T1 线索、未下载未校验」「演练未产出」等表述为历史时点，已被文末「文件级就绪」段与本节取代；§1 共同前提中 super 物理尺寸矛盾、§4 多项「未满足」状态以本节更新为准。定版建议不变：长期独立 `linux` + ESP、现在不实施；官方包唯一恢复骨干、第三方 REC 仅辅助、CN/Global 不混用、永不 `flash_all_lock`/不重锁。**恢复骨干仍未成立**，探针 NO-GO 不变。

### 骨干要素当前状态

| 要素 | 当前状态 | 证据/边界 |
|---|---|---|
| 本机版本基线 | 只读采集快照（2026-12-24 11:39）确认槽 `_a`、同版本 `OS3.0.303.0.WOLCNXM`、系统补丁 2026-03-01、面板 `o10u_42_02_0a` 定版；COW update state `none`、userdata 可用约 246.51 GiB 为时变/报告值 | [DEVICE_COLLECTION_2026-12-24.md](docs/evidence/DEVICE_COLLECTION_2026-12-24.md)，包内证据哈希 13/13。静态项可作基线，时变项探针/操作当天复测、非 `none` 即停；采集包启动链/敏感分区为**哈希 only**，哈希登记 ≠ 整镜像备份 |
| 同版本官方包 | 国行 Fastboot 包已下载核验在手（文件级就绪）：`OS3.0.303.0.WOLCNXM`，SHA256 `b3a4f529…`，`anti_version=1` 已记录 | `firmware/PROVENANCE.md`。文件级就绪 ≠ 恢复成立；包内刷写脚本从未运行，实际恢复/刷写须单独授权 |
| vbmeta / hashtree 链 | 离线样本 AVB 链核对完成（15 分区结构、SHA256_RSA4096、hash 描述符复算），hashtree 复算 2/8（vendor_dlkm/system_dlkm），G-D5 **部分关闭**；剩余 6 分区复算脚本已落盘、合成自测 24/24，真实复算未执行 | [VBMETA_CHAIN_2026-12-24.md](docs/recovery/VBMETA_CHAIN_2026-12-24.md)、[HASHTREE_REST_2026-12-24.md](docs/recovery/HASHTREE_REST_2026-12-24.md)。离线样本内部一致性 ≠ 设备信任根/ARB 已验；FEC 未复算，PASS 不宣称 FEC 有效 |
| 恢复演练 | 纸面演练 S1–S8 已完成：文件级 PASS、预案自洽，缺口 G-D1..G-D8 登记（G-D5 部分关闭） | [RECOVERY_DRILL_2026-12-24.md](docs/recovery/RECOVERY_DRILL_2026-12-24.md)。纸面/文件级演练 ≠ 真实恢复成功；真实演练/刷写仍须单独授权 |
| ARB | 包侧 `anti_version=1` 已记录，**设备侧 ARB 仍未核**（G-D1） | 禁止绕 ARB、禁止以试刷验证可刷性/降级；OTA 抬升 ARB 后 303 包可能不可回，见 OTA 行 |
| fastboot 通道 | 本机通道未建立/未验证，只读识别演练未做 | 第三方 `fastboot boot` 记录不等于本机国行通道可用；通道演练属设备动作，须单独授权 |
| Bootloader | 已解锁（用户确认 R-001）；采集再实证 KSU/SUSFS 伪装 uname/cmdline 与属性 | 不得以 `ro.boot.*` 判锁、不得重锁/关保护验证；独立验证仍待定 |
| super / 分区前提 | 块设备实测 11,811,160,064 B（11.0 GiB）子项关闭；LP metadata 声明 8,053,063,680 B（7.5 GiB）为本机真实值，尾部约 3.5 GiB 在 LP 分配外、成因未证（形态像 metadata 重建，不指认）；官方包 super 约 11 GiB 口径超出当前声明域，恢复官方 super 会改写 metadata | [SUPER_METADATA_2026-12-24.md](docs/hardware/SUPER_METADATA_2026-12-24.md)、[SUPER_CAUSE_2026-12-24.md](docs/hardware/SUPER_CAUSE_2026-12-24.md)。尾部 + 组内余量（约 62–67 MiB 两口径待统一标注）**禁用**于 ESP/linux/swap，不得改 metadata 扩域；R-004 不整体关闭，GPT 原始表项未采、PL-02 未满足。旧「1.46 GiB 未分配 / lpdump 疑误读」已作废不得引用。分区设计仍 ESP 1 GiB + linux 64 GiB（设计值），实施须 PL-01..09 + ☆全量备份 + GPT 单独授权 |
| OTA 风险 | 当前无 Linux 落盘载荷，OTA 主要代价为基线失效（内核/模块/DT/vbmeta 世代漂移、KSU 内核大概率被覆盖、槽位翻转使探针授权绑定失效）与 ARB 不可逆面；落盘后独立分区「不在 OTA 写入集」仍为理论兼容，L-006 未关闭、PL-04 未满足 | [OTA_RISK_2026-12-24.md](docs/recovery/OTA_RISK_2026-12-24.md)。建议 ★备份—探针窗口内冻结 OTA；窗口外接受 OTA 按新基线事件全量重采，安全补丁取舍归用户。OTA 接受不构成探针/划区授权；下一次 OTA 在 7.5 GiB 组上限内的扩组行为无公开保证，OTA 前单独评估、不得预先手工改 metadata |
| 探针介质面 | 介质纪律清单已落盘并挂为 P-05 子门禁 **P-05M**（禁止组合、登记、探针前后 manifest diff）；「RAM-only = 什么都没写」降级为目标表述 | [PROBE_MEDIA_2026-12-24.md](docs/boot-chain/PROBE_MEDIA_2026-12-24.md)、[SIPOLICY_CALLBACK_2026-12-24.md](docs/boot-chain/SIPOLICY_CALLBACK_2026-12-24.md)。SiPolicy 二选一、pstore 三选一、EFI 变量基线 H-1..H-4 须探针授权前定版/备齐；清单全勾不产生设备动作授权 |

### ★/☆ 备份门禁仍未满足项（V3 口径）

以下任一 ★ 缺失探针默认 NO-GO，豁免须用户明示残余风险；采集包哈希、官方包文件级就绪、纸面演练均不替代：

- ★ 整镜像备份：启动链小分区整镜像（采集仅哈希）、全 LUN GPT 快照与 super metadata 全 slot 对账（PL-02）、槽位状态双采一致性——未满足。
- ★ 校准/基带 NV（persist、modemst 等）加密异地备份——未采集；官方 ROM 不含本机校准，禁止他机镜像套用、禁止外传。
- ★ userdata 不可替代数据文件级备份 + 账号恢复确认——项目侧无完成记录；裸 userdata 镜像不作备份（FBE）。
- ★ 研究成果与备份集异地快照——同卷快照/研究包不满足异地（研究包引用须带时点实测大小/哈希）；异地介质决定与执行待用户。
- ☆ 双槽全量启动链、动态分区清单哈希、userdata 全量、恢复主机只读识别演练——未满足。
- 设备侧 ARB、逐分区与本机字节等同（U1）、strap 电平/供应商/DDIC——未核；不得以样本自洽冒充本机等同。

### 决策队列（顺序不变）

① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版；② ★备份采集 + 异地快照授权；③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 刷写与 Linux 划区先后（第三方占双槽 + super 并清 userdata，划区须在其前定版，官方包仍为唯一恢复骨干）；⑤ 存储布局/GPT 实施（最后，单独授权）。每步互不替代，本文不授权任何设备动作。

## 2026-12-24 并行 EJ：官改口径恢复回填（append-only）

> 本节为追加当前口径，不改写上方历史正文；与上方 super 成因表述冲突时以本节为准。依据：[SUPER_CAUSE_2026-12-24.md §8](docs/hardware/SUPER_CAUSE_2026-12-24.md)、[SUPER_METADATA_2026-12-24.md §8](docs/hardware/SUPER_METADATA_2026-12-24.md)。主机侧登记 only，未碰设备、未刷写/分区/切槽/重锁；恢复骨干仍未成立，探针 NO-GO 不变。

- **当前系统为官改（用户自述）**：用户 2026-12-24 11:59 Asia/Shanghai 说明当前为官改系统、只改很少、底层与官方通用，并推测 super 7.5 GiB 声明域源于此。super 成因最可信解释更新为官改制作/刷入时重建 LP metadata（形态 + 自述，具体环节未证），成因不必再单独深究；R-004 不整体关闭，GPT 原始表项/PL-02 仍未采集。
- **恢复预期不变**：官方同版本 Fastboot 包仍为唯一恢复骨干、第三方 REC 仅辅助；官方恢复预计把 metadata 改回约 11 GiB 并覆盖官改改动，官改改动本身正是官方包无法还原的部分。★整镜像、NV 加密异地、userdata 文件级、异地快照门禁不因「改动很少」豁免。
- **OTA 与尾部不变**：官改接受官方 OTA 的行为及 7.5 GiB 组上限内扩组行为未知，OTA 前单独评估、不得预先手工改 metadata；3.5 GiB 物理尾部与声明域内余量仍禁用（R-066）。「不必在意」仅指成因不必深究，不构成 OTA/恢复/探针或任何设备动作授权。
- **U1 不变**：「底层通用」支持官方样本作分析基线，不证明逐分区字节等同；逐分区本机比对、设备侧 ARB、fastboot 通道仍未核。永不 `flash_all_lock`/不重锁不变。

## 2026-12-24 并行 FA：恢复状态 V4（append-only，约 12:05 CST）

> 本节为追加当前口径，不改写上方历史正文；与 DG V3 / EJ 节冲突时以本节为准（官改口径承 EJ 不变）。依据：[阶段报告 V4](docs/STAGE_REPORT_V4_2026-12-24.md)、[决策队列](docs/DECISION_QUEUE_2026-12-24.md)、[用户回复模板](docs/USER_REPLY_TEMPLATES_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/切槽/重锁；不含可照抄的刷写或分区命令序列。定版建议不变：官方同版本 Fastboot 包唯一恢复骨干、第三方 REC 仅辅助、CN/Global 不混用、永不 `flash_all_lock`/不重锁。**恢复骨干仍未成立**，探针 NO-GO 不变。

### 骨干要素增量（V3/EJ 后）

| 要素 | V4 状态 | 证据/边界 |
|---|---|---|
| 启动链区段冻结表 | 主机侧样本区段/块图冻结表已备（Tier 1 七分区 + Tier 2 两分区，交叉核对 44/44），vbmeta 盐更正已回填（boot 内嵌描述符盐与顶层不同，7/7 复算结论不变） | [BOOT_SEGMENT_FREEZE_2026-12-24.md](docs/evidence/BOOT_SEGMENT_FREEZE_2026-12-24.md)。整分区哈希不等在官改背景下目标为差异定位、不能判改动；本机区段采集未授权未执行，U1 逐字节等同仍未证 |
| hashtree / vbmeta 链 | 执行准备完成（输入盘点、执行门禁、mi_ext 烟雾子集先行、全六分区顺序、禁用降级开关）；真实复算仍 **2/8** | [HASHTREE_EXEC_PREP_2026-12-24.md](docs/recovery/HASHTREE_EXEC_PREP_2026-12-24.md)。仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8 并关闭 G-D5，子集/INCOMPLETE/FAIL 不关闭；FEC 未验；样本自洽 ≠ 设备信任根/ARB |
| OTA 写入集 | OTA payload 解析器自测 22/22 并接回归、参考名单备齐，真实样本 SKIP（无官方 OTA 全量包样本） | L-006/PL-04 未关闭；名单缺席不证明 OTA 不触 Linux；官改接受官方 OTA 及 7.5 GiB 组上限扩组行为未知，OTA 前单独评估、不得预先手工改 metadata；建议 ★备份—探针窗口冻结 OTA，窗口外接受按新基线全量重采 |
| super / 分区前提 | 承 EJ：官改重建 LP metadata 为最可信成因（具体环节未证），成因排查降为可选；物理 11.0 GiB / 声明 7.5 GiB 不变 | 3.5 GiB 尾部与声明域余量仍禁用（R-066），官方恢复预计改回约 11 GiB 并覆盖官改改动；R-004 不整体关闭，GPT 原始表项/PL-02 未采；分区设计 ESP 1 GiB + linux 64 GiB 仅设计值，实施须 PL-01..09 + ☆全量备份 + GPT 单独授权 |
| 探针介质 / 变量面 | P-05M 子门禁、SiPolicy 二选一、pstore 三选一、EFI 变量面登记不变；「RAM-only 零写入」为目标表述 | 探针授权前定版 SiPolicy/pstore 并备齐介质 manifest；清单全勾不产生设备动作授权 |
| 研究包 / 异地 | 研究包 V5 292 条目、SHA256 `e29ec4df…3554`，292/292 校验 OK，登记已同步（证据哈希 55 PASS / 0 FAIL / 1 SKIP-LARGE） | 同卷快照不满足异地门禁；专有固件不进包；快照后新文件不在包内 |

### ★/☆ 备份门禁（V4 口径，未满足项不变）

以下任一 ★ 缺失探针默认 NO-GO，豁免须用户明示残余风险；采集包哈希、区段冻结表、官方包文件级就绪、纸面演练、研究包均不替代：

- ★ 整镜像备份（启动链小分区整镜像、全 LUN GPT 快照、super metadata 全 slot 对账、槽位双采一致）——未满足。
- ★ 校准/基带 NV（persist、modemst 等）加密异地备份——未采集，禁止他机镜像套用、禁止外传。
- ★ userdata 不可替代数据文件级备份 + 账号恢复确认——项目侧无完成记录，裸 userdata 镜像不作备份（FBE）。
- ★ 研究成果与备份集异地快照——同卷不满足，异地介质决定与执行待用户。
- ☆ 双槽全量启动链、动态分区清单哈希、userdata 全量、恢复主机只读识别演练——未满足。
- 设备侧 ARB、U1 字节等同、fastboot 通道、strap 电平/DDIC——未核。

### 决策队列（顺序不变，V4）

① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版（候选目录 12:05 CST 实查仍空）；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项，可与只读补采合并授权）；③ RAM-only 探针单独授权（绑完整镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。每步互不替代，报选项字母不连带探针/刷写授权，本文不授权任何设备动作。

## 2026-12-24 并行 FP：恢复状态 V5（append-only，约 12:08 CST）

> 本节为追加当前口径，不改写上方历史正文；与 FA V4 节冲突时以本节为准（官改口径承 EJ 不变）。依据：[阶段报告 V5](docs/STAGE_REPORT_V5_2026-12-24.md)、[简报 V5](docs/BRIEFING_V5_2026-12-24.md)、[一致性审计 V5](docs/audit/CONSISTENCY_V5_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/切槽/重锁；不含可照抄的刷写或分区命令序列。定版建议不变：官方同版本 Fastboot 包唯一恢复骨干、第三方 REC 仅辅助、CN/Global 不混用、永不 `flash_all_lock`/不重锁。**恢复骨干仍未成立**，探针 NO-GO 不变。

### 骨干要素增量（V4 后）

| 要素 | V5 状态 | 证据/边界 |
|---|---|---|
| hashtree / vbmeta 链 | 真实六分区复算执行中：`firmware/scratch-hashtree/super.img` 已开始解出（约 12:08 CST 约 2.6 GB 仍增长），未出结果，真实复算仍 **2/8** | 仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8 并关闭 G-D5，子集/INCOMPLETE/FAIL 不关闭；部分文件不得作对账输入；FEC 未验；样本自洽 ≠ 设备信任根/ARB |
| 固件供给清单 | vendor/odm 音频清单落盘（[VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)） | 本节实查 `firmware/vendor-odm-manifest.tsv` 仍不存在，全量供给未闭包（R-070）；音频清单不替代全量 manifest、不关闭恢复缺口 |
| OTA 写入集 | 不变：解析器自测 22/22 接回归、真实样本 SKIP | L-006/PL-04 未关闭；官改接受官方 OTA 及 7.5 GiB 组上限扩组行为未知，OTA 前单独评估、不得预先手工改 metadata；建议 ★备份—探针窗口冻结 OTA |
| super / 分区前提 | 不变：官改重建 LP metadata 为最可信成因，物理 11.0 GiB / 声明 7.5 GiB | 3.5 GiB 尾部与声明域余量仍禁用（R-066）；R-004 不整体关闭，GPT 原始表项/PL-02 未采；ESP 1 GiB + linux 64 GiB 仅设计值，实施须 PL-01..09 + ☆全量备份 + GPT 单独授权 |
| 探针介质 / 变量面 | 不变：P-05M、SiPolicy 二选一、pstore 三选一、EFI 变量面登记 | 探针授权前定版 SiPolicy/pstore 并备齐介质 manifest；清单全勾不产生设备动作授权；「RAM-only 零写入」为目标表述 |
| 静态回归 / 研究包 / 异地 | 回归最新全套实跑（DV，12:07 CST）80 pass / 0 fail / 9 skip（链接 880/0）；研究包 299 条目、11,138,127 B、SHA256 `3658d883…8100`（299/299 校验 OK，登记同步待集成批） | 同卷快照不满足异地门禁；专有固件不进包；快照后新文件不在包内；计数带时点（R-072 不关闭） |

### ★/☆ 备份门禁（V5 口径，未满足项不变）

以下任一 ★ 缺失探针默认 NO-GO，豁免须用户明示残余风险；采集包哈希、区段冻结表、官方包文件级就绪、纸面演练、研究包、音频清单、hashtree 执行中状态均不替代：

- ★ 整镜像备份（启动链小分区整镜像、全 LUN GPT 快照、super metadata 全 slot 对账、槽位双采一致）——未满足。
- ★ 校准/基带 NV（persist、modemst 等）加密异地备份——未采集，禁止他机镜像套用、禁止外传。
- ★ userdata 不可替代数据文件级备份 + 账号恢复确认——项目侧无完成记录，裸 userdata 镜像不作备份（FBE）。
- ★ 研究成果与备份集异地快照——同卷不满足，异地介质决定与执行待用户。
- ☆ 双槽全量启动链、动态分区清单哈希、userdata 全量、恢复主机只读识别演练——未满足。
- 设备侧 ARB、U1 字节等同、fastboot 通道、strap 电平/DDIC——未核。

### 决策队列（顺序不变，V5）

① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版（候选目录约 12:08 CST 实查仍空）；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项，可与只读补采合并授权）；③ RAM-only 探针单独授权（绑完整镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。每步互不替代，报选项字母不连带探针/刷写授权，本文不授权任何设备动作。

## 2026-12-24 并行 GE：恢复状态 V6（append-only，约 12:11 CST）

> 本节为追加当前口径，不改写上方历史正文；与 FP V5 节冲突时以本节为准（官改口径承 EJ 不变）。依据：[阶段报告 V6](docs/STAGE_REPORT_V6_2026-12-24.md)、[简报 V6](docs/BRIEFING_V6_2026-12-24.md)、[dropbear EQ-1](docs/nixos/DROPBEAR_EQ1_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/切槽/重锁；不含可照抄的刷写或分区命令序列。定版建议不变：官方同版本 Fastboot 包唯一恢复骨干、第三方 REC 仅辅助、CN/Global 不混用、永不 `flash_all_lock`/不重锁。**恢复骨干仍未成立**，探针 NO-GO 不变。

### 骨干要素增量（V5 后）

| 要素 | V6 状态 | 证据/边界 |
|---|---|---|
| hashtree / vbmeta 链 | 真实六分区复算执行中：本节实查 `firmware/scratch-hashtree/super.img` 约 4.2 GB 仍增长，未出结果，真实复算仍 **2/8** | 仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8 并关闭 G-D5，子集/INCOMPLETE/FAIL 不关闭；部分文件不得作对账输入；FEC 未验；样本自洽 ≠ 设备信任根/ARB |
| 固件供给清单 | vendor/odm 音频清单落盘不变；`firmware/scratch-wifi/` 提取中间物续增（vendor/odm 镜像与提取树） | 本节实查 `firmware/vendor-odm-manifest.tsv` 仍不存在，全量供给未闭包（R-070）；音频清单/scratch 不替代全量 manifest、不关闭恢复缺口；专有内容不打包不分发 |
| OTA 写入集 | 不变：解析器自测 22/22 接回归、真实样本 SKIP | L-006/PL-04 未关闭；官改接受官方 OTA 及 7.5 GiB 组上限扩组行为未知，OTA 前单独评估、不得预先手工改 metadata；建议 ★备份—探针窗口冻结 OTA |
| super / 分区前提 | 不变：官改重建 LP metadata 为最可信成因，物理 11.0 GiB / 声明 7.5 GiB | 3.5 GiB 尾部与声明域余量仍禁用（R-066）；R-004 不整体关闭，GPT 原始表项/PL-02 未采；ESP 1 GiB + linux 64 GiB 仅设计值，实施须 PL-01..09 + ☆全量备份 + GPT 单独授权 |
| 探针介质 / 变量面 / 登录面 | 不变：P-05M、SiPolicy 二选一、pstore 三选一、EFI 变量面登记；dropbear EQ-1 仓外首建关闭（2026.95 双验，产物不入仓） | 探针授权前定版 SiPolicy/pstore 并备齐介质 manifest；清单全勾不产生设备动作授权；「RAM-only 零写入」为目标表述；dropbear 逻辑冒烟未跑、真实钥未注入，不改变探针门禁 |
| 静态回归 / 研究包 / 异地 | 回归最新全套实跑（DV，12:07 CST）80 pass / 0 fail / 9 skip（链接 880/0）；研究包 304 条目、11,166,359 B、SHA256 `be2f9a7f…2965`（304/304 校验 OK，登记同步待集成批） | 同卷快照不满足异地门禁；专有固件不进包；快照后新文件不在包内；计数带时点（R-072 不关闭） |

### ★/☆ 备份门禁（V6 口径，未满足项不变）

以下任一 ★ 缺失探针默认 NO-GO，豁免须用户明示残余风险；采集包哈希、区段冻结表、官方包文件级就绪、纸面演练、研究包、音频清单、hashtree 执行中状态、dropbear 仓外首建均不替代：

- ★ 整镜像备份（启动链小分区整镜像、全 LUN GPT 快照、super metadata 全 slot 对账、槽位双采一致）——未满足。
- ★ 校准/基带 NV（persist、modemst 等）加密异地备份——未采集，禁止他机镜像套用、禁止外传。
- ★ userdata 不可替代数据文件级备份 + 账号恢复确认——项目侧无完成记录，裸 userdata 镜像不作备份（FBE）。
- ★ 研究成果与备份集异地快照——同卷不满足，异地介质决定与执行待用户。
- ☆ 双槽全量启动链、动态分区清单哈希、userdata 全量、恢复主机只读识别演练——未满足。
- 设备侧 ARB、U1 字节等同、fastboot 通道、strap 电平/DDIC——未核。

### 决策队列（顺序不变，V6）

① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版（候选目录约 12:11 CST 实查仍空）；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项，可与只读补采合并授权）；③ RAM-only 探针单独授权（绑完整镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。每步互不替代，报选项字母不连带探针/刷写授权，本文不授权任何设备动作。

## 2026-12-24 并行 GQ：恢复状态 V7（append-only，约 12:13 CST）

> 本节为追加当前口径，不改写上方历史正文；与 GE V6 节冲突时以本节为准（官改口径承 EJ 不变）。依据：[阶段报告 V7](docs/STAGE_REPORT_V7_2026-12-24.md)、[简报 V7](docs/BRIEFING_V7_2026-12-24.md)、[一致性审计 V6](docs/audit/CONSISTENCY_V6_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/切槽/重锁；不含可照抄的刷写或分区命令序列。定版建议不变：官方同版本 Fastboot 包唯一恢复骨干、第三方 REC 仅辅助、CN/Global 不混用、永不 `flash_all_lock`/不重锁。**恢复骨干仍未成立**，探针 NO-GO 不变。

### 骨干要素增量（V6 后）

| 要素 | V7 状态 | 证据/边界 |
|---|---|---|
| hashtree / vbmeta 链 | 真实六分区复算执行中：本节实查 `firmware/scratch-hashtree/super.img` 5,466,019,328 B 仍增长，未出结果，真实复算仍 **2/8** | 仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8 并关闭 G-D5，子集/INCOMPLETE/FAIL 不关闭；部分文件不得作对账输入；FEC 未验；样本自洽 ≠ 设备信任根/ARB |
| 固件供给清单 | vendor/odm 音频清单定版不变；`firmware/scratch-wifi/` 约 4.7G 提取中间物续增 | 本节实查 `firmware/vendor-odm-manifest.tsv` 仍不存在，全量供给未闭包（R-070）；音频清单/scratch 不替代全量 manifest、不关闭恢复缺口；专有内容不打包不分发 |
| OTA 写入集 | 不变：解析器自测 22/22 接回归、真实样本 SKIP | L-006/PL-04 未关闭；官改接受官方 OTA 及 7.5 GiB 组上限扩组行为未知，OTA 前单独评估、不得预先手工改 metadata；建议 ★备份—探针窗口冻结 OTA |
| super / 分区前提 | 不变：官改重建 LP metadata 为最可信成因，物理 11.0 GiB / 声明 7.5 GiB | 3.5 GiB 尾部与声明域余量仍禁用（R-066）；R-004 不整体关闭，GPT 原始表项/PL-02 未采；ESP 1 GiB + linux 64 GiB 仅设计值，实施须 PL-01..09 + ☆全量备份 + GPT 单独授权 |
| 探针介质 / 变量面 / 登录面 | 不变：P-05M、SiPolicy 二选一、pstore 三选一、EFI 变量面登记；dropbear EQ-1 仓外首建关闭承 V6 | 探针授权前定版 SiPolicy/pstore 并备齐介质 manifest；清单全勾不产生设备动作授权；「RAM-only 零写入」为目标表述；dropbear 逻辑冒烟未跑、真实钥未注入，不改变探针门禁 |
| 静态回归 / 研究包 / 异地 | 回归 80 pass / 0 fail / 9 skip 多跑实测（约 12:07–12:09 CST）；研究包 308 条目、11,184,943 B、SHA256 `9c8e914f…98d3`（308/308 校验 OK，指针以 EVIDENCE_INDEX 登记处为准） | 同卷快照不满足异地门禁；专有固件不进包；快照后新文件不在包内；计数带时点（R-072 不关闭） |

### ★/☆ 备份门禁（V7 口径，未满足项不变）

以下任一 ★ 缺失探针默认 NO-GO，豁免须用户明示残余风险；采集包哈希、区段冻结表、官方包文件级就绪、纸面演练、研究包、音频清单、hashtree 执行中状态、dropbear 仓外首建均不替代：

- ★ 整镜像备份（启动链小分区整镜像、全 LUN GPT 快照、super metadata 全 slot 对账、槽位双采一致）——未满足。
- ★ 校准/基带 NV（persist、modemst 等）加密异地备份——未采集，禁止他机镜像套用、禁止外传。
- ★ userdata 不可替代数据文件级备份 + 账号恢复确认——项目侧无完成记录，裸 userdata 镜像不作备份（FBE）。
- ★ 研究成果与备份集异地快照——同卷不满足，异地介质决定与执行待用户。
- ☆ 双槽全量启动链、动态分区清单哈希、userdata 全量、恢复主机只读识别演练——未满足。
- 设备侧 ARB、U1 字节等同、fastboot 通道、strap 电平/DDIC——未核。

### 决策队列（顺序不变，V7）

① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版（候选目录约 12:13 CST 实查仍空）；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项，可与只读补采合并授权）；③ RAM-only 探针单独授权（绑完整镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。每步互不替代，报选项字母不连带探针/刷写授权，本文不授权任何设备动作。

## 2026-12-24 并行 HD：恢复状态 V8（append-only，约 12:15 CST）

> 本节为追加当前口径，不改写上方历史正文；与 GQ V7 节冲突时以本节为准（官改口径承 EJ 不变）。依据：[阶段报告 V8](docs/STAGE_REPORT_V8_2026-12-24.md)、[简报 V8](docs/BRIEFING_V8_2026-12-24.md)、[一致性审计 V7](docs/audit/CONSISTENCY_V7_2026-12-24.md)、[dropbear EQ-2/EQ-3](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/切槽/重锁；不含可照抄的刷写或分区命令序列。定版建议不变：官方同版本 Fastboot 包唯一恢复骨干、第三方 REC 仅辅助、CN/Global 不混用、永不 `flash_all_lock`/不重锁。**恢复骨干仍未成立**，探针 NO-GO 不变。

### 骨干要素增量（V7 后）

| 要素 | V8 状态 | 证据/边界 |
|---|---|---|
| hashtree / vbmeta 链 | 真实六分区复算执行中：本节实查 `firmware/scratch-hashtree/super.img` 6,763,570,688 B 仍增长，未出结果，真实复算仍 **2/8** | 仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8 并关闭 G-D5，子集/INCOMPLETE/FAIL 不关闭；部分文件不得作对账输入；FEC 未验；样本自洽 ≠ 设备信任根/ARB |
| 固件供给清单 | vendor/odm 音频清单定版不变；`firmware/scratch-wifi/` 约 5.5G 提取中间物续增 | 本节实查 `firmware/vendor-odm-manifest.tsv` 仍不存在，全量供给未闭包（R-070）；音频清单/scratch 不替代全量 manifest、不关闭恢复缺口；专有内容不打包不分发 |
| OTA 写入集 | 不变：解析器自测 22/22 接回归、真实样本 SKIP | L-006/PL-04 未关闭；官改接受官方 OTA 及 7.5 GiB 组上限扩组行为未知，OTA 前单独评估、不得预先手工改 metadata；建议 ★备份—探针窗口冻结 OTA |
| super / 分区前提 | 不变：官改重建 LP metadata 为最可信成因，物理 11.0 GiB / 声明 7.5 GiB | 3.5 GiB 尾部与声明域余量仍禁用（R-066）；R-004 不整体关闭，GPT 原始表项/PL-02 未采；ESP 1 GiB + linux 64 GiB 仅设计值，实施须 PL-01..09 + ☆全量备份 + GPT 单独授权 |
| 探针介质 / 变量面 / 登录面 | 不变：P-05M、SiPolicy 二选一、pstore 三选一、EFI 变量面登记；dropbear EQ-2/EQ-3 逻辑冒烟关闭至 `SMOKE_LOGIC_ONLY` | 探针授权前定版 SiPolicy/pstore 并备齐介质 manifest；清单全勾不产生设备动作授权；「RAM-only 零写入」为目标表述；pin aarch64/T5 未关闭、真实钥未注入，不改变探针门禁 |
| 静态回归 / 研究包 / 异地 | 回归 80 pass / 0 fail / 9 skip 多跑实测（约 12:07–12:09 CST），证据哈希同步窗口 55/0/1（约 12:15 CST）；研究包 312 条目、11,214,391 B、SHA256 `cb676176…4157`（312/312 校验 OK，指针以 EVIDENCE_INDEX 登记处为准） | 同卷快照不满足异地门禁；专有固件不进包；快照后新文件不在包内；计数带时点（R-072 不关闭） |

### ★/☆ 备份门禁（V8 口径，未满足项不变）

以下任一 ★ 缺失探针默认 NO-GO，豁免须用户明示残余风险；采集包哈希、区段冻结表、官方包文件级就绪、纸面演练、研究包、音频清单、hashtree 执行中状态、dropbear 逻辑冒烟均不替代：

- ★ 整镜像备份（启动链小分区整镜像、全 LUN GPT 快照、super metadata 全 slot 对账、槽位双采一致）——未满足。
- ★ 校准/基带 NV（persist、modemst 等）加密异地备份——未采集，禁止他机镜像套用、禁止外传。
- ★ userdata 不可替代数据文件级备份 + 账号恢复确认——项目侧无完成记录，裸 userdata 镜像不作备份（FBE）。
- ★ 研究成果与备份集异地快照——同卷不满足，异地介质决定与执行待用户。
- ☆ 双槽全量启动链、动态分区清单哈希、userdata 全量、恢复主机只读识别演练——未满足。
- 设备侧 ARB、U1 字节等同、fastboot 通道、strap 电平/DDIC——未核。

### 决策队列（顺序不变，V8）

① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版（候选目录约 12:15 CST 实查仍空）；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项，可与只读补采合并授权）；③ RAM-only 探针单独授权（绑完整镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。每步互不替代，报选项字母不连带探针/刷写授权，本文不授权任何设备动作。

## 2026-12-24 并行 HU：恢复状态 V9（append-only，约 12:18 CST）

> 本节为追加当前口径，不改写上方历史正文；与 HD V8 节冲突时以本节为准（官改口径承 EJ 不变）。依据：[阶段报告 V9](docs/STAGE_REPORT_V9_2026-12-24.md)、[简报 V9](docs/BRIEFING_V9_2026-12-24.md)、[一致性审计 V8](docs/audit/CONSISTENCY_V8_2026-12-24.md)、[dropbear EQ-2/EQ-3](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/切槽/重锁；不含可照抄的刷写或分区命令序列。定版建议不变：官方同版本 Fastboot 包唯一恢复骨干、第三方 REC 仅辅助、CN/Global 不混用、永不 `flash_all_lock`/不重锁。**恢复骨干仍未成立**，探针 NO-GO 不变。

### 骨干要素增量（V8 后）

| 要素 | V9 状态 | 证据/边界 |
|---|---|---|
| hashtree / vbmeta 链 | 真实六分区复算执行中：本节实查 `firmware/scratch-hashtree/super.img` 8,561,346,048 B 仍增长，未出结果，真实复算仍 **2/8** | 仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8 并关闭 G-D5，子集/INCOMPLETE/FAIL 不关闭；部分文件不得作对账输入；FEC 未验；样本自洽 ≠ 设备信任根/ARB |
| 固件供给清单 | vendor/odm 音频清单定版不变 | 本节实查 `firmware/vendor-odm-manifest.tsv` 仍不存在，全量供给未闭包（R-070）；音频清单/scratch 不替代全量 manifest、不关闭恢复缺口；专有内容不打包不分发 |
| OTA 写入集 | 不变：解析器自测 22/22 接回归、真实样本 SKIP | L-006/PL-04 未关闭；官改接受官方 OTA 及 7.5 GiB 组上限扩组行为未知，OTA 前单独评估、不得预先手工改 metadata；建议 ★备份—探针窗口冻结 OTA |
| super / 分区前提 | 不变：官改重建 LP metadata 为最可信成因，物理 11.0 GiB / 声明 7.5 GiB | 3.5 GiB 尾部与声明域余量仍禁用（R-066）；R-004 不整体关闭，GPT 原始表项/PL-02 未采；ESP 1 GiB + linux 64 GiB 仅设计值，实施须 PL-01..09 + ☆全量备份 + GPT 单独授权 |
| 探针介质 / 变量面 / 登录面 | 不变：P-05M、SiPolicy 二选一、pstore 三选一、EFI 变量面登记；dropbear EQ-2/EQ-3 逻辑冒烟关闭至 `SMOKE_LOGIC_ONLY` | 探针授权前定版 SiPolicy/pstore 并备齐介质 manifest；清单全勾不产生设备动作授权；「RAM-only 零写入」为目标表述；pin aarch64/T5 未关闭、真实钥未注入，不改变探针门禁 |
| 静态回归 / 研究包 / 异地 | 回归 GR 约 12:13–12:14 CST 实跑 80/0/9、链接 1070/0，证据哈希约 12:17 CST 同步窗口 55/0/1；研究包 316 条目、11,176,820 B、SHA256 `d59e4ca9…cd20`（316/316 校验 OK，登记已同步，指针以 EVIDENCE_INDEX 登记处为准） | 同卷快照不满足异地门禁；专有固件不进包；快照后新文件不在包内；计数带时点（R-072 不关闭） |

### ★/☆ 备份门禁（V9 口径，未满足项不变）

以下任一 ★ 缺失探针默认 NO-GO，豁免须用户明示残余风险；采集包哈希、区段冻结表、官方包文件级就绪、纸面演练、研究包、音频清单、hashtree 执行中状态、dropbear 逻辑冒烟均不替代：

- ★ 整镜像备份（启动链小分区整镜像、全 LUN GPT 快照、super metadata 全 slot 对账、槽位双采一致）——未满足。
- ★ 校准/基带 NV（persist、modemst 等）加密异地备份——未采集，禁止他机镜像套用、禁止外传。
- ★ userdata 不可替代数据文件级备份 + 账号恢复确认——项目侧无完成记录，裸 userdata 镜像不作备份（FBE）。
- ★ 研究成果与备份集异地快照——同卷不满足，异地介质决定与执行待用户。
- ☆ 双槽全量启动链、动态分区清单哈希、userdata 全量、恢复主机只读识别演练——未满足。
- 设备侧 ARB、U1 字节等同、fastboot 通道、strap 电平/DDIC——未核。

### 决策队列（顺序不变，V9）

① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版（候选目录约 12:18 CST 实查仍空）；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项，可与只读补采合并授权）；③ RAM-only 探针单独授权（绑完整镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。每步互不替代，报选项字母不连带探针/刷写授权，本文不授权任何设备动作。

## 2026-12-24 并行 IM：恢复状态 V10（append-only，约 12:21 CST）

> 本节为追加当前口径，不改写上方历史正文；与 HU V9 节冲突时以本节为准（官改口径承 EJ 不变）。依据：[阶段报告 V12](docs/STAGE_REPORT_V12_2026-12-24.md)、[简报 V12](docs/BRIEFING_V12_2026-12-24.md)、[一致性审计 V10](docs/audit/CONSISTENCY_V10_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/切槽/重锁；不含可照抄的刷写或分区命令序列。定版建议不变：官方同版本 Fastboot 包唯一恢复骨干、第三方 REC 仅辅助、CN/Global 不混用、永不 `flash_all_lock`/不重锁。**恢复骨干仍未成立**，探针 NO-GO 不变。

### 骨干要素增量（V9 后）

| 要素 | V10 状态 | 证据/边界 |
|---|---|---|
| hashtree / vbmeta 链 | 真实六分区复算执行中：本节实查 `firmware/scratch-hashtree/super.img` 10,193,028,608 B 仍增长，未出结果，真实复算仍 **2/8** | 仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8 并关闭 G-D5，子集/INCOMPLETE/FAIL 不关闭；部分文件不得作对账输入；FEC 未验；样本自洽 ≠ 设备信任根/ARB |
| 固件供给清单 | 全量 `firmware/vendor-odm-manifest.tsv` 已落盘（本节复算 719,991 B、SHA256 `ee15659f…e3ae`、6,196 行），音频子清单被覆盖 | **manifest 存在 ≠ 供给闭包，R-070 不关闭**：369 token 求交、独立镜像成员清单、`.mdt` 枚举、反向表未做；manifest/scratch 不关闭恢复缺口；专有内容不打包不分发，manifest 本体未入研究包 |
| OTA 写入集 | 不变：解析器自测 22/22 接回归、真实样本 SKIP | L-006/PL-04 未关闭；官改接受官方 OTA 及 7.5 GiB 组上限扩组行为未知，OTA 前单独评估、不得预先手工改 metadata；建议 ★备份—探针窗口冻结 OTA |
| super / 分区前提 | 不变：官改重建 LP metadata 为最可信成因，物理 11.0 GiB / 声明 7.5 GiB | 3.5 GiB 尾部与声明域余量仍禁用（R-066）；R-004 不整体关闭，GPT 原始表项/PL-02 未采；ESP 1 GiB + linux 64 GiB 仅设计值，实施须 PL-01..09 + ☆全量备份 + GPT 单独授权 |
| 探针介质 / 变量面 / 登录面 | 不变：P-05M、SiPolicy 二选一、pstore 三选一、EFI 变量面登记；dropbear 上限 `SMOKE_LOGIC_ONLY` | 探针授权前定版 SiPolicy/pstore 并备齐介质 manifest；清单全勾不产生设备动作授权；「RAM-only 零写入」为目标表述；pin aarch64/T5 未关闭、真实钥未注入，不改变探针门禁 |
| 静态回归 / 研究包 / 异地 | 回归 HN 约 12:18–12:19 CST 实跑 79/1/9、链接 1229/0（唯一 FAIL 登记漂移），证据哈希 IF 约 12:21 CST 同步后 55/0/1；研究包 HX 版 324 条目、11,248,506 B、SHA256 `468ad3e5…22e98`（324/324 校验 OK，原子落盘，登记已同步，指针以 EVIDENCE_INDEX 登记处为准） | 同卷快照不满足异地门禁；专有固件不进包；快照后新文件不在包内；计数带时点（R-072 不关闭） |

### ★/☆ 备份门禁（V10 口径，未满足项不变）

以下任一 ★ 缺失探针默认 NO-GO，豁免须用户明示残余风险；采集包哈希、区段冻结表、官方包文件级就绪、纸面演练、研究包、全量 manifest、hashtree 执行中状态、dropbear 逻辑冒烟均不替代：

- ★ 整镜像备份（启动链小分区整镜像、全 LUN GPT 快照、super metadata 全 slot 对账、槽位双采一致）——未满足。
- ★ 校准/基带 NV（persist、modemst 等）加密异地备份——未采集，禁止他机镜像套用、禁止外传。
- ★ userdata 不可替代数据文件级备份 + 账号恢复确认——项目侧无完成记录，裸 userdata 镜像不作备份（FBE）。
- ★ 研究成果与备份集异地快照——同卷不满足，异地介质决定与执行待用户。
- ☆ 双槽全量启动链、动态分区清单哈希、userdata 全量、恢复主机只读识别演练——未满足。
- 设备侧 ARB、U1 字节等同、fastboot 通道、strap 电平/DDIC——未核。

### 决策队列（顺序不变，V10）

① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版（候选目录约 12:21 CST 实查仍空）；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项，可与只读补采合并授权）；③ RAM-only 探针单独授权（绑完整镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。每步互不替代，报选项字母不连带探针/刷写授权，本文不授权任何设备动作。

## 2026-12-24 并行 JE：恢复状态 V11（append-only，约 12:24 CST）

> 本节为追加当前口径，不改写上方历史正文；与 IM V10 节冲突时以本节为准（官改口径承 EJ 不变）。依据：[阶段报告 V14](docs/STAGE_REPORT_V14_2026-12-24.md)、[简报 V14](docs/BRIEFING_V14_2026-12-24.md)、[一致性审计 V13](docs/audit/CONSISTENCY_V13_2026-12-24.md)、[固件供给对账](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/切槽/重锁；不含可照抄的刷写或分区命令序列。定版建议不变：官方同版本 Fastboot 包唯一恢复骨干、第三方 REC 仅辅助、CN/Global 不混用、永不 `flash_all_lock`/不重锁。**恢复骨干仍未成立**，探针 NO-GO 不变。

### 骨干要素增量（V10 后）

| 要素 | V11 状态 | 证据/边界 |
|---|---|---|
| hashtree / vbmeta 链 | 真实六分区复算未见结果登记：本节实查 `firmware/scratch-hashtree/super.img` 10,196,658,420 B、大小短时稳定，真实复算仍 **2/8** | 仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8 并关闭 G-D5，子集/INCOMPLETE/FAIL 不关闭；部分文件不得作对账输入；FEC 未验；样本自洽 ≠ 设备信任根/ARB |
| 固件供给对账 | 369 token 对账完成（判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`）：SUPPLIED 23 / AMBIG 0 / MISSING 323 / TEMPLATE-INST 10 / PERSIST-ONLY 2 / OUT-OF-SCOPE 11，onyx 子集 11/1/37，27 件预期独立镜像不得宣称真缺失，aw882xx PID monitor 八件全无为新未决；反向表已做（命中 54、未命中 302） | **对账完成 ≠ 供给闭包，R-070 不关闭**：独立镜像成员清单+重跑求交、`.mdt` 枚举、PID 供给源、RTP 映射、三处分叉未做；供给清单/对账不关闭恢复缺口；专有内容不打包不分发，manifest/对账本体未入研究包 |
| OTA 写入集 | 不变：解析器自测 22/22 接回归、真实样本 SKIP | L-006/PL-04 未关闭；官改接受官方 OTA 及 7.5 GiB 组上限扩组行为未知，OTA 前单独评估、不得预先手工改 metadata；建议 ★备份—探针窗口冻结 OTA |
| super / 分区前提 | 不变：官改重建 LP metadata 为最可信成因，物理 11.0 GiB / 声明 7.5 GiB | 3.5 GiB 尾部与声明域余量仍禁用（R-066）；R-004 不整体关闭，GPT 原始表项/PL-02 未采；ESP 1 GiB + linux 64 GiB 仅设计值，实施须 PL-01..09 + ☆全量备份 + GPT 单独授权 |
| 探针介质 / 变量面 / 登录面 | 不变：P-05M、SiPolicy 二选一、pstore 三选一、EFI 变量面登记；dropbear 上限 `SMOKE_LOGIC_ONLY` | 探针授权前定版 SiPolicy/pstore 并备齐介质 manifest；清单齐全不产生设备动作授权；「RAM-only 零写入」为目标表述；pin aarch64/T5 未关闭、真实钥未注入，不改变探针门禁 |
| 静态回归 / 研究包 / 异地 | 回归 IE 约 12:21–12:22 CST 全套实跑 **80/0/9**、链接 1298/0（9 SKIP 不折入），证据哈希约 12:23 CST 同步窗口 55/0/1（其间曾 54/1/1 漂移）；研究包 IO 版 329 条目、11,280,999 B、SHA256 `2940ef89…35f85`（329/329 校验 OK，原子落盘，登记已同步，指针以 EVIDENCE_INDEX 登记处为准） | 同卷快照不满足异地门禁；专有固件不进包；快照后新文件不在包内；计数带时点（R-072 不关闭） |

### ★/☆ 备份门禁（V11 口径，未满足项不变）

以下任一 ★ 缺失探针默认 NO-GO，豁免须用户明示残余风险；采集包哈希、区段冻结表、官方包文件级就绪、纸面演练、研究包、全量 manifest、369 对账、hashtree 执行中状态、dropbear 逻辑冒烟均不替代：

- ★ 整镜像备份（启动链小分区整镜像、全 LUN GPT 快照、super metadata 全 slot 对账、槽位双采一致）——未满足。
- ★ 校准/基带 NV（persist、modemst 等）加密异地备份——未采集，禁止他机镜像套用、禁止外传。
- ★ userdata 不可替代数据文件级备份 + 账号恢复确认——项目侧无完成记录，裸 userdata 镜像不作备份（FBE）。
- ★ 研究成果与备份集异地快照——同卷不满足，异地介质决定与执行待用户。
- ☆ 双槽全量启动链、动态分区清单哈希、userdata 全量、恢复主机只读识别演练——未满足。
- 设备侧 ARB、U1 字节等同、fastboot 通道、strap 电平/DDIC——未核。

### 决策队列（顺序不变，V11）

① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版（候选目录约 12:24 CST 实查仍空）；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项，可与只读补采合并授权）；③ RAM-only 探针单独授权（绑完整镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。每步互不替代，报选项字母不连带探针/刷写授权，本文不授权任何设备动作。

## 2026-12-24 并行 LT：hashtree 8/8 回填（append-only，约 12:42 CST）

> 本节为追加当前口径，不改写上方历史正文；与上方 hashtree
> 「2/8 / 执行中」表述冲突时以本节为准。依据 EC
> [HASHTREE_EXEC_RESULT_2026-12-24.md](docs/recovery/HASHTREE_EXEC_RESULT_2026-12-24.md)。
> 主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/
> 切槽/重锁。**恢复骨干仍未成立**，探针 NO-GO 不变。

| 要素 | LT 状态 | 证据/边界 |
|---|---|---|
| hashtree / vbmeta 链 | 真实六分区复算完成：mi_ext/system_ext/system/odm/vendor/product + 回归 vendor_dlkm/system_dlkm 全部 PASS（root 全值相等、存储树逐字节相等、footer/内嵌副本一致），全量 `PASS_STATIC_ONLY`、exit 0，hashtree 记 **8/8**，**G-D5 hashtree 部分关闭** | 检查点 `firmware/scratch-hashtree/checkpoint-full.json` 30,051 B、SHA256 前缀 `fa2d0e8c…467f8`；sparse `super.img` 10,196,658,420 B、SHA256 前缀 `ccd0040d…7c39`（专有 scratch 不进研究包）。**FEC 未验**（`fec_verified=false`，只登记哈希，未复算纠错），8/8 不得写成 FEC 有效；G-D5 另一半包内 CRC/MD5 清单仍未关闭，G-D5 不整体关闭。只证明同版本官方样本内部自洽 ≠ 设备信任根/ARB/U1/可刷 |
| 其余骨干要素 | 不变 | ★整镜像/NV 加密异地/userdata 文件级/异地快照、☆双槽全量、设备 ARB、U1、fastboot 通道均未满足；官方同版本 Fastboot 包唯一恢复骨干、第三方 REC 仅辅助、CN/Global 不混用、永不 `flash_all_lock`/不重锁。决策队列顺序不变，②★备份+异地仍为当前唯一需用户拍板项；本节不授权任何设备动作 |

## 2026-12-24 并行 MN：恢复状态 V12（append-only，约 12:47 CST）

> 本节为追加当前口径，不改写上方历史正文；与 JE V11 节及 LT
> hashtree 节冲突时以本节为准（官改口径承 EJ 不变）。依据：
> [阶段报告 V21](docs/STAGE_REPORT_V21_2026-12-24.md)、
> [简报 V21](docs/BRIEFING_V21_2026-12-24.md)、
> [一致性审计 V19](docs/audit/CONSISTENCY_V19_2026-12-24.md)、
> [hashtree 结果](docs/recovery/HASHTREE_EXEC_RESULT_2026-12-24.md)、
> [闭源 DXE 写面](docs/boot-chain/CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md)、
> [探针日手册](docs/boot-chain/PROBE_DAY_RUNBOOK.md)。
> 主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/
> 切槽/重锁；不含可照抄的刷写或分区命令序列。定版建议不变：
> 官方同版本 Fastboot 包唯一恢复骨干、第三方 REC 仅辅助、
> CN/Global 不混用、永不 `flash_all_lock`/不重锁。
> **恢复骨干仍未成立**，探针 NO-GO 不变。

### 骨干要素增量（V11/LT 后）

| 要素 | V12 状态 | 证据/边界 |
|---|---|---|
| hashtree / vbmeta 链 | 真实六分区 + 回归两分区全部 PASS、全量 `PASS_STATIC_ONLY` exit 0，样本内部 **8/8**，**G-D5 hashtree 部分关闭**（承 LT） | **FEC 未验**（`fec_verified=false`，合成实现/抽样不替代真实复算登记），8/8 不得写成 FEC 有效；G-D5 另一半包内 CRC/MD5 清单仍未关闭，G-D5 不整体关闭。只证明同版本官方样本内部自洽 ≠ 设备信任根/ARB/U1/可刷 |
| 固件供给对账 | 六源合并求交 SUPPLIED 48 / AMBIG 2 / MISSING 296，ACF 内嵌改判 EMBEDDED 8 后 MISSING **288**，onyx 子集 27/2/1/8/**11** | **R-070 推进至 6/7 仍未满足**：子集 MISSING 11 去向、RTP 映射、AMBIG/bd 分叉、`.mdt` 完整性、`/lib/firmware` 布局未决；供给存在 ≠ 运行时加载，供给清单/对账不关闭恢复缺口；专有内容不打包不分发，manifest/对账本体未入研究包 |
| OTA 写入集 | 不变：解析器自测 22/22 接回归、真实样本 SKIP | L-006/PL-04 未关闭；官改接受官方 OTA 及 7.5 GiB 组上限扩组行为未知，OTA 前单独评估、不得预先手工改 metadata；建议 ★备份—探针窗口冻结 OTA |
| super / 分区前提 | 不变：官改重建 LP metadata 为最可信成因，物理 11.0 GiB / 声明 7.5 GiB | 3.5 GiB 尾部与声明域余量仍禁用（R-066）；R-004 不整体关闭，GPT 原始表项/PL-02 未采；ESP 1 GiB + linux 64 GiB 仅设计值，实施须 PL-01..09 + ☆全量备份 + GPT 单独授权 |
| 探针介质 / 变量面 / 登录面 | P-05M、SiPolicy 二选一、pstore 三选一未拍板不变；写面口径增补：F-3 默认链逐卷自动执行 `\EFI\BOOT\BOOTAA64.EFI`、菜单永不选 FFU/Mass Storage、闭源 DXE blackbox/logfs 可能写日志分区、SFN 别名面已备原始 FAT 扫描器；便携 Nix 落地、pin dropbear 2026.95 求值达标、`flake.lock` 落仓 | 探针授权前定版 SiPolicy/pstore 并备齐介质 manifest 与 logfs/`uefivarstore` 基线 diff；清单齐全不产生设备动作授权；「RAM-only 零写入」为目标表述、整机未证。dropbear 产物未获取、S-C/T5 未关闭、真实钥未注入，上限 `SMOKE_LOGIC_ONLY`，不改变探针门禁 |
| 静态回归 / 研究包 / 异地 | 回归 KT 全套实跑 **87/0/10**、链接 1632/0（10 SKIP 不折入），证据哈希 MC 约 12:45 CST 同步后 57/0/1；研究包 LS 版 402 条目、11,523,076 B、SHA256 `8aef23df…d73`（402/402 校验 OK，登记已同步，指针以 EVIDENCE_INDEX 登记处为准，本节实查大小/条目/哈希一致） | 同卷快照不满足异地门禁；专有固件与 `tools/` 不进包；快照后新文件不在包内；计数带时点（R-072 不关闭） |

### ★/☆ 备份门禁（V12 口径，未满足项不变）

以下任一 ★ 缺失探针默认 NO-GO，豁免须用户明示残余风险；采集包哈希、区段冻结表、官方包文件级就绪、纸面演练、研究包、全量 manifest、合并求交、hashtree 8/8、dropbear 求值/逻辑冒烟均不替代：

- ★ 整镜像备份（启动链小分区整镜像、全 LUN GPT 快照、super metadata 全 slot 对账、槽位双采一致）——未满足。
- ★ 校准/基带 NV（persist、modemst 等）加密异地备份——未采集，禁止他机镜像套用、禁止外传。
- ★ userdata 不可替代数据文件级备份 + 账号恢复确认——项目侧无完成记录，裸 userdata 镜像不作备份（FBE）。
- ★ 研究成果与备份集异地快照——同卷不满足，异地介质决定与执行待用户。
- ☆ 双槽全量启动链、动态分区清单哈希、userdata 全量、恢复主机只读识别演练——未满足。
- 设备侧 ARB、U1 字节等同、fastboot 通道、strap 电平/DDIC——未核。

### 决策队列（顺序不变，V12）

① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版（候选目录本节实查仍空，0 项）；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项，可与只读补采合并授权）；③ RAM-only 探针单独授权（绑完整镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）；④ 第三方 ROM/REC 与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。每步互不替代，报选项字母不连带探针/刷写授权，本文不授权任何设备动作。

## 2026-12-24 并行 NH：恢复状态 V13（append-only，约 13:01 CST）

> 本节为追加当前口径，不改写上方历史正文；与 MN V12 节冲突时
> 以本节为准（官改口径承 EJ 不变）。依据：
> [阶段报告 V23](docs/STAGE_REPORT_V23_2026-12-24.md)、
> [简报 V23](docs/BRIEFING_V23_2026-12-24.md)、
> [一致性审计 V20](docs/audit/CONSISTENCY_V20_2026-12-24.md)、
> [T5 裁定](docs/nixos/DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md)。
> 主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/
> 切槽/重锁；不含可照抄的刷写或分区命令序列。定版建议不变：
> 官方同版本 Fastboot 包唯一恢复骨干、第三方 REC 仅辅助、
> CN/Global 不混用、永不 `flash_all_lock`/不重锁。
> **恢复骨干仍未成立**，探针 NO-GO 不变。

### 骨干要素增量（V12 后）

| 要素 | V13 状态 | 证据/边界 |
|---|---|---|
| hashtree / vbmeta 链 | 承 V12：样本内部 **8/8**，**G-D5 hashtree 部分关闭** | **FEC 未验**、包内 CRC/MD5 半未关闭，G-D5 不整体关闭；样本自洽 ≠ 设备信任根/ARB/U1/可刷 |
| 固件供给对账 | 承 V12 的 48/2/8/288、onyx 子集 MISSING 11；LQ mdt 在表七集完整、三集零供给未决 | **R-070 仍 6/7 未满足**；供给存在 ≠ 运行时加载，供给清单/对账/mdt 完整不关闭恢复缺口；专有内容不打包不分发 |
| OTA 写入集 | 不变：解析器自测 22/22 接回归、真实样本 SKIP | L-006/PL-04 未关闭；官改接受官方 OTA 及 7.5 GiB 组上限扩组行为未知，OTA 前单独评估、不得预先手工改 metadata；建议 ★备份—探针窗口冻结 OTA |
| super / 分区前提 | 不变：官改重建 LP metadata 为最可信成因，物理 11.0 GiB / 声明 7.5 GiB | 3.5 GiB 尾部与声明域余量仍禁用（R-066）；R-004 不整体关闭，GPT 原始表项/PL-02 未采；ESP 1 GiB + linux 64 GiB 仅设计值，实施须 PL-01..09 + ☆全量备份 + GPT 单独授权 |
| 探针介质 / 变量面 / 登录面 | P-05M、SiPolicy 二选一、pstore 三选一未拍板不变，LSM A/B/C 新增待拍板（MR 默认净效果禁用 SELinux，NB 已入决策队列）；登录链闭合：MO A2 身份、MU 静态 busybox 15/15、MX qemu 目标件回环登录、ND 裁定 **`SMOKE_PASS_T5`**、MV 打包器默认 require 关闭无钥残余 | 探针授权前定版 SiPolicy/pstore/LSM 并备齐介质 manifest 与 logfs/`uefivarstore` 基线 diff；清单齐全不产生设备动作授权；「RAM-only 零写入」为目标表述、整机未证。T5 ≠ stage1 SSH 就绪：真实唯一钥源、T4 derivation、设备通道未关闭，不改变探针门禁 |
| 静态回归 / 研究包 / 异地 | 回归 LV/MS 全套实跑 **99/0/14**（14 SKIP 不折入），证据哈希 NC 约 13:00 CST 同步后 57/0/1；研究包 MZ 版 429 条目、11,576,456 B、SHA256 `272fd0cc…d8`（429/429 校验 OK，登记已同步，指针以 EVIDENCE_INDEX 登记处为准，本节实查大小/条目/哈希一致） | 同卷快照不满足异地门禁；专有固件与 `tools/` 不进包；快照后新文件不在包内；计数带时点（R-072 不关闭） |

### ★/☆ 备份门禁（V13 口径，未满足项不变）

以下任一 ★ 缺失探针默认 NO-GO，豁免须用户明示残余风险；采集包哈希、区段冻结表、官方包文件级就绪、纸面演练、研究包、全量 manifest、合并求交、hashtree 8/8、mdt 完整、T5 裁定均不替代：

- ★ 整镜像备份（启动链小分区整镜像、全 LUN GPT 快照、super metadata 全 slot 对账、槽位双采一致）——未满足。
- ★ 校准/基带 NV（persist、modemst 等）加密异地备份——未采集，禁止他机镜像套用、禁止外传。
- ★ userdata 不可替代数据文件级备份 + 账号恢复确认——项目侧无完成记录，裸 userdata 镜像不作备份（FBE）。
- ★ 研究成果与备份集异地快照——同卷不满足，异地介质决定与执行待用户。
- ☆ 双槽全量启动链、动态分区清单哈希、userdata 全量、恢复主机只读识别演练——未满足。
- 设备侧 ARB、U1 字节等同、fastboot 通道、strap 电平/DDIC——未核。

### 决策队列（顺序不变，V13）

① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版（候选目录本节实查仍空，0 项）；② ★备份采集 + 异地快照授权（当前唯一需用户拍板项，可与只读补采合并授权）；③ RAM-only 探针单独授权（绑完整镜像哈希，SiPolicy/pstore/LSM 先行定版，当天复测时变项）；④ 第三方 ROM/REC 与 Linux 划区先后；⑤ 存储布局/GPT 实施（最后，单独授权）。每步互不替代，报选项字母不连带探针/刷写授权，本文不授权任何设备动作。

## 2026-12-24 并行 NJ：FEC 抽样回填（append-only，约 13:03 CST）

> 本段取代上方 V13 表 hashtree/vbmeta 行「FEC 未验」口径，
> 其余要素与 ★/☆ 门禁、决策队列不变；历史正文不回改。
> 主机侧登记 only，未碰设备。

- **FEC 抽样级实证（LX）**：LX 真实样本抽样复算（种子 `20261224`，每分区 4,096 种子随机+ 确定性边界层，实际 4,101–4,105/分区；6 super 分区经 sparse extent 读、2 dlkm 读独立 img；每分区 FEC 区全量重哈希与 EC checkpoint `fec_sha256` 8/8 相等为输入绑定）：8 分区全部 `PASS_SAMPLED_ONLY`，合计 **32,836 / 40,001,536 码字 parity 逐字节一致、零 mismatch**（product 4,105/20,004,864，余类推），exit 0、520.9 s。证明 LJ 公开格式模型（交织/parity 字节序/覆盖区=image+tree）与同版本官方样本生成端一致，样本 FEC 内容真实可复算、非随机填充。依据
  [AVB_FEC_SAMPLED_LX_2026-12-24.md](docs/recovery/AVB_FEC_SAMPLED_LX_2026-12-24.md)。
- **边界不变**：verdict 上限抽样级，`fec_verified=false` 不变（每分区 n≈4,096 对 0.1% 坏码字检出率约 98.3%、0.01% 约 33.6%；未抽 99.92% 码字未验证），不得置真、不得写成全量 FEC 有效；纠错恢复未对真实字节演练，全量 40,001,536 码字验证仍需向量化/C 实现、是否投入属决策事项。不证明信任根/U1 本机等同/ARB/可刷；G-D5 hashtree 部分已关闭（EC/LT）、FEC 仅抽样级，另一半包内 CRC/MD5 清单以 LU 判定为准，**G-D5 不整体关闭**；恢复骨干仍未成立，探针 NO-GO、UNVERIFIED 禁止刷写不变。LX 脚本读多 GB scratch，不进无输入静态回归，
  登记为真实样本项 SKIP 口径（接线归集成线）。
- 三道未跨之门不变：① 候选 symvers CRC + protected 交集
  （本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍空 0 项，
  不预称 KMI、签名三选一不得默认）；② ★备份整镜像 + 异地
  快照（当前唯一需用户拍板项）；③ 绑镜像哈希的探针单独授权。
  本段不授权任何设备动作；并行追加将致登记漂移
  （R-072 不关闭），须终局集成批同步。

## 2026-12-24 并行 NV：G-D5 关闭回填（append-only，约 13:52 CST）

> 本段取代上方 V13 表 hashtree/vbmeta 行与 NJ 段中
> 「另一半包内 CRC/MD5 清单以 LU 判定为准，G-D5 不
> 整体关闭」口径，其余要素、★/☆ 门禁与决策队列
> 不变；历史正文不回改。主机侧登记 only，未碰设备，
> 未运行包内任何脚本。依据 LU
> [PACKAGE_CRC_MD5_LU_2026-12-24.md](docs/recovery/PACKAGE_CRC_MD5_LU_2026-12-24.md)
> （SHA256 前缀 `4bcb6321…3938`）。

- **CRC/MD5 一半关闭（LU 实测）**：同版官方包单遍
  流式逐文件复算，`crclist` **42/42 PASS**（整文件
  标准 CRC32 逐项全等）、`sparsecrclist` **5/5 PASS**
  （super 14/14、userdata 3/3、rescue/metadata/
  vm-bootsys 各 1/1 分段 CRC 全等）。包内 109 成员
  **无 MD5 清单**（无 `md5sum.xml`，只有生成器
  脚本），MD5 一半以「清单不存在」定版，**不得宣称
  MD5 已验**，自算 MD5 仅作自有对照。清单覆盖
  `images/` 98 文件中的 47 件，未覆盖件不得默认已核。
- **G-D5 关闭**：EC hashtree **8/8**（样本内部）+
  LU CRC 42/42、sparse 5/5 + MD5 清单不存在定版，
  **G-D5 记关闭**（样本/包内部自洽级，不含 FEC
  全量验证）。
- **边界不变**：FEC 仅 LX 抽样级实证（32,836 /
  40,001,536 码字零 mismatch），`fec_verified=false`
  不变，未抽 99.92% 未验证，G-D5 关闭不得写成 FEC
  全量有效。CRC 全等只证明包内部自洽，不证明来源
  真实性、U1 本机等同、设备 ARB、信任根或可刷；
  ★备份、异地快照、探针授权等门禁无一因本段跨越，
  恢复骨干仍未成立，探针 NO-GO、UNVERIFIED 禁止
  刷写不变。本段不授权任何设备动作；并行追加将致
  登记漂移（R-072 不关闭），须终局集成批同步
  EVIDENCE_INDEX/索引/研究包登记（不在本线范围）。

## 2026-12-25 ★备份/异地/userdata 批量记账（append-only）

- **★A 集采集完成**：经用户打通的 Termux SSH 通道只读采集（未写设备，槽 `_a`，电量 71%），当前槽启动链 7/7 整镜像存 `backups/star-2026-12-25/`，字节数与分区容量逐件相等，`MANIFEST.sha256` 复算 10/10 OK；boot_a `b1bfa462…dd7`、vendor_boot_a `3e8ab871…e7a`、recovery_a `09f9aa5d…02f`、dtbo_a `f95ac015…668`、init_boot_a `c25e82da…4b3`、vbmeta_a `1ba85e86…9f2`、vbmeta_system_a `0c2c9cd8…b19`；boot/vbmeta 设备端二次哈希与 VM 副本一致。依据 [STAR_BACKUP_EXECUTION_PACKAGE_2026-12-25.md](docs/recovery/STAR_BACKUP_EXECUTION_PACKAGE_2026-12-25.md)。
- **B 集仅哈希登记**：persist `6753b29f…aaf`、modemst1 `e00a43a3…5e0`、modemst2 `f45d3631…bde`、fsg `e040d515…ef0`、fsc `30e14955…b58`；内容未进 VM，用户侧加密备份未勾选，★未齐。
- **异地 Drive 加密快照完成**：A 集+研究包 496 条目归档（未加密 112,902,960 B `0a0248b4…9822`）经 gpg AES256 对称加密为 112,903,075 B `c4810f07…854c`，上传用户 Google Drive 私有（shared=false），回读下载大小与 SHA256 逐字节一致，验证副本与未加密 tar 已删，本地 A 集原件保留。解密口令单独保管、未入 chat/记忆/包；口令单副本风险已提示用户抄存。依据 [OFFSITE_SNAPSHOT_PREUPLOAD_2026-12-25.md](docs/recovery/OFFSITE_SNAPSHOT_PREUPLOAD_2026-12-25.md)。
- **userdata 清单与采集停滞**：只读清单完成，核心不可替代集约 4.89 GiB/6,329 文件（DCIM 4.64 GiB、Pictures 259 MiB、Documents 3.3 MiB），Download 10.21 GiB 可选、Android 应用数据 42.1 GiB 默认排除；内容未采。经移动数据+VPN 中继采集耗流量，用户已批准核心集加密采集但执行停滞/待续（速率未实测，推断 4–17 分钟），不得记为已备份。依据 [USERDATA_INVENTORY_2026-12-25.md](docs/recovery/USERDATA_INVENTORY_2026-12-25.md)。
- **三门状态**：①候选 KMI CRC 层已闭合，残余签名定版（工作假设 (a)）+CFI/运行时未验；②★A 集+异地快照已完成，残余 B 集内容用户侧备份+userdata 内容未采，★门未齐；③绑哈希 RAM-only 探针单独授权未给。探针 **NO-GO**，全部产物 UNVERIFIED 禁刷。备份成立不等于恢复已证。

## 2026-12-25 恢复口径漂移回填（append-only，取代上节过时登记）

> 本段取代上方「2026-12-25 ★备份/异地/userdata 批量记账」
> 节中「B 集仅哈希登记……用户侧加密备份未勾选，★未齐」
> 与三门残余含 B 集的口径；历史正文不回改。主机侧登记
> only，未碰设备、未解密、未读口令。依据
> [RECOVERY_BACKBONE_RECHECK_2026-12-25.md](docs/recovery/RECOVERY_BACKBONE_RECHECK_2026-12-25.md)
> （61 行，`a0bb7516…ffd3`）及 PROJECT_STATUS 后续节。

- **B 集加密上云完成**：手机 Termux `su` dd 五分区
  （persist/modemst1/modemst2/fsg/fsc）哈希对账，
  modemst1/2、fsg、fsc 与登记一致，persist 为活文件
  系统时点哈希与旧登记不一致属正常；手机本地 gpg
  AES256 加密件 17,030,865 B `a93832d2…5238` 经通道
  取回上传 Google Drive 私有并回读一致，明文未落 VM，
  VM 仅留加密件副本 `backups/bset-2026-12-25/`。
  残余：口令 VM 单副本待用户抄存、手机明文文件夹待
  用户确认删除。★残余自此仅 userdata 核心集。
- **userdata 口径更新**：核心集约 4.89 GiB/6,329 文件
  仍仅清单、内容未采；移动数据中继采集已实证停滞并
  主动终止删残件，等 WiFi 同局域网或 USB，采集草案
  已备（dry-run 默认、真执行须单独授权）。不得记为
  已备份。
- **异地快照时点口径**：A 集+研究包 496 条目时点
  加密件 112,903,075 B `c4810f07…854c` Drive 私有
  回读一致；研究包此后增量未同步异地，引用须带时点
  （R-072 结构未关闭）。口令单副本待抄存不变。
- **缺口口径**：G-D5 已关闭（包内部自洽级，FEC 仅
  抽样、`fec_verified=false` 不变）；G-D8 时点快照级
  关闭；G-D3 大部关闭，残余 userdata 核心集；G-D2
  部分（官方包本体 10.8 GB 仍 VM 单副本）；G-D4 未演；
  G-D1 设备侧 ARB、G-D6 fastboot 通道、G-D7 U1 本机
  等同仍开放，☆双槽/GPT 快照未满足。
- **三门状态（取代上节）**：①KMI CRC 闭合+签名 (a)
  保留 protected 表已定版，残余 CFI/运行时未验；
  ②★A 集+B 集加密上云+异地快照已完成，残余仅
  userdata 核心集（等 WiFi/USB）与口令抄存；③探针
  第一段 FD 已授权待有电脑单次执行，第二段 UKI
  未授权（绑 v4 哈希）。通道零验证、实刷零次——
  **恢复骨干仍未成立**，不得承诺刷官方包即可恢复；
  探针 NO-GO（未执行前），全部产物 UNVERIFIED 禁刷。
