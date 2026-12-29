# ONYX-LINUX 决策队列（一页版，2026-12-24 12:03 CST 口径，并行 ER）

> 主机侧汇总，未碰设备、未改共享看板（PROJECT_STATUS / TASK_BOARD /
> DECISION_LOG 均未动）；本页不授权任何设备动作。依据：
> [DECISION_LOG.md](../DECISION_LOG.md) DB/EJ 段、
> [BRIEFING_V4_2026-12-24.md](BRIEFING_V4_2026-12-24.md)、
> [STAGE_REPORT_V4_2026-12-24.md](STAGE_REPORT_V4_2026-12-24.md) §7。
> 全部产物 UNVERIFIED、禁止刷写；探针 **NO-GO**；R-001 纪律不变
> （Bootloader 已解锁为用户确认，属性伪装不判锁）。

**一句话**：主队列五步顺序不变、互不替代；当前卡在第 ① 步
等候选构建结果，你现在真正需要拍板的只有 ② 的授权范围，
③ 的两个子决策可在探针授权前再定，其余可延后。

## 主队列（顺序不变）

| # | 决策 / 授权 | 等什么 | 未定则卡住 | 你不回复时默认 |
|---|---|---|---|---|
| ① | ACK 候选结果 → symvers/protected 交集 → 签名三选一定版：(a) 保留 protected 求交 / (b) 清空清单（须明示）/ (c) 本机重签 system_dlkm | 构建产出；12:03 实查 `artifacts/kmi-candidate-2026-12-24/` 仍空，无 symvers/两表，不得预称 KMI 通过 | 候选内核定版、探针镜像构成 | 继续等结果；三选一**不得默认**，两表出来后带交集数字再请你定 |
| ② | ★备份采集 + 异地快照授权（整镜像、GPT、NV 加密异地、userdata 文件级） | 你的单独授权；采集包哈希 only ≠ 备份 | 探针放行、一切破坏性步骤 | 不采集、不碰设备；主机侧清单/脚本继续备齐 |
| ③ | RAM-only 探针单独授权（绑镜像哈希，当天复测时变项） | ①② 齐 + 下方两个子决策定版 + 风险接受 | UEFI 真机执行验证 | NO-GO 维持；不 `fastboot boot`、不刷写 |
| ④ | 第三方 ROM/REC 刷写与 Linux 划区先后 | 你是否/何时刷第三方的意向 | GPT 布局定版（第三方占双槽+super、清 userdata） | 按「先定划区、后刷第三方」做设计，不实施 |
| ⑤ | 存储布局/GPT 实施（ESP 1 GiB + linux 64 GiB 设计值） | PL-01..09 + ☆全量备份 + GPT 单独授权 | 双系统落盘 | 仅设计；super 3.5 GiB 尾部与组内余量禁用（R-066） |

## ③ 的前置子决策（探针授权前定版即可，现在不必答）

- **SiPolicy 二选一**：(A) 介质纪律（P-05M 已挂门禁，现为唯一防线）/
  (B) 禁用回调补丁（草案未应用未构建，推荐长期形态，落 B 后 A 降纵深）。
  未定版探针不放行。见
  [SIPOLICY_CALLBACK_2026-12-24.md](boot-chain/SIPOLICY_CALLBACK_2026-12-24.md)、
  [PROBE_MEDIA_2026-12-24.md](boot-chain/PROBE_MEDIA_2026-12-24.md)。
- **pstore 三选一**：(1) cmdline 禁用 efivars 后端（首选）/
  (2) ramoops 唯一后端源码证据 / (3) 显式接受 EFI 变量写入（须单独批准）。
  禁止默认；「RAM-only = 零写入」已降为目标表述，无变量基线/diff
  不得宣称零写入。见
  [RAMOOPS_2026-12-24.md](boot-chain/RAMOOPS_2026-12-24.md)、
  [EFI_VARS_SURFACE_2026-12-24.md](boot-chain/EFI_VARS_SURFACE_2026-12-24.md)。

## 可延后（不阻塞主队列，默认已备）

- **Mesa 825 条目**：回移补丁（草案 checker 9/0）vs 整 pin 升级二选一；
  L0 GPU OUT 冻结，未定不物化 overlay。见
  [MESA_PIN_2026-12-24.md](nixos/MESA_PIN_2026-12-24.md)、
  [MESA_OVERLAY_LANDING_2026-12-24.md](nixos/MESA_OVERLAY_LANDING_2026-12-24.md)。
- **中文输入 / 缩放**：默认 Fcitx5+Rime、整数缩放 2 起步实测，
  G3 后 D3 定版，须实测+你确认。见
  [INPUT_SCALE_2026-12-24.md](nixos/INPUT_SCALE_2026-12-24.md)。
- **OTA 处置**：建议 ★备份—探针窗口冻结 OTA；官改接受官方 OTA
  的行为与 7.5 GiB 组上限扩组未知，OTA 前单独评估、
  不得预先手改 metadata。见
  [OTA_RISK_2026-12-24.md](recovery/OTA_RISK_2026-12-24.md)。
- **只读补采范围**：GPT 原始表项、设备侧 ARB、strap 电平、
  启动链区段哈希——清单已备、未授权未执行，可与 ② 合并授权。
  见 [BOOT_HASH_COLLECT_2026-12-24.md](evidence/BOOT_HASH_COLLECT_2026-12-24.md)。
- **真实公钥注入**：你的动作；未注入前空钥 fail-closed，
  不得宣称 SSH 就绪（dropbear ≥2026.95 版本门亦待断言）。

## 已定版、不再重议（除非你明示推翻）

官改口径（11:59 自述：改动很少、底层与官方通用；super 7.5 GiB
按官改重建 metadata 理解、不再深究成因，但不证明逐字节等同、
不解除尾部禁用与备份门禁，见
[SUPER_CAUSE_2026-12-24.md](hardware/SUPER_CAUSE_2026-12-24.md) §8）；
L0 冻结、DT 单发布禁 ACPI 双发布、官方包唯一恢复骨干、
第三方 REC 仅辅助、永不重锁/`flash_all_lock`、CN/Global 不混用。

## 回复方式（任选其一即可，其余继续并行）

- 「② 授权，范围 = …」→ 启动 ★备份采集准备（仍逐项确认通道与落点）；
- 「② 暂缓」→ 主机侧继续，探针维持 NO-GO；
- 对 SiPolicy / pstore / Mesa 直接报选项字母 → 登记 DECISION_LOG
  后按该选项推进，不连带授权探针或刷写。

---

## V5 更新（2026-12-24 12:08 CST 口径，并行 FN，append-only）

> 本节为追加更新，不改写上方 ER 原文（原 72 行 / 5,257 B，
> 前缀 SHA256 `726cf04b…a9b0`）。主机侧汇总，未碰设备、
> 未改共享看板；本节不授权任何设备动作。依据：
> [BRIEFING_V5_2026-12-24.md](BRIEFING_V5_2026-12-24.md)、
> [STAGE_REPORT_V5_2026-12-24.md](STAGE_REPORT_V5_2026-12-24.md)、
> [CONSISTENCY_V5_2026-12-24.md](audit/CONSISTENCY_V5_2026-12-24.md)、
> [USER_REPLY_TEMPLATES_2026-12-24.md](USER_REPLY_TEMPLATES_2026-12-24.md)。
> 全部产物 UNVERIFIED、禁止刷写；探针 **NO-GO**；
> R-001 纪律不变。

**一句话（V5）**：决策队列五步顺序、互不替代关系与
「当前唯一需用户拍板项 = ② ★备份+异地授权」**全部不变**；
V4 后增量均为看板口径对齐、判据机检化、清单落盘与
决策材料层，**无新增用户决策项、无门禁跨越**，不得把
工具/登记层完成度折算为 KMI/供给/恢复/探针进度。

### 主队列 V5 复核（顺序不变）

| # | V5 状态 | 变化 / 未变 |
|---|---|---|
| ① | 仍等 ACK 候选结果；本线 12:08 CST 实查 `artifacts/kmi-candidate-2026-12-24/` 仍空，无 symvers、无 protected/unprotected 两表 | 未变：不得预称 KMI 通过；签名三选一 (a)/(b)/(c) 等两表交集数字后定版、**不得默认**，(b) 清空与 (c) 重签须明示 |
| ② | ★备份采集 + 异地快照仍未授权、未采集；采集包哈希、区段冻结表、研究包同卷快照均不替代 | 未变：**当前唯一需用户拍板项**；不回复默认不采集、不碰设备，主机侧清单继续备齐 |
| ③ | RAM-only 探针仍 NO-GO；P-05M 已挂门禁，SiPolicy 二选一与 pstore 三选一仍待探针授权前定版 | 未变：须 ①② 齐 + 子决策定版 + 绑镜像完整 SHA256 单独授权 + 当天复测时变项；「RAM-only = 零写入」维持目标表述 |
| ④ | 第三方 ROM/REC 与 Linux 划区先后仍待用户意向 | 未变：默认按「先定划区、后刷第三方」做设计不实施；官改不等同 AOSP/移植类第三方 ROM，不套用其口径 |
| ⑤ | GPT 实施仍最后、单独授权；ESP 1 GiB + linux 64 GiB 为设计值 | 未变：PL-01..09 + ☆全量备份未齐不实施；super 3.5 GiB 尾部与组内余量（62/67 MiB 双口径）均禁用（R-066） |

### V4 后增量对决策的影响（均不新增拍板项）

- **口径对齐批**：状态/任务/风险/决策/构建/恢复/驱动/
  主线/路线图/SBOM 已追加 V4 段，一致性 V5 无新冲突；
  上方 ER 队列与 DECISION_LOG EY 段顺序一致。回复模板
  已备，报选项字母只登记对应子决策，**不连带**探针、
  刷写或 ② 授权；未绑哈希/范围的口语（如「不必在意」）
  不构成设备授权。
- **dtbo 判据机检化**：reserved 14 项判据、thermal
  自测 11/11、battery-guard 阈值登记一致性已接回归
  （真实样本记 SKIP）。只关判据逻辑层，不改变 ③ 的
  探针前置：运行时 overlay 合并、热区可读与阈值标定
  仍须探针/实测，125 °C 占位 trip 禁作电池温度、
  `batt_therm`≠`charger_therm` 不变。回归计数引用须
  带时点（EU/DT 实跑 79/1/9、唯一 FAIL 为登记漂移；
  80/0/9 为预期口径，复跑确认前不得引作实测）。
- **vendor/odm 音频清单落盘**（W 线，370 行清单层，
  见 [VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)）：
  本线实查全量 `firmware/vendor-odm-manifest.tsv`
  仍不存在，供给闭包（R-070）未满足；不改变 L0
  音频 OUT 冻结，不新增音频决策项，G-A1 未全关。
- **dropbear 路线定版**：pin aarch64 为最终件首选、
  x86_64 自建先行（上限 `SMOKE_LOGIC_ONLY`）、强制
  ≥2026.95 + bundled-libtom + 源码双验；源码尚未
  下载、T5 维持 `SMOKE_BLOCKED`。真实公钥注入仍为
  用户动作（可延后项），未注入前空钥 fail-closed，
  不得宣称 SSH 就绪；此项不阻塞 ② 拍板。
- **hashtree 执行中**：EC 已开始选择性解出 super.img
  （12:08 CST 本线实查 scratch 文件仍在增长、未出
  结果登记）；hashtree 仍 2/8、FEC 未验。部分文件与
  烟雾子集不构成关闭证据，仅全六分区 exit 0
  `PASS_STATIC_ONLY`（禁降级开关）才记 8/8；不改变
  ②③ 门禁，恢复骨干仍未成立。
- **研究包滚动**：12:07 CST 快照 299 条目、
  SHA256 `3658d883…8100`（本线复算一致，登记同步
  待集成批）；firmware 专有排除，同卷 ≠ 异地，
  不替代 ② 的异地快照。登记漂移结构性复发
  （R-072）不关闭，引用数字/哈希须带时点。

### 可延后项 V5 复核（默认不变）

Mesa 825 回移 vs 整 pin 升级（M0 待决、未定不物化
overlay，L0 GPU OUT）；中文输入 Fcitx5+Rime 默认、
整数缩放 2（G3 后实测定版）；OTA 窗口冻结建议与
官改 OTA 单独评估（不得预先手改 metadata）；
只读补采范围（GPT/ARB/strap/区段哈希，可与 ②
合并授权）；真实公钥注入。以上均不阻塞 ②，
用户不回复时按上方默认继续主机侧并行。

### 回复方式（V5，与回复模板一致）

- 「② 授权，范围 = …」→ 启动 ★备份采集准备，
  仍逐项确认通道与落点，敏感项只加密异地；
- 「② 暂缓」→ 主机侧继续，探针维持 NO-GO；
- SiPolicy 报 A/B、pstore 报 (1)/(2)/(3)、
  Mesa 报 A/B/暂缓 → 只登记该子决策，
  不连带任何设备授权。模板见
  [USER_REPLY_TEMPLATES_2026-12-24.md](USER_REPLY_TEMPLATES_2026-12-24.md)。

---

## V6 更新：Mesa 825 决策材料（2026-12-24 约 12:43 CST 口径，并行 LY，append-only）

> 本节为追加更新，不改写上方 ER/FN 原文（追加前 161 行 /
> 11,017 B，SHA256 `cc2b8def…cf39c`）。主机侧汇总，未碰设备；
> 本节不授权任何设备动作。依据：
> [MESA_825_BUILD_COST_KJ_2026-12-24.md](nixos/MESA_825_BUILD_COST_KJ_2026-12-24.md)
> （KJ，205 行 / 13,449 B，SHA256 `9e116690…0100`）。
> **KJ 的条件式推荐不等于拍板，M0 仍待用户定版，本线不代选。**
> 全部产物 UNVERIFIED、禁止刷写；探针 **NO-GO**；L0 GPU OUT
> 冻结不变。主队列五步顺序与「当前唯一需用户拍板项 =
> ② ★备份+异地授权」不变，Mesa 仍为可延后项、不阻塞主队列。

### Mesa M0 待拍板项更新（取代上方「可延后」中 Mesa 条目的材料口径）

- **路径 A（825 条目 backport）**：差集为单文件补丁 +28 行、
  零 meson 选项改动、零依赖抬升；M0 定版后即可按 DP
  M1–M3 推进（L-eval 待 nix 主机、L-build-full 待 aarch64
  构建机），时间以构建机就绪后天计。重建面在隔离形态下
  仅 `mesa-onyx` 一包，`onyx-minimal` 零影响；pin 升到含
  条目版本后补丁按 DH §5 删除。KJ 条件式推荐为：**若桌面
  G2 准备需在 2027 年 2 月前推进，选 A**——该推荐以 G2
  时点为前提，不构成默认选择。
- **路径 B（等含条目 release 后整 pin 升级）**：2026-12-24
  `git ls-remote` 实测 Mesa tag 最高 `mesa-26.3.3`、无
  `mesa-27*` tag、主线 HEAD `afe44173…`，825 条目只在
  主线，**当前无可升目标**，现在升 pin 只付全闭包 churn
  且不关闭 checker FAIL。公开排期为二手来源（26.3.4 计划
  2026-12-30、27.0.0-rc1 计划 2027-01-27，正式版在其后
  数周，再加 nixpkgs 打包/cache 传播），B 可用点**不早于
  2027 年 2 月**且日期不可控；决策/执行时须以 tag 与 pin
  实测复核，不得以排期表作事实承诺。
- **路径 C（overlay 内只抬 Mesa src 到主线快照）**：KJ
  不推荐——构建量级同 A，差集却扩散到依赖下限、nixpkgs
  既有补丁适用性与 meson 选项漂移，src 为未发布快照。
  仅当 A 在 G2 像素校验因属性组等价性残余失败、且失败
  可归因于条目面而非 KGSL/GMU 时才重估 C；C 不列入
  本轮回复选项。
- **KJ 新增 codegen 实证**（超出 checker 模拟）：Mesa
  26.3.3 稀疏源码实际执行 freedreno 设备表 codegen，
  DH diff 抽取哈希与登记逐字一致、`git apply --check`
  通过、补丁后 checker PASS_STATIC_ONLY 9/0；生成头
  111,161 B（SHA256 `dbbcf287…e250`）含 825 记录指向
  `__info33`（chip=8、ccu=4、slices=2、VPC 六值与 med
  一致，内联 GPUProps 覆盖 gen1 默认值实证），未打补丁
  生成物无 825（负对照）；上游原样 `freedreno_dev_info.c`
  + 生成头在 x86_64 链接运行，裸 id 与 msm 形式命中同一
  `__info33`、patch 字节探针 NULL、exit 0，aarch64 交叉
  编译目标文件 ELF aarch64。checker 自测 10/10。
- **证据边界**：KJ 用最小 stub 头替代 Mesa `util/` 真实头，
  只证明设备表数据、codegen 模板、`dev_id_compare` 语义
  与结构体字段对齐；**不**证明完整 Mesa 构建、Turnip ICD
  加载、KGSL 枚举或渲染，未求值 Nix、未构建完整 Mesa。
  DH §4 等价性残余（主线属性组 quirk 未回移）不变，仍以
  G2 像素校验判定；runtime chip_id patch 字节、GMU/zap
  等既有未知不变。

### 回复方式（Mesa M0，与既有模板一致）

- 「Mesa 选 A」→ 登记 DECISION_LOG 后按 DP M1 起推进
  主机侧 overlay 物化/构建批次；不连带探针、刷写或
  ② 授权，L0 GPU OUT 不变。
- 「Mesa 选 B」→ 登记等待含条目 release 后整 pin 升级，
  未定版前不物化 overlay；release/pin 到位后先实测
  tag 与 checker 再议执行时点。
- 「Mesa 暂缓」→ 维持现状：不物化 overlay、L0 GPU OUT，
  材料已备齐至可拍板程度，后续报 A/B 即可。
- 不回复默认暂缓；KJ 推荐不得被引用为已选 A。

## V7 更新：LSM 定版子决策（2026-12-24 约 12:58 CST 口径，并行 NB，append-only）

- **新增可延后子决策（不改变主队列五步顺序）**：MR 实证合并 `lsm=landlock,yama,bpf` 净效果为仅 bpf（+capability）、SELinux 被禁用，landlock/yama 未编译为死名；不得保留隐式默认（pin 升级会静默改安全形态）。依据 [CMDLINE_DEFAULTS_MR_2026-12-24.md](nixos/CMDLINE_DEFAULTS_MR_2026-12-24.md)、[CONSISTENCY_V20_2026-12-24.md](audit/CONSISTENCY_V20_2026-12-24.md) V20-07。
- **候选**：A `security.lsm = lib.mkForce [ "bpf" ]`（与现净效果逐字等效、MR 建议项，SELinux 关闭登记 DECISION_LOG）；B `mkForce [ ]`（不生成 token，回退 selinux permissive+bpf，NixOS 无 policy 行为未知）；C `mkForce [ "selinux" "bpf" ]`（同 B 净效果、意图显式）。
- **回复方式**：「LSM 选 A/B/C」只登记子决策并据此改构建输入+复求值，不连带探针、刷写或 ②★备份授权；不回复默认维持现状且不得宣称默认无害。②★备份+异地仍为当前唯一需用户拍板的主队列项。
