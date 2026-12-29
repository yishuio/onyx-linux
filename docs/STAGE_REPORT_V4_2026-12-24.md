# ONYX-LINUX 阶段报告 V4（2026-12-24 12:03 Asia/Shanghai，并行 EO）

> 承接 [阶段报告 V3](STAGE_REPORT_V3_2026-12-24.md)（汇总时点
> 11:51 CST），本版只汇总其后约 12 分钟并行线增量与用户
> 11:59 CST 补充说明，并重申未跨之门。主机侧汇总 only：
> 未连接/操作真实手机，未 ADB/Fastboot，未 `fastboot boot`，
> 未刷写/写分区/改 GPT·槽位，未重锁，未改 AVB/verity，
> 未上传敏感数据，未改共享看板。所有 FD/img/内核产物
> UNVERIFIED、禁止刷写；探针 NO-GO 不变。当前状态引用以
> `PROJECT_STATUS.md`/`TASK_BOARD.md` 最新追加段（DM/EJ 段）
> 与本版互核为准；计数/哈希引用均带时点。

## 0. 一页结论

- **路线不变**：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK
  r15 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor
  modules → NixOS 最小系统（L0 冻结子集）→ 独立 ESP+linux
  分区双系统 → 桌面门序 G1..G6。DT 单发布禁 ACPI 双发布，
  super/整槽禁区，官方包唯一恢复骨干、第三方 REC 仅辅助。
- **V3 后三件大事**：① 用户 11:59 CST 说明本机为**官改系统**
  （官方基础少量修改、底层与官方通用），super 7.5 GiB
  声明域成因解释收窄、门禁不放松（§2）；② 工具/设计层
  密集落地：Mesa 825 回移草案、staging 模板 T1–T3、OTA
  解析器、启动链区段冻结表、dtbo 热区/reserved 补扫、
  desktop host 分档（§3）；③ 静态回归推进至 **75/0/7**
  （EB 11:59 CST 实跑），其后接线首跑 76/1/7、预期
  77/0/7 待复跑确认（§4）。
- **关键路径仍无结果**：12:03 CST 实查
  `artifacts/kmi-candidate-2026-12-24/` 仍为空（无 symvers、
  无 protected/unprotected 两表），
  `firmware/vendor-odm-manifest.tsv` 仍不存在（供给未闭包）。
  工具层完成度不得折算为 KMI/供给/恢复/探针门禁进度。
- **仍未跨过的门**：候选 symvers CRC + protected 交集、★备份
  整镜像+异地快照、绑镜像哈希的探针单独授权。任一未齐，
  不得上机、不得刷写、不得划区。

## 1. 真正完成（主机侧实证，口径承 V3 §1，此处只记增量）

- **UEFI/KMI 样本侧口径不变**：SEC HOB 版 FD `c3c51e90…`/
  img `64ae5dd9…` 静态验收 14/14，运行时零验证；925 条
  .ko、必需集 3905/3905 CRC 全等、kmi-check 6344/6344
  仅样本自洽，候选兼容未证（见 §5）。
- **研究包 V4 快照**：`onyx-linux-research-2026-12-24.tar.gz`
  10,965,410 B、265 条目、SHA256 `dced20bc…3daa`
  （11:56:31 CST 快照，解包校验 265/265 OK，登记已同步）；
  firmware 专有内容排除，同卷快照不满足异地门禁，快照后
  落盘文件不在包内。
- **启动链样本区段冻结**（DX）：官方样本 Tier 1 七分区 +
  Tier 2 两分区的 image/tail/file_span 区段哈希与 1 MiB
  块图已冻结落盘（[BOOT_SEGMENT_FREEZE](evidence/BOOT_SEGMENT_FREEZE_2026-12-24.md)），
  为本机区段采集备好同口径对照；本机采集未授权未执行。
- **dtbo 两项补扫关闭（离线样本层）**：板级热区全表
  （[THERMAL_DTBO](hardware/THERMAL_DTBO_2026-12-24.md)：
  overlay 注入 23 区，12 个板级 NTC 区 trip 全 125 °C
  占位、无 cooling-maps，纯 Linux 不构成自动保护；
  电池温度认 `batt_therm`、与 `charger_therm` 为两个量）；
  reserved-memory 全扫（[RESERVED_DTBO](hardware/RESERVED_DTBO_2026-12-24.md)：
  142 fragment 仅三个动保留区，qseecom 动态池扩容
  20→200 MiB、新增 shm/splash，合并后固定区 46 项）。
  U1 本机等同未证，Linux 热/内存交接零验证，R-034/R-055
  残余不变。

## 2. 官改系统说明与 super 口径（用户 11:59 CST 补充，EJ 回填）

用户原话：「super可能是因为我是官改系统的原因，不过，
不必在意，只修改了很少的东西，底层仍然与官方系统通用」。

- **成因解释收窄**：LP metadata 7.5 GiB 声明域最可信解释
  为官改制作/刷入时重建 super/LP metadata（形态证据 +
  用户自述双支撑，具体打包者/工具/环节未证）；成因排查
  降为可选，不再是推进前置。物理块设备 11.0 GiB 子项
  已关闭；**R-004 不整体关闭**（GPT 原始表项/PL-02 仍缺）。
- **官方样本基线维持**：同版本官方包 `OS3.0.303.0.WOLCNXM`
  继续作内核/模块/固件/DT 分析基线；官改不等同 AOSP/移植
  类第三方 ROM，不套用其占双槽等风险口径。
- **红线不变**：「改动很少」不证明逐分区字节等同（U1 未证，
  super 内部等同已被实测否定）；3.5 GiB 物理尾部与声明域
  内余量仍禁用（R-066）；官改接受官方 OTA 的路径与
  7.5 GiB 组上限扩组行为未知，OTA 前单独评估、不得预先
  手工改 metadata；官方恢复会覆盖官改改动，★备份/异地
  门禁不豁免。「不必在意」仅指成因不必深究，不构成
  OTA/恢复/探针或任何设备动作授权。
- **启动链哈希新口径**：本机 5 个启动链整分区哈希与官方包
  镜像均不等（[BOOT_CHAIN_HASH_COMPARE](evidence/BOOT_CHAIN_HASH_COMPARE_2026-12-24.md)），
  对尾部残留敏感、不能判定有效内容被改；官改背景下部分
  分区有效内容不同属合理预期，区段哈希（清单已设计、
  样本冻结表已备，见 §1）判定目标为差异定位与归因，
  `init_boot`（KSU）/`vbmeta`（flags）差异为预期项。
  采集须单独批准，哈希不替代整镜像备份。

## 3. 并行线增量（V3 后，设计/离线/合成级）

- **图形**：pin Mesa 26.3.3 默认含 KGSL/Zink 选项但设备表
  无 Adreno 825 条目（checker FAIL 6/3），「yupei 补丁不再
  必需」只对含条目的主线成立；回移草案单文件 +28 行、
  三处适配，/tmp 试打后 checker PASS_STATIC_ONLY 9/0
  （`patches-draft/mesa-825-backport.md`，未应用未构建）；
  落地契约定版「一个补丁、零选项改动」，M0 路径 A 回移
  vs B 整 pin 升级待决（[MESA_OVERLAY_LANDING](nixos/MESA_OVERLAY_LANDING_2026-12-24.md)）。
  等价性残余、运行时 chip_id、GMU/zap 未关闭，L0 GPU OUT。
- **stage1 staging T1–T3**：登录模板入仓
  `nixos/stage1/staging-login/`（passwd/shells/group +
  MANIFEST 模式契约）、materializer 脚本自测 26/26、
  T3 合成端到端三项验收实测满足（[STAGING_T3_E2E](nixos/STAGING_T3_E2E_2026-12-24.md)，
  临时钥不入仓）。dropbear T5 冒烟准备完成但本机无
  ≥2026.95 二进制、**当前不能跑**（[DROPBEAR_SMOKE](nixos/DROPBEAR_SMOKE_2026-12-24.md)）；
  derivation 消费待 nix，真实钥注入为用户动作，空钥
  fail-closed；物化/合成 PASS 不证 SSH 登录可用（R-071）。
- **OTA 工具层**：payload 解析器落盘（自测 22/22、blob
  永不读、签名恒不验、L-006/PL-04 恒 false）并接回归，
  参考名单备齐；无真实 OTA 样本下载/解析，onyx 写入集、
  固件分区归属、官改 OTA 路径仍未知，L-006 未关闭。
  ★备份—探针窗口冻结 OTA 建议不变。
- **hashtree 执行准备**：剩余 6 分区复算的输入盘点、执行门
  E-1..E-5、四步顺序与禁降级开关已定版
  （[HASHTREE_EXEC_PREP](recovery/HASHTREE_EXEC_PREP_2026-12-24.md)）；
  唯一缺口 `super.img` 未解出、W manifest 未产出。
  准备完成 ≠ 执行完成：hashtree 仍 2/8、G-D5 部分关闭、
  FEC 未验，恢复骨干仍未成立。
- **探针介质门禁**：P-05M 子门禁已挂入 runbook/日志模板/
  主机清单，介质扫描脚本自测 38/38 并接回归；SiPolicy
  二选一（A 介质纪律 / B 禁用回调补丁草案未构建）与
  pstore 三选一、EFI 变量基线 H-1..H-4 仍待探针授权前
  定版，「RAM-only = 零写入」维持目标表述降级。
- **桌面/输入设计**：desktop host 分档 D0 骨架→D1 显示
  探针→D2 GNOME→D3 日常，档位开启以 G 门实测为前置
  （[DESKTOP_HOST](nixos/DESKTOP_HOST_2026-12-24.md)）；
  中文输入三方案（默认 Fcitx5+Rime 待实测）与缩放候选表
  做成用户勾选材料，整数缩放 2 冻结
  （[INPUT_SCALE](nixos/INPUT_SCALE_2026-12-24.md)）。
  未改构建输入，桌面不可宣称可构建/可用。
- **battery-guard 阈值登记**：原厂锚点/策略占位/禁止混用
  三类分表（[BATTERY_GUARD_THRESHOLDS](hardware/BATTERY_GUARD_THRESHOLDS_2026-12-24.md)），
  45/50 °C 保持保守占位，125 °C 占位 trip 禁作电池温度；
  登记 ≠ 标定，`charge_full` 不自洽不得标定口径不变。
- **一致性审计 V4**（[CONSISTENCY_V4](audit/CONSISTENCY_V4_2026-12-24.md)）：
  核心路线无新冲突；滞后项 V4-01..13 中官改入档、回归
  复跑、索引补收（未收 11 份）等已部分由 EJ/EB/ED 线
  处理，其余留集成批。风险登记至少 **72 条**
  （R-067..R-072），最高残余 R-034/R-051/R-055/R-064/
  R-033 + 恢复骨干未成立不变。

## 4. CI 回归口径（带时点，SKIP 不折入 PASS）

- EB 11:59 CST 全套实跑 **75 pass / 0 fail / 7 skip**，
  相对链接 647 条 0 断裂，证据哈希 48/0/1（SKIP-LARGE
  专有固件包未复算）。7 项 SKIP：nix/qemu 环境缺失、
  固件包大文件、mdt 真实供给、hashtree 真实六分区、
  calibration 真实录制、OTA 真实样本。
- 其后 materializer 接线首跑 76/1/7（12:01 CST，唯一
  FAIL 为证据哈希登记漂移），同步后预期 77/0/7，
  **复跑确认前不得引用 77 为实测**；70/0/4 仅作
  11:47 CST 历史口径。静态/合成 PASS 不是构建/启动/
  KMI/恢复/真机验证。

## 5. 关键路径与未跨之门（不变）

- **ACK 候选构建**：stock + fragment 两版进行中，12:03 CST
  候选目录仍为空，无 symvers/两表，**不得预称 KMI 通过**。
  关闭标准：两版 symvers 分别对 3905 必需集 CRC 全等 +
  protected/unprotected 两表条数及与 4189 unsigned +
  351 降级 signed 导出的交集入档（R-064 残余高）；
  fragment 7 新增 + 1 pin，TMPFS 两项 mismatch 时去项
  二分；签名三选一等两表后定版，不得默认。失败/OOM/
  mismatch 如实报阻塞，不静默换基线。
- **供给未闭包**（R-070）：需求侧 369 token 与对账脚本齐，
  vendor/odm 与 WiFi/蓝牙清单未落盘，mdt 真实对账 SKIP；
  专有固件不打包不分发。
- **★备份/异地**：整镜像、GPT 快照、NV 加密异地、userdata
  文件级、异地快照仍缺；采集包哈希、区段冻结表均不替代。
- **探针**：P-01..P-22 且 P-05M 全勾为门禁口径，当天复测
  时变项（电量/COW/userdata）、风险接受、绑镜像哈希
  单独授权仍缺，**NO-GO 不变**。

## 6. 仅设计 / 不得宣称清单

- 仅设计：ESP 1 GiB + linux 64 GiB 分区（PL-01..09）、
  桌面 D0–D3/G1..G6、主线 DTS 骨架（未编译）、Mesa
  overlay 落地、中文输入方案、hashtree 剩余 6 分区复算、
  SiPolicy 禁用补丁、区段哈希本机采集。
- 不得宣称：候选 KMI 已过、UEFI 已在真机执行、任一 Linux
  驱动可用、恢复骨干已成立、采集包/哈希等于备份、super
  尾部可用、官改等于逐字节等同官方、staging 合成等于
  SSH 就绪、Mesa checker 等于渲染验证、OTA 工具就绪
  等于 L-006 关闭、静态回归等于启动验证、generation
  回滚恢复 Android。
- 等单独授权：★备份采集+异地、区段哈希/GPT 等只读补采、
  RAM-only 探针、第三方 ROM/REC 刷写、一切 GPT/分区/
  槽位/刷写实施。

## 7. 决策队列与下一步（顺序不变）

1. 候选构建结果 → symvers/protected 交集 → 签名三选一定版；
2. ★备份采集 + 异地快照授权；
3. RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore
   先行定版，当天复测时变项）；
4. 第三方 ROM/REC 刷写与 Linux 划区先后；
5. 存储布局/GPT 实施（最后，单独授权）。

主机侧可继续并行：W/J 供给清单、hashtree 真实六分区
执行、回归复跑确认与索引补收（集成批，避免共享看板
并发）、候选结果集成。每步互不替代，本报告不授权
任何设备动作。
