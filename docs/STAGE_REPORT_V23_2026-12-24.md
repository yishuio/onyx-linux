# ONYX-LINUX 阶段报告 V23（2026-12-24 约 13:00 Asia/Shanghai，并行 NE）

> 承接 [阶段报告 V22](STAGE_REPORT_V22_2026-12-24.md)（约 12:55 CST）。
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
  **V22 后主机侧增量以登录链闭合为标志，但三门仍无一跨越**。
- **关键路径仍无结果（本线实查）**：约 13:00 CST
  `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项，
  无 symvers、无 protected/unprotected 两表），
  不得预称 KMI 通过，签名三选一不得默认。
- **dropbear T5 裁定通过（MX/ND）**：qemu-aarch64 下
  pin 目标件 `-V`/`-h` 与 aarch64 server/dbclient/
  busybox ash 回环登录成功、错钥拒绝；ND 按 EK §6
  裁定 **`SMOKE_PASS_T5`**（主机侧登录逻辑 + pin
  aarch64 身份/运行断言），身份升级为
  `SC_IDENTITY_READY_RUNTIME_ASSERTED`。
  **T5 通过 ≠ stage1 SSH 就绪**（见 §1、§4）。
- **busybox 目标件冒烟全过（MU/MX）**：静态 1.37.0
  已获取、applet 并集 15/15；`--list`、`grep -E`、
  `od -An -tx1`、隔离 netns 内 `ip` 地址配置/回读
  均实跑，ash 默认 PATH 目标件实证。
- **两项 V22 残余关闭/推进**：打包器无钥残余已在
  打包层关闭（MV，默认 require、无 opt-out）；
  mdt 在表七集分段完整（LQ），R-070 仍 **6/7 未满足**。
- **登记层滚动**：看板 Nix 链回填（NB，BUILD V13/
  DECISION V17、LSM 入决策队列 V7）；研究包 MZ
  **429 条目** / 11,576,456 B / SHA256
  `272fd0cc…d8`（本线复算大小、条目与哈希一致，
  解包验 429/429 由 MZ 报告），同卷不满足异地门禁。

## 1. V22 后实质增量（主机侧，均未跨门）

- **qemu 获取 + 目标件冒烟（MX）**：评估 apt
  `qemu-user-static`/`qemu-system-arm`/nixpkgs 后，
  采用 Ubuntu noble-updates 官方 `qemu-user`
  `1:8.2.2+ds-0ubuntu1.20`，仅下载+解包（deb 哈希
  与 apt 元数据一致），裁剪至单二进制
  `qemu-aarch64` 落 `tools/qemu-mx/`（重打包须
  排除 `tools/`），未系统安装、未注册 binfmt。
  busybox：`--list` 396 行，grep/od rc=0，netns
  `ip link/addr` 成功、重复 add rc=2 EEXIST 与 LK
  逻辑相容，ash PATH `/sbin:/usr/sbin:/bin:/usr/bin`
  由强线索升级为目标件实证（LK 显式 PATH 不撤）。
  dropbear：sysroot 闭包软链 + `qemu -L`（不
  patchelf），`-V`=`Dropbear v2026.95`，`-h` 含
  `-D/-F/-E/-s/-g/-r/-p`，MO 的 RUNTIME_NOT_RUN
  部分关闭；回环登录 `MX_LOGIN_OK`、uid=0、
  错钥 rc=1 拒绝，临时钥/guest 整目录删除。
  qemu 专属垫片（`/bin/sh` x86 wrapper 转 ash、
  re-exec 降级）如实登记，真机原生无此面。
  见 [QEMU_AARCH64_SMOKE_MX](nixos/QEMU_AARCH64_SMOKE_MX_2026-12-24.md)。
- **T5 裁定（ND）**：SMK-01..09、11、12 全过
  （GB S-A/S-B 双钥/错钥/无钥/权限负例拒登+恢复
  复登/`command=`/chroot/清理），SMK-10 sk 按定版
  记 BLOCKED；S-C 身份齐全（MO pin 2026.95、
  cache 签名、src 967/967、bundled 排除法）；
  MX 补齐 GB 的 dash/x86 偏差另一半。A4 回填：
  manifest `runtime_assertions` 更新为
  `qemu-aarch64`，判定升级
  `SC_IDENTITY_READY_RUNTIME_ASSERTED`，校验器
  本身仍不宣称 T5。**边界**：无单次运行在
  aarch64 目标件跑完 SMK 全矩阵，权限负例/双钥/
  `command=` 在 x86 同版本件完成，等价性靠同版本
  + src 逐文件相同；差异面（`pass-path.patch`
  PATH/LD_LIBRARY_PATH 透传、zlib、bundled 排除法）
  已登记，LD_LIBRARY_PATH 透传须 staging 接线批
  处置；qemu-user 不证 ACK 内核/gadget/NSS/
  devtmpfs/熵源；A5 reproducibility 仍 not-run。
  R-071 版本门子项关闭、残余降为运行时面。
  见 [DROPBEAR_T5_ADJUDICATION_ND](nixos/DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md)。
- **打包器默认 require（MV）**：MT D 例残余在
  打包层关闭——`assemble-initrd`/`assemble-uki`/
  `accept-uki` 三入口未给 `--authorized-keys`
  唯一钥源一律 rc=2 REJECT、无产物，无 opt-out，
  manifest 不再可能为 null；staging 预置手抄钥
  不再能绕过唯一钥源对账。自测 **79/79 PASS**，
  变异校验摘除检查后复现 rc=0 无钥产出，证明
  负例真能失败。真实钥注入仍为用户动作。
  见 [PACKAGER_DEFAULT_REQUIRE_MV](nixos/PACKAGER_DEFAULT_REQUIRE_MV_2026-12-24.md)。
- **mdt 完整性（LQ）**：结论
  `PRESENT_SETS_COMPLETE_STATIC_ONLY`——七集全部
  SUPPLIED（adsp/cdsp/modem/wpss/三 `_dtb`），
  SEG-MISSING/SIZE-MISMATCH/EXTRA 全 0，逐段
  size == `p_filesz`；编号跳号逐一对应
  `p_filesz==0` 空段，属正常形态非缺段；两镜像
  41 组 `.mdt` 全部 SUPPLIED；`wcnss/slpi/spss1t`
  六源零供给仍 `MISSING-unresolved`，不宣称真缺。
  BO §6.4 推进，**R-070 仍 6/7 未满足**；分段
  完整 ≠ PAS/加载/拉起证明。见
  [MDT_COMPLETENESS_LQ](hardware/MDT_COMPLETENESS_LQ_2026-12-24.md)。
- **静态 busybox 获取（MU，V22 时点后确认）**：
  tmpfs 会话 store 单会话获取 `pkgsStatic.busybox`
  1.37.0，1 路径 fetched、零 built、官方签名；
  本体静态链接无 INTERP，applet 并集 **15/15**
  缺失 0（`tc` 不在预期内）；`default.script` 含
  store 绝对路径不得原样入 staging。语法冒烟
  已由 MX 补齐（见上）。见
  [BUSYBOX_STATIC_FETCH_MU](nixos/BUSYBOX_STATIC_FETCH_MU_2026-12-24.md)。
- **一致性 V20 + 看板回填（NA/NB）**：V20 核心
  路线无新冲突，V19 最大口径差已关闭，新最大
  口径差为看板低估 Nix 链进展（方向为低估、
  非放大宣称）；NB 六文件 append-only 回填
  （PROJECT/TASK/BUILD V13/DECISION V17/RISK/
  决策队列 V7 LSM 子决策），回归口径更新至
  LV/MS **99/0/14** 带时点，LSM A/B/C 未代选、
  不得保留隐式默认。见
  [CONSISTENCY_V20](audit/CONSISTENCY_V20_2026-12-24.md)。
- **登记/研究包（MS/MZ）**：证据登记同步后
  57 PASS / 0 FAIL / 1 SKIP（SKIP-LARGE 未复算），
  全套回归第二轮 **99 pass / 0 fail / 14 skip**
  （total 113，链接 1798/0）；研究包 MZ 快照
  约 12:58 CST，429 条目（+27/-0 相对 LS 402），
  排除专有 `firmware/`（仅五件元数据）、`tools/`
  （含 nix-kv/qemu-mx）、`research/`、`backups/`、
  pin 产物树，无 `.ko`/`.tgz`，原子落盘、解包
  429/429。索引/证据登记待集成线同步至新哈希，
  R-072 不关闭。见 [CI_STATIC_CHECKS](ci/CI_STATIC_CHECKS.md)。

## 2. 执行中事项（未出结果，不得预称）

- **ACK 候选构建**：候选目录仍空。关闭标准不变：
  stock/fragment 两版 symvers 分别对 3905 必需集
  CRC 全等 + protected/unprotected 两表条数及与
  4189 unsigned + 351 降级 signed 导出交集入档
  （R-064 残余高）；TMPFS 两项 mismatch 时去项二分；
  失败/OOM/mismatch 如实报阻塞，不静默换基线。
- **Haptics XML 解析、包内 CRC/MD5 清单、FEC
  真实抽样**（G-D5 另一半）、索引补收+MZ 登记
  同步：均在并行线执行中，未出最终结果，
  相关风险不关闭。蓝牙电压轨审计（LR）文档
  已落盘，结论以其报告/集成回填为准，
  本报告不预述。
- **待拍板未代选**：签名三选一、SiPolicy A/B、
  pstore 三选一（选项 1 仅推荐）、Mesa M0 A/B、
  LSM 定版 A/B/C（MR 建议 A，NB 已入决策队列）。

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
  + hashtree 8/8 ≠ 恢复成立，FEC/CRC-MD5 另一半
  未关，设备 ARB/U1 未验，第三方 Recovery 仅辅助。
  风险仍至少 **72 条**，②★备份+异地为当前唯一需
  用户拍板项。

## 4. 不得宣称清单（增补）

- 不得宣称：候选 KMI 已过、UEFI 已在真机执行、
  任一 Linux 驱动可用、恢复骨干已成立、
  hashtree 8/8 等于 FEC 有效或可刷、
  供给 48/8/288 等于供给闭包（R-070 未满）、
  mdt 分段完整等于远程处理器可拉起、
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
  登记同步/研究包滚动等于门禁跨越、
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

主机侧可继续并行：候选结果集成、FEC/CRC-MD5 收尾、
R-070 剩余项、staging 接线批（LD_LIBRARY_PATH
透传处置、闭包裁剪）、索引/证据同步与研究包再滚动。
每步互不替代，本报告不授权任何设备动作。
