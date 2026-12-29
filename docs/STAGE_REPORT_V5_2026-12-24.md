# ONYX-LINUX 阶段报告 V5（2026-12-24 12:07 Asia/Shanghai，并行 FI）

> 承接 [阶段报告 V4](STAGE_REPORT_V4_2026-12-24.md)（汇总时点
> 12:03 CST），本版只汇总其后约 4 分钟并行线增量，并重申
> 未跨之门。主机侧汇总 only：未连接/操作真实手机，
> 未 ADB/Fastboot，未 `fastboot boot`，未刷写/写分区/
> 改 GPT·槽位，未重锁，未改 AVB/verity，未上传敏感数据，
> 未改共享看板（本线唯一新增文件为本报告）。所有
> FD/img/内核产物 UNVERIFIED、禁止刷写；探针 NO-GO 不变。
> 计数/哈希引用均带时点，并行落盘可使登记再次漂移。

## 0. 一页结论

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI
  （RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性
  fragment + 原厂 vendor modules → NixOS 最小系统
  （L0 冻结）→ 独立 ESP+linux 双系统 → 桌面门序 G1..G6。
  未跨：① 候选 symvers CRC + protected 交集；
  ② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。
  任一未齐，不得上机、不得刷写、不得划区。
- **V4 后增量性质**：全部为文档集成、判据机检化与决策
  材料层——V4 口径已回填全部共享看板（状态/任务/风险/
  决策/构建/恢复/驱动/主线/路线图/SBOM，append-only，
  历史前缀不变）；dtbo reserved/thermal 判据接回归；
  决策队列与用户回复模板落盘；dropbear 自建路线定版。
  **无新增二进制物料、无门禁跨越**，工具层完成度不得
  折算为 KMI/供给/恢复/探针进度。
- **关键路径仍无结果**：12:07 CST 本线实查
  `artifacts/kmi-candidate-2026-12-24/` 仍为空（无 symvers、
  无 protected/unprotected 两表），
  `firmware/vendor-odm-manifest.tsv` 仍不存在（供给未闭包
  R-070）。不得预称 KMI 通过。

## 1. V4 后增量（主机侧实证/合成级）

- **看板 V4 集成完成**：官改口径（用户 11:59 CST 自述：
  官方基础少量修改、底层与官方通用）与 V4 增量已
  append-only 回填 `PROJECT_STATUS`/`TASK_BOARD`/
  `RISK_REGISTER`/`DECISION_LOG`/`BUILD_MATRIX`/
  `RECOVERY_STATUS`/`DRIVER_MATRIX`/
  `MAINLINE_MIGRATION_ROADMAP`/`ROADMAP`/`SBOM`；
  索引补收覆盖遗漏 0（12:04 CST 时点），CHANGELOG
  批量补记。风险仍至少 **72 条**，最高残余
  R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立不变；
  不新增风险编号防重复计权。
- **dtbo 判据机检化**：reserved-memory 14 项判据
  （样本同一性/覆盖/三处修正/负对照/布局）与 thermal
  解析自测 11/11、battery-guard 阈值登记一致性均已接
  回归（合成夹具，专有样本不进回归，真实样本记 SKIP）。
  合成 PASS 只证判据逻辑，不证运行时 FDT/overlay 合并、
  热区可读或标定；125 °C 占位 trip 禁作电池温度、
  `batt_therm`≠`charger_therm`、阈值登记≠标定不变。
- **决策材料**：[决策队列一页版](DECISION_QUEUE_2026-12-24.md)
  五步顺序不变（① 候选→交集→签名三选一 ② ★备份+异地
  ③ 探针绑哈希授权 ④ 第三方与划区先后 ⑤ GPT 实施），
  ② 为当前唯一需用户拍板项；[回复模板](USER_REPLY_TEMPLATES_2026-12-24.md)
  给出逐项最小回复形态，报选项不连带探针/刷写授权，
  「不必在意」等表述不构成设备授权。
- **dropbear 路线定版**（[DROPBEAR_BUILD](nixos/DROPBEAR_BUILD_2026-12-24.md)）：
  pin `pkgs.dropbear` aarch64 为最终件首选，上游 tarball
  x86_64 自建先行解 T5 阻塞（判定上限 `SMOKE_LOGIC_ONLY`），
  强制 ≥2026.95 + `--enable-bundled-libtom` + 源码双验；
  本机仍无合格二进制，T5 维持 `SMOKE_BLOCKED`，
  真实钥注入为用户动作，空钥 fail-closed。
- **研究包滚动快照**：12:02:56 CST 包 292 条目、
  SHA256 `e29ec4df…3554` 已登记同步（证据哈希
  55/0/1）；12:07 CST 本线实查根目录包已再滚动为
  11,138,127 B、299 条目、SHA256 前缀 `3658d883…`
  （并行重打包进行中，登记同步待集成批，本版不以其
  为定版指针）。firmware 专有内容排除，同卷快照
  不满足异地门禁。

## 2. CI 回归口径（带时点，SKIP 不折入 PASS）

- 最新全套实跑（12:02–12:06 CST 区间）**79 pass /
  1 fail / 9 skip**，唯一 FAIL 为证据哈希登记漂移
  （并行续改所致）；其后证据哈希单跑 **55 PASS /
  0 FAIL / 1 SKIP**（SKIP-LARGE 专有固件包未复算）。
- 据此现行**预期 80/0/9，复跑确认前不得引用为实测**；
  77/0/7 仅作 ED 时点预期、75/0/7 为 EB 实跑历史口径。
  9 项 SKIP：nix/qemu 环境缺失、固件包大文件、mdt
  真实供给、hashtree 真实六分区、calibration 真实录制、
  OTA 真实样本、thermal/reserved 真实样本判据。
- 静态/合成 PASS 不是构建/启动/KMI/恢复/真机验证；
  登记漂移复发 R-072 不关闭。

## 3. 关键路径与未跨之门（不变）

- **ACK 候选构建**：stock + fragment 两版进行中，
  候选目录仍空。关闭标准：两版 symvers 分别对 3905
  必需集 CRC 全等 + protected/unprotected 两表条数及
  与 4189 unsigned + 351 降级 signed 导出的交集入档
  （R-064 残余高）；fragment 7 新增 + 1 pin，TMPFS
  两项 mismatch 时去项二分；签名三选一等两表后定版、
  不得默认。失败/OOM/mismatch 如实报阻塞，
  不静默换基线。
- **供给未闭包**（R-070）：需求侧 369 token 与对账
  脚本齐，vendor/odm 与 WiFi/蓝牙清单未落盘，
  mdt 真实对账 SKIP；专有固件不打包不分发。
  hashtree 仍 2/8（执行准备完成 ≠ 执行，FEC 未验），
  恢复骨干仍未成立；OTA 解析器就绪不关闭 L-006，
  官改 OTA 路径单独评估。
- **官改/super 红线**：7.5 GiB 声明域成因收窄为官改
  重建 LP metadata（具体环节未证），官方同版本样本
  基线维持；不证明逐字节等同 U1，3.5 GiB 尾部与
  声明域余量仍禁用（R-066），R-004 不整体关闭，
  ★备份/异地门禁不豁免。
- **★备份/探针**：整镜像、GPT 快照、NV 加密异地、
  userdata 文件级、异地快照仍缺，采集包哈希与区段
  冻结表均不替代；探针 P-01..P-22 且 P-05M、
  SiPolicy/pstore 定版、当天复测时变项、风险接受、
  绑哈希单独授权仍缺，**NO-GO 不变**，
  「RAM-only = 零写入」维持目标表述降级。

## 4. 仅设计 / 不得宣称清单

- 仅设计：ESP 1 GiB + linux 64 GiB 分区（PL-01..09）、
  桌面 D0–D3/G1..G6、主线 DTS 骨架（未编译）、Mesa
  825 回移/overlay（M0 待决）、中文输入、hashtree
  剩余 6 分区复算、SiPolicy 禁用补丁、区段哈希
  本机采集、dropbear 自建执行批。
- 不得宣称：候选 KMI 已过、UEFI 已在真机执行、任一
  Linux 驱动可用、恢复骨干已成立、采集包/哈希等于
  备份、super 尾部可用、官改等于逐字节等同官方、
  staging 合成等于 SSH 就绪、Mesa checker 等于渲染
  验证、OTA 工具就绪等于 L-006 关闭、80/0/9 已实测、
  静态回归等于启动验证、generation 回滚恢复 Android。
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

主机侧可继续并行：W/J 供给清单、hashtree 真实六分区
执行、dropbear 自建执行批、回归复跑确认 80 口径与
研究包登记同步（集成批，避免共享看板并发）、候选
结果集成。每步互不替代，本报告不授权任何设备动作。
