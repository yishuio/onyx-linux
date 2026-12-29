# ONYX-LINUX 阶段报告 V22（2026-12-24 约 12:55 Asia/Shanghai，并行 MW）

> 承接 [阶段报告 V21](STAGE_REPORT_V21_2026-12-24.md)（约 12:44 CST）。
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
  **V21 后主机侧实质增量密集，但三门仍无一跨越**（见 §1）。
- **关键路径仍无结果（本线实查）**：约 12:55 CST
  `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项，
  无 symvers、无 protected/unprotected 两表），
  不得预称 KMI 通过，签名三选一不得默认。
- **Nix 求值链打通到产物身份（ME/MD/MO）**：
  `nixos/flake.lock` 落仓（593 B，SHA256 `4495f180…965f`，
  本线复算一致），配置只读求值成功；tmpfs 会话 store
  方案定版后，dropbear A2 substitute 本体执行成功，
  身份 `SC_IDENTITY_READY_RUNTIME_NOT_RUN`——S-C 身份
  就绪，**非 `SMOKE_PASS_T5`**，runtime `-V`/`-h` 未跑。
- **供给改判收尾（LZ）**：aw882xx 八 PID token 改判
  `SUPPLIED-EMBEDDED`，369 分布 48/2/8/288/10/2/11，
  onyx 子集 MISSING 19→11；R-070 仍 **6/7 未满足**。
- **新实质发现两项**：`lsm=` 默认净效果为**禁用
  SELinux**（MR，须显式定版）；打包器默认调用可产
  无钥镜像、仅靠运行时停泊兜底（MT，修复线已派）。

## 1. V21 后实质增量（主机侧，均未跨门）

- **flake.lock 落仓 + 配置求值（ME/MM）**：lock v7，
  仅 root+nixpkgs，rev `b0447f79…515c` 带 narHash；
  便携 Nix 2.36.1 只读求值 `onyx-minimal` 成功
  （aarch64-linux、stateVersion 25.11、gzip、dropbear
  2026.95、busybox 1.37.0、systemd 262.2、mesa 26.3.3）。
  新发现：pin 已移除 scripted initrd，
  `boot.initrd.systemd.enable` 失效；合并 kernelParams
  含重复 `loglevel`。MM 三修复后断言失败 3→2
  （余两条为空钥同根 fail-closed），单个 `loglevel=7`，
  journald 改新名；`toplevel.drvPath` 仍 exit 1，
  未绕过。求值不证构建/initrd/UKI/登录/真机。见
  [FLAKE_LOCK_EVAL_ME](nixos/FLAKE_LOCK_EVAL_ME_2026-12-24.md)、
  [FLAKE_FIX_MM](nixos/FLAKE_FIX_MM_2026-12-24.md)。
- **可写 store 定版 + dropbear A2（MD/MO）**：xattr
  阻塞根因实查（`user.hatch_tainted*` 不可移除），
  采用 tmpfs 会话 store（1.5 GiB，单会话原子
  build+inspect+copy-out）；A2 dry-run 7 路径全
  substitute 覆盖后本体执行成功，零 built、全自官方
  cache、签名经 Nix 验证。dropbear/dropbearkey 均
  AArch64、无 libtom 引用（bundled 排除法成立）；
  pin 内 GitHub 归档 src 树与 EQ-1 双验上游 tarball
  **967/967 文件逐一相同**；cache deriver 与本地 drv
  不同、out 相同已双记。未关闭：A4 runtime、A5
  reproducibility、T5 裁定。见
  [NIX_WRITABLE_STORE_MD](nixos/NIX_WRITABLE_STORE_MD_2026-12-24.md)、
  [DROPBEAR_A2_MO](nixos/DROPBEAR_A2_MO_2026-12-24.md)。
- **busybox 形态（MF/MQ）**：pin busybox 1.37.0 默认
  defconfig + **动态链接**，stage1 裸拷不成立；
  `pkgsStatic.busybox` dry-run 1 路径 1.74 MB
  substitute 覆盖、无 interp，远在 32 MiB 上限内。
  ash 默认 PATH 实测含 `/usr/sbin`（强线索级，
  LK 显式 PATH 不撤）；systemdMinimal 无
  bootloader/efi，取 stub 须全量 systemd 262.2，
  Debian 257.13 变量集结论不得平移。applet 集与
  od/grep/ip 冒烟仍未实证。见
  [BUSYBOX_SYSTEMD_PIN_MF](nixos/BUSYBOX_SYSTEMD_PIN_MF_2026-12-24.md)、
  [BUSYBOX_STATIC_DRYRUN_MQ](nixos/BUSYBOX_STATIC_DRYRUN_MQ_2026-12-24.md)。
- **cmdline 默认项审查（MR）**：`lsm=landlock,yama,bpf`
  非无害默认——样本实编 LSM 只有 selinux+bpf，
  ACK r15 源码实证 cmdline 给了 `lsm=` 即不回退，
  净效果仅 bpf 初始化、**SELinux 被禁用**；
  `root=fstab` 与探针打包禁词 `root=` 冲突，MM
  「合并列表是 UKI 单源」收窄为 stage2 单源，
  探针 cmdline 分线定版。候选 A/B/C 待拍板，
  不得保留隐式默认。见
  [CMDLINE_DEFAULTS_MR](nixos/CMDLINE_DEFAULTS_MR_2026-12-24.md)。
- **staging 真件试装（MT）**：登录段物化 + 真脚本 +
  MO 真 dropbear + 运行库裁剪集原路径入树，gzip
  1,461,726 B；空钥三例打包层 rc=2 REJECT。
  **新残余**：两旗标都不给时 rc=0 产无钥镜像，
  构建期防线靠调用纪律；关闭路径已登记、修复线
  已派。未运行 aarch64 dropbear、不宣称 T5。见
  [STAGE1_STAGING_TRIAL_MT](nixos/STAGE1_STAGING_TRIAL_MT_2026-12-24.md)。
- **闭源 DXE 写面 + logfs（LP/MJ）**：FV 内闭源 DXE
  实为 54 件（W1 11/W2 27/W3 16）；7 件链接
  blackbox 日志库、PmicDxe mount logfs，UEFI 日志
  可能写 logfs 分区，gating 未知；FV 字符串零命中
  SetVariable/uefivarstore，无第二变量服务。
  runbook 已增 logfs diff 观测纪律：无基线/非空
  diff/未证 gating 时 RAM-only 为「未证」，一次空
  diff 只证本次未观察。R-068 残余中不变。见
  [CLOSED_DXE_WRITE_SURFACE_LP](boot-chain/CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md)、
  [PROBE_DAY_RUNBOOK](boot-chain/PROBE_DAY_RUNBOOK.md)。
- **FAT SFN 扫描器（MA/MK）**：原始 FAT12/16/32
  目录解析器合成 20/20，SFN-1..4 硬规则覆盖 LC
  新残余的 SFN 别名面；已接入回归。PASS 不替代
  scan-probe-media/P-05M/探针授权。见
  [FAT_SFN_SCAN_MA](boot-chain/FAT_SFN_SCAN_MA_2026-12-24.md)。
- **供给改判与看板对齐（LZ/ML/MN/MP/MG/MI）**：
  EMBEDDED 8 改判后 MISSING 288、子集 11，
  R-070 6/7 未满足；一致性 V19 核心路线无新冲突，
  看板口径回填至 BUILD V12/DECISION V16/SBOM V12/
  RECOVERY V12/路线三件 V13，索引补收 19 件。
  见 [CONSISTENCY_V19](audit/CONSISTENCY_V19_2026-12-24.md)。
- **登记层**：回归接线 batch7 后终跑
  **99 pass / 0 fail / 14 skip**（12:52–12:54 CST，
  total 113，链接 1772/0，证据哈希 57/0/1，
  R-072 不关闭）；研究包仍 LS **402 条目** /
  11,523,076 B / SHA256 `8aef23df…d73`（本线实查
  大小与哈希一致），专有 firmware 与 `tools/`
  排除，同卷不满足异地门禁。见
  [CI_STATIC_CHECKS](ci/CI_STATIC_CHECKS.md)。

## 2. 执行中事项（未出结果，不得预称）

- **ACK 候选构建**：候选目录仍空。关闭标准不变：
  stock/fragment 两版 symvers 分别对 3905 必需集
  CRC 全等 + protected/unprotected 两表条数及与
  4189 unsigned + 351 降级 signed 导出交集入档
  （R-064 残余高）；TMPFS 两项 mismatch 时去项二分；
  失败/OOM/mismatch 如实报阻塞，不静默换基线。
- **Haptics XML 解析、mdt 完整性、蓝牙电压轨、
  包内 CRC/MD5 清单、FEC 真实抽样**（G-D5 另一半）、
  busybox 静态件获取与 applet 求交、打包器默认
  require 修复、登记同步复跑：均在并行线执行中，
  未出最终结果，相关风险不关闭。
- **待拍板未代选**：签名三选一、SiPolicy A/B、
  pstore 三选一（选项 1 仅推荐）、Mesa M0 A/B、
  LSM 定版 A/B/C（MR 建议 A）。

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
  ACF 内嵌等于扬声器保护生效、
  flake 求值等于构建/UKI/登录可用、
  dropbear A2 身份就绪等于 T5 或 SSH 可达、
  静态 busybox dry-run 等于 applet 集已证、
  `lsm=` 默认无害或 SELinux 形态已定版、
  无钥镜像靠运行时停泊等于构建期防线成立、
  闭源 DXE 分级等于整机零写入已证、
  SFN 扫描 PASS 等于任一真实卷干净、
  登记同步等于门禁跨越、generation 回滚恢复 Android。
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
R-070 剩余项、busybox 获取与 staging 复测、
打包器修复、索引/证据同步与研究包再滚动。
每步互不替代，本报告不授权任何设备动作。
